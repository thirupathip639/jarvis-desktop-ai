"""
System Scanner — UPGRADED
- Smart Windows app launching (tries native app before browser)
- Fuzzy app matching
- Full file operations
- System resource monitoring (CPU, RAM, Disk)
- Reminder system
"""

import os
import sys
import platform
import subprocess
import shutil
import psutil
from pathlib import Path
from datetime import datetime, timedelta
import threading
import time as _time


class SystemScanner:
    def __init__(self):
        self.os_name        = platform.system()
        self.os_version     = platform.version()
        self.machine        = platform.machine()
        self.node           = platform.node()
        self.python_version = sys.version
        self.apps:      list[dict] = []
        self.browsers:  list[dict] = []
        self.web_apps:  list[dict] = []
        self.scanned_at: str = ""
        self._reminders: list[dict] = []
        self._reminder_thread = None

    # ── Public ────────────────────────────────────────────────────────────────
    def scan(self) -> list[dict]:
        self.scanned_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.apps       = self._scan_apps()
        self.browsers   = self._detect_browsers()
        self.web_apps   = self._known_web_apps()
        return self.apps

    def get_summary(self) -> dict:
        return {
            "os":             f"{self.os_name} {platform.release()}",
            "machine":        self.machine,
            "hostname":       self.node,
            "python":         self.python_version.split()[0],
            "apps_count":     len(self.apps),
            "browsers_count": len(self.browsers),
            "web_apps_count": len(self.web_apps),
            "scanned_at":     self.scanned_at,
            "apps":           self.apps,
            "browsers":       self.browsers,
            "web_apps":       self.web_apps,
        }

    def get_resources(self) -> dict:
        """Return live CPU, RAM, disk stats."""
        try:
            cpu   = psutil.cpu_percent(interval=0.5)
            ram   = psutil.virtual_memory()
            disk  = psutil.disk_usage("/")
            temps = {}
            try:
                t = psutil.sensors_temperatures()
                if t:
                    for name, entries in t.items():
                        if entries:
                            temps[name] = entries[0].current
            except Exception:
                pass
            return {
                "cpu_percent":  cpu,
                "ram_total_gb": round(ram.total / 1e9, 1),
                "ram_used_gb":  round(ram.used  / 1e9, 1),
                "ram_percent":  ram.percent,
                "disk_total_gb":round(disk.total / 1e9, 1),
                "disk_used_gb": round(disk.used  / 1e9, 1),
                "disk_percent": disk.percent,
                "temperatures": temps,
            }
        except Exception as e:
            return {"error": str(e)}

    # ── Open App ──────────────────────────────────────────────────────────────
    def open_app(self, app_name: str) -> str:
        name_lower = app_name.lower().strip()

        # 1. Try known system shortcut (Notepad, Calculator, Spotify, etc.)
        result = self._try_system_shortcut(name_lower)
        if result:
            return result

        # 2. Try installed / scanned apps with fuzzy matching
        app = self._find_best_app_match(name_lower)
        if app and self._launch_app(app):
            return f"Launching {app['name']}, sir."

        # 3. Try web apps (only for web-only services)
        for wa in self.web_apps:
            aliases = [a.lower() for a in wa.get("aliases", [])]
            if name_lower in wa["name"].lower() or name_lower in aliases:
                self._open_url(wa["url"])
                return f"Opening {wa['name']} in your browser, sir."

        # 4. Generic OS fallback
        return self._try_generic_open(app_name)

    def open_url(self, url: str) -> str:
        if not url.startswith("http"):
            url = "https://" + url
        self._open_url(url)
        return f"Opening {url} in your browser, sir."

    # ── Reminders ─────────────────────────────────────────────────────────────
    def add_reminder(self, message: str, minutes: int) -> dict:
        fire_at = datetime.now() + timedelta(minutes=minutes)
        reminder = {
            "id":      len(self._reminders) + 1,
            "message": message,
            "fire_at": fire_at,
            "fired":   False,
        }
        self._reminders.append(reminder)
        self._ensure_reminder_thread()
        return {"success": True, "id": reminder["id"], "fire_at": fire_at.strftime("%I:%M %p")}

    def get_pending_reminders(self) -> list[dict]:
        now = datetime.now()
        due = []
        for r in self._reminders:
            if not r["fired"] and r["fire_at"] <= now:
                r["fired"] = True
                due.append({"id": r["id"], "message": r["message"]})
        return due

    def list_reminders(self) -> list[dict]:
        return [
            {
                "id":      r["id"],
                "message": r["message"],
                "fire_at": r["fire_at"].strftime("%I:%M %p"),
                "fired":   r["fired"],
            }
            for r in self._reminders
        ]

    def _ensure_reminder_thread(self):
        if self._reminder_thread and self._reminder_thread.is_alive():
            return
        self._reminder_thread = threading.Thread(target=self._reminder_loop, daemon=True)
        self._reminder_thread.start()

    def _reminder_loop(self):
        while True:
            _time.sleep(15)
            if not any(not r["fired"] for r in self._reminders):
                break

    # ── File Operations ───────────────────────────────────────────────────────
    def delete_file(self, file_path: str, use_trash: bool = True) -> dict:
        path = Path(file_path.strip().strip('"').strip("'"))
        if not path.exists():
            found = self._find_file_on_system(path.name)
            if found:
                path = Path(found)
            else:
                return {"success": False, "error": f"File not found: {file_path}"}

        protected = [
            Path(os.environ.get("SYSTEMROOT", "C:/Windows")),
            Path(os.environ.get("PROGRAMFILES", "C:/Program Files")),
            Path("/etc"), Path("/usr"), Path("/bin"),
        ]
        for p in protected:
            try:
                if path.is_relative_to(p):
                    return {"success": False, "error": "Cannot delete system files."}
            except Exception:
                pass

        try:
            if use_trash and self._move_to_trash(path):
                return {"success": True, "message": f"'{path.name}' moved to Recycle Bin."}
            if path.is_dir():
                shutil.rmtree(path)
            else:
                path.unlink()
            return {"success": True, "message": f"'{path.name}' permanently deleted."}
        except PermissionError:
            return {"success": False, "error": f"Permission denied: '{path.name}'."}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def list_files(self, folder: str = None) -> dict:
        if not folder:
            folder = str(Path.home() / "Desktop")
        p = Path(folder)
        if not p.exists():
            return {"success": False, "error": f"Folder not found: {folder}"}
        files = [
            {
                "name":   f.name,
                "path":   str(f),
                "is_dir": f.is_dir(),
                "size":   f.stat().st_size if f.is_file() else 0,
                "ext":    f.suffix.lower(),
            }
            for f in sorted(p.iterdir())
        ]
        return {"success": True, "folder": str(p), "files": files}

    # ── System Shortcuts (Windows-first, smart native launch) ─────────────────
    def _try_system_shortcut(self, name: str) -> str:
        local   = os.environ.get("LOCALAPPDATA", "")
        appdata = os.environ.get("APPDATA", "")
        pf      = os.environ.get("PROGRAMFILES", "C:/Program Files")
        pf86    = os.environ.get("PROGRAMFILES(X86)", "C:/Program Files (x86)")

        WIN = "Windows"
        shortcuts = {
            # ── Windows built-ins ──
            "notepad":        ("notepad.exe",       "shell", WIN),
            "calculator":     ("calc.exe",           "shell", WIN),
            "calc":           ("calc.exe",           "shell", WIN),
            "paint":          ("mspaint.exe",        "shell", WIN),
            "wordpad":        ("wordpad.exe",        "shell", WIN),
            "task manager":   ("taskmgr.exe",        "shell", WIN),
            "file explorer":  ("explorer.exe",       "shell", WIN),
            "explorer":       ("explorer.exe",       "shell", WIN),
            "cmd":            ("cmd.exe",            "shell", WIN),
            "command prompt": ("cmd.exe",            "shell", WIN),
            "powershell":     ("powershell.exe",     "shell", WIN),
            "control panel":  ("control.exe",        "shell", WIN),
            "snipping tool":  ("SnippingTool.exe",   "shell", WIN),
            "sticky notes":   ("StickyNotes.exe",    "shell", WIN),
            "settings":       ("ms-settings:",       "uri",   WIN),
            "store":          ("ms-windows-store:",  "uri",   WIN),
            "microsoft store":("ms-windows-store:",  "uri",   WIN),
            "camera":         ("microsoft.windows.camera:", "uri", WIN),
            "clock":          ("ms-clock:",          "uri",   WIN),
            "photos":         ("ms-photos:",         "uri",   WIN),
            "maps":           ("bingmaps:",          "uri",   WIN),
            # ── Common installed apps ──
            "vscode":               (f"{local}/Programs/Microsoft VS Code/Code.exe", "path", WIN),
            "visual studio code":   (f"{local}/Programs/Microsoft VS Code/Code.exe", "path", WIN),
            "code":                 (f"{local}/Programs/Microsoft VS Code/Code.exe", "path", WIN),
            "spotify":              (f"{appdata}/Spotify/Spotify.exe", "path", WIN),
            "discord":              (f"{local}/Discord/app-*/Discord.exe", "glob", WIN),
            "steam":                (f"{pf}/Steam/Steam.exe",          "path", WIN),
            "vlc":                  (f"{pf}/VideoLAN/VLC/vlc.exe",     "path", WIN),
            "vlc media player":     (f"{pf}/VideoLAN/VLC/vlc.exe",     "path", WIN),
            "chrome":               (f"{local}/Google/Chrome/Application/chrome.exe", "path", WIN),
            "google chrome":        (f"{local}/Google/Chrome/Application/chrome.exe", "path", WIN),
            "firefox":              (f"{pf}/Mozilla Firefox/firefox.exe", "path", WIN),
            "mozilla firefox":      (f"{pf}/Mozilla Firefox/firefox.exe", "path", WIN),
            "edge":                 (f"{pf86}/Microsoft/Edge/Application/msedge.exe", "path", WIN),
            "microsoft edge":       (f"{pf86}/Microsoft/Edge/Application/msedge.exe", "path", WIN),
            "word":                 (self._find_office("WINWORD.EXE"), "path", WIN),
            "microsoft word":       (self._find_office("WINWORD.EXE"), "path", WIN),
            "excel":                (self._find_office("EXCEL.EXE"),   "path", WIN),
            "microsoft excel":      (self._find_office("EXCEL.EXE"),   "path", WIN),
            "powerpoint":           (self._find_office("POWERPNT.EXE"),"path", WIN),
            "microsoft powerpoint": (self._find_office("POWERPNT.EXE"),"path", WIN),
            "teams":                (f"{local}/Microsoft/Teams/current/Teams.exe", "path", WIN),
            "microsoft teams":      (f"{local}/Microsoft/Teams/current/Teams.exe", "path", WIN),
            "zoom":                 (f"{appdata}/../Roaming/Zoom/bin/Zoom.exe",    "path", WIN),
            "whatsapp":             (f"{local}/WhatsApp/WhatsApp.exe",  "path", WIN),
            "telegram":             (f"{appdata}/Telegram Desktop/Telegram.exe", "path", WIN),
            "obs":                  (f"{pf}/obs-studio/bin/64bit/obs64.exe", "path", WIN),
            "obs studio":           (f"{pf}/obs-studio/bin/64bit/obs64.exe", "path", WIN),
            "7-zip":                (f"{pf}/7-Zip/7zFM.exe",           "path", WIN),
            "winrar":               (f"{pf}/WinRAR/WinRAR.exe",        "path", WIN),
            "notepad++":            (f"{pf}/Notepad++/notepad++.exe",  "path", WIN),
            "sublime":              (f"{pf}/Sublime Text/sublime_text.exe", "path", WIN),
            "sublime text":         (f"{pf}/Sublime Text/sublime_text.exe", "path", WIN),
        }
        # macOS shortcuts
        MAC_SHORTCUTS = {
            "safari":     ("Safari",        "mac"),
            "finder":     ("Finder",        "mac"),
            "terminal":   ("Terminal",      "mac"),
            "calculator": ("Calculator",    "mac"),
            "notes":      ("Notes",         "mac"),
            "calendar":   ("Calendar",      "mac"),
            "mail":       ("Mail",          "mac"),
            "spotify":    ("Spotify",       "mac"),
            "chrome":     ("Google Chrome", "mac"),
            "vscode":     ("Visual Studio Code", "mac"),
        }

        if self.os_name == "Windows":
            entry = shortcuts.get(name)
            if not entry:
                return None
            target, launch_type, _ = entry
            return self._windows_launch(name.title(), target, launch_type)

        elif self.os_name == "Darwin":
            entry = MAC_SHORTCUTS.get(name)
            if not entry:
                return None
            app_name, _ = entry
            try:
                subprocess.Popen(["open", "-a", app_name])
                return f"Opening {app_name}, sir."
            except Exception:
                return None
        return None

    def _windows_launch(self, display: str, target: str, launch_type: str) -> str:
        try:
            if launch_type == "shell":
                subprocess.Popen(target, shell=True)
                return f"Opening {display}, sir."
            elif launch_type == "uri":
                os.startfile(target)
                return f"Opening {display}, sir."
            elif launch_type == "glob":
                import glob
                matches = glob.glob(target)
                if matches:
                    subprocess.Popen([matches[0]])
                    return f"Launching {display}, sir."
                return None
            elif launch_type == "path":
                p = Path(target)
                if p.exists():
                    subprocess.Popen([str(p)])
                    return f"Launching {display}, sir."
                return None
        except Exception:
            return None
        return None

    def _find_office(self, exe: str) -> str:
        """Find MS Office executable across Office versions."""
        pf = os.environ.get("PROGRAMFILES", "C:/Program Files")
        pf86 = os.environ.get("PROGRAMFILES(X86)", "C:/Program Files (x86)")
        for base in [pf, pf86]:
            office_path = Path(base) / "Microsoft Office"
            if office_path.exists():
                for d in office_path.iterdir():
                    candidate = d / exe
                    if candidate.exists():
                        return str(candidate)
        return ""

    def _find_best_app_match(self, name: str) -> dict | None:
        """Fuzzy match against scanned apps."""
        best, best_score = None, 0
        for app in self.apps:
            app_name = app["name"].lower()
            if name == app_name:
                return app
            if name in app_name or app_name in name:
                score = len(name) / max(len(app_name), 1)
                if score > best_score:
                    best, best_score = app, score
        return best if best_score > 0.4 else None

    def _find_file_on_system(self, filename: str) -> str:
        search_dirs = [
            Path.home() / "Desktop",
            Path.home() / "Documents",
            Path.home() / "Downloads",
        ]
        for d in search_dirs:
            if d.exists():
                matches = list(d.rglob(filename))
                if matches:
                    return str(matches[0])
        return ""

    # ── App Scanning ──────────────────────────────────────────────────────────
    def _scan_apps(self) -> list[dict]:
        if   self.os_name == "Windows": return self._scan_windows()
        elif self.os_name == "Darwin":  return self._scan_macos()
        else:                           return self._scan_linux()

    def _scan_windows(self) -> list[dict]:
        apps, seen = [], set()
        common_paths = [
            Path(os.environ.get("PROGRAMFILES", "C:/Program Files")),
            Path(os.environ.get("PROGRAMFILES(X86)", "C:/Program Files (x86)")),
            Path(os.environ.get("LOCALAPPDATA", "")) / "Programs",
            Path(os.environ.get("APPDATA", "")) / "Microsoft/Windows/Start Menu/Programs",
        ]
        for base in common_paths:
            if base.exists():
                for exe in base.rglob("*.exe"):
                    name = exe.stem
                    if name not in seen and len(name) > 2 and not name.startswith("unins"):
                        seen.add(name)
                        apps.append({"name": name, "path": str(exe), "type": "desktop"})
                        if len(apps) >= 400:
                            break
            if len(apps) >= 400:
                break
        # Registry
        try:
            import winreg
            for hive in [winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER]:
                key_path = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"
                with winreg.OpenKey(hive, key_path) as key:
                    for i in range(winreg.QueryInfoKey(key)[0]):
                        try:
                            sub  = winreg.OpenKey(key, winreg.EnumKey(key, i))
                            name = winreg.QueryValueEx(sub, "DisplayName")[0]
                            if name and name not in seen and len(name) > 2:
                                seen.add(name)
                                apps.append({"name": name, "path": "", "type": "installed"})
                        except Exception:
                            pass
        except Exception:
            pass
        return apps[:500]

    def _scan_macos(self) -> list[dict]:
        apps, seen = [], set()
        for d in [Path("/Applications"), Path.home() / "Applications"]:
            if d.exists():
                for app in d.glob("*.app"):
                    name = app.stem
                    if name not in seen:
                        seen.add(name)
                        apps.append({"name": name, "path": str(app), "type": "desktop"})
        return apps

    def _scan_linux(self) -> list[dict]:
        apps, seen = [], set()
        for d in [Path("/usr/share/applications"), Path("/usr/local/share/applications"),
                  Path.home() / ".local/share/applications"]:
            if d.exists():
                for f in d.glob("*.desktop"):
                    try:
                        content = f.read_text(errors="ignore")
                        name, exec_cmd = "", ""
                        for line in content.splitlines():
                            if line.startswith("Name=") and not name:
                                name = line.split("=", 1)[1].strip()
                            if line.startswith("Exec=") and not exec_cmd:
                                exec_cmd = line.split("=", 1)[1].strip().split()[0]
                        if name and name not in seen:
                            seen.add(name)
                            apps.append({"name": name, "path": exec_cmd, "type": "desktop"})
                    except Exception:
                        pass
        return apps

    # ── Browsers ──────────────────────────────────────────────────────────────
    def _detect_browsers(self) -> list[dict]:
        browsers, seen = [], set()
        local = os.environ.get("LOCALAPPDATA", "")
        pf86  = os.environ.get("PROGRAMFILES(X86)", "")
        pf    = os.environ.get("PROGRAMFILES", "")
        win_paths = {
            "Google Chrome":   [Path(local) / "Google/Chrome/Application/chrome.exe"],
            "Microsoft Edge":  [Path(pf86)  / "Microsoft/Edge/Application/msedge.exe"],
            "Mozilla Firefox": [Path(pf)    / "Mozilla Firefox/firefox.exe",
                                Path(pf86)  / "Mozilla Firefox/firefox.exe"],
            "Brave":           [Path(local) / "BraveSoftware/Brave-Browser/Application/brave.exe"],
        }
        for name, cmds in {
            "Google Chrome":   ["chrome", "google-chrome"],
            "Mozilla Firefox": ["firefox"],
            "Microsoft Edge":  ["msedge", "microsoft-edge"],
            "Brave":           ["brave-browser", "brave"],
            "Opera":           ["opera"],
        }.items():
            if name in seen:
                continue
            for cmd in cmds:
                p = shutil.which(cmd)
                if p:
                    browsers.append({"name": name, "cmd": cmd, "path": p})
                    seen.add(name); break
            if name not in seen and self.os_name == "Windows":
                for p in win_paths.get(name, []):
                    if p.exists():
                        browsers.append({"name": name, "cmd": str(p), "path": str(p)})
                        seen.add(name); break
        return browsers

    # ── Known Web Apps ────────────────────────────────────────────────────────
    def _known_web_apps(self) -> list[dict]:
        return [
            {"name": "WhatsApp Web",    "url": "https://web.whatsapp.com",    "icon": "💬", "aliases": ["whatsapp web"]},
            {"name": "Google",          "url": "https://google.com",           "icon": "🔍", "aliases": ["google"]},
            {"name": "Gmail",           "url": "https://mail.google.com",      "icon": "📧", "aliases": ["gmail", "mail"]},
            {"name": "Google Maps",     "url": "https://maps.google.com",      "icon": "🗺️", "aliases": ["google maps"]},
            {"name": "YouTube",         "url": "https://youtube.com",          "icon": "▶️", "aliases": ["youtube"]},
            {"name": "Google Drive",    "url": "https://drive.google.com",     "icon": "💾", "aliases": ["drive", "google drive"]},
            {"name": "Google Docs",     "url": "https://docs.google.com",      "icon": "📝", "aliases": ["docs", "google docs"]},
            {"name": "Google Sheets",   "url": "https://sheets.google.com",    "icon": "📊", "aliases": ["sheets", "google sheets"]},
            {"name": "Google Meet",     "url": "https://meet.google.com",      "icon": "📹", "aliases": ["meet", "google meet"]},
            {"name": "Google Calendar", "url": "https://calendar.google.com",  "icon": "📅", "aliases": ["calendar", "google calendar"]},
            {"name": "Facebook",        "url": "https://facebook.com",         "icon": "👥", "aliases": ["facebook", "fb"]},
            {"name": "Instagram",       "url": "https://instagram.com",        "icon": "📸", "aliases": ["instagram", "insta"]},
            {"name": "Twitter / X",     "url": "https://x.com",                "icon": "🐦", "aliases": ["twitter", "x"]},
            {"name": "LinkedIn",        "url": "https://linkedin.com",         "icon": "💼", "aliases": ["linkedin"]},
            {"name": "Netflix",         "url": "https://netflix.com",          "icon": "🎬", "aliases": ["netflix"]},
            {"name": "Spotify Web",     "url": "https://open.spotify.com",     "icon": "🎵", "aliases": ["spotify web"]},
            {"name": "GitHub",          "url": "https://github.com",           "icon": "🐙", "aliases": ["github"]},
            {"name": "ChatGPT",         "url": "https://chat.openai.com",      "icon": "🤖", "aliases": ["chatgpt", "openai"]},
            {"name": "Amazon",          "url": "https://amazon.com",           "icon": "📦", "aliases": ["amazon"]},
            {"name": "Wikipedia",       "url": "https://wikipedia.org",        "icon": "📖", "aliases": ["wikipedia", "wiki"]},
            {"name": "Reddit",          "url": "https://reddit.com",           "icon": "🤝", "aliases": ["reddit"]},
            {"name": "Stack Overflow",  "url": "https://stackoverflow.com",    "icon": "💻", "aliases": ["stackoverflow", "stack overflow"]},
            {"name": "Zoom Web",        "url": "https://zoom.us",              "icon": "📞", "aliases": ["zoom web"]},
            {"name": "Notion",          "url": "https://notion.so",            "icon": "📋", "aliases": ["notion"]},
            {"name": "Canva",           "url": "https://canva.com",            "icon": "🎨", "aliases": ["canva"]},
            {"name": "Figma",           "url": "https://figma.com",            "icon": "✏️", "aliases": ["figma"]},
        ]

    # ── Launchers ─────────────────────────────────────────────────────────────
    def _open_url(self, url: str):
        import webbrowser
        webbrowser.open(url)

    def _launch_app(self, app: dict) -> bool:
        path = app.get("path", "")
        if not path:
            return False
        try:
            if self.os_name == "Windows":
                if path.endswith(".lnk") or Path(path).exists():
                    subprocess.Popen([path])
                else:
                    return False
            elif self.os_name == "Darwin":
                subprocess.Popen(["open", path])
            else:
                subprocess.Popen([path])
            return True
        except Exception:
            return False

    def _try_generic_open(self, name: str) -> str:
        try:
            if self.os_name == "Windows":
                result = subprocess.run(f'where "{name}"', shell=True, capture_output=True, text=True)
                if result.returncode == 0 and result.stdout.strip():
                    subprocess.Popen([result.stdout.strip().splitlines()[0]])
                    return f"Opening {name}, sir."
                subprocess.Popen(f'start "" "{name}"', shell=True)
                return f"Attempting to open {name}, sir."
            elif self.os_name == "Darwin":
                subprocess.Popen(["open", "-a", name])
                return f"Attempting to open {name}, sir."
            else:
                subprocess.Popen([name])
                return f"Attempting to open {name}, sir."
        except Exception:
            return f"I couldn't find '{name}' on your system, sir. It may not be installed."

    def _move_to_trash(self, path: Path) -> bool:
        try:
            import send2trash
            send2trash.send2trash(str(path))
            return True
        except ImportError:
            if self.os_name == "Darwin":
                subprocess.run(["osascript", "-e",
                    f'tell app "Finder" to delete POSIX file "{path}"'], capture_output=True)
                return True
        return False
