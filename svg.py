from pathlib import Path
from typing import Dict, Any, List


def render_svg_for_scene(scene: Dict[str, Any], out_path: Path, width: int = 1280, height: int = 720) -> None:
    """
    Produce a simple SVG visual based on scene tags.
    """
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tags: List[str] = scene.get("visual", {}).get("tags", [])
    label: str = scene.get("visual", {}).get("label", "")
    elements: List[str] = []

    # Background
    elements.append(f'<rect x="0" y="0" width="{width}" height="{height}" fill="#0e0f12" />')

    if "river" in tags:
        elements.append(f'<rect x="0" y="{height//3}" width="{width}" height="{height//3}" fill="#1e90ff" opacity="0.6"/>')
        # flow arrows
        for i in range(6):
            x = 100 + i * (width // 7)
            y = height // 2
            elements.append(_arrow(x, y, x + 120, y, "#ffffff"))

    if "boat" in tags:
        bx = width // 5
        by = height // 2 - 40
        elements.append(f'<rect x="{bx}" y="{by}" width="160" height="80" rx="12" fill="#ff6b6b" />')
        elements.append(f'<circle cx="{bx+40}" cy="{by}" r="18" fill="#ffd93d"/>')

    if "vectors" in tags:
        # velocity vectors near boat
        elements.append(_arrow(width//5 + 80, height//2 + 60, width//5 + 260, height//2 + 60, "#00ff99"))
        elements.append(f'<text x="{width//5 + 265}" y="{height//2 + 65}" fill="#00ff99" font-size="28" font-family="Helvetica">v</text>')

    if "math" in tags:
        elements.append(f'<rect x="{width-520}" y="80" width="440" height="200" fill="#222" rx="12" stroke="#444"/>')
        elements.append(f'<text x="{width-500}" y="120" fill="#e0e0e0" font-size="28" font-family="Helvetica">v_rel = v_boat - v_flow</text>')
        elements.append(f'<text x="{width-500}" y="160" fill="#e0e0e0" font-size="28" font-family="Helvetica">t = d / v_rel</text>')
        elements.append(f'<text x="{width-500}" y="200" fill="#e0e0e0" font-size="28" font-family="Helvetica">Solve for unknowns</text>')

    # Title label
    elements.append(f'<text x="40" y="70" fill="#ffffff" font-size="36" font-family="Helvetica">{_escape(label)}</text>')

    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">' + "".join(elements) + "</svg>"
    out_path.write_text(svg, encoding="utf-8")


def _arrow(x1: int, y1: int, x2: int, y2: int, color: str) -> str:
    return (
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="6" />'
        f'<polygon points="{x2},{y2} {x2-16},{y2-8} {x2-16},{y2+8}" fill="{color}" />'
    )


def _escape(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

