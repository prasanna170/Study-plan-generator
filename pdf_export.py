from io import BytesIO
from typing import Dict, List
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas

def wrap_text(text: str, font_name: str, font_size: int, max_width: int):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if stringWidth(trial, font_name, font_size) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines

def create_pdf_with_links(plan_text: str, course_map: Dict[str, List[Dict[str, str]]]) -> bytes:
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)

    width, height = A4
    left = 50
    top = height - 50
    y = top
    max_width = width - 2 * left

    # ---------- PLAN TEXT ----------
    c.setFont("Helvetica-Bold", 16)
    c.drawString(left, y, "Study Plan")
    y -= 30

    c.setFont("Helvetica", 10)

    for paragraph in plan_text.split("\n"):

        if y < 80:
            c.showPage()
            y = top
            c.setFont("Helvetica", 10)

        paragraph = paragraph.strip()
        if not paragraph:
            y -= 6
            continue

        for line in wrap_text(paragraph, "Helvetica", 10, max_width):
            c.drawString(left, y, line)
            y -= 14

    # ---------- NEW PAGE FOR LINKS ----------
    c.showPage()
    y = top

    c.setFont("Helvetica-Bold", 14)
    c.drawString(left, y, "Ranked Recommended Course Links")
    y -= 24

    for topic, courses in course_map.items():

        usable_courses = [c for c in courses if c.get("url") and c.get("title")]
        if not usable_courses:
            continue

        if y < 90:
            c.showPage()
            y = top

        # Topic title
        c.setFont("Helvetica-Bold", 11)
        c.drawString(left, y, topic)
        y -= 16

        c.setFont("Helvetica", 10)

        for course in usable_courses[:3]:

            if y < 70:
                c.showPage()
                y = top
                c.setFont("Helvetica", 10)

            rank = course.get("rank", "")
            title = f"{rank}. {course['title']} ({course.get('provider','')})"
            url = course["url"]

            c.drawString(left + 10, y, title)

            text_width = stringWidth(title, "Helvetica", 10)

            c.linkURL(
                url,
                (left + 10, y - 2, left + 10 + text_width, y + 10),
                relative=0,
                thickness=0,
            )

            y -= 14

        y -= 8

    c.save()

    pdf_data = buffer.getvalue()
    buffer.close()
    return pdf_data
