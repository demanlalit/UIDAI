"""Debug the fpdf issue - output to file."""
import traceback, io

lines = []
try:
    from fpdf import FPDF

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=12)
    pdf.add_page()

    lines.append(f"Page width: {pdf.w}")
    lines.append(f"Left margin: {pdf.l_margin}")
    lines.append(f"Right margin: {pdf.r_margin}")
    lines.append(f"Effective width: {pdf.w - pdf.l_margin - pdf.r_margin}")
    lines.append(f"epw: {pdf.epw}")

    pdf.set_font("Helvetica", "B", 16)
    pdf.multi_cell(0, 10, "Test Title")
    lines.append(f"After title - x={pdf.x}, y={pdf.y}")

    pdf.set_font("Helvetica", "", 10)
    lines.append(f"Before multi_cell - x={pdf.x}, y={pdf.y}, l_margin={pdf.l_margin}")

    # Try with explicit width instead of 0
    try:
        pdf.multi_cell(0, 7, "Report type: state")
        lines.append("multi_cell(0, 7, ...) succeeded!")
    except Exception as e1:
        lines.append(f"multi_cell(0, 7, ...) FAILED: {e1}")

        # try using cell instead
        try:
            pdf2 = FPDF()
            pdf2.set_auto_page_break(auto=True, margin=12)
            pdf2.add_page()
            pdf2.set_font("Helvetica", "B", 16)
            pdf2.multi_cell(w=0, h=10, text="Test Title")
            lines.append(f"After title2 - x={pdf2.x}, y={pdf2.y}")
            pdf2.set_font("Helvetica", "", 10)
            lines.append(f"Before cell2 - x={pdf2.x}, y={pdf2.y}")
            pdf2.multi_cell(w=0, h=7, text="Report type: state")
            lines.append("multi_cell with keyword args succeeded!")
        except Exception as e2:
            lines.append(f"multi_cell keyword FAILED: {e2}")

            # Check if multi_cell with explicit width works
            try:
                pdf3 = FPDF()
                pdf3.set_auto_page_break(auto=True, margin=12)
                pdf3.add_page()
                pdf3.set_font("Helvetica", "B", 16)
                pdf3.multi_cell(w=0, h=10, text="Test Title", new_x="LMARGIN", new_y="NEXT")
                lines.append(f"After title3 - x={pdf3.x}, y={pdf3.y}")
                pdf3.set_font("Helvetica", "", 10)
                lines.append(f"Before cell3 - x={pdf3.x}, y={pdf3.y}")
                pdf3.multi_cell(w=0, h=7, text="Report type: state")
                lines.append("multi_cell with new_x/new_y succeeded!")
            except Exception as e3:
                lines.append(f"multi_cell new_x/new_y FAILED: {e3}")
                buf = io.StringIO()
                traceback.print_exc(file=buf)
                lines.append(buf.getvalue())

except Exception:
    buf = io.StringIO()
    traceback.print_exc(file=buf)
    lines.append(buf.getvalue())

with open("_test_fpdf_result.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
print("Done - check _test_fpdf_result.txt")
