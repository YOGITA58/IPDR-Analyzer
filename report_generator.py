from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

def generate_report(
    total_calls,
    total_duration,
    suspicious_count,
    risk_level
):

    pdf = SimpleDocTemplate("IPDR_Report.pdf")

    styles = getSampleStyleSheet()

    content = []

    title = Paragraph(
        "IPDR Investigation Report",
        styles["Title"]
    )

    content.append(title)
    content.append(Spacer(1, 12))

    content.append(
        Paragraph(
            f"Total Calls: {total_calls}",
            styles["Normal"]
        )
    )

    content.append(
        Paragraph(
            f"Total Duration: {total_duration} sec",
            styles["Normal"]
        )
    )

    content.append(
        Paragraph(
            f"Suspicious Calls: {suspicious_count}",
            styles["Normal"]
        )
    )

    content.append(
        Paragraph(
            f"Risk Level: {risk_level}",
            styles["Normal"]
        )
    )

    pdf.build(content)