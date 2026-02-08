import json
import shlex
import subprocess
from pathlib import Path
from .tts import macos_say, tts_available, voice_from_env, rate_from_env


def _run(cmd: str) -> None:
    subprocess.run(cmd, shell=True, check=True)


def render_audio_for_storyboard(spec_path: Path, out_dir: Path) -> None:
    data = json.loads(spec_path.read_text(encoding="utf-8"))
    sb = data.get("storyboard") or data
    scenes = sb.get("scenes") or []
    out_dir.mkdir(parents=True, exist_ok=True)
    wpm = rate_from_env()
    voice = voice_from_env()

    m4as = []
    for sc in scenes:
        sid = sc["id"]
        narr = sc.get("voiceover") or sc.get("onscreen_text", {}).get("text") or ""
        aiff = out_dir / f"{sid}.aiff"
        m4a = out_dir / f"{sid}.m4a"
        if tts_available() and narr:
            macos_say(narr, aiff, voice=voice, rate_wpm=wpm)
            _run(f"ffmpeg -y -i {shlex.quote(str(aiff))} -ar 22050 -ac 1 -c:a aac {shlex.quote(str(m4a))}")
            m4as.append(m4a)

    if m4as:
        lst = out_dir / "audio_list.txt"
        lst.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in m4as), encoding="utf-8")
        _run(f"ffmpeg -y -f concat -safe 0 -i {shlex.quote(str(lst))} -c:a aac {shlex.quote(str(out_dir / 'narration.m4a'))}")
