import json
import shlex
import subprocess
from pathlib import Path
from typing import List, Tuple


def _run(cmd: str) -> None:
    subprocess.run(cmd, shell=True, check=True)


def _ffprobe_duration(path: Path) -> float:
    cmd = f"ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 {shlex.quote(str(path))}"
    out = subprocess.run(cmd, shell=True, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        return float(out.stdout.decode("utf-8").strip())
    except Exception:
        return 0.0


def _audio_uniformize(src_dir: Path) -> Tuple[List[Path], List[float]]:
    audio_dir = src_dir / "audio"
    out_dir = src_dir / "segments_audio"
    out_dir.mkdir(parents=True, exist_ok=True)
    files = sorted(audio_dir.glob("scene_*.aiff"))
    out_files: List[Path] = []
    durations: List[float] = []
    for f in files:
        o = out_dir / (f.stem + ".m4a")
        cmd = f"ffmpeg -y -i {shlex.quote(str(f))} -ar 22050 -ac 1 -c:a aac {shlex.quote(str(o))}"
        _run(cmd)
        out_files.append(o)
        durations.append(_ffprobe_duration(o))
    return out_files, durations


def _concat_audio(uniform_files: List[Path], out_path: Path) -> float:
    lst = out_path.parent / "audio_list.txt"
    lines = []
    for p in uniform_files:
        ap = p.resolve().as_posix()
        lines.append(f"file '{ap}'")
    lst.write_text("\n".join(lines), encoding="utf-8")
    cmd = f"ffmpeg -y -f concat -safe 0 -i {shlex.quote(str(lst))} -c:a aac {shlex.quote(str(out_path))}"
    _run(cmd)
    return _ffprobe_duration(out_path)


def _build_drawtext_filters(storyboard: dict, starts: List[float], durations: List[float]) -> str:
    filters = []
    title = storyboard.get("title", "Lecture")
    font = "/Library/Fonts/Arial.ttf"
    filters.append(
        f"drawtext=fontfile='{font}':text='{_esc(title)}':x=40:y=60:fontsize=36:fontcolor=white"
    )
    scenes = storyboard.get("scenes") or []
    for i, sc in enumerate(scenes):
        txt = _wrap(sc.get("narration", ""), width=56)
        s = starts[i]
        e = s + durations[i]
        filters.append(
            f"drawtext=fontfile='{font}':text='{_esc(txt)}':x=40:y=600:fontsize=28:fontcolor=white:"
            f"box=1:boxcolor=#00000088:boxborderw=12:enable='between(t,{s:.2f},{e:.2f})'"
        )
    return ",".join(filters)


def _esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def _wrap(s: str, width: int) -> str:
    import textwrap
    return "\\n".join(textwrap.wrap(s, width=width))


def _build_motion_filters(total: float, raft_speed: float = 40.0, boat_speed: float = 160.0) -> str:
    # River band
    river = "drawbox=x=0:y=240:w=1280:h=240:color=0x1e90ff88:t=max"
    # Trees (simple rectangles) on banks
    trees = [
        "drawbox=x=60:y=120:w=24:h=80:color=0x2e8b57ff:t=max",
        "drawbox=x=180:y=120:w=24:h=80:color=0x2e8b57ff:t=max",
        "drawbox=x=1100:y=520:w=24:h=80:color=0x2e8b57ff:t=max",
        "drawbox=x=980:y=520:w=24:h=80:color=0x2e8b57ff:t=max",
    ]
    # Flow arrows (static for simplicity)
    arrows = [
        "drawbox=x=100:y=340:w=120:h=6:color=0xffffffff:t=max",
        "drawbox=x=380:y=340:w=120:h=6:color=0xffffffff:t=max",
        "drawbox=x=660:y=340:w=120:h=6:color=0xffffffff:t=max",
        "drawbox=x=940:y=340:w=120:h=6:color=0xffffffff:t=max",
    ]
    # Raft: slow downstream motion
    raft_x = "(100 + {v}*t)".format(v=raft_speed)
    raft = f"drawbox=x={raft_x}:y=360:w=120:h=40:color=0xffd93dff:t=max"
    # Boat: downstream for 0-0.6T, upstream for 0.6T- T
    phase = total * 0.6
    boat_x = f"if(lt(t,{phase:.2f}),200 + {boat_speed}*t,1000 - {boat_speed}*(t-{phase:.2f}))"
    boat = f"drawbox=x={boat_x}:y=320:w=160:h=80:color=0xff6b6bff:t=max"
    # Velocity vector near boat
    vec_x1 = f"if(lt(t,{phase:.2f}),200 + {boat_speed}*t + 80,1000 - {boat_speed}*(t-{phase:.2f}) + 80)"
    vec = f"drawbox=x={vec_x1}:y=400:w=180:h=6:color=0x00ff99ff:t=max"
    all_filters = [river] + trees + arrows + [raft, boat, vec]
    return ",".join(all_filters)


def build_animated_lecture(src_dir: Path, out_path: Path) -> None:
    storyboard = json.loads((src_dir / "storyboard.json").read_text(encoding="utf-8"))
    uniform_audio, per_durs = _audio_uniformize(src_dir)
    narration = src_dir / "narration.m4a"
    total = _concat_audio(uniform_audio, narration)
    starts = []
    acc = 0.0
    for d in per_durs:
        starts.append(acc)
        acc += d
    motion = _build_motion_filters(total)
    texts = _build_drawtext_filters(storyboard, starts, per_durs)
    filters = (motion + "," + texts) if motion else texts
    cmd = (
        f"ffmpeg -y -f lavfi -i color=c=0x0e0f12:size=1280x720:rate=30 "
        f"-i {shlex.quote(str(narration))} -vf \"{filters}\" "
        f"-c:v libx264 -pix_fmt yuv420p -c:a aac -shortest {shlex.quote(str(out_path))}"
    )
    _run(cmd)
