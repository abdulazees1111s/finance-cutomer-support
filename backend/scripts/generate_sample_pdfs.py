from pathlib import Path
import fitz

SAMPLES = {
    "sample_1.pdf": (
        "FinBase Fixed Deposits & Wealth Products",
        [
            ("Section 1: FD Tenures & Minimum Deposit", "Minimum FD deposit is ₹1,000. Tenures range from 7 days to 10 years."),
            ("Section 2: Interest Rate Matrix", "1-year to <2-year FD: 7.50% p.a. (Regular), 8.00% p.a. (Senior Citizens 60+)."),
        ],
    ),
    "sample_2.pdf": (
        "FinBase Payments, UPI & Refund Settlement",
        [
            ("Section 3: UPI Limits", "Standard daily UPI limit is ₹1,00,000. After a PIN reset, outward UPI payments are capped at ₹5,000 for 24 hours."),
            ("Section 4: Failed Transaction Reversal", "Auto-reversal for failed UPI transactions completes within T+2 business days."),
        ],
    ),
    "sample_3.pdf": (
        "FinBase Credit Cards Policy",
        [
            ("Section 5: FinBase Neo Credit Card", "Joining fee: Zero. Annual fee: Zero. Cashback: 1% on eligible retail spends."),
        ],
    ),
    "sample_4.pdf": (
        "FinBase Savings Accounts & Banking Operations",
        [
            ("Section 6: Account Eligibility", "FinBase Savings Account is a zero-balance digital account subject to RBI guidelines."),
        ],
    ),
    "sample_5.pdf": (
        "FinBase Personal Loans Master Policy",
        [
            ("Section 21: Master Schedule of Personal Loan Fees", "Foreclosure before 24 months: 3% of outstanding principal + 18% GST. Processing fee: up to 2%."),
        ],
    ),
    "sample_6.pdf": (
        "FinBase KYC, Compliance & Security",
        [
            ("Section 9: Accepted Documents & Video KYC", "Accepted KYC documents: Aadhaar, PAN, Passport, Voter ID. Video KYC requires original PAN and live network check."),
        ],
    ),
}


def build_samples(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for filename, (title, sections) in SAMPLES.items():
        doc = fitz.open()
        page = doc.new_page()
        y = 72
        page.insert_text((72, y), title, fontsize=16)
        y += 32
        for heading, body in sections:
            page.insert_text((72, y), heading, fontsize=12)
            y += 20
            page.insert_text((72, y), body, fontsize=10)
            y += 36
        target = out_dir / filename
        doc.save(target)
        doc.close()
        print(f"Created {target}")


if __name__ == "__main__":
    build_samples(Path(__file__).resolve().parents[1] / "data")