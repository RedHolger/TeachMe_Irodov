import json
import shlex
import subprocess
from pathlib import Path
import textwrap


def _which(cmd: str) -> bool:
    try:
        subprocess.run(f"which {shlex.quote(cmd)}", shell=True, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return True
    except subprocess.CalledProcessError:
        return False


def _escape_drawtext(s: str) -> str:
    return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def _wrap_text(s: str, width: int = 64) -> str:
    lines = textwrap.wrap(s, width=width)
    return "\\n".join(lines)


def _fontfile() -> str:
    candidates = [
        "/Library/Fonts/Arial.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/SFNS.ttf",
    ]
    for f in candidates:
        if Path(f).exists():
            return f
    return "/Library/Fonts/Arial.ttf"


def build_segments(src_dir: Path, out_dir: Path) -> None:
    storyboard = json.loads((src_dir / "storyboard.json").read_text(encoding="utf-8"))
    scenes = storyboard.get("scenes") or []
    seg_dir = out_dir / "segments"
    seg_dir.mkdir(parents=True, exist_ok=True)
    font = _fontfile()
    for sc in scenes:
        sid = sc["id"]
        audio = src_dir / "audio" / f"{sid}.aiff"
        label = sc.get("visual", {}).get("label", storyboard.get("title", "Lecture"))
        narr = sc["narration"]
        label_text = _escape_drawtext(label)
        narr_text = _escape_drawtext(_wrap_text(narr))
        vf = (
            f"drawtext=fontfile='{font}':text='{label_text}':x=40:y=60:fontsize=36:"
            f"fontcolor=white,"
            f"drawtext=fontfile='{font}':text='{narr_text}':x=40:y=140:fontsize=28:"
            f"fontcolor=white:box=1:boxcolor=#00000088:boxborderw=12"
        )
        cmd = (
            f"ffmpeg -y -f lavfi -i color=c=0x0e0f12:size=1280x720:rate=30 "
            f"-i {shlex.quote(str(audio))} -vf {shlex.quote(vf)} "
            f"-c:v libx264 -tune stillimage -pix_fmt yuv420p -c:a aac -shortest "
            f"{shlex.quote(str(seg_dir / f'{sid}.mp4'))}"
        )
        subprocess.run(cmd, shell=True, check=True)


def concat_segments(src_dir: Path, out_path: Path) -> None:
    seg_dir = src_dir / "segments"
    files = sorted(seg_dir.glob("scene_*.mp4"))
    list_file = seg_dir / "list.txt"
    list_lines = "\n".join(f"file '{f.name}'" for f in files)
    list_file.write_text(list_lines, encoding="utf-8")
    cmd = (
        f"ffmpeg -y -f concat -safe 0 -i {shlex.quote(str(list_file))} "
        f"-c copy {shlex.quote(str(out_path))}"
    )
    subprocess.run(cmd, shell=True, check=True)

