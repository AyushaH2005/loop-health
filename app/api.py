from fastapi import APIRouter, File, UploadFile, HTTPException, Form
from fastapi.responses import JSONResponse, StreamingResponse, FileResponse
from .stt import stt_audio_file
from .rag import semantic_search
from .db_utils import fetch_by_name
from .tts import tts_text
from .config import settings
import os, tempfile, uuid
import openai

openai.api_key = settings.OPENAI_API_KEY

router = APIRouter()

@router.post("/upload_audio")
async def upload_audio(file: UploadFile = File(...), session_id: str = Form(None)):
    # save to temp
    tmp = f"/tmp/{uuid.uuid4()}.wav"
    with open(tmp, "wb") as f:
        f.write(await file.read())
    text = stt_audio_file(tmp)
    os.remove(tmp)
    return {"text": text}

@router.post("/query_text")
async def query_text(query: str, session_id: str = Form(None)):
    """
    Main query pipeline:
     1) lexical/exact check (for 'is X in network' type queries) using fuzzy matching
     2) semantic retrieval using FAISS
     3) LLM to synthesize final spoken answer and follow-ups
    """
    # quick exact-name intent detection: if query contains "confirm" or "is ... in my network"
    q_lower = query.lower()
    # heuristics for "is <name> in network" or "confirm if X in my network"
    if "confirm" in q_lower or "in my network" in q_lower or q_lower.strip().startswith("is"):
        # extract the probable hospital name (simple heuristic, robust pipeline can use LLM)
        # We'll ask the LLM to extract the name when naive heuristics are insufficient.
        # For now: attempt fuzzy match for the whole query
        matches = fetch_by_name(query, limit=5)
        top = matches[0] if matches else None
        if top and top['score'] > 70:  # threshold
            answer = f"Yes. {top['name']} located at {top['address']}, {top['city']} is in the network."
            # TTS bytes:
            audio = tts_text(answer)
            return StreamingResponse(iter([audio]), media_type="audio/mpeg")
        else:
            # Ask clarifying question
            return {"text": "I found multiple matches or none — can you tell me the city for the hospital?"}

    # General search: semantic RAG
    sem = semantic_search(query, k=settings.TOP_K)
    # Build prompt for LLM summarization
    context_text = "\n".join([f"{r['name']} - {r['address']}, {r['city']}" for r in sem])
    prompt = f"You are Loop AI — a helpful assistant for hospital network queries. User asked: {query}\nHere are top matching hospitals:\n{context_text}\nRespond with a friendly spoken reply that lists up to 3 hospitals and ask a follow-up if helpful."
    # Call OpenAI completion
    resp = openai.ChatCompletion.create(
        model="gpt-4o-mini",
        messages=[{"role":"system","content":"You are Loop AI — introduce yourself briefly."},
                  {"role":"user","content":prompt}],
        max_tokens=250
    )
    llm_text = resp['choices'][0]['message']['content'].strip()
    audio = tts_text(llm_text)
    return StreamingResponse(iter([audio]), media_type="audio/mpeg")
