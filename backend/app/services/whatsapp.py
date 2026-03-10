def normalize_incoming_whatsapp(payload: dict) -> dict:
    return {
        "from": payload.get("From") or payload.get("from") or "unknown",
        "text": payload.get("Body") or payload.get("text") or "",
        "profile_name": payload.get("ProfileName") or "",
    }
