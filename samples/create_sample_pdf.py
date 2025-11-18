from __future__ import annotations

from pathlib import Path

from fpdf import FPDF

CONTRACT_TEXT = """
MASTER SOFTWARE SERVICES AGREEMENT

Effective Date: 12 March 2024
Project Kickoff: 25 March 2024
Total Contract Value: USD 148,750 (One Hundred Forty-Eight Thousand Seven Hundred Fifty Dollars)
Payment Terms: 40% upfront, 30% on beta delivery, 30% on final acceptance.

Statement of Work Summary:
1. Discovery workshops focusing on workflow automation.
2. Implementation of PDF intelligence services with API access.
3. Deployment, monitoring, and enablement for internal analysts.

Key Contacts:
Client Sponsor: Priya Shah (Chief Operating Officer)
Vendor Delivery Lead: Marcus Lin (Director of Engineering)

Termination & Exit:
Either party may terminate with 30 days written notice if the other party fails to cure a material breach.

Signatures:
Client: Priya Shah, COO, Horizon BioTech, signed 15 March 2024 in San Francisco, CA.
Vendor: Marcus Lin, Director of Engineering, Northwind Digital, signed 16 March 2024 in Seattle, WA.
""".strip()


def main() -> None:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    for paragraph in CONTRACT_TEXT.split("\n\n"):
        pdf.multi_cell(0, 8, paragraph)
        pdf.ln(4)

    output_path = Path(__file__).with_name("sample-contract.pdf")
    pdf.output(str(output_path))
    print(f"Sample PDF saved to {output_path}")


if __name__ == "__main__":
    main()
