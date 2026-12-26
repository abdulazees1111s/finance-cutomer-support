import re


def _detect_section(text: str) -> str:
    for line in text.splitlines():
        s = line.strip()
        if re.match(r"^(Section\s+\d+[:.\-\s]+|\d+\.\d*\s+[A-Z])", s, re.IGNORECASE):
            return s[:120]
    return "General Policy"


def clean_text(raw: str) -> str:
    text = raw.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    # Join mid-sentence line wraps while preserving tables, bullets, and headings
    text = re.sub(r"(?<![.!?:])\n(?=[a-z0-9₹])", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def preprocess_records(records: list[dict]) -> list[dict]:
    cleaned: list[dict] = []
    for rec in records:
        text = clean_text(rec["text"])
        if not text:
            continue
        meta = dict(rec["metadata"])
        meta["section"] = _detect_section(text)
        cleaned.append({"text": text, "metadata": meta})
    return cleaned