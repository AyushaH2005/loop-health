import os
import requests
from .config import settings

def stt_audio_file(file_path):
    # Option 1: if you have OpenAI API for audio -> use it
    # Example using openai python library:
    import openai
    openai.api_key = settings.OPENAI_API_KEY
    with open(file_path, "rb") as f:
        transcript = openai.Audio.transcribe("gpt-4o-mini-transcribe", f)  # change model as available
    return transcript["text"]
