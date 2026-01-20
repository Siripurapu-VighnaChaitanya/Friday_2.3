# language_manager.py
from tts import speak
from command_listener import listen_for_command

def choose_language():
    speak("Please choose language. English, Telugu, or Hindi.")

    while True:
        lang = listen_for_command("en")
        if not lang:
            continue

        print("Language heard:", lang)

        if "english" in lang:
            speak("English selected")
            return "en"

        if "telugu" in lang:
            speak("Telugu selected")
            return "te"

        if "hindi" in lang:
            speak("Hindi selected")
            return "hi"

        speak("Please say English, Telugu, or Hindi.")
