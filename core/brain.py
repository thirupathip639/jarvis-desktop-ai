"""
JARVIS Brain — UPGRADED
New: reminders, music/media controls, smart app launching,
     WhatsApp, email, weather API, file manager, AI fallback
"""

import re
import datetime
import platform
import os
import random
import subprocess


class JarvisBrain:
    def __init__(self, scanner):
        self.scanner             = scanner
        self.name                = "JARVIS"
        self.conversation_history = []
        self._pending_action     = None

    # ══════════════════════════════════════════════════════
    #  MAIN ENTRY POINT
    # ══════════════════════════════════════════════════════
    def process(self, command: str) -> dict:
        cmd = command.strip().lower()
        self.conversation_history.append({"role": "user", "text": command})
        response = self._route(cmd, command)
        self.conversation_history.append({"role": "jarvis", "text": response["text"]})
        return response

    # ══════════════════════════════════════════════════════
    #  ROUTER
    # ══════════════════════════════════════════════════════
    def _route(self, cmd: str, raw: str) -> dict:

        # ── Pending confirmation ─────────────────────────
        if self._pending_action:
            return self._handle_confirmation(cmd, raw)

        # ── Greetings ────────────────────────────────────
        if any(w in cmd for w in ["hello jarvis", "hi jarvis", "hey jarvis",
                                   "good morning", "good evening", "good afternoon"]):
            return self._greet()

        # ── Time / Date ──────────────────────────────────
        if any(w in cmd for w in ["what time", "current time", "tell me the time"]) \
                or cmd.strip() in ["time", "what time is it"]:
            return self._get_time()
        if any(w in cmd for w in ["what date", "today's date", "what day", "what is today"]):
            return self._get_date()

        # ── System info ──────────────────────────────────
        if any(w in cmd for w in ["system info", "my system", "computer info", "system details"]):
            return self._system_info()

        # ── Resources / CPU / RAM ────────────────────────
        if any(w in cmd for w in ["cpu", "ram", "memory", "disk usage", "resources",
                                   "system resources", "performance"]):
            return self._get_resources()

        # ── App list ─────────────────────────────────────
        if any(w in cmd for w in ["list apps", "show apps", "installed apps", "what apps", "scan apps"]):
            return self._list_apps()

        # ── List Files ───────────────────────────────────
        if any(w in cmd for w in ["list files", "show files", "files on desktop", "desktop files"]):
            folder = None
            if "download" in cmd:
                folder = str(os.path.join(os.path.expanduser("~"), "Downloads"))
            elif "document" in cmd:
                folder = str(os.path.join(os.path.expanduser("~"), "Documents"))
            return self._list_files(folder)

        # ── Reminders ────────────────────────────────────
        reminder_match = re.search(
            r"(?:set|add|create|remind me)\s+(?:a\s+)?reminder\s+(?:to|for)?\s+(.+?)\s+"
            r"(?:in|after)\s+(\d+)\s*(minute|min|hour|hr|second|sec)s?",
            cmd
        )
        if reminder_match:
            return self._set_reminder(
                reminder_match.group(1).strip(),
                int(reminder_match.group(2)),
                reminder_match.group(3)
            )
        if any(w in cmd for w in ["my reminders", "list reminders", "show reminders"]):
            return self._list_reminders()
        # Quick reminder: "remind me in 5 minutes"
        quick_remind = re.search(r"remind me\s+(?:in\s+)?(\d+)\s*(minute|min|hour|hr)s?\s+(?:to\s+)?(.+)", cmd)
        if quick_remind:
            return self._set_reminder(
                quick_remind.group(3).strip(),
                int(quick_remind.group(1)),
                quick_remind.group(2)
            )

        # ── Delete File ───────────────────────────────────
        delete_match = re.search(
            r"(?:delete|remove|trash|erase)\s+(?:the\s+)?(?:file\s+)?(.+?)(?:\s+(?:file|folder))?$",
            cmd
        )
        if delete_match:
            filename = delete_match.group(1).strip()
            if filename and len(filename) > 1 and "history" not in filename:
                return self._confirm_delete(filename, raw)

        # ── WhatsApp ─────────────────────────────────────
        wa_match = re.search(
            r"(?:send\s+)?whatsapp\s+(?:message\s+)?(?:to\s+)?([^\s]+)\s+(?:saying\s+|say\s+)?(.+)",
            cmd
        )
        if wa_match:
            return self._send_whatsapp(wa_match.group(1).strip(), wa_match.group(2).strip())

        # ── Email ────────────────────────────────────────
        email_match = re.search(
            r"(?:send\s+)?(?:an?\s+)?email\s+(?:to\s+)?([^\s@]+@[^\s]+|[^\s]+)\s+"
            r"(?:subject\s+['\"]?([^'\"]+)['\"]?\s+)?(?:saying\s+|body\s+)?(.+)",
            cmd
        )
        if email_match:
            return self._send_email(
                email_match.group(1).strip(),
                email_match.group(2) or "Message from JARVIS",
                email_match.group(3).strip()
            )

        # ── Music / Media ─────────────────────────────────
        if any(w in cmd for w in ["play music", "play song", "play spotify", "open spotify",
                                   "next track", "next song", "previous song", "previous track",
                                   "pause music", "resume music", "stop music",
                                   "volume up", "volume down", "mute", "unmute"]):
            return self._media_control(cmd)

        # ── Open / Launch ────────────────────────────────
        open_match = re.search(r"^(?:open|launch|start|run)\s+(.+)", cmd)
        if open_match:
            return self._open(open_match.group(1).strip())

        # ── Search ───────────────────────────────────────
        search_match = re.search(r"^search\s+(?:for\s+)?(.+)", cmd)
        if search_match:
            return self._search(search_match.group(1).strip())

        # ── Weather ──────────────────────────────────────
        if "weather" in cmd:
            return self._weather(cmd)

        # ── Calculator ───────────────────────────────────
        calc_match = re.search(r"(?:calculate|compute|what(?:'s| is)\s+)([\d\s\+\-\*\/\%\^\(\)\.]+)", cmd)
        if calc_match:
            return self._calculate(calc_match.group(1))

        # ── Screenshot ───────────────────────────────────
        if "screenshot" in cmd:
            return self._screenshot()

        # ── News ─────────────────────────────────────────
        if "news" in cmd:
            return self._news()

        # ── Joke ─────────────────────────────────────────
        if "joke" in cmd or "make me laugh" in cmd:
            return self._joke()

        # ── Shutdown / Sleep ─────────────────────────────
        if "shutdown" in cmd or "shut down" in cmd:
            return {"text": "Initiating system shutdown. Goodbye, sir.", "action": "shutdown"}
        if any(w in cmd for w in ["sleep mode", "put to sleep", "hibernate"]):
            return {"text": "Putting the system to sleep. Good night, sir.", "action": "sleep"}

        # ── Exit ─────────────────────────────────────────
        if any(w in cmd for w in ["stop", "exit", "quit", "goodbye", "bye"]):
            return {"text": "Goodbye, sir. Standing by whenever you need me.", "action": "none"}

        # ── Thanks ───────────────────────────────────────
        if any(w in cmd for w in ["thank you", "thanks", "thank u"]):
            return {"text": "Always at your service, sir. Is there anything else?", "action": "none"}

        # ── Help ─────────────────────────────────────────
        if "help" in cmd or "what can you do" in cmd:
            return self._help()

        # ── AI Fallback ──────────────────────────────────
        return self._ai_response(raw)

    # ══════════════════════════════════════════════════════
    #  GPT-4o AI BRAIN
    # ══════════════════════════════════════════════════════
    def _ai_response(self, raw: str) -> dict:
        try:
            from config import OPENAI_API_KEY, OPENAI_MODEL, OPENAI_MAX_TOKENS, \
                               OPENAI_MEMORY, JARVIS_PERSONALITY, ENABLE_OPENAI
        except ImportError:
            return self._fallback_response(raw)

        if not ENABLE_OPENAI or not OPENAI_API_KEY or "YOUR_" in OPENAI_API_KEY:
            return self._fallback_response(raw)

        try:
            import requests
            history_msgs = []
            for entry in self.conversation_history[-(OPENAI_MEMORY * 2):]:
                role = "assistant" if entry["role"] == "jarvis" else "user"
                history_msgs.append({"role": role, "content": entry["text"]})

            now     = datetime.datetime.now()
            context = (
                f"\nDate/Time: {now.strftime('%A, %B %d, %Y at %I:%M %p')}. "
                f"OS: {platform.system()} {platform.release()}."
            )
            messages = [
                {"role": "system", "content": JARVIS_PERSONALITY + context},
                *history_msgs,
                {"role": "user", "content": raw}
            ]
            response = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {OPENAI_API_KEY}", "Content-Type": "application/json"},
                json={"model": OPENAI_MODEL, "messages": messages,
                      "max_tokens": OPENAI_MAX_TOKENS, "temperature": 0.75},
                timeout=15
            )
            if response.status_code == 200:
                reply = response.json()["choices"][0]["message"]["content"].strip()
                return {"text": reply, "action": "none", "source": "openai"}
            elif response.status_code == 401:
                return {"text": "Invalid OpenAI API key, sir. Please check config.py.", "action": "error"}
            elif response.status_code == 429:
                return {"text": "AI rate limit reached. Please wait a moment, sir.", "action": "none"}
            else:
                err = response.json().get("error", {}).get("message", "Unknown error")
                return {"text": f"AI error: {err}", "action": "error"}
        except Exception as e:
            return {"text": f"AI module error: {str(e)}", "action": "error"}

    def _fallback_response(self, raw: str) -> dict:
        responses = [
            f"I'm not sure how to handle that, sir. Enable OpenAI in config.py for intelligent replies.",
            "That command isn't in my library yet, sir. Say 'help' to see what I can do.",
            "I didn't quite catch that, sir. Could you rephrase it?",
        ]
        return {"text": random.choice(responses), "action": "none"}

    # ══════════════════════════════════════════════════════
    #  SYSTEM HANDLERS
    # ══════════════════════════════════════════════════════
    def _greet(self) -> dict:
        hour = datetime.datetime.now().hour
        if   hour < 12: greeting = "Good morning"
        elif hour < 17: greeting = "Good afternoon"
        else:           greeting = "Good evening"
        msgs = [
            f"{greeting}, sir. All systems are operational. How may I assist you?",
            f"{greeting}! JARVIS is online and ready. What can I do for you today, sir?",
            f"{greeting}, sir. Systems nominal. At your service.",
        ]
        return {"text": random.choice(msgs), "action": "none"}

    def _get_time(self) -> dict:
        t = datetime.datetime.now().strftime("%I:%M %p")
        return {"text": f"The current time is {t}, sir.", "action": "none"}

    def _get_date(self) -> dict:
        d = datetime.datetime.now().strftime("%A, %B %d, %Y")
        return {"text": f"Today is {d}, sir.", "action": "none"}

    def _system_info(self) -> dict:
        s    = self.scanner.get_summary()
        text = (
            f"System report, sir. Running {s['os']} on {s['machine']}. "
            f"Hostname: {s['hostname']}. Python {s['python']}. "
            f"I've catalogued {s['apps_count']} applications and {s['web_apps_count']} web services."
        )
        return {"text": text, "action": "show_system", "data": s}

    def _get_resources(self) -> dict:
        r = self.scanner.get_resources()
        if "error" in r:
            return {"text": f"Resource monitoring unavailable: {r['error']}", "action": "none"}
        text = (
            f"System performance report, sir. "
            f"CPU usage is at {r['cpu_percent']}%. "
            f"RAM: {r['ram_used_gb']} GB used of {r['ram_total_gb']} GB ({r['ram_percent']}%). "
            f"Disk: {r['disk_used_gb']} GB used of {r['disk_total_gb']} GB ({r['disk_percent']}%)."
        )
        return {"text": text, "action": "show_resources", "data": r}

    def _list_apps(self) -> dict:
        s = self.scanner.get_summary()
        return {
            "text": f"Scan complete, sir. I found {s['apps_count']} installed applications "
                    f"and {s['web_apps_count']} web services on your system.",
            "action": "show_apps", "data": s
        }

    def _list_files(self, folder: str = None) -> dict:
        result = self.scanner.list_files(folder)
        if not result["success"]:
            return {"text": result["error"], "action": "none"}
        files = result["files"]
        names = [f["name"] for f in files[:10]]
        more  = len(files) - 10 if len(files) > 10 else 0
        text  = f"I found {len(files)} items in {result['folder']}, sir. "
        text += "Here are the first items: " + ", ".join(names)
        if more:
            text += f" … and {more} more."
        return {"text": text, "action": "list_files", "data": result}

    def _open(self, target: str) -> dict:
        result = self.scanner.open_app(target)
        return {"text": result, "action": "opened", "data": {"target": target}}

    def _search(self, query: str) -> dict:
        import webbrowser
        url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
        webbrowser.open(url)
        return {"text": f'Searching Google for "{query}", sir.', "action": "search",
                "data": {"query": query, "url": url}}

    # ══════════════════════════════════════════════════════
    #  REMINDERS
    # ══════════════════════════════════════════════════════
    def _set_reminder(self, message: str, amount: int, unit: str) -> dict:
        unit = unit.lower()
        if unit in ("hour", "hr"):
            minutes = amount * 60
        elif unit in ("second", "sec"):
            minutes = max(1, amount // 60)
        else:
            minutes = amount

        result  = self.scanner.add_reminder(message, minutes)
        fire_at = result["fire_at"]
        text    = f"Reminder set, sir. I'll remind you to {message} at {fire_at}."
        return {"text": text, "action": "reminder_set",
                "data": {"message": message, "minutes": minutes, "fire_at": fire_at}}

    def _list_reminders(self) -> dict:
        reminders = self.scanner.list_reminders()
        pending   = [r for r in reminders if not r["fired"]]
        if not pending:
            return {"text": "You have no pending reminders, sir.", "action": "none"}
        items = ", ".join([f"'{r['message']}' at {r['fire_at']}" for r in pending])
        return {"text": f"You have {len(pending)} pending reminder(s), sir: {items}.",
                "action": "list_reminders", "data": pending}

    # ══════════════════════════════════════════════════════
    #  MEDIA CONTROLS
    # ══════════════════════════════════════════════════════
    def _media_control(self, cmd: str) -> dict:
        os_name = platform.system()

        # Spotify — try to open/control native app first
        if "spotify" in cmd or "play music" in cmd or "play song" in cmd:
            result = self.scanner.open_app("spotify")
            return {"text": result, "action": "media", "data": {"control": "open_spotify"}}

        # Media key simulation (Windows)
        if os_name == "Windows":
            try:
                import ctypes
                VK_MEDIA_NEXT_TRACK  = 0xB0
                VK_MEDIA_PREV_TRACK  = 0xB1
                VK_MEDIA_STOP        = 0xB2
                VK_MEDIA_PLAY_PAUSE  = 0xB3
                VK_VOLUME_MUTE       = 0xAD
                VK_VOLUME_DOWN       = 0xAE
                VK_VOLUME_UP         = 0xAF

                def press_key(vk):
                    ctypes.windll.user32.keybd_event(vk, 0, 0, 0)
                    ctypes.windll.user32.keybd_event(vk, 0, 2, 0)

                if any(w in cmd for w in ["next track", "next song"]):
                    press_key(VK_MEDIA_NEXT_TRACK)
                    return {"text": "Skipping to next track, sir.", "action": "media"}
                elif any(w in cmd for w in ["previous track", "previous song", "prev song"]):
                    press_key(VK_MEDIA_PREV_TRACK)
                    return {"text": "Going to previous track, sir.", "action": "media"}
                elif any(w in cmd for w in ["pause music", "pause", "stop music"]):
                    press_key(VK_MEDIA_PLAY_PAUSE)
                    return {"text": "Pausing music, sir.", "action": "media"}
                elif any(w in cmd for w in ["resume music", "play", "resume"]):
                    press_key(VK_MEDIA_PLAY_PAUSE)
                    return {"text": "Resuming music, sir.", "action": "media"}
                elif "volume up" in cmd:
                    for _ in range(3): press_key(VK_VOLUME_UP)
                    return {"text": "Volume increased, sir.", "action": "media"}
                elif "volume down" in cmd:
                    for _ in range(3): press_key(VK_VOLUME_DOWN)
                    return {"text": "Volume decreased, sir.", "action": "media"}
                elif cmd in ("mute", "mute audio"):
                    press_key(VK_VOLUME_MUTE)
                    return {"text": "Audio muted, sir.", "action": "media"}
                elif "unmute" in cmd:
                    press_key(VK_VOLUME_MUTE)
                    return {"text": "Audio unmuted, sir.", "action": "media"}
            except Exception as e:
                return {"text": f"Media control error: {e}", "action": "none"}

        # macOS media keys
        elif os_name == "Darwin":
            if any(w in cmd for w in ["next track", "next song"]):
                subprocess.run(["osascript", "-e", 'tell application "Spotify" to next track'])
                return {"text": "Skipping to next track, sir.", "action": "media"}
            elif any(w in cmd for w in ["pause", "pause music"]):
                subprocess.run(["osascript", "-e", 'tell application "Spotify" to pause'])
                return {"text": "Music paused, sir.", "action": "media"}
            elif any(w in cmd for w in ["resume", "play music"]):
                subprocess.run(["osascript", "-e", 'tell application "Spotify" to play'])
                return {"text": "Music resumed, sir.", "action": "media"}

        return {"text": "Media control executed, sir.", "action": "media"}

    # ══════════════════════════════════════════════════════
    #  WEATHER
    # ══════════════════════════════════════════════════════
    def _weather(self, cmd: str) -> dict:
        match = re.search(r"weather\s+(?:in|of|at|for)?\s*(.+)", cmd)
        city  = match.group(1).strip() if match else None

        try:
            from config import WEATHER_API_KEY, DEFAULT_CITY, ENABLE_WEATHER_API
            if ENABLE_WEATHER_API and WEATHER_API_KEY and "YOUR_" not in WEATHER_API_KEY:
                return self._weather_api(city or DEFAULT_CITY)
        except ImportError:
            pass

        # Fallback: open Google weather
        import webbrowser
        location = city or "my location"
        url = f"https://www.google.com/search?q=weather+{(city or 'today').replace(' ', '+')}"
        webbrowser.open(url)
        return {"text": f"Fetching weather for {location}, sir.", "action": "weather"}

    def _weather_api(self, city: str) -> dict:
        import requests
        from config import WEATHER_API_KEY
        try:
            url  = (f"https://api.openweathermap.org/data/2.5/weather"
                    f"?q={city}&appid={WEATHER_API_KEY}&units=metric")
            r    = requests.get(url, timeout=6)
            data = r.json()
            if r.status_code == 200:
                desc  = data["weather"][0]["description"].capitalize()
                temp  = data["main"]["temp"]
                feels = data["main"]["feels_like"]
                humid = data["main"]["humidity"]
                return {"text": (f"Weather in {city.title()}: {desc}. "
                                 f"Temperature {temp}°C, feels like {feels}°C. "
                                 f"Humidity {humid}%, sir."),
                        "action": "weather", "data": data}
            return {"text": f"City '{city}' not found, sir.", "action": "none"}
        except Exception as e:
            return {"text": f"Weather API error: {e}", "action": "none"}

    # ══════════════════════════════════════════════════════
    #  UTILS
    # ══════════════════════════════════════════════════════
    def _calculate(self, expr: str) -> dict:
        try:
            clean  = re.sub(r"[^0-9\+\-\*\/\%\^\(\)\.\s]", "", expr).replace("^", "**")
            result = eval(clean)
            return {"text": f"The result is {result}, sir.", "action": "none"}
        except Exception:
            return {"text": "I couldn't compute that, sir. Please rephrase.", "action": "none"}

    def _screenshot(self) -> dict:
        try:
            import pyautogui, time as t
            ts   = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            path = os.path.join(os.path.expanduser("~"), "Desktop", f"jarvis_{ts}.png")
            t.sleep(0.5)
            pyautogui.screenshot(path)
            return {"text": f"Screenshot saved to Desktop as jarvis_{ts}.png, sir.", "action": "none"}
        except ImportError:
            return {"text": "Please run: pip install pyautogui", "action": "none"}
        except Exception as e:
            return {"text": f"Screenshot failed: {e}", "action": "none"}

    def _news(self) -> dict:
        import webbrowser
        webbrowser.open("https://news.google.com")
        return {"text": "Opening Google News for you, sir.", "action": "none"}

    def _joke(self) -> dict:
        jokes = [
            "Why do programmers prefer dark mode? Because light attracts bugs!",
            "I told my computer I needed a break. Now it won't stop sending me Kit-Kat ads.",
            "Why did the Python programmer wear glasses? Because he couldn't C!",
            "There are 10 types of people: those who understand binary and those who don't.",
            "Why was the computer cold? It left its Windows open.",
            "I would tell you a UDP joke, but you might not get it.",
            "A SQL query walks into a bar, walks up to two tables and asks… 'Can I join you?'",
        ]
        return {"text": random.choice(jokes), "action": "none"}

    def _help(self) -> dict:
        text = (
            "Here's what I can do, sir: "
            "Open any installed app or website by saying 'Open' followed by the name. "
            "Control media — next track, previous track, pause, resume, volume up/down. "
            "Set reminders — say 'remind me to call John in 30 minutes'. "
            "Send WhatsApp messages, emails, check weather, search the web, and calculate. "
            "List and manage your files, take screenshots, check system resources like CPU and RAM. "
            "With OpenAI enabled, I can answer virtually any question and hold full conversations."
        )
        return {"text": text, "action": "show_help"}

    # ══════════════════════════════════════════════════════
    #  DELETE CONFIRMATION
    # ══════════════════════════════════════════════════════
    def _confirm_delete(self, filename: str, raw: str) -> dict:
        permanent = any(w in raw for w in ["permanently", "forever", "perm"])
        self._pending_action = {"type": "delete", "filename": filename, "permanent": permanent}
        warn = "permanently — this cannot be undone" if permanent else "moved to Recycle Bin"
        return {
            "text": f"Are you sure you want to delete '{filename}'? It will be {warn}. Say YES to confirm or NO to cancel.",
            "action": "confirm_delete",
            "data": {"filename": filename, "permanent": permanent}
        }

    def _handle_confirmation(self, cmd: str, raw: str) -> dict:
        action = self._pending_action
        self._pending_action = None
        if any(w in cmd for w in ["yes", "confirm", "do it", "yeah", "ok", "okay", "sure"]):
            if action["type"] == "delete":
                return self._do_delete(action["filename"], action.get("permanent", False))
        return {"text": "Deletion cancelled, sir. The file is safe.", "action": "none"}

    def _do_delete(self, filename: str, permanent: bool = False) -> dict:
        try:
            from config import ENABLE_DELETE, DELETE_TO_TRASH
        except ImportError:
            ENABLE_DELETE = True; DELETE_TO_TRASH = True
        if not ENABLE_DELETE:
            return {"text": "File deletion is disabled in config.py, sir.", "action": "none"}
        result = self.scanner.delete_file(filename, use_trash=DELETE_TO_TRASH and not permanent)
        if result["success"]:
            return {"text": result["message"], "action": "deleted", "data": result}
        return {"text": f"Could not delete: {result['error']}", "action": "error"}

    # ══════════════════════════════════════════════════════
    #  MESSAGING
    # ══════════════════════════════════════════════════════
    def _send_whatsapp(self, recipient: str, message: str) -> dict:
        try:
            from config import TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, \
                               TWILIO_FROM, DEFAULT_PHONE, ENABLE_WHATSAPP
        except ImportError:
            return {"text": "WhatsApp not configured. Please update config.py, sir.", "action": "none"}
        if not ENABLE_WHATSAPP or "YOUR_" in TWILIO_ACCOUNT_SID:
            return {"text": "WhatsApp is not yet enabled, sir. Add Twilio keys to config.py and set ENABLE_WHATSAPP = True.", "action": "none"}
        to_number = recipient if recipient.startswith("+") else DEFAULT_PHONE
        try:
            from twilio.rest import Client
            client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
            msg = client.messages.create(body=message, from_=TWILIO_FROM, to=f"whatsapp:{to_number}")
            return {"text": f"WhatsApp message sent to {to_number}, sir.", "action": "whatsapp_sent",
                    "data": {"sid": msg.sid, "to": to_number, "message": message}}
        except ImportError:
            return {"text": "Please run: pip install twilio", "action": "none"}
        except Exception as e:
            return {"text": f"WhatsApp failed: {str(e)}", "action": "error"}

    def _send_email(self, recipient: str, subject: str, body: str) -> dict:
        try:
            from config import EMAIL_ADDRESS, EMAIL_PASSWORD, DEFAULT_EMAIL, ENABLE_EMAIL
        except ImportError:
            return {"text": "Email not configured. Please update config.py, sir.", "action": "none"}
        if not ENABLE_EMAIL or "your_email" in EMAIL_ADDRESS:
            return {"text": "Email is not yet enabled, sir. Add Gmail credentials to config.py and set ENABLE_EMAIL = True.", "action": "none"}
        to_addr = recipient if "@" in recipient else DEFAULT_EMAIL
        try:
            import smtplib
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart
            msg = MIMEMultipart()
            msg["From"] = EMAIL_ADDRESS; msg["To"] = to_addr; msg["Subject"] = subject
            msg.attach(MIMEText(body, "plain"))
            with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
                server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
                server.sendmail(EMAIL_ADDRESS, to_addr, msg.as_string())
            return {"text": f"Email sent to {to_addr} with subject '{subject}', sir.", "action": "email_sent",
                    "data": {"to": to_addr, "subject": subject}}
        except Exception as e:
            return {"text": f"Email failed: {str(e)}", "action": "error"}
