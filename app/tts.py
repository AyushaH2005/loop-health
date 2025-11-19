import requests
from .config import settings
def tts_text(text):
    # Example ElevenLabs API
    api_key = settings.TTS_API_KEY
    ELEVEN_URL = "https://api.elevenlabs.io/v1/text-to-speech/your-voice-id"
    headers = {"xi-api-key": api_key, "Content-Type": "application/json"}
    payload = {"text": text, "voice_settings": {"stability":0.5,"similarity_boost":0.75}}
    r = requests.post(ELEVEN_URL, json=payload, headers=headers)
    if r.status_code == 200:
        # write to temporary file and return path or bytes
        return r.content  # caller will serve as audio/mp3
    else:
        raise Exception(f"TTS failed: {r.status_code} {r.text}")
