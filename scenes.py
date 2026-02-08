import math
import textwrap
from typing import List, Dict, Any


def chunk_text(text: str, max_chars: int = 220) -> List[str]:
    """Split text into small narration chunks preserving sentence boundaries."""
    paragraphs = [p.strip() for p in text.split("\n") if p.strip()]
    chunks: List[str] = []
    for p in paragraphs:
        sentences = _split_sentences(p)
        buf = ""
        for s in sentences:
            if len(buf) + len(s) + 1 <= max_chars:
                buf = (buf + " " + s).strip()
            else:
                if buf:
                    chunks.append(buf)
                buf = s
        if buf:
            chunks.append(buf)
    return chunks


def _split_sentences(p: str) -> List[str]:
    # Minimal sentence splitter that prefers ., ?, !
    # Keeps abbreviations crude; good enough for short narration lines.
    out: List[str] = []
    cur = []
    for ch in p:
        cur.append(ch)
        if ch in ".?!":
            s = "".join(cur).strip()
            if s:
                out.append(s)
            cur = []
    if cur:
        s = "".join(cur).strip()
        if s:
            out.append(s)
    return out


def estimate_duration_seconds(text: str, wpm: int = 210) -> float:
    """Estimate narration time at a given words-per-minute."""
    words = len(text.split())
    minutes = words / max(60.0, float(wpm))
    return max(1.5, minutes * 60.0)


def build_storyboard(title: str, explanation: str, max_chars: int = 220, wpm: int = 210) -> Dict[str, Any]:
    """Create a storyboard with atomic scenes and lightweight relations."""
    chunks = chunk_text(explanation, max_chars=max_chars)
    scenes: List[Dict[str, Any]] = []
    for idx, c in enumerate(chunks, 1):
        scenes.append(
            {
                "id": f"scene_{idx:02d}",
                "narration": c,
                "duration_sec": round(estimate_duration_seconds(c, wpm), 2),
                "visual": _suggest_visual(title, idx, c),
                "next": f"scene_{idx+1:02d}" if idx < len(chunks) else None,
            }
        )
    return {"title": title, "wpm": wpm, "scenes": scenes}


def _suggest_visual(title: str, idx: int, narration: str) -> Dict[str, Any]:
    """Heuristic visual cue; can be replaced with richer planners later."""
    # Simple tags for downstream SVG generation.
    narration_lower = narration.lower()
    tags = []
    if any(t in narration_lower for t in ["river", "boat", "raft", "current", "flow"]):
        tags.append("river")
        tags.append("boat")
    if any(t in narration_lower for t in ["velocity", "speed", "v", "u"]):
        tags.append("vectors")
    if any(t in narration_lower for t in ["equation", "solve", "substitute"]):
        tags.append("math")
    if not tags:
        tags = ["text"]
    return {"kind": "auto", "tags": tags, "label": f"{title} — {idx}"}

