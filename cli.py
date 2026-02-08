import argparse
import json
import os
from pathlib import Path

from .llm import generate_explanation
from .scenes import build_storyboard
from .tts import macos_say, tts_available, voice_from_env, rate_from_env
from .svg import render_svg_for_scene
from .book import extract_text, find_pages_for_keywords
from .assemble import build_segments, concat_segments
from .animation import build_animated_lecture
from .veo import write_veo_storyboard, write_veo_question_long, write_veo_solution
from .providers import write_storyboard
from .sora_render import render_sora_storyboard
from .audio import render_audio_for_storyboard


def _load_input(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    title = data.get("title") or "Irodov Lesson"
    problem = data.get("problem_text") or ""
    context = data.get("context") or ""
    prompt = f"{title}\n\nProblem:\n{problem}\n\nContext:\n{context}\n\nExplain solution step by step for IIT-JEE students."
    return {"title": title, "prompt": prompt}


def _write_json(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2), encoding="utf-8")


def cmd_generate(args: argparse.Namespace) -> None:
    in_path = Path(args.input)
    out_dir = Path(args.out)
    spec = _load_input(in_path)
    explanation = generate_explanation(spec["prompt"])

    wpm = rate_from_env()
    storyboard = build_storyboard(spec["title"], explanation, max_chars=args.max_chars, wpm=wpm)
    _write_json(out_dir / "storyboard.json", storyboard)

    for scene in storyboard["scenes"]:
        sid = scene["id"]
        narr = scene["narration"]
        render_svg_for_scene(scene, out_dir / "svgs" / f"{sid}.svg")
        if tts_available():
            macos_say(narr, out_dir / "audio" / f"{sid}.aiff", voice=voice_from_env(), rate_wpm=wpm)
        else:
            (out_dir / "audio").mkdir(parents=True, exist_ok=True)
            (out_dir / "audio" / f"{sid}.txt").write_text(narr, encoding="utf-8")


def cmd_ingest(args: argparse.Namespace) -> None:
    pdf = args.pdf
    out_path = Path(args.out)
    title = args.title
    pages_tuple = None
    if args.pages:
        s, e = args.pages.split(":")
        pages_tuple = (int(s), int(e))
    elif args.keywords:
        kws = [k.strip() for k in args.keywords.split(",") if k.strip()]
        rng = find_pages_for_keywords(pdf, kws)
        if rng:
            pages_tuple = rng
    txt = extract_text(pdf, pages_tuple)
    context = {"source_pdf": pdf}
    if pages_tuple:
        context["pages"] = {"start": pages_tuple[0], "end": pages_tuple[1]}
    spec = {
        "title": title,
        "problem_text": txt or "",
        "context": context,
    }
    _write_json(out_path, spec)

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="teachme-irodov")
    sub = p.add_subparsers(dest="command", required=True)
    g = sub.add_parser("generate")
    g.add_argument("input", help="Path to lesson spec JSON")
    g.add_argument("--out", required=True, help="Output directory")
    g.add_argument("--max-chars", type=int, default=220, help="Max narration chars per scene")
    g.set_defaults(func=cmd_generate)
    i = sub.add_parser("ingest")
    i.add_argument("--pdf", required=True, help="Path to Irodov PDF")
    i.add_argument("--title", required=True, help="Lesson title")
    i.add_argument("--out", required=True, help="Output JSON spec path")
    i.add_argument("--pages", help="Page range 'start:end'")
    i.add_argument("--keywords", help="Comma-separated keywords to locate pages")
    i.set_defaults(func=cmd_ingest)
    a = sub.add_parser("assemble")
    a.add_argument("--from", dest="src", required=True, help="Source lesson output dir (with storyboard/audio)")
    a.add_argument("--out", required=True, help="Final mp4 path")
    def _cmd_assemble(args: argparse.Namespace):
        src_dir = Path(args.src)
        out_path = Path(args.out)
        build_segments(src_dir, src_dir)
        concat_segments(src_dir, out_path)
    a.set_defaults(func=_cmd_assemble)
    an = sub.add_parser("animate")
    an.add_argument("--from", dest="src", required=True, help="Source lesson output dir (with storyboard/audio)")
    an.add_argument("--out", required=True, help="Final mp4 path")
    def _cmd_animate(args: argparse.Namespace):
        src_dir = Path(args.src)
        out_path = Path(args.out)
        build_animated_lecture(src_dir, out_path)
    an.set_defaults(func=_cmd_animate)
    v = sub.add_parser("veo")
    v.add_argument("--out", required=True, help="Output Veo storyboard JSON path")
    def _cmd_veo(args: argparse.Namespace):
        write_veo_storyboard(Path(args.out))
    v.set_defaults(func=_cmd_veo)
    vq = sub.add_parser("veo-question-long")
    vq.add_argument("--out", required=True, help="Output extended question Veo JSON path")
    def _cmd_veo_question_long(args: argparse.Namespace):
        write_veo_question_long(Path(args.out))
    vq.set_defaults(func=_cmd_veo_question_long)
    vs = sub.add_parser("veo-solution")
    vs.add_argument("--out", required=True, help="Output solution Veo JSON path")
    def _cmd_veo_solution(args: argparse.Namespace):
        write_veo_solution(Path(args.out))
    vs.set_defaults(func=_cmd_veo_solution)
    sb = sub.add_parser("storyboard")
    sb.add_argument("--provider", choices=["veo", "sora"], required=True)
    sb.add_argument("--type", choices=["question", "question-long", "solution"], required=True)
    sb.add_argument("--out", required=True)
    def _cmd_storyboard(args: argparse.Namespace):
        write_storyboard(args.provider, args.type, Path(args.out))
    sb.set_defaults(func=_cmd_storyboard)
    sr = sub.add_parser("render-sora")
    sr.add_argument("--spec", required=True, help="Sora storyboard JSON path")
    sr.add_argument("--out", required=True, help="Final mp4 path")
    def _cmd_render_sora(args: argparse.Namespace):
        render_sora_storyboard(Path(args.spec), Path(args.out))
    sr.set_defaults(func=_cmd_render_sora)
    au = sub.add_parser("audio")
    au.add_argument("--spec", required=True, help="Storyboard JSON path")
    au.add_argument("--out-dir", required=True, help="Output audio directory")
    def _cmd_audio(args: argparse.Namespace):
        render_audio_for_storyboard(Path(args.spec), Path(args.out_dir))
    au.set_defaults(func=_cmd_audio)
    return p


def main():
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
