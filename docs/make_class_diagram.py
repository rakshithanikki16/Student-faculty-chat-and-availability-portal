from pathlib import Path
import math

from PIL import Image, ImageDraw, ImageFont


OUT = Path(__file__).with_name("class_diagram.png")
WIDTH, HEIGHT = 1900, 1350

BG = "#f6f9fc"
INK = "#11243d"
MUTED = "#58687f"
BLUE = "#0f5ea5"
GREEN = "#0f8a6a"
BORDER = "#b8cbe0"
WHITE = "#ffffff"
HEADER = "#eaf4ff"


def font(size, bold=False):
    name = "segoeuib.ttf" if bold else "segoeui.ttf"
    path = Path("C:/Windows/Fonts") / name
    if path.exists():
        return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


TITLE = font(48, True)
CLASS = font(22, True)
FIELD = font(15)
SMALL = font(15)
REL = font(15, True)


def center_text(draw, box, text, fnt, fill=INK):
    x, y, w, h = box
    lines = text.split("\n")
    metrics = [draw.textbbox((0, 0), line, font=fnt) for line in lines]
    widths = [m[2] - m[0] for m in metrics]
    heights = [m[3] - m[1] for m in metrics]
    total_h = sum(heights) + (len(lines) - 1) * 4
    cy = y + (h - total_h) / 2
    for line, tw, th in zip(lines, widths, heights):
        draw.text((x + (w - tw) / 2, cy), line, font=fnt, fill=fill)
        cy += th + 4


def class_box(draw, x, y, w, h, name, fields, methods=None, accent=BLUE):
    draw.rounded_rectangle((x + 7, y + 8, x + w + 7, y + h + 8), radius=16, fill="#dce5ee")
    draw.rounded_rectangle((x, y, x + w, y + h), radius=16, fill=WHITE, outline=BORDER, width=2)
    draw.rounded_rectangle((x, y, x + w, y + 46), radius=16, fill=HEADER, outline=BORDER, width=2)
    draw.line((x, y + 46, x + w, y + 46), fill=BORDER, width=2)
    center_text(draw, (x, y, w, 44), name, CLASS, accent)

    cy = y + 58
    for field in fields:
        draw.text((x + 14, cy), field, font=FIELD, fill=INK)
        cy += 22

    if methods:
        draw.line((x, cy + 6, x + w, cy + 6), fill=BORDER, width=1)
        cy += 16
        for method in methods:
            draw.text((x + 14, cy), method, font=FIELD, fill=MUTED)
            cy += 22


def arrow(draw, start, end, label=None):
    x1, y1 = start
    x2, y2 = end
    draw.line((x1, y1, x2, y2), fill=BLUE, width=3)
    angle = math.atan2(y2 - y1, x2 - x1)
    size = 12
    left = (x2 - size * math.cos(angle - math.pi / 6), y2 - size * math.sin(angle - math.pi / 6))
    right = (x2 - size * math.cos(angle + math.pi / 6), y2 - size * math.sin(angle + math.pi / 6))
    draw.polygon([(x2, y2), left, right], fill=BLUE)
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        bbox = draw.textbbox((0, 0), label, font=REL)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.rounded_rectangle((mx - tw / 2 - 8, my - th / 2 - 5, mx + tw / 2 + 8, my + th / 2 + 5), radius=8, fill=BG)
        draw.text((mx - tw / 2, my - th / 2), label, font=REL, fill=MUTED)


def main():
    img = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(img)

    center_text(draw, (0, 38, WIDTH, 62), "Class Diagram Overview", TITLE)
    center_text(draw, (0, 100, WIDTH, 30), "Student Faculty Chat and Availability Portal", SMALL, MUTED)

    class_box(draw, 760, 150, 380, 250, "User", [
        "+ username",
        "+ email",
        "+ role",
        "+ status",
        "+ department",
        "+ last_seen",
        "+ is_blocked",
    ], ["+ is_student()", "+ is_faculty()", "+ is_admin_user()"], BLUE)

    class_box(draw, 80, 470, 320, 230, "Appointment", [
        "+ student",
        "+ faculty",
        "+ date_time",
        "+ reason",
        "+ status",
        "+ meeting_mode",
    ], None, GREEN)
    class_box(draw, 430, 470, 320, 250, "Message", [
        "+ sender",
        "+ receiver",
        "+ content",
        "+ message_type",
        "+ delivery_status",
        "+ timestamp",
        "+ seen_at",
    ], None, GREEN)
    class_box(draw, 780, 470, 320, 220, "FacultyAvailability", [
        "+ faculty",
        "+ manual_status",
        "+ auto_status",
        "+ auto_reply_enabled",
        "+ auto_reply_text",
    ], ["+ effective_status()"], GREEN)
    class_box(draw, 1130, 470, 320, 220, "TimetableEntry", [
        "+ faculty",
        "+ weekday",
        "+ start_time",
        "+ end_time",
        "+ subject",
        "+ room",
    ], None, GREEN)
    class_box(draw, 1480, 470, 320, 220, "LeaveRequest", [
        "+ faculty",
        "+ start_date",
        "+ end_date",
        "+ reason",
        "+ status",
        "+ admin_notes",
    ], None, GREEN)

    class_box(draw, 80, 830, 320, 210, "Notification", [
        "+ recipient",
        "+ title",
        "+ body",
        "+ notification_type",
        "+ action_url",
        "+ is_read",
    ], None, GREEN)
    class_box(draw, 430, 830, 320, 210, "Announcement", [
        "+ title",
        "+ body",
        "+ audience",
        "+ created_by",
        "+ is_active",
    ], None, GREEN)
    class_box(draw, 780, 830, 320, 210, "IssueReport", [
        "+ reporter",
        "+ category",
        "+ title",
        "+ description",
        "+ status",
    ], None, GREEN)
    class_box(draw, 1130, 830, 320, 190, "MessageAttachment", [
        "+ message",
        "+ file",
        "+ file_name",
        "+ file_type",
        "+ uploaded_at",
    ], ["+ category()"], BLUE)
    class_box(draw, 1480, 830, 320, 180, "MessageReaction", [
        "+ message",
        "+ user",
        "+ emoji",
        "+ created_at",
    ], None, BLUE)

    class_box(draw, 760, 1130, 380, 165, "ActivityLog", [
        "+ user",
        "+ action",
        "+ metadata",
        "+ created_at",
    ], None, BLUE)

    # User relationships
    arrow(draw, (760, 270), (400, 555), "1..*")
    arrow(draw, (830, 400), (590, 470), "1..*")
    arrow(draw, (950, 400), (940, 470), "1")
    arrow(draw, (1140, 270), (1290, 470), "1..*")
    arrow(draw, (1140, 292), (1640, 470), "1..*")
    arrow(draw, (760, 335), (240, 830), "1..*")
    arrow(draw, (820, 400), (590, 830), "1..*")
    arrow(draw, (1010, 400), (940, 830), "1..*")
    arrow(draw, (1140, 340), (1640, 830), "1..*")
    arrow(draw, (950, 400), (950, 1130), "1..*")

    # Message relationships
    arrow(draw, (590, 720), (1290, 830), "1..*")
    arrow(draw, (700, 720), (1480, 880), "1..*")

    draw.text((80, 1308), "Class diagram shows main Django model classes and their associations. Django auth support classes are omitted for clarity.", font=SMALL, fill=MUTED)

    img.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
