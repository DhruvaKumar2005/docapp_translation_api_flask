import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from models import VoiceTranslateRequest, VoiceTranslateResponse
from translation_service import run_full_pipeline

load_dotenv()

app = FastAPI(
    title="Voice Translate API",
    description="Stateless voice-to-voice translation using Google Cloud STT, Translation, and TTS.",
    version="1.0.0",
)

# Allow calling from your Node backend or Postman
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health_check():
    return {"status": "ok"}

@app.post("/api/translate/voice", response_model=VoiceTranslateResponse)
async def translate_voice(body: VoiceTranslateRequest):
    try:
        source_text, translated_text, audio_b64 = run_full_pipeline(
            audio_b64=body.audioContent,
            source_language_code=body.sourceLanguageCode,
            target_language_code=body.targetLanguageCode,
        )
        return VoiceTranslateResponse(
            sourceText=source_text,
            translatedText=translated_text,
            audioContent=audio_b64,
            sourceLanguageCode=body.sourceLanguageCode,
            targetLanguageCode=body.targetLanguageCode,
            error=None,
        )
    except Exception as e:
        # In production you’d log the stack trace
        raise HTTPException(status_code=500, detail=str(e))
