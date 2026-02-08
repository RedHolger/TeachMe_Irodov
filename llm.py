import json
import os
import urllib.request
import urllib.error


def _gemini_api_key() -> str | None:
    key = os.environ.get("GEMINI_API_KEY")
    if key:
        return key
    # Optional local .env loader without external deps
    # Looks for a .env file in CWD or project root and parses lines KEY=VALUE
    for candidate in (os.getcwd(), os.path.dirname(os.path.abspath(__file__)), os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))):
        env_path = os.path.join(candidate, ".env")
        if os.path.isfile(env_path):
            try:
                with open(env_path, "r", encoding="utf-8") as f:
                    for line in f:
                        s = line.strip()
                        if not s or s.startswith("#"):
                            continue
                        if "=" in s:
                            k, v = s.split("=", 1)
                            if k.strip() == "GEMINI_API_KEY":
                                v = v.strip().strip('"').strip("'")
                                if v:
                                    return v
            except OSError:
                continue
    return None


def _post_json(url: str, payload: dict, timeout: int = 20) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url, data=data, headers={"Content-Type": "application/json"}, method="POST"
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _gemini_generate_content(prompt: str) -> str | None:
    api_key = _gemini_api_key()
    if not api_key:
        return None
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        "gemini-1.5-pro:generateContent?key=" + api_key
    )
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.4, "topP": 0.9, "topK": 40},
    }
    try:
        resp = _post_json(url, payload)
        candidates = resp.get("candidates") or []
        if not candidates:
            return None
        parts = candidates[0].get("content", {}).get("parts") or []
        for p in parts:
            t = p.get("text")
            if t:
                return t
        return None
    except (urllib.error.URLError, urllib.error.HTTPError, json.JSONDecodeError):
        return None


def generate_explanation(prompt: str) -> str:
    """
    Returns an explanation for a physics problem.
    Uses Gemini when GEMINI_API_KEY is present; otherwise uses a clean deterministic stub.
    """
    text = _gemini_generate_content(prompt)
    if text:
        return text.strip()
    return _stub_explanation(prompt)


def _stub_explanation(prompt: str) -> str:
    # Deterministic, concise scaffold when LLM is unavailable.
    # Splits into short, atomic statements suitable for scene narration.
    lines = [
        "We restate the problem and define variables clearly.",
        "We analyze the motion and identify the reference frames.",
        "We write governing equations and isolate unknowns.",
        "We substitute numerical values and compute step by step.",
        "We state the final answer and check dimensional consistency.",
    ]
    return "\n".join(lines)
