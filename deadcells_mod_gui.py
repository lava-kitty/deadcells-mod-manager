#!/usr/bin/env python3
"""
Dead Cells v1.0 Mod Manager - graphical interface
=================================================
Starts a small local server (this computer only) and opens the mod manager
page in a window. Uses only the Python standard library, so it runs the same
on Linux and Windows.

All mod data and patching logic comes from deadcells_v1_modder.py, which sits
next to this file. Text edited here (mod names, before/after descriptions,
type, topic group) is written back into that script.

    python3 deadcells_mod_gui.py            open the window
    python3 deadcells_mod_gui.py --tab      open in a normal browser tab
    python3 deadcells_mod_gui.py --dir DIR  game folder
"""

import sys
import os

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:            # embedded Windows Python does not add it
    sys.path.insert(0, HERE)

import argparse
import ast
import importlib
import importlib.util
import json
import re
import secrets
import shutil
import subprocess
import threading
import time
import webbrowser
import hashlib
import io
import urllib.request
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

import deadcells_v1_modder as M

SCRIPT_PATH = os.path.abspath(M.__file__)
MODS_PATH = os.path.join(HERE, "deadcells_mods.py")    # the mods' texts and bytes; part of the script in players' copies
if not os.path.isfile(MODS_PATH):
    MODS_PATH = SCRIPT_PATH
HTML_PATH = os.path.join(HERE, "deadcells_mod_gui.html")
CONFIG_PATH = os.path.join(HERE, "dc_mod_gui.json")
DEFAULT_PORT = 8377

# ---- updates ---------------------------------------------------------
PACK_VERSION = "0.13.2"         # release tag = "v" + this (dc-make-release.py reads it)
UPDATE_REPO = "lava-kitty/deadcells-mod-manager"
# Ed25519 public key of the pack author. An update is only installed when its
# signature checks out with this key, so a hacked GitHub account or download
# can't push code to players. The private key never leaves the author's PC.
UPDATE_PUBKEY = "0a3ed15d81aedc25f6988a1f17c8a340d8b69f6f94526eca98d20a87b4a0d05d"
UPDATE_ZIP = "DeadCellsModManager-update.zip"
UPDATE_SIG = "DeadCellsModManager-update.sig"
UPDATE_NOTES = "DeadCellsModManager-notes.json"   # signed patch notes of every version
# the only files an update may write (never game files or saves)
UPDATE_FILES = ("deadcells_v1_modder.py", "deadcells_mod_gui.py", "deadcells_mod_gui.html",
                "Start Mod Manager.sh", "Start Mod Manager.bat", "README.md", "LICENSE")
UPDATE_REQUIRED = UPDATE_FILES[:3]
OLD_VERSION_DIR = os.path.join(HERE, "previous version")
SAVE_BACKUPS = os.path.join(HERE, "save backups")


# ----------------------------------------------------------------------
# Editing the mods file (deadcells_mods.py) in place
# ----------------------------------------------------------------------
class SourceEdit:
    """Replace single literals in the modder script without touching anything
    else. Each edit is located with the Python parser, and the result is only
    written when the new file parses to exactly the expected tree."""

    _NL = re.compile(rb"\r\n|\r|\n")
    _backed_up = False

    def __init__(self, path):
        self.path = path
        with open(path, "rb") as f:
            self.raw = f.read()
        self.tree = ast.parse(self.raw)
        self.starts = [0] + [m.end() for m in self._NL.finditer(self.raw)]
        self.subs = []

    def _span(self, node):
        return (self.starts[node.lineno - 1] + node.col_offset,
                self.starts[node.end_lineno - 1] + node.end_col_offset)

    def top(self, name):
        for n in self.tree.body:
            if isinstance(n, ast.Assign) and len(n.targets) == 1 and getattr(n.targets[0], "id", None) == name:
                return n.value
        raise KeyError(name)

    @staticmethod
    def dict_get(d, key):
        if isinstance(d, ast.Dict):
            for k, v in zip(d.keys, d.values):
                if isinstance(k, ast.Constant) and k.value == key:
                    return v
        return None

    def find_dict(self, list_name, key, value):
        for d in self.top(list_name).elts:
            v = self.dict_get(d, key)
            if isinstance(v, ast.Constant) and v.value == value:
                return d
        raise KeyError(f"{list_name}[{key}={value!r}]")

    def set_str(self, node, value):
        if not (isinstance(node, ast.Constant) and isinstance(node.value, str)):
            raise ValueError("this text is not a plain string in the script; edit the script by hand")
        if node.value == value:
            return
        self.subs.append((*self._span(node), json.dumps(value, ensure_ascii=False).encode("utf-8")))
        node.value = value

    def set_generated_text(self, num, key, value):
        """Store text for a mod built by code (not a PATCHES literal) in the
        GENERATED_TEXT dict literal: the whole dict is rewritten."""
        for n in self.tree.body:
            if isinstance(n, ast.Assign) and len(n.targets) == 1 and getattr(n.targets[0], "id", None) == "GENERATED_TEXT":
                break
        else:
            raise ValueError("GENERATED_TEXT is missing from the script; this mod's text can't be edited here")
        data = ast.literal_eval(n.value)
        if data.get(num, {}).get(key) == value:
            return
        data.setdefault(num, {})[key] = value
        lines = ["{"]
        for k in sorted(data):
            lines.append(f"    {k}: {{")
            for f, v in data[k].items():
                lines.append(f"        {json.dumps(f)}: {json.dumps(v, ensure_ascii=False)},")
            lines.append("    },")
        text = "\n".join(lines) + "\n}" if data else "{}"
        self.subs.append((*self._span(n.value), text.encode("utf-8")))
        n.value = ast.parse(text, mode="eval").body

    def set_int_list(self, node, values):
        if not (isinstance(node, ast.List) and all(isinstance(e, ast.Constant) for e in node.elts)):
            raise ValueError("unexpected list format in the script")
        self.subs.append((*self._span(node), repr(list(values)).encode("ascii")))
        node.elts = [ast.Constant(v) for v in values]

    def commit(self):
        if not self.subs:
            return False
        new = self.raw
        for start, end, text in sorted(self.subs, reverse=True):
            new = new[:start] + text + new[end:]
        if ast.dump(ast.parse(new)) != ast.dump(self.tree):
            raise ValueError("edit check failed, nothing was written")
        if not SourceEdit._backed_up:
            with open(f"{self.path}.bak_gui_{time.strftime('%Y%m%d_%H%M%S')}", "wb") as f:
                f.write(self.raw)
            SourceEdit._backed_up = True
        tmp = self.path + ".tmp"
        with open(tmp, "wb") as f:
            f.write(new)
            f.flush()
            os.fsync(f.fileno())
        try:
            shutil.copymode(self.path, tmp)
        except OSError:
            pass
        os.replace(tmp, self.path)
        return True


# ----------------------------------------------------------------------
# Settings file (dc_mod_gui.json next to this script)
# ----------------------------------------------------------------------
def config_load():
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def config_set(**kw):
    d = config_load()
    d.update(kw)
    try:
        M.write_json(CONFIG_PATH, d)
    except OSError:
        pass


