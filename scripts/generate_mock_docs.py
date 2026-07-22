"""Generates the mock deal documents (data/*.pdf) used by the assistant.

Note: em dashes and curly apostrophes in the source text are normalized to
plain ASCII (hyphens / straight apostrophes) since fpdf2's core fonts only
support the Latin-1 character set. Wording and facts are unchanged.
"""

from pathlib import Path

from fpdf import FPDF

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

DOCUMENTS = [
    {
        "filename": "overview_memo.pdf",
        "title": "Vantage Lending: Company & Product Overview",
        "body": (
            "Vantage Lending operates an AI-driven underwriting platform that enables "
            "partner banks to originate small business loans. Vantage's model has been "
            "used to originate over $420M in cumulative loan volume across 18 partner "
            "banks. Portfolio credit performance has remained strong, with a trailing "
            "12-month default rate under 3%. Vantage is seeking growth capital to expand "
            "its underwriting platform into additional partner banks and loan products."
        ),
    },
    {
        "filename": "portfolio_summary.pdf",
        "title": "Loan Portfolio Performance Summary - Q1 2026",
        "body": (
            "As of Q1 2026, Vantage's platform has facilitated $420M in cumulative loan "
            "originations across 18 partner banks. Portfolio performance has softened "
            "over the past two quarters: the trailing 12-month default rate stands at "
            "5.4%, up from 2.8% a year earlier, driven primarily by loans originated in "
            "late 2024 under an earlier underwriting model version. Vantage has since "
            "deployed an updated risk model (v3.2) to address this."
        ),
    },
    {
        "filename": "patent_summary.pdf",
        "title": "Intellectual Property Summary - Vantage Risk Scoring Engine",
        "body": (
            "Vantage holds one issued US patent covering its core risk-scoring "
            "methodology (filed 2020, granted 2022, expiring 2040), and one pending "
            "patent application covering a real-time cash-flow analysis feature (filed "
            "2024, application pending). No known third-party infringement claims at "
            "this time."
        ),
    },
    {
        "filename": "term_sheet_draft.pdf",
        "title": "Draft Term Sheet - Proposed Series C Investment",
        "body": (
            "Proposed terms: $35M Series C investment at a $220M pre-money valuation; "
            "1x non-participating liquidation preference; board seat for lead investor; "
            "pro-rata rights for existing investors; anticipated close Q3 2026."
        ),
    },
    {
        "filename": "financial_highlights.pdf",
        "title": "Vantage Lending: Financial Highlights (Confidential)",
        "body": (
            "Annual recurring revenue of $18M as of Q1 2026, up from $11M the prior "
            "year. Quarterly cash burn of approximately $2.4M, with $22M cash on hand, "
            "implying roughly 9 months of runway absent this financing round. Prior "
            "Series B raise of $28M closed in 2024."
        ),
    },
    {
        "filename": "regulatory_note.pdf",
        "title": "Regulatory & Licensing Status Summary",
        "body": (
            "Vantage's partner banks originate loans under each bank's existing "
            "charter, limiting Vantage's direct state lending license requirements. "
            "However, Vantage's wholly-owned servicing subsidiary holds money "
            "transmitter licenses in 29 states; 3 renewal applications are currently "
            "pending with state regulators. No active enforcement actions are on file "
            "with the CFPB or state banking regulators as of this filing."
        ),
    },
]


def build_pdf(title: str, body: str) -> FPDF:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("helvetica", style="B", size=14)
    pdf.multi_cell(0, 10, title)
    pdf.ln(4)
    pdf.set_font("helvetica", size=11)
    pdf.multi_cell(0, 7, body)
    return pdf


def main() -> None:
    DATA_DIR.mkdir(exist_ok=True)
    for doc in DOCUMENTS:
        pdf = build_pdf(doc["title"], doc["body"])
        out_path = DATA_DIR / doc["filename"]
        pdf.output(str(out_path))
        print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
