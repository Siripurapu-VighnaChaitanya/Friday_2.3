# qwen_engine.py
import subprocess

def qwen_response(query):
    try:
        process = subprocess.Popen(
            ["ollama", "run", "qwen:7b"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="ignore"
        )

        prompt = f"""
You are a helpful assistant.
Answer clearly in English in 2-3 sentences.

Question:
{query}
"""

        stdout, _ = process.communicate(prompt, timeout=40)

        if not stdout:
            return None

        lines = [l.strip() for l in stdout.splitlines() if l.strip()]
        return " ".join(lines)

    except:
        return None
