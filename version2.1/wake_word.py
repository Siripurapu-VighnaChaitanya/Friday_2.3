# wake_word.py
import speech_recognition as sr
import time
from tts import IS_SPEAKING

r = sr.Recognizer()

# ================= WAKE WORD CONFIG =================
WAKE_WORD = "hello friday"
WAKE_LOCKED = False          # 🔒 HARD LOCK
LAST_WAKE_TIME = 0
WAKE_COOLDOWN = 4            # seconds

def reset_wake_lock():
    """Call this AFTER language selection is done"""
    global WAKE_LOCKED
    WAKE_LOCKED = False

def listen_for_wake_word():
    global LAST_WAKE_TIME, WAKE_LOCKED

    # 🔒 If already triggered, do nothing
    if WAKE_LOCKED:
        return False

    # 🚫 Do not listen while speaking
    while IS_SPEAKING:
        time.sleep(0.1)

    with sr.Microphone() as source:
        print("🎧 Listening for wake word...")
        r.adjust_for_ambient_noise(source, duration=0.4)
        try:
            audio = r.listen(source, timeout=5, phrase_time_limit=3)
        except:
            return False

    try:
        text = r.recognize_google(audio, language="en-IN").lower().strip()

        now = time.time()
        if WAKE_WORD in text:
            # ⛔ cooldown protection
            if now - LAST_WAKE_TIME < WAKE_COOLDOWN:
                return False

            LAST_WAKE_TIME = now
            WAKE_LOCKED = True   # 🔒 LOCK IMMEDIATELY

            print("Heard:", text)
            return True

        return False

    except:
        return False
