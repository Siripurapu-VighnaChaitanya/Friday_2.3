# app_controller.py
import os
from app_indexer import build_app_index
from tts import speak

# ================== LOAD APPS ==================
APP_INDEX = build_app_index()

# ================== 🔴 NEW: LANGUAGE → ENGLISH MAP ==================
LANG_APP_MAP = {
    # ---------- Telugu ----------
    "వాట్సాప్": "whatsapp",
    "ఫైల్ మేనేజర్": "file manager",
    "ఫైల్ ఎక్స్ప్లోరర్": "file explorer",
    "క్రోమ్": "chrome",
    "క్యాలిక్యులేటర్": "calculator",
    "కెమెరా": "camera",
    "నోట్ప్యాడ్": "notepad",

    # ---------- Hindi ----------
    "व्हाट्सएप": "whatsapp",
    "फाइल मैनेजर": "file manager",
    "फाइल एक्सप्लोरर": "file explorer",
    "क्रोम": "chrome",
    "कैलकुलेटर": "calculator",
    "कैमरा": "camera",
    "नोटपैड": "notepad",
}

# ================== SYSTEM APPS (OPEN) ==================
SYSTEM_APPS = {
    "notepad": "notepad",
    "file manager": "explorer",
    "file explorer": "explorer",
    "explorer": "explorer",
    "camera": "start microsoft.windows.camera:",
    "calculator": "calc",
    "settings": "start ms-settings:",
    "task manager": "taskmgr",
    "whatsapp": "start whatsapp:",
    "chrome": "start chrome"
}

# ================== PROCESS MAP (CLOSE) ==================
APP_PROCESS_MAP = {
    "whatsapp": "WhatsApp.exe",
    # ❌ REMOVED explorer.exe mapping (very important)
    "chrome": "chrome.exe",
    "camera": "WindowsCamera.exe",
    "calculator": "CalculatorApp.exe",
    "task manager": "Taskmgr.exe",
    "notepad": "notepad.exe",
    "word": "WINWORD.EXE",
    "excel": "EXCEL.EXE",
    "powerpoint": "POWERPNT.EXE"
}

# ================== NORMALIZE APP NAME ==================
def normalize_app_name(spoken: str) -> str:
    spoken = spoken.lower().strip()

    for local_name, english_name in LANG_APP_MAP.items():
        if local_name in spoken:
            return english_name

    return spoken

# ================== OPEN APP ==================
def open_app(spoken, lang, msg):
    spoken = normalize_app_name(spoken)

    if spoken in SYSTEM_APPS:
        os.system(SYSTEM_APPS[spoken])
        speak(msg("open_app", lang, app=spoken), lang)
        return True

    for app_name, shortcut in APP_INDEX.items():
        if spoken in app_name:
            os.startfile(shortcut)
            speak(msg("open_app", lang, app=spoken), lang)
            return True

    speak(msg("app_not_found", lang), lang)
    return False


# ================== CLOSE APP ==================
def close_app(spoken, lang, msg):
    spoken = normalize_app_name(spoken)

    # 🔴 FIX 1: SAFE CLOSE FILE MANAGER (NO BLACK SCREEN)
    if spoken in ("file manager", "file explorer", "explorer"):
        os.system(
            'powershell -Command "(New-Object -ComObject Shell.Application).Windows() '
            '| ForEach-Object {$_.Quit()}"'
        )
        speak(msg("close_app", lang, app=spoken), lang)
        return True

    exe = APP_PROCESS_MAP.get(spoken)

    # 🔴 UWP / Store Apps
    if spoken in ("whatsapp", "camera", "microsoft store"):
        os.system(
            f'powershell -Command "Get-Process | '
            f'Where-Object {{$_.ProcessName -like \\"*{spoken}*\\"}} | '
            f'Stop-Process -Force"'
        )
        speak(msg("close_app", lang, app=spoken), lang)
        return True

    # 🔵 Desktop Apps
    if exe:
        os.system(f'taskkill /f /im "{exe}"')
        speak(msg("close_app", lang, app=spoken), lang)
        return True

    speak(msg("app_not_found", lang), lang)
    return False
