from typing import Optional, Tuple, List


def _extract_with_pdfminer(path: str, pages: Optional[Tuple[int, int]]) -> Optional[str]:
    try:
        from pdfminer.high_level import extract_text
    except Exception:
        return None
    page_numbers = None
    if pages:
        start, end = pages
        page_numbers = list(range(max(0, start - 1), end))
    try:
        return extract_text(path, page_numbers=page_numbers)
    except Exception:
        return None


def _extract_with_pypdf2(path: str, pages: Optional[Tuple[int, int]]) -> Optional[str]:
    try:
        import PyPDF2
    except Exception:
        return None
    try:
        reader = PyPDF2.PdfReader(path)
        if pages:
            start, end = pages
            chunks = []
            for i in range(max(0, start - 1), min(end, len(reader.pages))):
                chunks.append(reader.pages[i].extract_text() or "")
            return "\n".join(chunks)
        else:
            chunks = []
            for p in reader.pages:
                chunks.append(p.extract_text() or "")
            return "\n".join(chunks)
    except Exception:
        return None


def extract_text(path: str, pages: Optional[Tuple[int, int]] = None) -> Optional[str]:
    t = _extract_with_pdfminer(path, pages)
    if t:
        return t
    t = _extract_with_pypdf2(path, pages)
    if t:
        return t
    return None


def find_pages_for_keywords(path: str, keywords: List[str], max_pages: int = 800) -> Optional[Tuple[int, int]]:
    try:
        from pdfminer.high_level import extract_text
    except Exception:
        return None
    try:
        first = None
        last = None
        for i in range(max_pages):
            txt = extract_text(path, page_numbers=[i]) or ""
            low = txt.lower()
            if any(k.lower() in low for k in keywords):
                if first is None:
                    first = i + 1
                last = i + 1
        if first is not None and last is not None:
            return (first, last)
        return None
    except Exception:
        return None

