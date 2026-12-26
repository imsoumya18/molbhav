"""Speak a line in each language, listen to it back, and compare.

Run from the project folder:  python -m scripts.voice_check
"""
import asyncio
import base64
import platform
import subprocess
import tempfile
import time
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path

from dotenv import load_dotenv

from molbhav.sarvam import Sarvam, SarvamError

LINES = {
    "te-IN": "నమస్కారం! ఏసీ రిపేర్‌కి ఎంత అవుతుంది?",
    "hi-IN": "नमस्ते! एसी रिपेयर का कितना लगेगा?",
    "bn-IN": "নমস্কার! এসি রিপেয়ার করতে কত লাগবে?",
}


def letters(text: str) -> str:
    """Keep letters and vowel signs only, so punctuation doesn't count as a mistake."""
    return "".join(c for c in text.lower() if unicodedata.category(c)[0] in "LM")


async def main():
    load_dotenv()
    sarvam = Sarvam()
    for lang, line in LINES.items():
        try:
            t0 = time.perf_counter()
            audio = base64.b64decode(await sarvam.speak(line, lang))
            t1 = time.perf_counter()
            heard = await sarvam.listen(audio)
            t2 = time.perf_counter()
        except SarvamError as e:
            print(f"\n{lang}: FAILED: {e}")
            continue
        match = SequenceMatcher(None, letters(line), letters(heard["text"])).ratio()
        print(f"\n{lang}\n  said     {line}\n  heard    {heard['text']}  ({heard['lang']})")
        print(f"  match    {match:.0%}\n  time     speak {t1 - t0:.1f}s, listen {t2 - t1:.1f}s")
        if platform.system() == "Darwin":
            path = Path(tempfile.gettempdir()) / f"molbhav_{lang}.wav"
            path.write_bytes(audio)
            subprocess.run(["afplay", str(path)], check=False)


if __name__ == "__main__":
    asyncio.run(main())
