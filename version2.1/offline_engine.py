# offline_engine.py
import os
import re
import datetime
import pyautogui
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

from tts import speak, stop_speaking
from app_controller import open_app, close_app   # ✅ NEW IMPORT

# ================== GLOBAL STATE ==================
PENDING_CONFIRM = None

# ================== LANGUAGE MESSAGES ==================
MESSAGES = {
    "open_app": {
        "en": "Opening {app}",
        "te": "{app} ఓపెన్ చేస్తున్నాను",
        "hi": "{app} खोल रहा हूँ"
    },
    "close_app": {
        "en": "Closing {app}",
        "te": "{app} మూసేస్తున్నాను",
        "hi": "{app} बंद कर रहा हूँ"
    },
    "app_not_found": {
        "en": "I could not find that application",
        "te": "ఆ యాప్ నాకు కనిపించలేదు",
        "hi": "मुझे वह ऐप नहीं मिला"
    },
    "time": {
        "en": "The time is {value}",
        "te": "ఇప్పుడు సమయం {value}",
        "hi": "अभी समय {value} है"
    },
    "date": {
        "en": "Today's date is {value}",
        "te": "ఈ రోజు తేదీ {value}",
        "hi": "आज की तारीख {value} है"
    },
    "day": {
        "en": "Today is {value}",
        "te": "ఈ రోజు {value}",
        "hi": "आज {value} है"
    },
    "screenshot": {
        "en": "Screenshot taken",
        "te": "స్క్రీన్ షాట్ తీసాను",
        "hi": "स्क्रीनशॉट लिया गया"
    },
    "wifi_on": {
        "en": "WiFi turned on",
        "te": "వైఫై ఆన్ చేశాను",
        "hi": "वाईफाई चालू कर दिया"
    },
    "wifi_off": {
        "en": "WiFi turned off",
        "te": "వైఫై ఆఫ్ చేశాను",
        "hi": "वाईफाई बंद कर दिया"
    },
    "bluetooth": {
        "en": "Opening Bluetooth settings",
        "te": "బ్లూటూత్ సెట్టింగ్స్ ఓపెన్ చేస్తున్నాను",
        "hi": "ब्लूटूथ सेटिंग्स खोल रहा हूँ"
    },
    "hotspot": {
        "en": "Opening Hotspot settings",
        "te": "హాట్‌స్పాట్ సెట్టింగ్స్ ఓపెన్ చేస్తున్నాను",
        "hi": "हॉटस्पॉट सेटिंग्स खोल रहा हूँ"
    },
    "volume_set": {
        "en": "Volume set to {value} percent",
        "te": "వాల్యూమ్ {value} శాతానికి సెట్ చేశాను",
        "hi": "वॉल्यूम {value} प्रतिशत पर सेट किया"
    },
    "volume_up": {
        "en": "Volume increased",
        "te": "వాల్యూమ్ పెంచాను",
        "hi": "वॉल्यूम बढ़ा दिया"
    },
    "volume_down": {
        "en": "Volume decreased",
        "te": "వాల్యూమ్ తగ్గించాను",
        "hi": "वॉल्यूम कम कर दिया"
    },
    "confirm": {
        "en": "Are you sure?",
        "te": "మీకు ఖచ్చితంగా కావాలా?",
        "hi": "क्या आप निश्चित हैं?"
    },
    "cancel": {
        "en": "Cancelled",
        "te": "రద్దు చేశాను",
        "hi": "रद्द कर दिया"
    }
}

def msg(key, lang, **kw):
    return MESSAGES[key].get(lang, MESSAGES[key]["en"]).format(**kw)

# ================== VOLUME ==================
def set_volume(percent):
    devices = AudioUtilities.GetSpeakers()
    interface = devices.Activate(
        IAudioEndpointVolume._iid_, CLSCTX_ALL, None
    )
    volume = cast(interface, POINTER(IAudioEndpointVolume))
    volume.SetMasterVolumeLevelScalar(percent / 100, None)

