# command_listener.py
import speech_recognition as sr
import time
from tts import IS_SPEAKING

recognizer = sr.Recognizer()
recognizer.pause_threshold = 0.6
recognizer.energy_threshold = 250

STOP_WORDS = [
    "stop", "stop speaking",

    # Telugu
    "ఆపు", "చాలు ఆపు",

    # Hindi
    "रोक", "रोक दो"
]

def listen_for_command(lang="en"):
    """
    If speaking:
        - Listen ONLY for stop commands (short listening)
    If not speaking:
        - Normal full command listening
    """

    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.3)

        try:
            # 🎯 IF SPEAKING → SHORT LISTEN
            if IS_SPEAKING:
                audio = recognizer.listen(
                    source,
                    timeout=2,
                    phrase_time_limit=3
                )
            else:
                # 🎤 NORMAL LISTEN
                audio = recognizer.listen(
                    source,
                    timeout=6,
                    phrase_time_limit=8
                )

        except:
            return None

    try:
        if lang == "te":
            text = recognizer.recognize_google(audio, language="te-IN").lower()
        elif lang == "hi":
            text = recognizer.recognize_google(audio, language="hi-IN").lower()
        else:
            text = recognizer.recognize_google(audio, language="en-IN").lower()

        # 🛑 IF SPEAKING → ACCEPT ONLY STOP WORDS
        if IS_SPEAKING:
            if any(word in text for word in STOP_WORDS):
                return text
            else:
                return None

        return text

    except:
        return None
