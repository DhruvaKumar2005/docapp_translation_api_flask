from pydantic import BaseModel, Field
from typing import Optional

class VoiceTranslateRequest(BaseModel):
    audioContent: str = Field(
        ...,
        description="Base64-encoded LINEAR16 16kHz mono audio"
    )
    sourceLanguageCode: str = Field(
        "en-IN",
        description="Source speech language code for Google STT"
    )
    targetLanguageCode: str = Field(
        "hi-IN",
        description="Target language code for translation and TTS"
    )

class VoiceTranslateResponse(BaseModel):
    sourceText: str
    translatedText: str
    audioContent: str = Field(
        ...,
        description="Base64-encoded WAV (LINEAR16) audio of translated speech"
    )
    sourceLanguageCode: str
    targetLanguageCode: str
    error: Optional[str] = None
