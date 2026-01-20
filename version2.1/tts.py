# tts.py
import threading
import tempfile
import os
import time
import pygame
from gtts import gTTS

IS_SPEAKING = False
STOP_REQUESTED = False
_lock = threading.Lock()

pygame.mixer.init()

# ================= STOP SPEAKING =================
def stop_speaking():
    global STOP_REQUESTED
    STOP_REQUESTED = True
    try:
        pygame.mixer.music.stop()
    except:
        pass

# ================= SPEAK =================
def speak(text, lang="en"):
    global IS_SPEAKING, STOP_REQUESTED

    if not text:
        return

    print("🗣️ Friday:", text)

    def _run():
        global IS_SPEAKING, STOP_REQUESTED
        with _lock:
            IS_SPEAKING = True
            STOP_REQUESTED = False
            audio_path = None

            try:
                # 🔊 Use gTTS for ALL languages (interruptible)
                tts = gTTS(text=text, lang=lang)

                with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as f:
                    audio_path = f.name
                    tts.save(audio_path)

                pygame.mixer.music.load(audio_path)
                pygame.mixer.music.play()

                while pygame.mixer.music.get_busy():
                    if STOP_REQUESTED:
                        pygame.mixer.music.stop()
                        break
                    time.sleep(0.05)

            except Exception as e:
                print("❌ TTS Error:", e)

            finally:
                if audio_path and os.path.exists(audio_path):
                    try:
                        os.remove(audio_path)
                    except:
                        pass
                IS_SPEAKING = False

    threading.Thread(target=_run, daemon=True).start()
