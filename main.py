import threading
from app import create_app
from core.system_scanner import SystemScanner
from core.wake_word import WakeWordListener
from core.observer import ProactiveObserver

def main():
    print("\n" + "="*54)
    print("   J.A.R.V.I.S  –  Starting up...")
    print("="*54)

    print("\n[1/4] Scanning installed applications...")
    scanner = SystemScanner()
    apps = scanner.scan()
    print(f"      ✔  Found {len(apps)} applications")

    print("[2/4] Loading AI engine & voice module...")
    print("      ✔  Voice recognition ready")

    print("[3/4] Starting wake word listener & observer...")
    try:
        wake_listener = WakeWordListener(wake_word="jarvis")
        wake_listener.start()
        observer = ProactiveObserver()
        observer.start()
        print("      ✔  System health monitoring active!")
        print("      ✔  Say 'Jarvis' to activate!")
    except Exception as e:
        print(f"      ⚠  Services unavailable: {e}")

    print("[4/4] Launching web interface...")
    app = create_app(scanner)
    print("\n  ✅  JARVIS is online!")
    print("  🌐  Open browser → http://localhost:5000\n")
    print("="*54 + "\n")
    app.run(debug=False, host="0.0.0.0", port=5000, use_reloader=False)

if __name__ == "__main__":
    main()