# ----------------------------------------------------------------------
# Ed25519 signature check (RFC 8032), standard library only
# ----------------------------------------------------------------------
_P = 2 ** 255 - 19
_Q = 2 ** 252 + 27742317777372353535851937790883648493
_D = -121665 * pow(121666, _P - 2, _P) % _P
_I = pow(2, (_P - 1) // 4, _P)


def _xrecover(y, sign):
    x2 = (y * y - 1) * pow(_D * y * y + 1, _P - 2, _P) % _P
    if x2 == 0:
        return None if sign else 0
    x = pow(x2, (_P + 3) // 8, _P)
    if (x * x - x2) % _P:
        x = x * _I % _P
    if (x * x - x2) % _P:
        return None
    return _P - x if (x & 1) != sign else x


def _padd(a, b):
    x1, y1, z1, t1 = a
    x2, y2, z2, t2 = b
    A = (y1 - x1) * (y2 - x2) % _P
    B = (y1 + x1) * (y2 + x2) % _P
    C = t1 * 2 * _D * t2 % _P
    D = z1 * 2 * z2 % _P
    E, F, G, H = B - A, D - C, D + C, B + A
    return (E * F % _P, G * H % _P, F * G % _P, E * H % _P)


def _pmul(s, pt):
    acc = (0, 1, 1, 0)
    while s:
        if s & 1:
            acc = _padd(acc, pt)
        pt = _padd(pt, pt)
        s >>= 1
    return acc


def _pdecode(b):
    y = int.from_bytes(b, "little")
    sign, y = y >> 255, y & ((1 << 255) - 1)
    if y >= _P:
        return None
    x = _xrecover(y, sign)
    return None if x is None else (x, y, 1, x * y % _P)


_GY = 4 * pow(5, _P - 2, _P) % _P
_G = (_xrecover(_GY, 0), _GY, 1, _xrecover(_GY, 0) * _GY % _P)


def ed25519_verify(pub, msg, sig):
    if len(pub) != 32 or len(sig) != 64:
        return False
    A, R = _pdecode(pub), _pdecode(sig[:32])
    s = int.from_bytes(sig[32:], "little")
    if A is None or R is None or s >= _Q:
        return False
    h = int.from_bytes(hashlib.sha512(sig[:32] + pub + msg).digest(), "little") % _Q
    l, r = _pmul(s, _G), _padd(R, _pmul(h, A))
    return (l[0] * r[2] - r[0] * l[2]) % _P == 0 and (l[1] * r[2] - r[1] * l[2]) % _P == 0


def update_message(repo, version, sha256):
    """The exact text the author signs (same as dc-sign-release.py)."""
    return f"DCMM-UPDATE-1\n{repo}\n{version}\n{sha256}\n".encode()


def notes_message(repo, notes):
    """The exact text the author signs for the patch notes (same as dc-sign-release.py)."""
    return f"DCMM-NOTES-1\n{repo}\n{notes}".encode()


def signed_by_author(msg, sig_hex):
    try:
        return ed25519_verify(bytes.fromhex(UPDATE_PUBKEY), msg, bytes.fromhex(str(sig_hex)))
    except ValueError:
        return False


# ----------------------------------------------------------------------
# Updates from GitHub Releases: checked automatically, installed on click
# ----------------------------------------------------------------------
def _vtuple(v):
    v = str(v).strip().lstrip("vV")
    if not re.fullmatch(r"\d+(\.\d+){0,3}", v):
        return None
    t = tuple(int(x) for x in v.split("."))
    return t + (0,) * (4 - len(t))


def _safe_url(url):
    # https only; plain http only to this computer (local tests)
    return url.startswith("https://") or url.startswith("http://127.0.0.1:")


def _fetch(url, limit, accept="*/*"):
    if not _safe_url(url):
        raise ValueError("refusing a non-https address")
    req = urllib.request.Request(url, headers={"User-Agent": f"DeadCellsModManager/{PACK_VERSION}",
                                               "Accept": accept})
    with urllib.request.urlopen(req, timeout=20) as r:
        if not _safe_url(r.geturl()):
            raise ValueError("the download was redirected to a non-https address")
        data = r.read(limit + 1)
    if len(data) > limit:
        raise ValueError("the download is larger than expected")
    return data


class Updater:
    # the list, not /releases/latest: GitHub leaves pre-releases out of "latest"
    API = os.environ.get("DCMM_UPDATE_API") or f"https://api.github.com/repos/{UPDATE_REPO}/releases?per_page=100"

    def __init__(self, app):
        self.app = app
        self.checking = False
        self.available = None     # {"version", "zip", "sig"}
        # every version's text, newest first. Only signed text is ever saved under this name
        # ("patch_notes", used up to 0.11.1, was not signed)
        self.notes = config_load().get("signed_notes", [])
        self.notes_fresh = False  # fetched in this session (else: the copy saved last time)
        self.notes_error = ""
        self.error = ""
        self.latest = False       # the last check found nothing newer
        self.installed = None     # version installed in this session (restart pending)
        self.html = None          # page served after an update (the running server is still the old one)

    @staticmethod
    def blocked():
        """Why this copy can't update itself ("" = it can)."""
        if os.path.isdir(os.path.join(HERE, ".git")):
            return "Updates are off in a git checkout: use git pull."
        try:
            with open(SCRIPT_PATH, "r", encoding="utf-8") as f:
                if '_Orig("' not in f.read():
                    return "dev"    # the pack author's copy: blocked, no message
        except OSError:
            return "Updates are off: the mod list script can't be read."
        return ""

    @staticmethod
    def enabled():
        return config_load().get("update_check", True) is not False

    def state(self):
        a = self.available
        return {"version": PACK_VERSION, "check": self.enabled(), "blocked": self.blocked(),
                "checking": self.checking, "error": self.error, "latest": self.latest,
                "installed": self.installed,
                "available": {"version": a["version"]} if a else None,
                "notes": self.notes, "notesFresh": self.notes_fresh, "notesError": self.notes_error}

    def check_async(self):
        if not self.installed and not self.blocked():
            self._start_check()

    def load_notes(self):
        """The patch notes window was opened. Also works in copies that can't update."""
        if not self.notes_fresh:
            self._start_check()

    def _start_check(self):
        if not self.checking:
            self.checking = True
            threading.Thread(target=self._check, daemon=True).start()

    @staticmethod
    def _published(rels):
        """The published releases, highest version number first, pre-releases included."""
        rels = [r for r in rels if not r.get("draft") and _vtuple(r.get("tag_name", ""))]
        return sorted(rels, key=lambda r: _vtuple(r["tag_name"]), reverse=True)

    @staticmethod
    def _assets(rel):
        return {a.get("name"): a.get("browser_download_url", "") for a in rel.get("assets", [])}

    def _load_notes(self, rels):
        """Get the newest signed patch notes and remember them, also on disk so they can be
        read offline. The release text on GitHub itself is not signed, so it is never shown."""
        try:
            url = next((a[UPDATE_NOTES] for a in map(self._assets, rels) if a.get(UPDATE_NOTES)), None)
            if not url:
                raise ValueError("No signed patch notes found")
            d = json.loads(_fetch(url, 4 << 20))
            if not signed_by_author(notes_message(UPDATE_REPO, d["notes"]), d["sig"]):
                raise ValueError("The signature of the new patch notes is wrong, so they are not shown")
            notes = json.loads(d["notes"])
        except Exception as e:  # noqa: BLE001 - offline, damaged file, ...
            self.notes_error = str(e) if type(e) is ValueError else "The patch notes could not be downloaded"
            return
        if notes != self.notes:
            config_set(signed_notes=notes)
        self.notes, self.notes_fresh, self.notes_error = notes, True, ""

    def _offer(self, rel):
        """Offer this release as an update if it is newer than this copy."""
        ver = rel["tag_name"].strip().lstrip("vV")
        if _vtuple(ver) <= _vtuple(PACK_VERSION):
            self.available, self.latest = None, True
            return
        assets = self._assets(rel)
        if not (assets.get(UPDATE_ZIP) and assets.get(UPDATE_SIG)):
            raise ValueError(f"release v{ver} has no update files")
        self.available, self.latest = {"version": ver, "zip": assets[UPDATE_ZIP], "sig": assets[UPDATE_SIG]}, False

    def _check(self):
        try:
            rels = self._published(json.loads(_fetch(self.API, 8 << 20, "application/vnd.github+json")))
            if not rels:
                self.available, self.latest, self.error = None, False, "no releases found"
                return
            self._load_notes(rels)
            if self.enabled() and not self.installed and not self.blocked():
                self._offer(rels[0])
            self.error = ""
        except Exception as e:  # noqa: BLE001 - offline, rate limit, private repo, ...
            code = getattr(e, "code", None)
            self.error = ("no releases found" if code == 404 else
                          f"GitHub answered {code}" if code else
                          f"could not reach GitHub ({getattr(e, 'reason', e)})")
            if not self.notes_fresh:
                self.notes_error = "GitHub can't be reached"
        finally:
            self.checking = False

    def _download(self):
        """Fetch and verify the update. Returns {name: bytes}. Raises on any problem."""
        a = self.available
        sig = json.loads(_fetch(a["sig"], 64 * 1024))
        blob = _fetch(a["zip"], 40 * 1024 * 1024)
        digest = hashlib.sha256(blob).hexdigest()
        if not (sig.get("repo") == UPDATE_REPO and sig.get("version") == a["version"]
                and sig.get("sha256") == digest
                and signed_by_author(update_message(UPDATE_REPO, a["version"], digest), sig.get("sig", ""))):
            raise ValueError("the update's signature is wrong, so it was NOT installed. "
                             "Download the mod manager again from its GitHub page.")
        files = {}
        with zipfile.ZipFile(io.BytesIO(blob)) as z:
            for info in z.infolist():
                if info.is_dir():
                    continue
                if info.filename not in UPDATE_FILES or info.filename in files:
                    raise ValueError(f"unexpected file in the update: {info.filename!r}")
                if info.file_size > 20 * 1024 * 1024:
                    raise ValueError(f"{info.filename} in the update is too large")
                files[info.filename] = z.read(info)
        missing = [n for n in UPDATE_REQUIRED if n not in files]
        if missing:
            raise ValueError("the update is missing " + ", ".join(missing))
        for n in ("deadcells_v1_modder.py", "deadcells_mod_gui.py"):
            ast.parse(files[n])
        m = re.search(rb'^PACK_VERSION = "([^"]+)"', files["deadcells_mod_gui.py"], re.M)
        if not m or m.group(1).decode() != a["version"]:
            raise ValueError("the update's version number doesn't match its release")
        return files

    @staticmethod
    def _write_files(files):
        for name, data in files.items():
            dst = os.path.join(HERE, name)
            tmp = dst + ".update-tmp"
            with open(tmp, "wb") as f:
                f.write(data)
            if os.name != "nt" and name.endswith((".py", ".sh")):
                os.chmod(tmp, 0o755)
            os.replace(tmp, dst)

    @staticmethod
    def _mods_now(app):
        """The mods that are on ({id: name}; numbers can change between versions) and their settings."""
        mgr, st = app.mgr, app.statuses()
        on = {n for n, s in st.items() if s == "ON"} | set(M.broken_mods(mgr))
        params = [prm["key"] for p in M.PATCHES if p["num"] in on for r in p["regions"] for prm in r.get("params", [])]
        return {"on": {M.PATCH_BY_NUM[n]["id"]: M.PATCH_BY_NUM[n]["name"] for n in sorted(on)}, "velocity": mgr.get_velocity_scale() if st.get(17) == "ON" else None,
                "combo": mgr.get_combo_bonus(), "params": {key: mgr.get_param(key) for key in params}}

    @staticmethod
    def _keep_old_files():
        """Copy the current files to "previous version". Returns the names copied."""
        os.makedirs(OLD_VERSION_DIR, exist_ok=True)
        kept = [name for name in UPDATE_FILES if os.path.isfile(os.path.join(HERE, name))]
        for name in kept:
            shutil.copy2(os.path.join(HERE, name), os.path.join(OLD_VERSION_DIR, name))
        return kept

    def _mods_back_on(self, app, before):
        """Load the new mod list, turn the same mods on in it and write the game files."""
        app.reload_modder()
        mgr = app.mgr
        M.apply_preset(mgr, {M.num_of(i) for i in before["on"]} - {None}, before["velocity"])
        for key, raw in before["params"].items():
            try:
                mgr.set_param(key, raw)
            except Exception:  # noqa: BLE001 - setting gone in the new version
                pass
        try:
            if before["combo"] not in (None, mgr.get_combo_bonus()):
                mgr.set_combo_bonus(before["combo"])
        except Exception:  # noqa: BLE001
            pass
        if not app.save():
            raise OSError("the game files could not be written (is the game running?)")

    @staticmethod
    def _undo_files(app, files, kept):
        """The update went wrong: old files back, files it added gone, game files read again."""
        for name in UPDATE_FILES:
            if name in kept:
                shutil.copy2(os.path.join(OLD_VERSION_DIR, name), os.path.join(HERE, name))
            elif name in files:
                try:
                    os.remove(os.path.join(HERE, name))
                except OSError:
                    pass
        try:
            app.reload_modder()
            app.mgr.load_files()
            app._note_files()
        except Exception:  # noqa: BLE001
            pass

    def _fail(self, text):
        self.error = text
        self.app.msgs.append(text)

    def install(self):
        """Download, verify, swap the files and switch the same mods back on.
        Called with app.lock held."""
        app = self.app
        if self.blocked() or not self.available or self.installed:
            app.msgs.append(self.blocked() or "No update to install.")
            return
        if app.mgr is None:
            app.msgs.append("Pick the game folder first.")
            return
        try:
            files = self._download()
        except Exception as e:  # noqa: BLE001
            return self._fail(f"Update failed: {e}")
        before = self._mods_now(app)
        try:
            kept = self._keep_old_files()
        except OSError as e:
            return self._fail(f"Update not installed: the current version could not be copied ({e.strerror or e}).")
        # 1. every mod off with the OLD definitions (in memory only)
        M.apply_preset(app.mgr, set())
        left = [n for n, s in app.statuses().items() if s in ("ON", "CONFLICT")]
        if left:
            app.mgr.load_files()
            return self._fail("Update not installed: these mods could not be turned off first: "
                              + ", ".join(f"#{n}" for n in left))
        # 2. write the new files, same mods on again
        try:
            with open(HTML_PATH, "rb") as f:
                old_html = f.read()
        except OSError:
            old_html = None
        try:
            self._write_files(files)
            self._mods_back_on(app, before)
        except Exception as e:  # noqa: BLE001
            self._undo_files(app, files, kept)
            return self._fail(f"Update failed, the old version was put back: {e}")
        self.html = old_html
        self.installed, self.available, self.error = self.available["version"], None, ""
        app.new_mods_on()
        self._report_installed(before["on"])

    def _report_installed(self, on):
        st = self.app.statuses()
        gone = [name for i, name in on.items() if M.num_of(i) is None]
        lost = [name for i, name in on.items() if st.get(M.num_of(i), "ON") != "ON"]
        msg = f"Updated to v{self.installed}. Close the mod manager and open it again to finish. New and changed mods are listed on the start screen."
        if gone:
            msg += " Removed in this version: " + ", ".join(gone) + "."
        if lost:
            msg += " Could not turn back on: " + ", ".join(lost) + "."
        self.app.msgs.append(msg)


# ----------------------------------------------------------------------
# Application state
# ----------------------------------------------------------------------
def _mtime(path):
    try:
        return os.stat(path).st_mtime_ns
    except OSError:
        return 0


def part2_gear():
    """tools/rotg/gearini.py, or None in a copy of the pack without it"""
    path = os.path.join(M.DeadCellsModManager.part2_tools(), "gearini.py")
    if not os.path.isfile(path):
        return None
    spec = importlib.util.spec_from_file_location("gearini", path)
    gear = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gear)
    return gear


def part2_items():
    """What the page shows as Rise of the Giant's lists: weapons, mutations and what the new enemies drop."""
    gear = part2_gear()
    no = gear.not_wanted() if gear else []
    return gear and {"all": gear.wanted(), "list": [{"id": i, "name": n, "on": on, "part": "no" if i in no else "mutation" if i.startswith("P_") else "weapon"}
                                                    for i, n, on in gear.items()],
                     "drops": gear.drops_wanted(), "dropList": [{"id": i, "name": f"{item} ({mob})", "on": on} for i, item, mob, on in gear.drops() if i.split(":")[2] not in no]}


def unlocks_of(num):
    """What "Unlock now" offers for a mod (UNLOCKS in deadcells_saves.py, plus Rise of the Giant's new items that are on)"""
    out = list(M.UNLOCKS.get(num, []))
    gear = part2_gear() if num == M.DeadCellsModManager.PART2 else None
    items = [(i, n) for i, n, on in gear.items() if on] if gear and gear.wanted() else []
    return out + [M.item_unlock(items)] if items else out


class App:
    def __init__(self, game_dir=None, editor=False):
        self.editor = editor      # --editor: text editing allowed (pack author only)
        self.lock = threading.RLock()
        self.mgr = None
        self.error = None
        self.msgs = []
        self.seen = {}
        self.show_hidden = False  # secret Ctrl+Shift+H in the page
        self.slots = []           # save slots for the "Unlock now" window, read when it opens
        self._start_choices()
        self.upd = Updater(self)
        self.start_dir = game_dir
        self.loaded = False       # was a game open before? Then the mod list has its bytes in it
        self.restart = False      # the mods were changed while the game was running
        self.asked = None         # the folder the player typed, while its game can't be used
        self.typo = None          # or why there is no game in it
        self.find_game()

    # ---- game folder ---------------------------------------------------
    def find_game(self):
        game_dir, found = self.start_dir or self._saved_dir(), False
        if not game_dir:
            game_dir = M.find_default_game_dir()
            found = game_dir != "." and M.is_v1_0(game_dir)      # not ".": a copied game folder must not point back
        self.open_dir(game_dir, remember=found)

    @staticmethod
    def other_copies(game_dir):
        """The Dead Cells copies on this PC that don't get the mods, and why they can't ("problem", empty = they could)"""
        out = []
        for d in M.game_copies():
            if os.path.realpath(d) != os.path.realpath(game_dir):
                mgr, problem = M.DeadCellsModManager(d), ""
                try:
                    mgr.verify_environment()
                except (OSError, ValueError) as e:
                    problem = str(e)
                out.append({"dir": mgr.game_dir, "platform": mgr.platform, "linux": mgr.linux, "problem": problem})
        return out

    @staticmethod
    def _saved_dir():
        d = config_load().get("game_dir")
        return d if isinstance(d, str) and M.has_game(d) else None

    def choose_dir(self, game_dir):
        """The player picked this folder"""
        game_dir, before = os.path.expanduser(str(game_dir).strip().strip('"')), self.error
        ok = self.open_dir(game_dir, remember=True)
        self.asked = self.typo = None
        if ok:
            return
        if self.mgr:
            self.msgs.append(self.error)
        elif M.has_game(game_dir):
            self.asked = game_dir
        else:
            self.typo, self.error = self.error, before

    def open_dir(self, game_dir, remember=False):
        global M
        mgr = M.DeadCellsModManager(game_dir)
        try:
            mgr.verify_environment()
        except (OSError, ValueError) as e:
            self.error = str(e)
            return False
        if self.loaded:           # start with a clean mod list
            M = importlib.reload(M)
            mgr = M.DeadCellsModManager(game_dir)
        self.loaded = True
        try:
            mgr.load_files()
        except Exception as e:  # noqa: BLE001 - shown to the user
            # any other error = the files are there but can't be read as Dead Cells
            self.error = str(e) if isinstance(e, OSError) else mgr.damaged(f"A file of this {mgr.platform} copy is damaged.")
            if self.mgr:
                self.reload_modder()
            return False
        self.mgr, self.error = mgr, None
        self._note_files()
        try:
            if mgr.exe_dirty:
                self.msgs.append("modmanager_code.dat is missing or damaged, so it's unknown which mods are in the game. "
                                 "Turn your preset on again.")
            self.msgs += mgr.create_backups_if_missing()
        except OSError as e:
            self.msgs.append(f"Could not create backups: {e}")
        if remember:
            config_set(game_dir=mgr.game_dir)
        self.new_mods_on()
        return True

    # ---- staying in sync with the files on disk -----------------------
    def _note_files(self):
        self.seen = {p: _mtime(p) for p in (*self._game_files(), SCRIPT_PATH, MODS_PATH)}

    def _game_files(self):
        return self.mgr.game_exe, self.mgr.exe_path, self.mgr.lib_path, self.mgr.pak_path

    def _note_scripts(self):
        self.seen.update({p: _mtime(p) for p in (SCRIPT_PATH, MODS_PATH)})

    def reload_modder(self):
        """Re-read the modder script (after a text edit here, or when it was
        changed outside), keeping the loaded game files."""
        global M
        old = self.mgr
        for path in {SCRIPT_PATH, MODS_PATH}:
            try:   # a same-size edit within the same second would reuse the stale .pyc
                os.remove(importlib.util.cache_from_source(path))
            except OSError:
                pass
        M = importlib.reload(M)
        new = M.DeadCellsModManager(old.game_dir)
        for attr in ("exe_data", "pak_data", "exe_dirty", "pak_dirty", "exe_ranges", "pak_ranges", "platform", "part2", "part2_mods"):
            setattr(new, attr, getattr(old, attr))
        if hasattr(new, "_resolve_originals"):   # published copy: fill in the _Orig placeholders
            new._resolve_originals()
        self.mgr = new
        self._note_scripts()
        hook = os.path.join(HERE, "tools", "after-edit")     # only on the pack author's PC
        if self.editor and os.path.exists(hook) and subprocess.run([hook]).returncode:
            self.msgs.append("The mod list for GitHub could not be rebuilt")

    def sync(self):
        if self.mgr is None:
            self.find_game()         # the player may have fixed it in Steam by now
            if self.mgr is None and self.asked:
                self.choose_dir(self.asked)      # keeps the message about that folder
            return
        if any(_mtime(p) != self.seen.get(p) for p in (SCRIPT_PATH, MODS_PATH)):
            try:
                self.reload_modder()
                self.msgs.append("Mod list reloaded (the script changed)")
            except Exception as e:  # noqa: BLE001
                self._note_scripts()
                self.msgs.append(f"Could not reload the script: {e}")
        downloading = self.mgr.steam and M.steam_install(self.mgr.game_dir)[1] == "running"      # Steam swaps the files at the end
        if downloading or any(_mtime(p) != self.seen.get(p) for p in self._game_files()):
            try:
                M.DeadCellsModManager(self.mgr.game_dir).verify_environment()        # a new one: it can be another build now
            except (OSError, ValueError) as e:       # another version now, or broken: never write into it
                self.mgr, self.error = None, str(e)
                return
            try:
                self.mgr.load_files()
                self.msgs.append("Game files changed outside this window, reloaded")
            except Exception as e:  # noqa: BLE001 - e.g. Steam is just writing them
                self.msgs.append(f"Could not re-read the game files: {e}")
            self._note_files()

    def save(self):
        """Write pending byte changes. Returns False (and resyncs) on failure."""
        try:
            self.mgr.save_files()
            self._note_files()
        except OSError as e:
            self.msgs.append(M.write_problem(e, self.mgr.game_dir))
        except Exception as e:  # noqa: BLE001 - the game's code could not be built; no file was written yet
            self.msgs.append(f"Error: could not put the mods into the game, nothing was changed ({type(e).__name__}: {e})")
        else:
            self._mods_in(False)               # state() sets it again if any are on
            self.restart = M.game_running(self.mgr.game_dir)
            return True
        try:
            self.mgr.load_files()
        except OSError:
            pass
        self._note_files()
        return False

    def statuses(self):
        return {p["num"]: self.mgr.get_patch_status(p) for p in M.PATCHES}

    # ---- the player's own choices (kept by mod id in the settings file) ----
    # turned_off = mods switched off by hand: built-in presets leave them off
    # known_mods = mods the player has seen: the others are "new" on the start screen
    # preset_in = the preset picked last, by game folder: its new mods are turned on after an update
    # known_changes = the MOD_CHANGES texts the player has seen, by mod id
    # renumbered = came from 0.10.0 or older, whose updater can turn on wrong mods
    @staticmethod
    def _start_choices():
        cfg = config_load()
        if "known_mods" not in cfg:
            old = bool(cfg) or os.path.isdir(OLD_VERSION_DIR)
            config_set(known_mods=M.OLD_IDS if old else [p["id"] for p in M.PATCHES if p["num"] not in M.HIDDEN_MODS],
                       known_changes={} if old else M.MOD_CHANGES, renumbered=old)

    def turned_off(self, st):
        return {M.num_of(i) for i in config_load().get("turned_off", [])} - {None} - {n for n, s in st.items() if s == "ON"}

    def remember_off(self, nums=()):
        """Add these mods to the ones turned off by hand, and drop those that are on."""
        off = self.turned_off(self.statuses()) | set(nums)
        config_set(turned_off=[M.PATCH_BY_NUM[n]["id"] for n in sorted(off)])

    def preset_mods(self, pr, st):
        """(mods to turn on, mods left out because the player turned them off)"""
        full = M.preset_closure(pr["mods"])
        mods = M.preset_closure(full - self.turned_off(st)) if pr["builtin"] else full
        return mods, sorted(full - mods)

    def chosen_preset(self, st):
        """The built-in preset this copy is on, also with mods added or turned off by hand since (None = the player's own choice)."""
        cfg = config_load()
        known = {M.num_of(i) for i in cfg.get("known_mods", [])}
        on = {n for n, s in st.items() if s == "ON"}
        presets, pid = M.all_presets(), cfg.get("preset_in", {}).get(os.path.realpath(self.mgr.game_dir))
        if pid:
            fits = [pr for pr in presets if pr["id"] == pid]
        else:       # picked before 0.13.2, which didn't store it: everything they knew and didn't turn off is on
            extras = {x["num"] for x in M.HOME_SCREEN["toggles"]}
            if any(M.preset_closure(pr["mods"]) - extras == on - extras for pr in presets if not pr["builtin"]):
                return None
            fits = [pr for pr in presets if self.preset_mods(pr, st)[0] & known <= on]
        # with most of it turned off again it is no longer that preset
        mostly_on = lambda mods: len(mods & on) * 2 > len(mods)
        return max((pr for pr in fits if pr["builtin"] and mostly_on(M.preset_closure(pr["mods"]) & known)),
                   key=lambda pr: len(pr["mods"]), default=None)

    def new_mods_on(self):
        """Turn on the new mods of the preset in use, except those turned off by hand."""
        st = self.statuses()
        new = self.new_mods(st)
        if new and new["preset"]:
            mods = self.preset_mods(M.find_preset(new["preset"]), st)[0]
            self.toggle([n for n in new["mods"] if n in mods and st[n] != "ON"], True)

    def new_mods(self, st):
        """What the start screen's box of new and changed mods shows (None = nothing)."""
        cfg = config_load()
        known = {M.num_of(i) for i in cfg.get("known_mods", [])}
        new = [p["num"] for p in M.PATCHES if p["num"] not in known | M.BUILT_IN | set(M.HIDDEN_MODS)]
        preset = M.find_preset("recommended")["mods"]
        new.sort(key=lambda n: (n not in preset, n))      # cheats and extras last
        seen = cfg.get("known_changes", {})
        changed = {M.num_of(i): text for i, text in M.MOD_CHANGES.items() if seen.get(i) != text}
        changed = {n: text for n, text in changed.items() if n not in set(new) | set(M.HIDDEN_MODS)}
        if not new and not changed:
            return None
        renumbered = cfg.get("renumbered", False)
        mine = None if renumbered else self.chosen_preset(st)       # renumbered: wrong mods may be on
        return {"mods": new, "main": [n for n in new if n in preset], "changed": changed, "renumbered": renumbered, "preset": mine and mine["id"]}

    def new_mods_done(self):
        """Close the box. New mods left off stay off, unless no choice was made yet (no mods on, or a preset is still to be picked)."""
        st = self.statuses()
        new = self.new_mods(st)
        if new and not new["renumbered"] and "ON" in st.values():
            self.remember_off(n for n in new["mods"] if st[n] != "ON")
        config_set(renumbered=False, known_mods=[p["id"] for p in M.PATCHES if p["num"] not in M.HIDDEN_MODS], known_changes=M.MOD_CHANGES)

    # ---- state sent to the page -------------------------------------
    # ---- setup guide (deadcells_guide.py writes the steps) ------------
    def save_facts(self, game_dir):
        """What there is to know about saves of newer versions, and the copies of them"""
        copies, skipped = M.folder_backups(SAVE_BACKUPS), set(config_load().get("skipped_saves", []))
        copied = {h for b in copies for h in b["newer"].values()}
        now = {d: (platform, M.folder_saves(d, True), M.folder_saves(d, False)) for platform, d in M.save_folders(game_dir)}
        missing = [(platform, d, {n: h for n, h in new.items() if h not in copied}) for d, (platform, new, _) in now.items()]
        copies = [b for b in copies if b["from"] in now]         # the others belong to a game that is gone
        there = lambda b, key: set(b[key].values()) <= {h for saves in now[b["from"]][1:] for h in saves.values()}
        newer, last_old = [b for b in copies if b["newer"]], {}
        for b in copies:
            if b["v1.0"]:
                last_old.setdefault(b["from"], b)
        return {"pending": [m for m in missing if set(m[2].values()) - skipped], "skipped": [m for m in missing if m[2]],
                "kept": bool(newer), "root": SAVE_BACKUPS, "newer": newer, "put_back": [b for b in newer if not there(b, "newer")],
                # every slot that ever had a newer save has one again, the same or one played further
                "in_place": all(set(b["newer"]) <= set(now[b["from"]][1]) for b in newer),
                # after going back and coming again: the newer saves are in the game's folder, the v1.0 ones only in the copy
                "v1_0": [b for d, b in last_old.items() if now[d][1] and not there(b, "v1.0")],
                "accounts": len({b["from"] for b in copies if b["platform"] == "Steam"}) > 1}

    def _mods_in(self, on):
        """Remember which copies have mods in them (by folder), to notice when something else takes them out"""
        d, dirs = os.path.realpath(self.mgr.game_dir), config_load().get("mods_in", [])
        if on != (d in dirs) or "mods_in" not in config_load():
            config_set(mods_in=[x for x in dirs if x != d] + [d] * on)

    def _going_back(self):
        """The folder of the copy that goes back to a newer version. Over once that copy left v1.0 and is v1.0 again."""
        cfg = config_load()
        back = cfg.get("going_back")
        if back:
            here = self.mgr is not None and os.path.realpath(self.mgr.game_dir) == os.path.realpath(back)
            if here and cfg.get("went_back"):
                back = None
                config_set(going_back=None, went_back=False)
            elif not here and not cfg.get("went_back") and M.steam_install(back)[1] != "running":
                config_set(went_back=True)
        return back

    def guide(self, game_dir, st):
        """The page's checklist. locked = nothing else can be done until its open step is."""
        on, back = "ON" in st.values(), self._going_back()
        if on:
            self._mods_in(True)
        mods_in = config_load().get("mods_in")            # None = no mods were ever put in
        self.restart = self.restart and M.game_running(game_dir)
        mgr = M.DeadCellsModManager(back or game_dir)
        there = M.has_game(mgr.game_dir)
        beta, download = M.steam_install(mgr.game_dir) if mgr.steam else (None, "")
        here = self.mgr is not None and os.path.realpath(self.mgr.game_dir) == os.path.realpath(mgr.game_dir)
        facts = {**self.save_facts(mgr.game_dir), "ok": here, "on": on and here, "error": self.error or "", "dir": mgr.game_dir, "beta": beta,
                 "download": download, "platform": mgr.platform if there or back else "Steam", "has_game": there,
                 "linux_build": mgr.linux, "on_linux": os.name != "nt", "home": M.HOME_SCREEN, "restart": self.restart,
                 "lost": here and not on and os.path.realpath(mgr.game_dir) in (mods_in or [])}
        return {"back": bool(back), "steps": M.back_steps(facts) if back else M.setup_steps(facts), "locked": bool(back or facts["pending"]),
                "show": bool(back or facts["pending"] or facts["lost"] or mods_in is None and not on), "restart": self.restart}

    def _guide_dir(self):
        return self.mgr.game_dir if self.mgr else self.asked or self._saved_dir() or os.path.abspath(M.find_default_game_dir())

    def back_up_saves(self):
        try:
            for platform, folder, _ in self.save_facts(self._guide_dir())["skipped"]:
                M.back_up_folder(folder, platform, SAVE_BACKUPS)
        except OSError as e:
            self.msgs.append(f"Your saves are NOT backed up yet ({e.strerror or e}{': ' + e.filename if e.filename else ''}). Copies go into {SAVE_BACKUPS}")

    def skip_saves(self):
        skip = [h for _, _, saves in self.save_facts(self._guide_dir())["pending"] for h in saves.values()]
        config_set(skipped_saves=config_load().get("skipped_saves", []) + skip)

    def put_saves_back(self, name, version):
        if any(M.game_running(d) for d in [*M.game_copies(), self._guide_dir()]):
            self.msgs.append("The game is running. Close it first, else it overwrites the saves again.")
            return
        backup = next((b for b in M.folder_backups(SAVE_BACKUPS) if b["name"] == name and version in ("newer", "v1.0") and b[version]), None)
        if not backup:
            self.msgs.append("That copy isn't there any more.")
            return
        try:
            M.put_saves_back(backup, version, SAVE_BACKUPS)
            self.msgs.append("Your saves are back.")
        except OSError as e:
            self.msgs.append(f"Not all saves could be put back ({e.strerror or e}). Nothing is lost, the copies are in {SAVE_BACKUPS}. "
                             "Close the game and try again.")

    def go_back(self, on):
        config_set(going_back=self.mgr.game_dir if on and self.mgr else None, went_back=False)

    def state(self):
        msgs, self.msgs = self.msgs, []
        if self.mgr is None:
            game_dir = self._guide_dir()
            return {"guide": self.guide(game_dir, {}), "error": self.error or "Game not found", "msgs": msgs, "update": self.upd.state(),
                    "typo": self.typo, "dir": game_dir, "copies": self.other_copies(game_dir)}
        st = self.statuses()
        mods = {}
        for p in M.PATCHES:
            n = p["num"]
            if n in M.AUTOMATIC or n in M.HIDDEN_MODS and not self.show_hidden:
                continue
            kind = M.KINDS_BY_ID[M.MOD_KIND[n]]
            grp = M.GROUP_OF[n]
            mods[n] = {
                "num": n, "id": p["id"], "name": p["name"],
                "display": M.display_name(self.mgr, p, st[n]),
                "before": p["before"], "after": p["after"],
                "status": st[n], "target": M.patch_target(p),
                "kind": kind["id"], "tag": kind["tag"], "kindName": kind["name"],
                "group": grp["id"], "groupName": grp["name"], "short": grp.get("short", grp["name"]),
                "requires": [r for r in M.REQUIRES.get(n, []) if r not in M.AUTOMATIC],
                "missing": [r for r in M.REQUIRES.get(n, []) if st[r] != "ON" and r not in M.AUTOMATIC],
                "hidden": n in M.HIDDEN_MODS, "builtIn": n in M.BUILT_IN,
                "params": [{"key": prm["key"], "label": prm.get("label", prm["key"]), "unit": prm.get("unit", ""),
                            "div": prm.get("div", prm["scale"]),
                            "value": self.mgr.get_param(prm["key"]) / prm.get("div", prm["scale"])}
                           for r in p["regions"] for prm in r.get("params", [])],
                "items": part2_items() if n == M.DeadCellsModManager.PART2 else None,
                "v12": (self.mgr.v12_dir() or "") if n == M.DeadCellsModManager.PART2 else None,
                "v12Command": M.DeadCellsModManager.V12_COMMAND if n == M.DeadCellsModManager.PART2 else None,
                "unlocks": [{k: u[k] for k in ("id", "name", "note")} for u in unlocks_of(n)],
            }
        presets = []
        for pr in M.all_presets():
            target, skipped = self.preset_mods(pr, st)
            on, off = M.preset_diff(st, target)
            presets.append({"id": pr["id"], "name": pr["name"], "desc": pr["desc"], "builtin": pr["builtin"],
                            "kind": M.preset_kind(pr["mods"]),
                            "mods": sorted(target), "skipped": skipped, "on": on, "off": off})
        view = lambda groups: [{"id": g["id"], "name": g["name"], "desc": g["desc"],
                                "kind": g.get("kind"), "mods": [n for n in g["mods"] if n in mods]}
                               for g in groups]
        hidden = [{"id": g["id"], "name": g["name"], "desc": g["desc"], "kind": None, "base": g.get("base"), "parts": g.get("parts"),
                   "mods": [n for n in g["mods"] if n in mods]} for g in M.HIDDEN_GROUPS if g["id"] != "automatic"] if self.show_hidden else []
        return {
            "error": None, "guide": self.guide(self.mgr.game_dir, st), "msgs": msgs, "slots": self.slots, "platform": self.mgr.platform, "dir": self.mgr.game_dir,
            "copies": self.other_copies(self.mgr.game_dir),
            "mods": mods,
            "views": {v: view(gs) + hidden for v, gs in M.VIEW_GROUPS.items()},
            "showHidden": self.show_hidden,
            "kinds": [{"id": k["id"], "name": k["name"], "tag": k["tag"], "desc": k["desc"]} for k in M.KINDS],
            "groups": [{"id": g["id"], "name": g["name"]} for g in M.GROUPS + M.HIDDEN_GROUPS if g["id"] != "automatic"],
            "presets": presets,
            "news": self.new_mods(st),
            # mods that need a warning on the start screen (parked ones only when half-applied)
            "broken": [{"num": n, "status": s} for n, s in sorted(st.items())
                       if s == "CONFLICT" or (s == "INCOMPATIBLE" and n not in M.HIDDEN_MODS)],
            "backup": self.backup_date(),
            "editor": self.editor,
            "home": M.HOME_SCREEN,
            "velocity": self.mgr.get_velocity_scale() if st.get(17) == "ON" else None,
            "velocityScales": M.VELOCITY_SCALES,
            "comboBonus": self.mgr.get_combo_bonus(),
            "names": {n: p["name"] for n, p in M.PATCH_BY_NUM.items()},
            "update": self.upd.state(),
        }

    # ---- actions -------------------------------------------------------
    def toggle(self, nums, force=None):
        patches = [M.PATCH_BY_NUM[int(n)] for n in nums if int(n) in M.PATCH_BY_NUM]
        patches = [p for p in patches if p["num"] not in M.BUILT_IN] or patches      # a group: only what can be switched
        if not patches:
            return
        st = self.statuses()
        if force is None:
            force = not all(st[p["num"]] == "ON" for p in patches)
        notes = M.repair_if_broken(self.mgr, patches)
        changed = []
        for p in patches:
            ok, sub = self.mgr.set_mod(p, bool(force))
            notes += sub
            if ok:
                changed.append(p)
        if not self.save():      # nothing was changed: only say why
            return
        self.msgs += notes
        self.remember_off(() if force else [p["num"] for p in changed])
        if len(patches) == 1 and changed:
            self.msgs.insert(0, f"#{changed[0]['num']} turned {'ON' if force else 'off'}")
        elif changed:
            self.msgs.insert(0, f"{'Enabled' if force else 'Disabled'} " + ", ".join(f"#{p['num']}" for p in changed))

    def velocity(self, scale):
        p = M.PATCH_BY_NUM[17]
        if self.mgr.get_patch_status(p) != "ON":
            self.mgr.set_mod(p, True)
        _, m = self.mgr.set_velocity_scale((lambda f: int(f) if f == int(f) else f)(float(scale)))
        if self.save():
            self.remember_off()
            self.msgs.append(m)

    def param(self, key, value):
        _, r, prm = self.mgr._param_slot(key)
        ok, m = self.mgr.set_param(key, round(float(value) * prm.get("div", prm["scale"])))
        if self.save():
            self.msgs.append(m)

    def set_v12(self, path):
        """The folder of the player's own Dead Cells v1.2, for Rise of the Giant."""
        path = os.path.abspath(os.path.expanduser(path.strip().strip("\"'")))
        if not self.mgr.is_v12(path):
            self.msgs.append("That isn't Dead Cells v1.2 for Linux: the folder needs its hlboot.dat and res.pak.")
            return
        M.save_mod_params({**M.load_mod_params(), "v12": path})
        self.msgs.append("Dead Cells v1.2 found. You can switch Rise of the Giant on now.")

    def part2_item(self, item, on):
        """Rise of the Giant's lists: item = a weapon or mutation, "all", a blueprint of an enemy, or "drops"."""
        gear = part2_gear()
        gear.switch(item, on)
        self.mgr.exe_dirty = self.mgr.exe_dirty or self.mgr.part2
        if not self.save():
            gear.switch(item, not on)
        else:
            names = {"all": "New weapons and mutations", "drops": "Blueprints from new enemies", **{i: n for i, n, _ in gear.items()},
                     **{i: f"{n} blueprint ({mob})" for i, n, mob, _ in gear.drops()}}
            name = names[item]
            self.msgs.append(f"{name}: {'ON' if on else 'off'}" + ("" if self.mgr.part2 else " (counts once Rise of the Giant is on)"))

    def unlock_slots(self, num):
        """Reads the save slots for the "Unlock now" window. No slots = it says why instead."""
        self.slots = []
        if self.mgr.steam and num == 169:
            self.give_rune()
        elif self.mgr.steam:
            self.msgs.append("Unlock now can't change Steam saves yet: Steam keeps them in its cloud.")
        elif M.game_running(self.mgr.game_dir):
            self.msgs.append("Close the game first: it would write over the changed save.")
        else:
            self.slots = M.save_slots(os.path.join(self.mgr.game_dir, "save"), unlocks_of(num))
            if not self.slots:
                self.msgs.append("No save files found.")

    def give_rune(self):
        """Steam keeps the saves in its cloud, so there the game itself gives the rune when it loads one."""
        before = M.load_mod_params()
        M.save_mod_params({**before, "rune_given": True})
        self.mgr.exe_dirty = True               # built into the code while saving
        if self.save():
            self.msgs.append("Survivor's Rune unlocked: you have it in every save slot you load.")
        else:
            M.save_mod_params(before)

    def unlock(self, num, ids, slots):
        chosen = [u for u in unlocks_of(num) if u["id"] in ids]
        self.unlock_slots(num)                  # the game may have been started since the window opened
        slots = [s["slot"] for s in self.slots if s["slot"] in slots and not s.get("bad")]
        if not (chosen and slots):
            return
        try:
            M.unlock_slots(os.path.join(self.mgr.game_dir, "save"), os.path.join(self.mgr.game_dir, "save backups"), slots, chosen)
        except (OSError, ValueError) as e:
            self.msgs.append(f"Could not unlock: {e}")
            return
        self.msgs.append(f"Unlocked in slot {', '.join(str(n + 1) for n in slots)}: {', '.join(u['name'] for u in chosen)}. "
                         "The old saves are in 'save backups'.")

    def combo_bonus(self, value):
        _, m = self.mgr.set_combo_bonus(value)
        if self.save():
            self.msgs.append(m)

    def preset_apply(self, pid, keep=None):
        """keep = extra mod numbers to leave on as well (start screen's "Vital extras")."""
        pr = M.find_preset(pid)
        if not pr:
            self.msgs.append("No such preset")
            return
        keep = {int(n) for n in (keep or []) if str(n).isdigit() and int(n) in M.PATCH_BY_NUM}
        mods, skipped = self.preset_mods(pr, self.statuses())
        n_on, n_off, errs = M.apply_preset(self.mgr, mods | keep, pr["velocity"])
        if skipped:
            errs.append(f"{len(skipped)} left off, because you turned off them or a mod they need")
        if self.save():
            config_set(preset_in={**config_load().get("preset_in", {}), os.path.realpath(self.mgr.game_dir): pr["id"]})
            if pr["id"] != "vanilla":
                config_set(renumbered=False)
            try:      # re-read the files, so the page shows what is really on disk
                self.mgr.load_files()
            except OSError as e:
                errs.append(f"Error: could not re-read the game files to check them ({e.strerror or e})")
            self.msgs += [f"Preset '{pr['name']}': {n_on} turned on, {n_off} turned off"] + errs

    def preset_reset(self, pid, keep=None):
        """Forget what was turned off by hand in this preset, and apply all of it."""
        pr = M.find_preset(pid)
        if pr:
            off = self.turned_off(self.statuses()) - set(self.preset_mods(pr, self.statuses())[1])
            config_set(turned_off=[M.PATCH_BY_NUM[n]["id"] for n in sorted(off)])
        self.preset_apply(pid, keep)

    def preset_save(self, name):
        try:
            self.msgs.append(M.save_current_preset(self.mgr, name)[1])
        except OSError as e:
            self.msgs.append(f"Could not save: {e}")

    def preset_delete(self, name):
        data = M.load_user_presets()
        if name not in data:
            self.msgs.append("Built-in presets can't be deleted.")
            return
        del data[name]
        try:
            M.save_user_presets(data)
            self.msgs.append(f"Deleted '{name}'.")
        except OSError as e:
            self.msgs.append(f"Could not delete: {e}")

    def repair(self):
        """Start again from the .bak files and turn the same mods back on."""
        msgs = M.repair_mods(self.mgr)
        if self.save():
            self.msgs += msgs

    def backup_date(self):
        """When the first-install backup was made ("" = there is no complete backup)."""
        try:
            return time.strftime("%Y-%m-%d", time.localtime(max(
                os.path.getmtime(p + ".bak") for p in (self.mgr.game_exe, self.mgr.pak_path))))
        except OSError:
            return ""

    def restore(self):
        try:
            _, m = self.mgr.restore_backups()
            self._mods_in(False)
        except OSError as e:
            m = "Could not restore. " + M.write_problem(e, self.mgr.game_dir)
            try:      # part of it may be done: show what is on disk now
                self.mgr.load_files()
            except Exception:  # noqa: BLE001
                pass
        self._note_files()
        self.msgs.append(m)

    def toggle_hidden(self):
        self.show_hidden = not self.show_hidden
        self.msgs.append("Hidden mods shown at the bottom" if self.show_hidden else "Hidden mods tucked away again")

    def update_check(self, on):
        config_set(update_check=on)
        if on:
            self.upd.check_async()

    def home_edit(self, path, value):
        """Change one start screen text in HOME_SCREEN. path = "title",
        "cards.0.desc", "toggles.0.name", "ready_steps.2", ..."""
        value = str(value).replace("\r\n", "\n").strip()
        parts = str(path).split(".")
        src = SourceEdit(MODS_PATH)
        node = src.top("HOME_SCREEN")
        for part in parts:
            if isinstance(node, ast.List) and part.isdigit() and int(part) < len(node.elts):
                node = node.elts[int(part)]
            elif isinstance(node, ast.Dict) and src.dict_get(node, part) is not None:
                node = src.dict_get(node, part)
            else:
                raise ValueError("unknown start screen text")
        if not value and parts[-1] != "badge":
            raise ValueError("this text can't be empty")
        src.set_str(node, value)
        if src.commit():
            self.reload_modder()
            self.msgs.append("Start screen text saved")

    def group_edit(self, view, gid, fields):
        """Change a group's name / description: topic groups live in GROUPS /
        HIDDEN_GROUPS, type groups in KINDS (matched by gid)."""
        src = SourceEdit(MODS_PATH)
        if any(g["id"] == gid for g in M.HIDDEN_GROUPS):      # the same in every view
            d = src.find_dict("HIDDEN_GROUPS", "id", gid)
        elif view == "type":
            d = src.find_dict("KINDS", "gid", gid)
        elif view == "topic":
            d = src.find_dict("GROUPS", "id", gid)
        else:
            raise ValueError("this list can't be renamed")
        done = []
        for key in ("name", "desc"):
            if key in fields:
                val = " ".join(str(fields[key]).split())
                if not val:
                    raise ValueError(f"the group {key} can't be empty")
                n0 = len(src.subs)
                src.set_str(src.dict_get(d, key), val)
                if len(src.subs) > n0:
                    done.append({"name": "name", "desc": "description"}[key])
        if src.commit():
            self.reload_modder()
            self.msgs.append(f"Group: saved {', '.join(done)}")

    def edit(self, num, fields):
        """Change a mod's name / before / after / type / topic group in the
        modder script itself, then reload it."""
        num = int(num)
        if num not in M.PATCH_BY_NUM:
            raise ValueError("no such mod")
        src = SourceEdit(MODS_PATH)
        try:
            patch = src.find_dict("PATCHES", "num", num)
        except KeyError:
            patch = None          # built by code (affix tool mods): text goes to GENERATED_TEXT
        done = []
        for key in ("name", "before", "after"):
            if key in fields:
                val = str(fields[key]).replace("\r\n", "\n").strip()
                if key == "name":
                    val = " ".join(val.split())
                if not val:
                    raise ValueError(f"the {key} text can't be empty")
                n0 = len(src.subs)
                if patch is None:
                    if val != M.PATCH_BY_NUM[num][key]:
                        src.set_generated_text(num, key, val)
                else:
                    src.set_str(src.dict_get(patch, key), val)
                if len(src.subs) > n0:
                    done.append({"name": "name", "before": "BEFORE text", "after": "AFTER text"}[key])
        if "kind" in fields and fields["kind"] != M.MOD_KIND[num]:
            if fields["kind"] not in M.KINDS_BY_ID:
                raise ValueError("unknown type")
            src.set_str(src.dict_get(src.top("MOD_KIND"), num), fields["kind"])
            done.append("type")
        if "group" in fields and fields["group"] != M.GROUP_OF[num]["id"]:
            old = M.GROUP_OF[num]
            allg = M.GROUPS + M.HIDDEN_GROUPS
            if fields["group"] not in [g["id"] for g in allg]:
                raise ValueError("unknown group")
            old_hidden = old in M.HIDDEN_GROUPS
            if len(old["mods"]) == 1 and not old_hidden:
                raise ValueError(f"#{num} is the only mod in '{old['name']}'; a group can't be left empty")
            old_list = "HIDDEN_GROUPS" if old_hidden else "GROUPS"
            new_list = "HIDDEN_GROUPS" if fields["group"] in [g["id"] for g in M.HIDDEN_GROUPS] else "GROUPS"
            a = src.dict_get(src.find_dict(old_list, "id", old["id"]), "mods")
            b = src.dict_get(src.find_dict(new_list, "id", fields["group"]), "mods")
            src.set_int_list(a, [e.value for e in a.elts if e.value != num])
            src.set_int_list(b, [e.value for e in b.elts] + [num])
            done.append("group")
        if src.commit():
            self.reload_modder()
            self.msgs.append(f"#{num}: saved {', '.join(done)}")


# ----------------------------------------------------------------------
# HTTP
# ----------------------------------------------------------------------
class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = False


# These also work while no usable game was found
ANYTIME = {
    "setdir": lambda app, b: app.choose_dir(b.get("path", "")),
    "saves/backup": lambda app, b: app.back_up_saves(),
    "saves/skip": lambda app, b: app.skip_saves(),
    "saves/putback": lambda app, b: app.put_saves_back(b.get("name"), b.get("version")),
    "guide/back": lambda app, b: app.go_back(bool(b.get("on"))),
}
# What the page can ask for: POST /api/<name>. A new button needs one line here.
ACTIONS = {
    "toggle": lambda app, b: app.toggle(b.get("nums", []), b.get("force")),
    "velocity": lambda app, b: app.velocity(b.get("scale")),
    "param": lambda app, b: app.param(b.get("key"), b.get("value")),
    "v12": lambda app, b: app.set_v12(b.get("path", "")),
    "part2": lambda app, b: app.part2_item(b.get("item"), bool(b.get("on"))),
    "unlock/slots": lambda app, b: app.unlock_slots(b.get("num")),
    "unlock": lambda app, b: app.unlock(b.get("num"), b.get("ids", []), b.get("slots", [])),
    "combobonus": lambda app, b: app.combo_bonus(b.get("value", "3.5")),
    "preset/apply": lambda app, b: app.preset_apply(b.get("id"), b.get("keep")),
    "preset/reset": lambda app, b: app.preset_reset(b.get("id"), b.get("keep")),
    "newmods/done": lambda app, b: app.new_mods_done(),
    "preset/save": lambda app, b: app.preset_save(b.get("name", "")),
    "preset/delete": lambda app, b: app.preset_delete(b.get("name")),
    "hidden": lambda app, b: app.toggle_hidden(),
    "restore": lambda app, b: app.restore(),
    "repair": lambda app, b: app.repair(),
    "update/check": lambda app, b: app.update_check(bool(b.get("on", True))),
    "update/install": lambda app, b: app.upd.install(),
    "update/notes": lambda app, b: app.upd.load_notes(),
}
# only with --editor (pack author)
EDIT_ACTIONS = {
    "edit": lambda app, b: app.edit(b.get("num"), b.get("fields", {})),
    "homeedit": lambda app, b: app.home_edit(b.get("path", ""), b.get("value", "")),
    "groupedit": lambda app, b: app.group_edit(b.get("view"), b.get("id"), b.get("fields", {})),
}


def run_action(app, act, body):
    """Do one action from the page. Returns False if there is no such action."""
    if act in ANYTIME:
        ANYTIME[act](app, body)
        return True
    if app.mgr is None:       # no game folder yet: nothing else can run
        return True
    app.sync()
    if app.mgr is None:       # the game was switched to another version meanwhile
        return True
    if act in ACTIONS:
        ACTIONS[act](app, body)
    elif act in EDIT_ACTIONS and app.editor:
        EDIT_ACTIONS[act](app, body)
    elif act in EDIT_ACTIONS:
        app.msgs.append("Editing is off. Start the mod manager with --editor to edit text.")
    else:
        return False
    return True


class Handler(BaseHTTPRequestHandler):
    app = token = life = None        # set by main()

    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json"):
        if not isinstance(body, bytes):
            body = json.dumps(body).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _allowed(self, query):
        host = (self.headers.get("Host") or "").split(":")[0]
        tok = self.headers.get("X-Token") or (query.get("t") or [""])[0]
        return host in ("127.0.0.1", "localhost") and secrets.compare_digest(tok, self.token)

    def _live(self):
        # Held open for as long as the window exists. The server stays up
        # while one is open, because timers on hidden pages get slowed or
        # paused (game in front, PC asleep) and pings alone aren't reliable.
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        with self.life["lock"]:
            self.life["streams"] += 1
            self.life["bye"] = 0
            self.life["last"] = time.time()
        try:
            while not self.life["stopping"]:
                self.wfile.write(b": hb\n\n")
                self.wfile.flush()
                time.sleep(10)
        except OSError:
            pass
        finally:
            with self.life["lock"]:
                self.life["streams"] -= 1
                self.life["closed"] = time.time()
        self.close_connection = True

    def do_GET(self):
        url = urlparse(self.path)
        q = parse_qs(url.query)
        if url.path in ("/", "/index.html"):
            try:
                if self.app.upd.html is not None:    # updated: keep the page that fits this server
                    page = self.app.upd.html
                else:
                    with open(HTML_PATH, "rb") as f:
                        page = f.read()
                if self._allowed(q):
                    self.life["last"] = time.time()
                    with self.app.lock:
                        self.app.sync()
                        first = json.dumps(self.app.state()).replace("</", "<\\/").encode("utf-8")
                    page = page.replace(b"/*STATE*/null", first, 1)
                return self._send(200, page, "text/html")
            except OSError:
                return self._send(500, b"deadcells_mod_gui.html is missing (it must sit next to deadcells_mod_gui.py)", "text/plain")
        if url.path == "/api/live" and self._allowed(q):
            return self._live()
        if url.path == "/api/state" and self._allowed(q):
            self.life["last"] = time.time()
            self.life["bye"] = 0
            with self.app.lock:
                self.app.sync()
                return self._send(200, self.app.state())
        self._send(404, {"error": "not found"})

    def do_POST(self):
        url = urlparse(self.path)
        if not self._allowed(parse_qs(url.query)):
            return self._send(403, {"error": "forbidden"})
        try:
            n = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(n) or b"{}") if n else {}
        except ValueError:
            body = {}
        self.life["last"] = time.time()
        act = url.path[len("/api/"):] if url.path.startswith("/api/") else ""
        if act == "bye":
            self.life["bye"] = time.time()
            return self._send(200, {})
        self.life["bye"] = 0
        if act == "ping":
            return self._send(200, {})
        with self.app.lock:
            try:
                known = run_action(self.app, act, body)
            except Exception as e:  # noqa: BLE001 - reported in the window
                known = True
                self.app.msgs.append(f"Error: {e}")
            if not known:
                return self._send(404, {"error": "not found"})
            return self._send(200, self.app.state())


