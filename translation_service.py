import base64
from google.cloud import speech, translate_v2 as translate, texttospeech


def get_speech_client() -> speech.SpeechClient:
    return speech.SpeechClient()


def get_translate_client() -> translate.Client:
    return translate.Client()


def get_tts_client() -> texttospeech.TextToSpeechClient:
    return texttospeech.TextToSpeechClient()


def decode_base64_audio(b64: str) -> bytes:
    return base64.b64decode(b64)


def encode_base64_audio(raw: bytes) -> str:
    return base64.b64encode(raw).decode("utf-8")


def speech_to_text_linear16(
    audio_bytes: bytes,
    language_code: str = "en-IN",
    sample_rate_hz: int = 16000,
) -> str:
    client = get_speech_client()
    audio = speech.RecognitionAudio(content=audio_bytes)
    config = speech.RecognitionConfig(
        encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
        sample_rate_hertz=sample_rate_hz,
        language_code=language_code,
    )
    response = client.recognize(config=config, audio=audio)
    transcript_parts = [
        result.alternatives[0].transcript for result in response.results
    ]
    return " ".join(transcript_parts)


def translate_text(text: str, target_lang: str = "hi") -> str:
    client = get_translate_client()
    # For Translation API, language without region, e.g. "hi" not "hi-IN"
    if "-" in target_lang:
        target_lang = target_lang.split("-")[0]
    result = client.translate(text, target_language=target_lang)
    return result["translatedText"]


def text_to_speech_wav(
    text: str,
    language_code: str = "hi-IN",
    gender: texttospeech.SsmlVoiceGender = texttospeech.SsmlVoiceGender.NEUTRAL,
) -> bytes:
    client = get_tts_client()
    synthesis_input = texttospeech.SynthesisInput(text=text)
    voice = texttospeech.VoiceSelectionParams(
        language_code=language_code,
        ssml_gender=gender,
    )
    audio_config = texttospeech.AudioConfig(
        audio_encoding=texttospeech.AudioEncoding.LINEAR16
    )
    response = client.synthesize_speech(
        input=synthesis_input,
        voice=voice,
        audio_config=audio_config,
    )
    return response.audio_content


def run_full_pipeline(
    audio_b64: str,
    source_language_code: str,
    target_language_code: str,
) -> tuple[str, str, str]:
    """
    Returns (source_text, translated_text, translated_audio_b64)
    """
    audio_bytes = decode_base64_audio(audio_b64)
    source_text = speech_to_text_linear16(
        audio_bytes=audio_bytes,
        language_code=source_language_code,
    )
    translated_text = translate_text(
        text=source_text,
        target_lang=target_language_code,
    )
    tts_bytes = text_to_speech_wav(
        text=translated_text,
        language_code=target_language_code,
    )
    tts_b64 = encode_base64_audio(tts_bytes)
    return source_text, translated_text, tts_b64
