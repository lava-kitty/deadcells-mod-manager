#!/usr/bin/env python3
"""
Dead Cells v1.0 Mod Manager - graphical interface
=================================================
Starts a small local server (this computer only) and opens the mod manager
page in a window. Uses only the Python standard library, so it runs the same
on Linux and Windows.

All mod data and patching logic comes from deadcells_v1_modder.py, which sits
next to this file. Text edited here (mod names, before/after descriptions,
type, topic group) is written back into that script, so the terminal menu and
this window always show the same thing.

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
HTML_PATH = os.path.join(HERE, "deadcells_mod_gui.html")
CONFIG_PATH = os.path.join(HERE, "dc_mod_gui.json")
DEFAULT_PORT = 8377

# ---- updates ---------------------------------------------------------
PACK_VERSION = "0.9.2"          # release tag = "v" + this (dc-make-release.py reads it)
UPDATE_REPO = "lava-kitty/deadcells-mod-manager"
# Ed25519 public key of the pack author. An update is only installed when its
# signature checks out with this key, so a hacked GitHub account or download
# can't push code to players. The private key never leaves the author's PC.
UPDATE_PUBKEY = "0a3ed15d81aedc25f6988a1f17c8a340d8b69f6f94526eca98d20a87b4a0d05d"
UPDATE_ZIP = "DeadCellsModManager-update.zip"
UPDATE_SIG = "DeadCellsModManager-update.sig"
# the only files an update may write (never game files or saves)
UPDATE_FILES = ("deadcells_v1_modder.py", "deadcells_mod_gui.py", "deadcells_mod_gui.html",
                "Start Mod Manager.sh", "Start Mod Manager.bat", "README.md", "LICENSE")
UPDATE_REQUIRED = UPDATE_FILES[:3]
OLD_VERSION_DIR = os.path.join(HERE, "previous version")


# ----------------------------------------------------------------------
# Editing deadcells_v1_modder.py in place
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
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(d, f, indent=2)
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
    API = os.environ.get("DCMM_UPDATE_API") or f"https://api.github.com/repos/{UPDATE_REPO}/releases?per_page=30"

    def __init__(self, app):
        self.app = app
        self.checking = False
        self.available = None     # {"version", "notes", "zip", "sig"}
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
                    return "Updates are off in this copy (development files)."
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
                "available": {"version": a["version"], "notes": a["notes"]} if a else None}

    def check_async(self):
        if self.checking or self.installed or self.blocked():
            return
        self.checking = True
        threading.Thread(target=self._check, daemon=True).start()

    @staticmethod
    def _newest(rels):
        """The published release with the highest version number, pre-releases
        included (None = there is none)."""
        rels = [r for r in rels if not r.get("draft") and _vtuple(r.get("tag_name", ""))]
        return max(rels, key=lambda r: _vtuple(r["tag_name"]), default=None)

    def _check(self):
        try:
            rel = self._newest(json.loads(_fetch(self.API, 8 << 20, "application/vnd.github+json")))
            if rel is None:
                self.available, self.latest, self.error = None, False, "no releases found"
                return
            ver = str(rel["tag_name"]).strip().lstrip("vV")
            if _vtuple(ver) <= _vtuple(PACK_VERSION):
                self.available, self.latest, self.error = None, True, ""
                return
            assets = {a.get("name"): a.get("browser_download_url", "") for a in rel.get("assets", [])}
            if not (assets.get(UPDATE_ZIP) and assets.get(UPDATE_SIG)):
                raise ValueError(f"release v{ver} has no update files")
            notes = str(rel.get("body") or "").replace("\r\n", "\n").strip()
            self.available = {"version": ver, "notes": notes[:20000], "zip": assets[UPDATE_ZIP], "sig": assets[UPDATE_SIG]}
            self.latest, self.error = False, ""
        except Exception as e:  # noqa: BLE001 - offline, rate limit, private repo, ...
            code = getattr(e, "code", None)
            self.error = ("no releases found" if code == 404 else
                          f"GitHub answered {code}" if code else
                          f"could not reach GitHub ({getattr(e, 'reason', e)})")
        finally:
            self.checking = False

    def _download(self):
        """Fetch and verify the update. Returns {name: bytes}. Raises on any problem."""
        a = self.available
        sig = json.loads(_fetch(a["sig"], 64 * 1024))
        blob = _fetch(a["zip"], 40 * 1024 * 1024)
        digest = hashlib.sha256(blob).hexdigest()
        try:
            good = (sig.get("repo") == UPDATE_REPO and sig.get("version") == a["version"]
                    and sig.get("sha256") == digest
                    and ed25519_verify(bytes.fromhex(UPDATE_PUBKEY),
                                       update_message(UPDATE_REPO, a["version"], digest),
                                       bytes.fromhex(str(sig.get("sig", "")))))
        except ValueError:
            good = False
        if not good:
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
            self.error = f"Update failed: {e}"
            app.msgs.append(self.error)
            return
        mgr = app.mgr
        st = app.statuses()
        on = {n for n, s in st.items() if s == "ON"} | set(M.broken_mods(mgr))
        velocity = mgr.get_velocity_scale() if st.get(17) == "ON" else None
        combo = mgr.get_combo_bonus()
        params = {}
        for p in M.PATCHES:
            if p["num"] in on:
                for r in p["regions"]:
                    for prm in r.get("params", []):
                        params[prm["key"]] = mgr.get_param(prm["key"])
        # 1. every mod off with the OLD definitions (in memory only)
        M.apply_preset(mgr, set())
        left = [n for n, s in app.statuses().items() if s in ("ON", "CONFLICT")]
        if left:
            mgr.load_files()
            self.error = ("Update not installed: these mods could not be turned off first: "
                          + ", ".join(f"#{n}" for n in left))
            app.msgs.append(self.error)
            return
        # 2. keep the current files, then write the new ones
        os.makedirs(OLD_VERSION_DIR, exist_ok=True)
        kept = []
        for name in UPDATE_FILES:
            src = os.path.join(HERE, name)
            if os.path.isfile(src):
                shutil.copy2(src, os.path.join(OLD_VERSION_DIR, name))
                kept.append(name)
        try:
            with open(HTML_PATH, "rb") as f:
                old_html = f.read()
        except OSError:
            old_html = None
        try:
            self._write_files(files)
            # 3. load the new mod list and turn the same mods back on
            app.reload_modder()
            mgr = app.mgr
            M.apply_preset(mgr, {n for n in on if n in M.PATCH_BY_NUM}, velocity)
            for key, raw in params.items():
                try:
                    mgr.set_param(key, raw)
                except Exception:  # noqa: BLE001 - setting gone in the new version
                    pass
            try:
                if combo is not None and combo != mgr.get_combo_bonus():
                    mgr.set_combo_bonus(combo)
            except Exception:  # noqa: BLE001
                pass
            if not app.save():
                raise OSError("the game files could not be written (is the game running?)")
        except Exception as e:  # noqa: BLE001 - put the old version back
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
            self.error = f"Update failed, the old version was put back: {e}"
            app.msgs.append(self.error)
            return
        gone = sorted(n for n in on if n not in M.PATCH_BY_NUM)
        now_on = {n for n, s in app.statuses().items() if s == "ON"}
        lost = sorted(n for n in on if n in M.PATCH_BY_NUM and n not in now_on)
        self.html = old_html
        self.installed, self.available, self.error = self.available["version"], None, ""
        msg = f"Updated to v{self.installed}. Close the mod manager and open it again to finish."
        if gone:
            msg += " Removed in this version: " + ", ".join(f"#{n}" for n in gone) + "."
        if lost:
            msg += " Could not turn back on: " + ", ".join(f"#{n}" for n in lost) + "."
        app.msgs.append(msg)


# ----------------------------------------------------------------------
# Application state
# ----------------------------------------------------------------------
def _mtime(path):
    try:
        return os.stat(path).st_mtime_ns
    except OSError:
        return 0


class App:
    def __init__(self, game_dir=None, editor=False):
        self.editor = editor      # --editor: text editing allowed (pack author only)
        self.lock = threading.RLock()
        self.mgr = None
        self.error = None
        self.msgs = []
        self.seen = {}
        self.show_hidden = False  # secret Ctrl+Shift+H in the page
        self.upd = Updater(self)
        self.open_dir(game_dir or self._saved_dir() or M.find_default_game_dir())

    # ---- game folder ---------------------------------------------------
    @staticmethod
    def _saved_dir():
        d = config_load().get("game_dir")
        return d if isinstance(d, str) and os.path.isdir(d) else None

    def open_dir(self, game_dir, remember=False):
        game_dir = os.path.expanduser(str(game_dir).strip().strip('"'))
        mgr = M.DeadCellsModManager(game_dir)
        try:
            mgr.verify_environment()
            mgr.load_files()
        except Exception as e:  # noqa: BLE001 - shown to the user
            self.error = str(e)
            if self.mgr is None:
                self.mgr = None
            return False
        self.mgr, self.error = mgr, None
        self._note_files()
        try:
            self.msgs += mgr.create_backups_if_missing()
        except OSError as e:
            self.msgs.append(f"Could not create backups: {e}")
        if remember:
            config_set(game_dir=mgr.game_dir)
        return True

    # ---- staying in sync with the files on disk -----------------------
    def _note_files(self):
        self.seen = {p: _mtime(p) for p in (self.mgr.exe_path, self.mgr.pak_path, SCRIPT_PATH)}

    def reload_modder(self):
        """Re-read the modder script (after a text edit here, or when it was
        changed outside), keeping the loaded game files."""
        global M
        old = self.mgr
        try:   # a same-size edit within the same second would reuse the stale .pyc
            os.remove(importlib.util.cache_from_source(SCRIPT_PATH))
        except OSError:
            pass
        M = importlib.reload(M)
        new = M.DeadCellsModManager(old.game_dir)
        for attr in ("exe_data", "pak_data", "exe_dirty", "pak_dirty", "exe_ranges", "pak_ranges", "platform"):
            setattr(new, attr, getattr(old, attr))
        if hasattr(new, "_resolve_originals"):   # published copy: fill in the _Orig placeholders
            new._resolve_originals()
        self.mgr = new
        self.seen[SCRIPT_PATH] = _mtime(SCRIPT_PATH)

    def sync(self):
        if self.mgr is None:
            return
        if _mtime(SCRIPT_PATH) != self.seen.get(SCRIPT_PATH):
            try:
                self.reload_modder()
                self.msgs.append("Mod list reloaded (the script changed)")
            except Exception as e:  # noqa: BLE001
                self.seen[SCRIPT_PATH] = _mtime(SCRIPT_PATH)
                self.msgs.append(f"Could not reload the script: {e}")
        if any(_mtime(p) != self.seen.get(p) for p in (self.mgr.exe_path, self.mgr.pak_path)):
            try:
                self.mgr.load_files()
                self.msgs.append("Game files changed outside this window, reloaded")
            except OSError as e:
                self.msgs.append(f"Could not re-read the game files: {e}")
            self._note_files()

    def save(self):
        """Write pending byte changes. Returns False (and resyncs) on failure."""
        try:
            self.mgr.save_files()
            self._note_files()
            return True
        except OSError as e:
            self.msgs.append(f"Could not write the game files ({e.strerror or e}). Close the game and try again.")
            try:
                self.mgr.load_files()
            except OSError:
                pass
            self._note_files()
            return False

    def statuses(self):
        return {p["num"]: self.mgr.get_patch_status(p) for p in M.PATCHES}

    # ---- state sent to the page -------------------------------------
    def state(self):
        msgs, self.msgs = self.msgs, []
        if self.mgr is None:
            return {"error": self.error or "Game not found", "msgs": msgs, "update": self.upd.state(),
                    "dir": self._saved_dir() or os.path.abspath(M.find_default_game_dir())}
        st = self.statuses()
        mods = {}
        for p in M.PATCHES:
            n = p["num"]
            if n in M.HIDDEN_MODS and not self.show_hidden:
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
                "requires": M.REQUIRES.get(n, []),
                "missing": [r for r in M.REQUIRES.get(n, []) if st[r] != "ON"],
                "hidden": n in M.HIDDEN_MODS,
                "params": [{"key": prm["key"], "label": prm.get("label", prm["key"]), "unit": prm.get("unit", ""),
                            "div": prm.get("div", prm["scale"]),
                            "value": self.mgr.get_param(prm["key"]) / prm.get("div", prm["scale"])}
                           for r in p["regions"] for prm in r.get("params", [])],
            }
        presets = []
        for pr in M.all_presets():
            on, off = M.preset_diff(st, pr["mods"])
            presets.append({"id": pr["id"], "name": pr["name"], "desc": pr["desc"], "builtin": pr["builtin"],
                            "kind": M.preset_kind(pr["mods"]),
                            "mods": sorted(M.preset_closure(pr["mods"])), "on": on, "off": off})
        view = lambda groups: [{"id": g["id"], "name": g["name"], "desc": g["desc"],
                                "kind": g.get("kind"), "mods": [n for n in g["mods"] if n in mods]}
                               for g in groups]
        hidden = [{"id": g["id"], "name": g["name"], "desc": g["desc"], "kind": None,
                   "mods": [n for n in g["mods"] if n in mods]} for g in M.HIDDEN_GROUPS] if self.show_hidden else []
        return {
            "error": None, "msgs": msgs, "platform": self.mgr.platform, "dir": self.mgr.game_dir,
            "mods": mods,
            "views": {v: view(gs) + hidden for v, gs in M.VIEW_GROUPS.items()},
            "showHidden": self.show_hidden,
            "kinds": [{"id": k["id"], "name": k["name"], "tag": k["tag"], "desc": k["desc"]} for k in M.KINDS],
            "groups": [{"id": g["id"], "name": g["name"]} for g in M.GROUPS + M.HIDDEN_GROUPS],
            "presets": presets,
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
        if not patches:
            return
        st = self.statuses()
        if force is None:
            force = not all(st[p["num"]] == "ON" for p in patches)
        self.msgs += M.repair_if_broken(self.mgr, patches)
        changed = []
        for p in patches:
            ok, sub = self.mgr.set_mod(p, bool(force))
            self.msgs += sub
            if ok:
                changed.append(p)
        if not self.save():
            return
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
            self.msgs.append(m)

    def param(self, key, value):
        _, r, prm = self.mgr._param_slot(key)
        ok, m = self.mgr.set_param(key, round(float(value) * prm.get("div", prm["scale"])))
        if self.save():
            self.msgs.append(m)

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
        n_on, n_off, errs = M.apply_preset(self.mgr, set(pr["mods"]) | keep, pr["velocity"])
        if self.save():
            try:      # re-read the files, so the page shows what is really on disk
                self.mgr.load_files()
            except OSError as e:
                errs.append(f"Error: could not re-read the game files to check them ({e.strerror or e})")
            self.msgs += [f"Preset '{pr['name']}': {n_on} turned on, {n_off} turned off"] + errs

    def preset_save(self, name):
        name = str(name).strip()[:30]
        if not name:
            return
        if any(name.lower() in (b["name"].lower(), b["id"]) for b in M.BUILTIN_PRESETS):
            self.msgs.append("That name is taken by a built-in preset.")
            return
        st = self.statuses()
        on_now = sorted(n for n, s in st.items() if s == "ON")
        data = {k: v for k, v in M.load_user_presets().items() if k.lower() != name.lower()}
        data[name] = {"mods": on_now, "velocity": self.mgr.get_velocity_scale() if st.get(17) == "ON" else None}
        try:
            M.save_user_presets(data)
            self.msgs.append(f"Saved preset '{name}' ({len(on_now)} mods on).")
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
                os.path.getmtime(p + ".bak") for p in (self.mgr.exe_path, self.mgr.pak_path))))
        except OSError:
            return ""

    def restore(self):
        try:
            _, m = self.mgr.restore_backups()
        except OSError as e:
            m = f"Could not restore ({e.strerror or e}). Close the game and try again."
        self._note_files()
        self.msgs.append(m)

    def home_edit(self, path, value):
        """Change one start screen text in HOME_SCREEN. path = "title",
        "cards.0.desc", "toggles.0.name", "ready_steps.2", ..."""
        value = str(value).replace("\r\n", "\n").strip()
        parts = str(path).split(".")
        src = SourceEdit(SCRIPT_PATH)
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
        src = SourceEdit(SCRIPT_PATH)
        if view == "type":
            d = src.find_dict("KINDS", "gid", gid)
        elif view == "topic" or any(g["id"] == gid for g in M.HIDDEN_GROUPS):
            lst = "HIDDEN_GROUPS" if any(g["id"] == gid for g in M.HIDDEN_GROUPS) else "GROUPS"
            d = src.find_dict(lst, "id", gid)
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
        src = SourceEdit(SCRIPT_PATH)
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
            self.msgs.append(f"#{num}: saved {', '.join(done)} (the terminal menu shows it too)")


# ----------------------------------------------------------------------
# HTTP
# ----------------------------------------------------------------------
class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = False


def make_handler(app, token, life):
    class Handler(BaseHTTPRequestHandler):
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
            return host in ("127.0.0.1", "localhost") and secrets.compare_digest(tok, token)

        def _live(self):
            # Held open for as long as the window exists. The server stays up
            # while one is open, because timers on hidden pages get slowed or
            # paused (game in front, PC asleep) and pings alone aren't reliable.
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            with life["lock"]:
                life["streams"] += 1
                life["bye"] = 0
                life["last"] = time.time()
            try:
                while not life["stopping"]:
                    self.wfile.write(b": hb\n\n")
                    self.wfile.flush()
                    time.sleep(10)
            except OSError:
                pass
            finally:
                with life["lock"]:
                    life["streams"] -= 1
                    life["closed"] = time.time()
            self.close_connection = True

        def do_GET(self):
            url = urlparse(self.path)
            q = parse_qs(url.query)
            if url.path in ("/", "/index.html"):
                try:
                    if app.upd.html is not None:    # updated: keep the page that fits this server
                        page = app.upd.html
                    else:
                        with open(HTML_PATH, "rb") as f:
                            page = f.read()
                    if self._allowed(q):
                        life["last"] = time.time()
                        with app.lock:
                            app.sync()
                            first = json.dumps(app.state()).replace("</", "<\\/").encode("utf-8")
                        page = page.replace(b"/*STATE*/null", first, 1)
                    return self._send(200, page, "text/html")
                except OSError:
                    return self._send(500, b"deadcells_mod_gui.html is missing (it must sit next to deadcells_mod_gui.py)", "text/plain")
            if url.path == "/api/live" and self._allowed(q):
                return self._live()
            if url.path == "/api/state" and self._allowed(q):
                life["last"] = time.time()
                life["bye"] = 0
                with app.lock:
                    app.sync()
                    return self._send(200, app.state())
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
            life["last"] = time.time()
            act = url.path[len("/api/"):] if url.path.startswith("/api/") else ""
            if act == "bye":
                life["bye"] = time.time()
                return self._send(200, {})
            life["bye"] = 0
            if act == "ping":
                return self._send(200, {})
            with app.lock:
                try:
                    if act == "setdir":
                        app.open_dir(body.get("path", ""), remember=True)
                    elif app.mgr is None:
                        pass
                    else:
                        app.sync()
                        if act == "toggle":
                            app.toggle(body.get("nums", []), body.get("force"))
                        elif act == "velocity":
                            app.velocity(body.get("scale"))
                        elif act == "param":
                            app.param(body.get("key"), body.get("value"))
                        elif act == "combobonus":
                            app.combo_bonus(body.get("value", "3.5"))
                        elif act == "preset/apply":
                            app.preset_apply(body.get("id"), body.get("keep"))
                        elif act == "preset/save":
                            app.preset_save(body.get("name", ""))
                        elif act == "preset/delete":
                            app.preset_delete(body.get("name"))
                        elif act == "hidden":
                            app.show_hidden = not app.show_hidden
                            app.msgs.append("Hidden mods shown at the bottom" if app.show_hidden else "Hidden mods tucked away again")
                        elif act == "restore":
                            app.restore()
                        elif act == "repair":
                            app.repair()
                        elif act == "update/check":
                            on = bool(body.get("on", True))
                            config_set(update_check=on)
                            if on:
                                app.upd.check_async()
                        elif act == "update/install":
                            app.upd.install()
                        elif act in ("edit", "homeedit", "groupedit") and not app.editor:
                            app.msgs.append("Editing is off. Start the mod manager with --editor to edit text.")
                        elif act == "edit":
                            app.edit(body.get("num"), body.get("fields", {}))
                        elif act == "homeedit":
                            app.home_edit(body.get("path", ""), body.get("value", ""))
                        elif act == "groupedit":
                            app.group_edit(body.get("view"), body.get("id"), body.get("fields", {}))
                        else:
                            return self._send(404, {"error": "not found"})
                except Exception as e:  # noqa: BLE001 - reported in the window
                    app.msgs.append(f"Error: {e}")
                return self._send(200, app.state())

    return Handler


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

    app = App(args.dir, args.editor)
    if app.upd.enabled():
        app.upd.check_async()
    token = secrets.token_urlsafe(16)
    life = {"last": 0.0, "bye": 0.0, "streams": 0, "closed": 0.0, "stopping": False,
            "lock": threading.Lock()}
    handler = make_handler(app, token, life)
    try:
        srv = Server(("127.0.0.1", args.port), handler)
    except OSError:
        srv = Server(("127.0.0.1", 0), handler)
    url = f"http://127.0.0.1:{srv.server_address[1]}/?t={token}"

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
        threading.Thread(target=srv.shutdown, daemon=True).start()

    threading.Thread(target=watchdog, daemon=True).start()
    print("Dead Cells mod manager is running." + ("  (editor on)" if args.editor else ""))
    print(f"  {url}")
    print("It stops by itself when you close the window (or press Ctrl+C here).")
    sys.stdout.flush()
    if not args.no_open and not open_window(url, args.tab):
        print("Could not open a browser. Open the address above yourself.")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    srv.server_close()


if __name__ == "__main__":
    main()
