from offline_engine import offline_response
from qwen_engine import qwen_response
from translator import to_english, from_english
from tts import speak

# ------------------ HELPERS ------------------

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

APP_KEYWORDS = (
    "open", "close", "start",
    "ఓపెన్", "క్లోజ్",
    "खोलो", "बंद"
)

def looks_like_confirmation(text: str) -> bool:
    return any(word in text for word in YES_WORDS + NO_WORDS)

def looks_like_system_command(text: str) -> bool:
    return any(word in text for word in APP_KEYWORDS)

# ------------------ MAIN HANDLER ------------------

def handle_query(query, lang):
    query_l = query.lower()

    # 1️⃣ OFFLINE ENGINE FIRST (highest priority)
    handled = offline_response(query, lang)
    if handled:
        return

    # 2️⃣ 🚫 BLOCK AI FOR CONFIRMATION REPLIES
    if looks_like_confirmation(query_l):
        # Offline engine already asked something,
        # AI must not interfere
        return

    # 3️⃣ 🚫 BLOCK AI FOR APP / SYSTEM COMMANDS
    if looks_like_system_command(query_l):
        # App not found / invalid command already handled
        return

    # 4️⃣ TRANSLATE QUERY TO ENGLISH
    if lang in ("te", "hi"):
        english_query = to_english(query)
    else:
        english_query = query

    # 5️⃣ ASK LLM
    english_answer = qwen_response(english_query)

    if not english_answer:
        speak("Sorry, I could not find an answer.", lang)
        return

    # 6️⃣ TRANSLATE BACK
    if lang in ("te", "hi"):
        final_answer = from_english(english_answer, lang)
    else:
        final_answer = english_answer

    speak(final_answer, lang)