# ================== NETWORK ==================
def wifi(on=True):
    state = "enabled" if on else "disabled"
    os.system(f'netsh interface set interface "Wi-Fi" {state}')

def bluetooth():
    os.system("start ms-settings:bluetooth")

def hotspot():
    os.system("start ms-settings:network-mobilehotspot")

# ================== MAIN ENGINE ==================
# ================== CONFIRMATION WORDS ==================
YES_WORDS = (
    "yes", "yeah", "yep", "sure", "ok", "okay",
    "అవును", "సరే",
    "हाँ", "ठीक", "ठीक है"
)

NO_WORDS = (
    "no", "nope",
    "కాదు",
    "नहीं"
)

def offline_response(query, lang="en"):
    global PENDING_CONFIRM
    q = query.lower().strip()
    now = datetime.datetime.now()

    # ----- STOP SPEAKING -----
    if q in ("stop", "ఆపు", "చాలు ఆపు", "रोक दो", "बंद करो"):
        stop_speaking()
        return True

    # ----- CONFIRMATION -----
    if PENDING_CONFIRM:
        if any(word in q for word in YES_WORDS):
            action = PENDING_CONFIRM
            PENDING_CONFIRM = None
            action()
            return True

        if any(word in q for word in NO_WORDS):
            speak(msg("cancel", lang), lang)
            PENDING_CONFIRM = None
            return True

        # ⛔ Ignore everything else while waiting for yes/no
        return True


    # ----- TIME / DATE / DAY -----
    if "time" in q or "సమయం" in q or "समय" in q:
        speak(msg("time", lang, value=now.strftime("%I:%M %p")), lang)
        return True

    if "date" in q or "తేదీ" in q or "तारीख" in q:
        speak(msg("date", lang, value=now.strftime("%d %B %Y")), lang)
        return True

    if "day" in q or "రోజు" in q or "दिन" in q:
        speak(msg("day", lang, value=now.strftime("%A")), lang)
        return True

    # ----- SCREENSHOT -----
    if "screenshot" in q or "స్క్రీన్" in q or "स्क्रीनशాట్" in q:
        pyautogui.screenshot(f"screenshot_{now.strftime('%H%M%S')}.png")
        speak(msg("screenshot", lang), lang)
        return True

    # ----- OPEN APP -----
    if q.startswith(("open ", "ఓపెన్ ", "खोलो ")):
        return open_app(q.split(" ", 1)[1], lang, msg)

    # ----- CLOSE APP -----
    if q.startswith(("close ", "క్లోజ్ ", "बंद ")):
        app = q.split(" ", 1)[1]
        PENDING_CONFIRM = lambda: close_app(app, lang, msg)
        speak(msg("confirm", lang), lang)
        return True

    # ----- WIFI -----
    if "wifi on" in q:
        wifi(True)
        speak(msg("wifi_on", lang), lang)
        return True

    if "wifi off" in q:
        PENDING_CONFIRM = lambda: wifi(False)
        speak(msg("confirm", lang), lang)
        return True

    # ----- BLUETOOTH / HOTSPOT -----
    if "bluetooth" in q:
        bluetooth()
        speak(msg("bluetooth", lang), lang)
        return True

    if "hotspot" in q:
        hotspot()
        speak(msg("hotspot", lang), lang)
        return True

    # ----- VOLUME -----
    match = re.search(r'(\d+)\s*(percent|%)', q)
    if "volume" in q and match:
        p = max(0, min(100, int(match.group(1))))
        set_volume(p)
        speak(msg("volume_set", lang, value=p), lang)
        return True

    if "increase volume" in q or "వాల్యూమ్ పెంచు" in q or "आवाज़ बढ़ाओ" in q:
        set_volume(75)
        speak(msg("volume_up", lang), lang)
        return True

    if "decrease volume" in q or "వాల్యూమ్ తగ్గించు" in q or "आवाज़ कम करो" in q:
        set_volume(25)
        speak(msg("volume_down", lang), lang)
        return True

    return False
