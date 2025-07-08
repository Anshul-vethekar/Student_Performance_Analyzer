 # Exports full report (tables + charts) as PDF
# export/report_exporter.py
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import datetime, os

def export_dashboard_pdf(username: str,
                         semester: str,
                         subjects: list[dict],
                         chart_path: str,
                         out_dir="exports") -> str:
    """
    • subjects  = list of dicts from analyzer
    • chart_path = the PNG your make_composite() already generates
    Returns absolute path of saved PDF.
    """
    os.makedirs(out_dir, exist_ok=True)
    ts   = datetime.datetime.now().strftime("%Y%m%d_%H%M")
    fname = f"{username}_{semester.replace(' ','_')}_{ts}.pdf"
    out_path = os.path.join(out_dir, fname)

    c = canvas.Canvas(out_path, pagesize=A4)
    width, height = A4

    # --- Header ------------------------------------------------------------
    c.setFont("Helvetica-Bold", 16)
    c.drawString(40, height-50, "Student Performance Analyzer – Report")
    c.setFont("Helvetica", 11)
    c.drawString(40, height-70, f"Student: {username}")
    c.drawString(300, height-70, f"Semester: {semester}")
    c.drawString(40, height-85, f"Generated: {datetime.datetime.now().strftime('%d %b %Y %I:%M %p')}")

    # --- Subject Table ------------------------------------------------------
    c.setFont("Helvetica-Bold", 12)
    y = height-120
    c.drawString(40, y, "Subject")
    c.drawString(280, y, "Grade")
    c.drawString(340, y, "GPA")
    c.line(40, y-3, 400, y-3)
    c.setFont("Helvetica", 11)
    y -= 18
    for s in subjects:
        c.drawString(40, y, s["subject"][:35])
        c.drawString(280, y, s["grade"])
        c.drawString(340, y, f"{s['gpa_weight']:.2f}")
        y -= 16
        if y < 120:   # page break safety
            c.showPage()
            y = height-60

    # --- Composite Chart ----------------------------------------------------
    c.showPage()        # new page for big graphic
    c.drawImage(ImageReader(chart_path), 40, 80, width=515, preserveAspectRatio=True)

    c.save()
    return os.path.abspath(out_path)
