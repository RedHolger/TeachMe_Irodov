import os
import shlex
import subprocess
from pathlib import Path


def macos_say(text: str, out_path: Path, voice: str = "Samantha", rate_wpm: int = 210) -> None:
    """
    Generate AI-style narration using macOS 'say' into an AIFF file.
    """
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = f'say -o {shlex.quote(str(out_path))} -v {shlex.quote(voice)} -r {int(rate_wpm)} {shlex.quote(text)}'
    subprocess.run(cmd, shell=True, check=True)


def tts_available() -> bool:
    try:
        subprocess.run("which say", shell=True, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return True
    except subprocess.CalledProcessError:
        return False


def voice_from_env() -> str:
    return os.environ.get("VOICE", "Samantha")


def rate_from_env() -> int:
    try:
        return int(os.environ.get("SAY_RATE", "210"))
    except ValueError:
        return 210

