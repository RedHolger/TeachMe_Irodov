import json
import shlex
import subprocess
from pathlib import Path
from .tts import macos_say, tts_available, voice_from_env, rate_from_env


def _run(cmd: str) -> None:
    subprocess.run(cmd, shell=True, check=True)


def _esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def _font() -> str:
    candidates = [
        "/Library/Fonts/Arial.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/SFNS.ttf",
    ]
    for f in candidates:
        if Path(f).exists():
            return f
    return "/Library/Fonts/Arial.ttf"


def render_sora_storyboard(spec_path: Path, out_path: Path) -> None:
    data = json.loads(spec_path.read_text(encoding="utf-8"))
    sb = data.get("storyboard") or data
    title = sb.get("title", "Lecture")
    scenes = sb.get("scenes") or []
    work = out_path.parent / "segments_sora"
    work.mkdir(parents=True, exist_ok=True)
    font = _font()
    wpm = rate_from_env()

    seg_files = []
    for sc in scenes:
        sid = sc["id"]
        voice = sc.get("voiceover") or ""
        ons = sc.get("onscreen_text", {}).get("text") or ""
        label = sc.get("visual") or ""
        dur = float(sc.get("duration", 2.0))

        audio_file = work / f"{sid}.aiff"
        if tts_available() and voice:
            macos_say(voice, audio_file, voice=voice_from_env(), rate_wpm=wpm)

        vf = (
            f"drawbox=x=0:y=240:w=1280:h=240:color=0x1e90ff88:t=fill,"
            f"drawbox=x=60:y=120:w=24:h=80:color=0x2e8b57ff:t=fill,"
            f"drawbox=x=1100:y=520:w=24:h=80:color=0x2e8b57ff:t=fill,"
            f"drawtext=fontfile='{font}':text='{_esc(title)}':x=40:y=60:fontsize=36:fontcolor=white,"
            f"drawtext=fontfile='{font}':text='{_esc(ons)}':x=40:y=560:fontsize=30:fontcolor=white:box=1:boxcolor=#00000088:boxborderw=12,"
            f"drawtext=fontfile='{font}':text='{_esc(label)}':x=40:y=140:fontsize=26:fontcolor=white"
        )

        cmd = (
            f"ffmpeg -y -f lavfi -t {dur:.2f} -i color=c=0x0e0f12:size=1280x720:rate=30 "
            + (f"-i {shlex.quote(str(audio_file))} " if audio_file.exists() else "")
            + f"-vf {shlex.quote(vf)} "
            + "-c:v libx264 -pix_fmt yuv420p "
            + ("-c:a aac -shortest " if audio_file.exists() else "")
            + f"{shlex.quote(str(work / f'{sid}.mp4'))}"
        )
        _run(cmd)
        seg_files.append(work / f"{sid}.mp4")

    lst = work / "list.txt"
    lst.write_text("\n".join(f"file '{p.name}'" for p in seg_files), encoding="utf-8")
    cmd = f"ffmpeg -y -f concat -safe 0 -i {shlex.quote(str(lst))} -c copy {shlex.quote(str(out_path))}"
    _run(cmd)
