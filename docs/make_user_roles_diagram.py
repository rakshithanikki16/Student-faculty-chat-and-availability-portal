from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


OUT = Path(__file__).with_name("user_roles_diagram.png")
WIDTH, HEIGHT = 1700, 1050

BG = "#f6f9fc"
INK = "#11243d"
MUTED = "#58687f"
BLUE = "#0f5ea5"
GREEN = "#0f8a6a"
GOLD = "#b9770e"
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
HEAD = font(26, True)
TEXT = font(18)
SMALL = font(16)


def center_text(draw, box, text, fnt, fill=INK):
    x, y, w, h = box
    bbox = draw.multiline_textbbox((0, 0), text, font=fnt, spacing=5, align="center")
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.multiline_text((x + (w - tw) / 2, y + (h - th) / 2), text, font=fnt, fill=fill, spacing=5, align="center")


def card(draw, x, y, w, h, title, items, accent):
    draw.rounded_rectangle((x + 8, y + 10, x + w + 8, y + h + 10), radius=24, fill="#dce5ee")
    draw.rounded_rectangle((x, y, x + w, y + h), radius=24, fill=WHITE, outline=BORDER, width=2)
    draw.rounded_rectangle((x, y, x + w, y + 88), radius=24, fill=HEADER, outline=BORDER, width=2)
    center_text(draw, (x, y + 15, w, 54), title, HEAD, accent)
    draw.line((x, y + 88, x + w, y + 88), fill=BORDER, width=2)

    cy = y + 118
    for item in items:
        draw.ellipse((x + 34, cy + 7, x + 44, cy + 17), fill=accent)
        draw.text((x + 58, cy), item, font=TEXT, fill=INK)
        cy += 42


def main():
    img = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(img)

    center_text(draw, (0, 40, WIDTH, 65), "User Roles", TITLE)
    center_text(draw, (0, 105, WIDTH, 30), "Student Faculty Chat and Availability Portal", SMALL, MUTED)

    student_items = [
        "Register and login",
        "View faculty directory",
        "Check faculty availability",
        "Chat and share files",
        "Request appointments",
        "View notifications",
        "Submit issue reports",
    ]
    faculty_items = [
        "Secure faculty login",
        "Update availability",
        "Manage timetable",
        "Accept / reject appointments",
        "Apply leave",
        "Chat with students",
        "Receive announcements",
    ]
    admin_items = [
        "Create faculty accounts",
        "Manage users",
        "Approve / reject leave",
        "Publish announcements",
        "Review issue reports",
        "Monitor activity logs",
        "Manage system data",
    ]

    card(draw, 95, 240, 460, 600, "Student", student_items, BLUE)
    card(draw, 620, 240, 460, 600, "Faculty", faculty_items, GREEN)
    card(draw, 1145, 240, 460, 600, "Admin", admin_items, GOLD)

    draw.rounded_rectangle((420, 900, 1280, 970), radius=24, fill=WHITE, outline=BORDER, width=2)
    center_text(draw, (440, 910, 820, 48), "Role-based access control ensures each user can access only their permitted dashboard and features.", TEXT, MUTED)

    img.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
