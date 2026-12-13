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
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

import deadcells_v1_modder as M

SCRIPT_PATH = os.path.abspath(M.__file__)
HTML_PATH = os.path.join(HERE, "deadcells_mod_gui.html")
CONFIG_PATH = os.path.join(HERE, "dc_mod_gui.json")
DEFAULT_PORT = 8377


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
        self.open_dir(game_dir or self._saved_dir() or M.find_default_game_dir())

    # ---- game folder ---------------------------------------------------
    @staticmethod
    def _saved_dir():
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                d = json.load(f).get("game_dir")
            return d if d and os.path.isdir(d) else None
        except (OSError, ValueError, AttributeError):
            return None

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
            try:
                with open(CONFIG_PATH, "w", encoding="utf-8") as f:
                    json.dump({"game_dir": mgr.game_dir}, f, indent=2)
            except OSError:
                pass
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
            return {"error": self.error or "Game not found", "msgs": msgs,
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
        on_now = {n for n, s in st.items() if s == "ON"}
        presets = []
        for pr in M.all_presets():
            tgt = M.preset_closure(pr["mods"])
            presets.append({"id": pr["id"], "name": pr["name"], "desc": pr["desc"], "builtin": pr["builtin"],
                            "kind": M.preset_kind(pr["mods"]),
                            "on": sorted(tgt - on_now), "off": sorted(n for n in on_now - tgt)})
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
            "editor": self.editor,
            "home": M.HOME_SCREEN,
            "velocity": self.mgr.get_velocity_scale() if st.get(17) == "ON" else None,
            "velocityScales": M.VELOCITY_SCALES,
            "comboBonus": self.mgr.get_combo_bonus(),
            "names": {n: p["name"] for n, p in M.PATCH_BY_NUM.items()},
        }

    # ---- actions -------------------------------------------------------
    def toggle(self, nums, force=None):
        patches = [M.PATCH_BY_NUM[int(n)] for n in nums if int(n) in M.PATCH_BY_NUM]
        if not patches:
            return
        st = self.statuses()
        if force is None:
            force = not all(st[p["num"]] == "ON" for p in patches)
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
