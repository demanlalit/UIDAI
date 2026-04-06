"""Debug the fpdf issue."""
from fpdf import FPDF

pdf = FPDF()
pdf.set_auto_page_break(auto=True, margin=12)
pdf.add_page()

print(f"Page width: {pdf.w}")
print(f"Left margin: {pdf.l_margin}")
print(f"Right margin: {pdf.r_margin}")
print(f"Effective width: {pdf.w - pdf.l_margin - pdf.r_margin}")
print(f"epw: {pdf.epw}")

pdf.set_font("Helvetica", "B", 16)
pdf.multi_cell(0, 10, "Test Title")
print(f"After title - x={pdf.x}, y={pdf.y}")

pdf.set_font("Helvetica", "", 10)
print(f"Before multi_cell - x={pdf.x}, y={pdf.y}, l_margin={pdf.l_margin}")
pdf.multi_cell(0, 7, "Report type: state")
print("multi_cell succeeded!")

output = pdf.output(dest="S")
print(f"Output size: {len(output)}")
