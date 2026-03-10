import base64


def transcribe_stub(language: str = "hi") -> dict:
    return {
        "text": "मुझे 2 दिन से बुखार है",
        "language": language,
        "note": "Stub transcription. Replace with Whisper in production.",
    }


def synthesize_stub(text: str, language: str = "hi") -> dict:
    encoded = base64.b64encode(text.encode("utf-8")).decode("utf-8")
    return {
        "audio_base64": encoded,
        "mime": "text/plain",
        "language": language,
        "note": "Stub TTS payload. Replace with real TTS engine for natural voice.",
    }
