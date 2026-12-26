from pathlib import Path
import fitz

CATEGORY_MAP = {
    "sample_1.pdf": "fixed_deposits_wealth",
    "sample_2.pdf": "payments_upi",
    "sample_3.pdf": "credit_cards",
    "sample_4.pdf": "savings_banking",
    "sample_5.pdf": "personal_loans",
    "sample_6.pdf": "kyc_security",
}


def _table_to_text(rows: list[list[str | None]]) -> str:
    cleaned_rows = []
    for row in rows:
        cells = [(c or "").strip().replace("\n", " ") for c in row]
        if any(cells):
            cleaned_rows.append(" | ".join(cells))
    return "\n".join(cleaned_rows)


def load_pdf_records(pdf_path: Path) -> list[dict]:
    category = CATEGORY_MAP.get(pdf_path.name, "general_banking")
    records: list[dict] = []

    with fitz.open(pdf_path) as doc:
        for page_idx, page in enumerate(doc):
            text = page.get_text("text") or ""
            table_blocks: list[str] = []
            try:
                tabs = page.find_tables()
                for tab in tabs.tables:
                    formatted = _table_to_text(tab.extract())
                    if formatted:
                        table_blocks.append(f"[TABLE]\n{formatted}\n[/TABLE]")
            except Exception:
                pass

            combined = text.strip()
            if table_blocks:
                combined = f"{combined}\n\n" + "\n\n".join(table_blocks)

            if combined:
                records.append({
                    "text": combined,
                    "metadata": {
                        "source": pdf_path.name,
                        "page": page_idx + 1,
                        "category": category,
                    },
                })
    return records


def load_all_pdfs(data_dir: Path) -> list[dict]:
    all_records: list[dict] = []
    for pdf_path in sorted(data_dir.glob("*.pdf")):
        all_records.extend(load_pdf_records(pdf_path))
    return all_records