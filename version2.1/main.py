# main.py
import time

from wake_word import listen_for_wake_word, reset_wake_lock
from command_listener import listen_for_command
from language_manager import choose_language
from mode_manager import handle_query
from tts import speak, stop_speaking   # ✅ stop control

# ------------------ STATE ------------------
ACTIVE = False
LANGUAGE = None

# ------------------ START ------------------
speak("Friday is running. Say hello friday to wake me up.")

while True:

    # ============== IDLE MODE ==============
    if not ACTIVE:
        print("👂 Listening for wake word...")
        wake_detected = listen_for_wake_word()

        if not wake_detected:
            time.sleep(0.3)
            continue

        print("✅ Wake word detected")

        speak("Hello Chaitanya")

        LANGUAGE = choose_language()
        ACTIVE = True

        speak("I am ready. You can speak now.")
        continue

    # ============== ACTIVE MODE ==============
    print("🎤 Listening for command...")
    query = listen_for_command(LANGUAGE)

    if not query:
        continue

    query = query.lower()
    print("User:", query)

    # -------- 🛑 STOP SPEAKING (IMMEDIATE) --------
    stop_words = [
        "stop", "stop speaking",

        # Telugu
        "ఆపు", "చాలు ఆపు",

        # Hindi
        "रोक", "रोक दो"
    ]

    if any(word in query for word in stop_words):
        stop_speaking()   # 🔥 HARD STOP TTS
        continue

    # -------- 💤 EXIT / SLEEP MODE --------
    exit_words = [
        "friday exit",
        "go to sleep",
        "exit",

        # Telugu
        "వెళ్ళు",
        "నిద్ర",

        # Hindi
        "सो जाओ",
        #"बंद करो"
    ]

    if any(word in query for word in exit_words):
        stop_speaking()   # ✅ stop any ongoing speech
        speak("Going back to sleep", LANGUAGE)

        ACTIVE = False
        LANGUAGE = None

        reset_wake_lock()  # 🔓 allow wake word again
        time.sleep(0.5)
        continue

    # -------- HANDLE QUERY --------
    try:
        handle_query(query, LANGUAGE)
    except Exception as e:
        print("❌ Error handling query:", e)
        speak("Sorry, something went wrong.")
