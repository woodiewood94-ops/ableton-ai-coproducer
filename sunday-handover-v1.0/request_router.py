"""Deterministic first-pass specialist routing for the Co-Producer PoC."""

ROUTES = {
    "studio_assistant": ("Studio Assistant", ("audit", "organize", "cleanup", "session", "track")),
    "session_musician": ("Session Musician", ("chords", "melody", "play", "performance")),
    "studio_engineer": ("Studio Engineer / Mix Expert", ("mix", "eq", "compress", "balance", "noise")),
    "mastering": ("Mastering Engineer", ("master", "loudness", "limiter", "delivery")),
}


def classify(request):
    text = request.lower()
    matches = [(key, role) for key, (role, words) in ROUTES.items() if any(word in text for word in words)]
    if not matches:
        return {"route": "co_producer", "role": "Co-Producer", "status": "needs_clarification"}
    if len(matches) > 1:
        return {"route": "co_producer", "role": "Co-Producer", "status": "needs_clarification",
                "reason": "ambiguous specialist request", "candidate_roles": [role for _, role in matches]}
    key, role = matches[0]
    return {"route": key, "role": role, "status": "connected" if key == "studio_assistant" else "deferred"}
