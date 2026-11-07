from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    ListFlowable,
    ListItem,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
)

styles = getSampleStyleSheet()


def md_to_pdf(src: Path, dest: Path) -> None:
    story = []
    bullets = []

    def flush() -> None:
        nonlocal bullets
        if bullets:
            story.append(
                ListFlowable(
                    [ListItem(Paragraph(item, styles["BodyText"])) for item in bullets],
                    bulletType="bullet",
                )
            )
            bullets = []

    for line in src.read_text(encoding="utf-8").splitlines():
        line = line.rstrip()
        if line.startswith("# "):
            flush()
            story.extend(
                [Paragraph(line[2:], styles["Title"]), Spacer(1, 12)]
            )
        elif line.startswith("## "):
            flush()
            story.extend([Spacer(1, 8), Paragraph(line[3:], styles["Heading2"])])
        elif line.startswith("- "):
            bullets.append(line[2:])
        elif line[:2].strip().rstrip(".").isdigit() and ". " in line[:4]:
            bullets.append(line.split(". ", 1)[1])
        elif line:
            flush()
            story.append(Paragraph(line, styles["BodyText"]))
    flush()
    SimpleDocTemplate(str(dest), pagesize=letter).build(story)


md_to_pdf(Path("handbook.md"), Path("handbook.pdf"))
md_to_pdf(Path("company_profile.md"), Path("company_profile.pdf"))
print("Done")
