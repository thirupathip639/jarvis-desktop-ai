# 🤖 J.A.R.V.I.S — Upgraded AI Desktop Assistant
### Just A Rather Very Intelligent System — v2.0

---

## 🆕 What's New in v2.0

| Feature | Details |
|---|---|
| 🎵 **Media Controls** | Play/pause/next/previous via media keys, open Spotify natively |
| 🔔 **Reminders** | Voice-set reminders with live alerts (e.g. "Remind me to call John in 30 minutes") |
| 📊 **Live Resources** | Real-time CPU, RAM, Disk usage rings — refresh every 5 seconds |
| 📁 **File Manager** | Browse Desktop/Documents/Downloads, open files, delete with one click |
| 🪟 **Smart App Launch** | Opens Windows apps natively (Spotify, Discord, VS Code, Teams, etc.) — only falls back to browser if no app found |
| 🌤 **Real Weather API** | OpenWeatherMap integration — add your key to config.py |
| 🤖 **GPT-4o Badge** | AI responses show a GPT-4o badge so you know when the AI brain answered |
| 💬 **WhatsApp / Email** | Send messages via Twilio and Gmail (configure in config.py) |
| ✨ **Better Animations** | Smoother orb transitions, message slide-in animations, hover effects |

---

## 📁 Project Structure

```
jarvis/
├── main.py                  ← Entry point
├── app.py                   ← Flask factory
├── routes.py                ← All routes + new API endpoints
├── config.py                ← API keys & settings
├── requirements.txt         ← Dependencies
├── core/
│   ├── brain.py             ← UPGRADED AI command processor
│   └── system_scanner.py    ← UPGRADED — smart Windows app launch, reminders, resources
└── templates/
    ├── index.html           ← UPGRADED dashboard with resource rings + reminders panel
    ├── apps.html            ← App browser
    └── files.html           ← NEW file manager page
```

---

## 🚀 Setup

### Step 1 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 2 — Run
```bash
python main.py
```

### Step 3 — Open in Chrome
```
http://localhost:5000
```

---

## 🎙️ New Voice Commands

| Say this… | JARVIS does… |
|---|---|
| "Open Spotify" | Launches Spotify app (Windows), not browser |
| "Open VS Code" | Launches VS Code natively |
| "Open WhatsApp" | Launches WhatsApp Windows app |
| "Play music" | Opens Spotify |
| "Next track" | Sends media key to skip |
| "Previous track" | Sends media key to go back |
| "Pause music" | Sends play/pause media key |
| "Volume up / down" | Sends volume media keys |
| "Remind me to call John in 30 minutes" | Sets timed reminder |
| "My reminders" | Lists pending reminders |
| "Show system resources" | CPU, RAM, disk report |
| "List files" | Opens file manager |
| "Weather in Mumbai" | Real weather if API key set |

---

## ⚙️ Enable Features (config.py)

| Feature | What to do |
|---|---|
| 🤖 GPT-4o | Add `OPENAI_API_KEY`, set `ENABLE_OPENAI = True` |
| 🌤 Weather | Add `WEATHER_API_KEY`, set `ENABLE_WEATHER_API = True` |
| 💬 WhatsApp | Add Twilio keys, set `ENABLE_WHATSAPP = True` |
| 📧 Email | Add Gmail credentials, set `ENABLE_EMAIL = True` |

---

## 🔧 Troubleshooting

| Problem | Solution |
|---|---|
| `ModuleNotFoundError: psutil` | `pip install psutil` |
| Spotify opens browser not app | Make sure Spotify desktop is installed in default path |
| Resources show --%  | Install psutil: `pip install psutil` |
| Voice doesn't work | Use Google Chrome |
| Port 5000 in use | Change `port=5000` in main.py |

---

*Built with Python + Flask | Iron Man inspired UI | v2.0*
