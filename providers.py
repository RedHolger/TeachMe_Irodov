import os
from pathlib import Path
import json
from .veo import (
    build_motorboat_question_scenes,
    build_motorboat_question_scenes_long,
    build_motorboat_solution_scenes,
)


def _env(key: str) -> str | None:
    val = os.environ.get(key)
    if val:
        return val
    for candidate in (
        os.getcwd(),
        os.path.dirname(os.path.abspath(__file__)),
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..")),
    ):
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
                            if k.strip() == key:
                                v = v.strip().strip('"').strip("'")
                                if v:
                                    return v
            except OSError:
                continue
    return None


def _wrap_provider_payload(provider: str, data: dict) -> dict:
    if provider == "veo":
        return {"provider": "veo", "storyboard": data}
    if provider == "sora":
        return {
            "provider": "sora",
            "model": _env("SORA_MODEL") or "sora-1.2",
            "storyboard": data,
            "render": {"camera_flow": data.get("notes", {}).get("camera_flow", "continuous")},
            "audio": {"voiceover": True},
            "auth": {"use_env": "SORA_API_KEY"},
        }
    return {"provider": provider, "storyboard": data}


def write_storyboard(provider: str, kind: str, out_path: Path) -> None:
    if kind == "question":
        data = build_motorboat_question_scenes()
    elif kind == "question-long":
        data = build_motorboat_question_scenes_long()
    elif kind == "solution":
        data = build_motorboat_solution_scenes()
    else:
        raise ValueError("Unknown kind")
    payload = _wrap_provider_payload(provider, data)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
