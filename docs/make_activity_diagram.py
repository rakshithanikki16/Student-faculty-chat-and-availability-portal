from pathlib import Path
import math

from PIL import Image, ImageDraw, ImageFont


OUT = Path(__file__).with_name("activity_diagram.png")
WIDTH, HEIGHT = 1800, 1380

BG = "#f6f9fc"
INK = "#11243d"
MUTED = "#58687f"
BLUE = "#0f5ea5"
GREEN = "#0f8a6a"
BORDER = "#b8cbe0"
WHITE = "#ffffff"


def font(size, bold=False):
    name = "segoeuib.ttf" if bold else "segoeui.ttf"
    path = Path("C:/Windows/Fonts") / name
    if path.exists():
        return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


TITLE = font(48, True)
TEXT = font(20, True)
SMALL = font(16)


def center_text(draw, box, text, fnt, fill=INK):
    x, y, w, h = box
    lines = text.split("\n")
    line_heights = []
    line_widths = []
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=fnt)
        line_widths.append(bbox[2] - bbox[0])
        line_heights.append(bbox[3] - bbox[1])
    total_h = sum(line_heights) + (len(lines) - 1) * 4
    cy = y + (h - total_h) / 2
    for line, line_w, line_h in zip(lines, line_widths, line_heights):
        draw.text((x + (w - line_w) / 2, cy), line, font=fnt, fill=fill)
        cy += line_h + 4


def rounded_box(draw, xy, text, outline=BLUE, fill=WHITE):
    x, y, w, h = xy
    shadow = (x + 7, y + 8, x + w + 7, y + h + 8)
    draw.rounded_rectangle(shadow, radius=20, fill="#dce5ee")
    draw.rounded_rectangle((x, y, x + w, y + h), radius=20, fill=fill, outline=outline, width=3)
    center_text(draw, (x + 12, y + 8, w - 24, h - 16), text, TEXT)


def diamond(draw, xy, text):
    x, y, w, h = xy
    points = [(x + w / 2, y), (x + w, y + h / 2), (x + w / 2, y + h), (x, y + h / 2)]
    draw.polygon(points, fill=WHITE, outline=BLUE)
    draw.line(points + [points[0]], fill=BLUE, width=3)
    center_text(draw, (x + 40, y + 22, w - 80, h - 44), text, TEXT)


def arrow(draw, start, end, label=None):
    x1, y1 = start
    x2, y2 = end
    draw.line((x1, y1, x2, y2), fill=BLUE, width=4)
    angle = math.atan2(y2 - y1, x2 - x1)
    size = 14
    left = (x2 - size * math.cos(angle - math.pi / 6), y2 - size * math.sin(angle - math.pi / 6))
    right = (x2 - size * math.cos(angle + math.pi / 6), y2 - size * math.sin(angle + math.pi / 6))
    draw.polygon([(x2, y2), left, right], fill=BLUE)
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        bbox = draw.textbbox((0, 0), label, font=SMALL)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.rounded_rectangle((mx - tw / 2 - 8, my - th / 2 - 5, mx + tw / 2 + 8, my + th / 2 + 5), radius=8, fill=BG)
        draw.text((mx - tw / 2, my - th / 2), label, font=SMALL, fill=MUTED)


def main():
    img = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(img)

    center_text(draw, (0, 40, WIDTH, 60), "Activity Diagram", TITLE)
    center_text(draw, (0, 105, WIDTH, 30), "Student Faculty Chat and Availability Portal", SMALL, MUTED)

    draw.ellipse((870, 145, 930, 205), fill=INK)
    rounded_box(draw, (760, 240, 280, 70), "Open Portal", BLUE)
    rounded_box(draw, (760, 350, 280, 70), "Login / Register", BLUE)
    diamond(draw, (730, 465, 340, 130), "Select User Role")

    arrow(draw, (900, 205), (900, 240))
    arrow(draw, (900, 310), (900, 350))
    arrow(draw, (900, 420), (900, 465))

    rounded_box(draw, (165, 650, 300, 76), "Student Dashboard", GREEN)
    rounded_box(draw, (750, 650, 300, 76), "Faculty Dashboard", GREEN)
    rounded_box(draw, (1335, 650, 300, 76), "Admin Dashboard", GREEN)

    arrow(draw, (730, 530), (315, 650), "Student")
    arrow(draw, (900, 595), (900, 650), "Faculty")
    arrow(draw, (1070, 530), (1485, 650), "Admin")

    student = ["View Faculty Availability", "Chat with Faculty", "Request Appointment", "View Notifications", "Submit Issue Report"]
    faculty = ["Update Availability", "Manage Timetable", "Accept / Reject Appointment", "Apply Leave", "Chat with Students"]
    admin = ["Create Faculty Account", "Manage Users", "Approve / Reject Leave", "Publish Announcement", "Review Issues and Logs"]

    for base_x, items in [(120, student), (705, faculty), (1290, admin)]:
        y = 790
        for item in items:
            rounded_box(draw, (base_x, y, 390, 58), item, BORDER)
            y += 74

    arrow(draw, (315, 726), (315, 790))
    arrow(draw, (900, 726), (900, 790))
    arrow(draw, (1485, 726), (1485, 790))

    rounded_box(draw, (760, 1160, 280, 62), "Store Data\nin Database", BLUE)
    draw.ellipse((870, 1260, 930, 1320), fill=INK)
    arrow(draw, (315, 1144), (760, 1190))
    arrow(draw, (900, 1144), (900, 1160))
    arrow(draw, (1485, 1144), (1040, 1190))
    arrow(draw, (900, 1222), (900, 1260))

    draw.text((80, 1340), "The activity diagram shows role-based workflows from portal access to database storage and end.", font=SMALL, fill=MUTED)

    img.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
