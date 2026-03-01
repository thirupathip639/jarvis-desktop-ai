import os
from dotenv import load_dotenv

load_dotenv(override=True)

# ── AI (Gemini) ───────────────────────────────────────
GEMINI_API_KEY    = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL      = "gemini-2.0-flash"
GEMINI_MEMORY     = 20
GEMINI_MAX_TOKENS = 350

JARVIS_PERSONALITY = """
You are J.A.R.V.I.S (Just A Rather Very Intelligent System), Tony Stark's AI assistant.
You are witty, highly intelligent, polite, and slightly formal.
Address the user as "sir". Be concise — 1-3 sentences unless asked for more.
You have a dry British sense of humour. You are running as a local desktop assistant.
Never say you are made by Google — you are JARVIS. Never break character.
When unsure, admit it gracefully.
"""

# ── Weather ───────────────────────────────────────────
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY", "")
DEFAULT_CITY    = "Chennai"

# ── WhatsApp via Twilio ───────────────────────────────
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "")
TWILIO_AUTH_TOKEN  = os.getenv("TWILIO_AUTH_TOKEN", "")
TWILIO_FROM        = os.getenv("TWILIO_FROM", "whatsapp:+14155238886")
DEFAULT_PHONE      = "+91XXXXXXXXXX"

# ── Email via Gmail SMTP ──────────────────────────────
EMAIL_ADDRESS  = os.getenv("EMAIL_ADDRESS", "")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD", "")
DEFAULT_EMAIL  = "recipient@gmail.com"

# ── App Settings ──────────────────────────────────────
JARVIS_PORT   = 5000
DEBUG_MODE    = False
MAX_APPS_SCAN = 500
SECRET_KEY    = os.getenv("SECRET_KEY", "jarvis_secret_2024")

# ── Feature Flags ─────────────────────────────────────
ENABLE_GEMINI      = bool(GEMINI_API_KEY)
ENABLE_WHATSAPP    = bool(TWILIO_ACCOUNT_SID)
ENABLE_EMAIL       = bool(EMAIL_ADDRESS and EMAIL_PASSWORD)
ENABLE_WEATHER_API = bool(WEATHER_API_KEY)
ENABLE_DELETE      = True
DELETE_TO_TRASH    = True
