"""Small async client for the Sarvam APIs that MolBhav uses."""
import json
import os

import httpx

BASE = "https://api.sarvam.ai"
STT_MODEL = "saaras:v4"
TTS_MODEL = "bulbul:v3"


class SarvamError(RuntimeError):
    """A Sarvam request failed. The message is safe to log: it never holds the key."""


class Sarvam:
    def __init__(self, key: str | None = None, transport: httpx.AsyncBaseTransport | None = None):
        self.key = (key or os.getenv("SARVAM_API_KEY", "")).strip()
        self.http = httpx.AsyncClient(base_url=BASE, timeout=45, transport=transport)

    async def _post(self, path: str, **kw) -> dict:
        if not self.key:
            raise SarvamError("SARVAM_API_KEY is missing. Add it to your .env file.")
        try:
            r = await self.http.post(path, headers={"api-subscription-key": self.key}, **kw)
        except httpx.HTTPError as e:
            raise SarvamError(f"Could not reach Sarvam ({type(e).__name__}).") from e
        if r.status_code >= 400:
            try:
                message = r.json()["error"]["message"]
            except (ValueError, KeyError, TypeError):
                message = r.text[:200]
            raise SarvamError(f"{path} returned {r.status_code}: {message}")
        return r.json()

    async def speak(self, text: str, lang: str) -> str:
        """Bulbul, text to speech. Returns a base64 WAV."""
        out = await self._post("/text-to-speech", json={
            "text": text[:2500], "language_code": lang, "model": TTS_MODEL,
            "speaker": "shubh", "enable_preprocessing": True,
        })
        return out["audios"][0]

    async def listen(self, audio: bytes, mime: str = "audio/wav",
                     keyterms: list[str] | None = None) -> dict:
        """Saaras, speech to text. It works out the language itself. Max 30 seconds."""
        mime = mime.split(";")[0]
        data = {"model": STT_MODEL, "mode": "transcribe", "language_code": "unknown"}
        if keyterms:
            data["keyterms"] = json.dumps([k[:64] for k in keyterms[:50]], ensure_ascii=False)
        name = "turn." + mime.split("/")[-1]
        out = await self._post("/speech-to-text", data=data, files={"file": (name, audio, mime)})
        return {"text": (out.get("transcript") or "").strip(), "lang": out.get("language_code")}