def find_app_browser():
    """A Chromium-family browser that can show the page as its own window."""
    if os.name == "nt":
        roots = [os.environ.get(v) for v in ("PROGRAMFILES(X86)", "PROGRAMFILES", "LOCALAPPDATA")]
        for sub in (r"Microsoft\Edge\Application\msedge.exe", r"Google\Chrome\Application\chrome.exe",
                    r"BraveSoftware\Brave-Browser\Application\brave.exe"):
            for root in roots:
                if root and os.path.isfile(os.path.join(root, sub)):
                    return os.path.join(root, sub)
        return None
    if sys.platform == "darwin":
        return None
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
                 "brave-browser", "microsoft-edge", "microsoft-edge-stable", "vivaldi"):
        path = shutil.which(name)
        if path:
            return path
    return None


def open_window(url, tab=False):
    if not tab:
        exe = find_app_browser()
        if exe:
            try:
                subprocess.Popen([exe, f"--app={url}", "--window-size=1500,950"],
                                 stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return True
            except OSError:
                pass
    try:
        return bool(webbrowser.open(url))
    except Exception:  # noqa: BLE001
        return False


def main(argv=None):
    ap = argparse.ArgumentParser(description="Dead Cells v1.0 Mod Manager (graphical interface)")
    ap.add_argument("--dir", default=None, help="Path to the Dead Cells game folder")
    ap.add_argument("--port", type=int, default=DEFAULT_PORT, help=f"Local port (default {DEFAULT_PORT})")
    ap.add_argument("--tab", action="store_true", help="Open in a normal browser tab instead of an app window")
    ap.add_argument("--no-open", action="store_true", help="Only start the server and print the address")
    ap.add_argument("--editor", action="store_true", help="Allow editing names and descriptions (for the pack author)")
    args = ap.parse_args(argv)

    token = secrets.token_urlsafe(16)
    life = {"last": 0.0, "bye": 0.0, "streams": 0, "closed": 0.0, "stopping": False,
            "lock": threading.Lock()}
    Handler.token, Handler.life = token, life
    try:
        srv = Server(("127.0.0.1", args.port), Handler)
    except OSError:
        srv = Server(("127.0.0.1", 0), Handler)
    url = f"http://127.0.0.1:{srv.server_address[1]}/?t={token}"
    # The browser starts while the game files are read: its page waits for serve_forever()
    print(f"Dead Cells mod manager: {url}")
    sys.stdout.flush()
    if not args.no_open and not open_window(url, args.tab):
        print("Could not open a browser. Open the address above yourself.")
    app = Handler.app = App(args.dir, args.editor)
    if app.upd.enabled():
        app.upd.check_async()

    def watchdog():
        # stop when the window is closed: shortly after its goodbye, or when its
        # live connection has been gone for a while. While the live connection
        # is open the server never times out (hidden pages get their timers
        # slowed or frozen, and a suspend looks like a long silence).
        why = ""
        while not why:
            time.sleep(1)
            now = time.time()
            with life["lock"]:
                streams, closed = life["streams"], life["closed"]
            if life["bye"] and now - life["bye"] > 4:
                why = "the window was closed"
            elif streams:
                continue
            elif closed and now - max(closed, life["last"]) > 90:
                why = "the window's connection was gone for 90 s"
            elif not closed and life["last"] and now - life["last"] > 240:
                why = "no contact from the window for 240 s"
        life["stopping"] = True
        print(f"Stopping: {why}.")
        sys.stdout.flush()
        with app.lock:      # let a running save finish first
            srv.shutdown()

    def prepare():
        while not life["streams"]:      # let the page show first
            time.sleep(0.1)
        with app.lock:
            try:
                app.mgr and app.mgr.prepare()
            except Exception:  # noqa: BLE001 - the first save reports it
                pass

    threading.Thread(target=watchdog, daemon=True).start()
    threading.Thread(target=prepare, daemon=True).start()
    print("Running." + ("  (editor on)" if args.editor else "") + " It stops by itself when you close the window (or press Ctrl+C here).")
    sys.stdout.flush()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    srv.server_close()


if __name__ == "__main__":
    main()
