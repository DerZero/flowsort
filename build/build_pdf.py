"""Генератор PDF-инструкции из Markdown с помощью fpdf2."""
import re
from pathlib import Path

from fpdf import FPDF


class GuidePDF(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(100, 100, 100)
        self.cell(0, 10, "FlowSort — Полная инструкция", align="R", new_x="LMARGIN", new_y="NEXT")
        self.line(10, 18, 200, 18)
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f"Стр. {self.page_no()}/{{nb}}", align="C")


def markdown_to_pdf(md_path: Path, pdf_path: Path):
    pdf = GuidePDF()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    text = md_path.read_text(encoding="utf-8")

    for line in text.splitlines():
        # Заголовки
        if line.startswith("# "):
            pdf.set_font("Helvetica", "B", 20)
            pdf.set_text_color(20, 60, 120)
            pdf.multi_cell(0, 12, line[2:])
            pdf.ln(5)
        elif line.startswith("## "):
            pdf.ln(3)
            pdf.set_font("Helvetica", "B", 15)
            pdf.set_text_color(40, 80, 140)
            pdf.multi_cell(0, 10, line[3:])
            pdf.ln(2)
        elif line.startswith("### "):
            pdf.ln(2)
            pdf.set_font("Helvetica", "B", 12)
            pdf.set_text_color(60, 60, 60)
            pdf.multi_cell(0, 8, line[4:])
            pdf.ln(1)
        elif line.startswith("---"):
            pdf.ln(3)
            pdf.line(10, pdf.get_y(), 200, pdf.get_y())
            pdf.ln(5)
        elif line.strip() == "":
            pdf.ln(3)
        else:
            # Обычный текст — убираем Markdown-разметку
            clean = re.sub(r"\*\*(.+?)\*\*", r"\1", line)
            clean = re.sub(r"\*(.+?)\*", r"\1", clean)
            clean = re.sub(r"`(.+?)`", r"\1", clean)

            pdf.set_font("Helvetica", "", 11)
            pdf.set_text_color(30, 30, 30)
            pdf.multi_cell(0, 6, clean)

    pdf.output(str(pdf_path))
    print(f"✓ PDF создан: {pdf_path}")


if __name__ == "__main__":
    project_root = Path(__file__).parent.parent
    md_file = project_root / "docs" / "guide.md"
    pdf_file = project_root / "docs" / "guide.pdf"
    markdown_to_pdf(md_file, pdf_file)
