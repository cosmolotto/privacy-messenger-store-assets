"""Play Store asset generator for Privacy Messenger."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from pathlib import Path

OUT = Path(__file__).parent

BG = (10, 14, 26)
SURFACE = (26, 35, 50)
SURFACE_HI = (36, 48, 68)
ACCENT = (0, 217, 163)
ACCENT_DIM = (0, 150, 113)
TEXT = (232, 238, 247)
TEXT_DIM = (140, 155, 180)
BUBBLE_ME = (0, 217, 163)
BUBBLE_THEM = (40, 52, 72)


def font(size, bold=False):
    candidates = [
        "/System/Library/Fonts/SFNS.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/Library/Fonts/Arial.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size, index=1 if bold and path.endswith(".ttc") else 0)
            except Exception:
                continue
    return ImageFont.load_default()


def vertical_gradient(size, top, bottom):
    w, h = size
    img = Image.new("RGB", size, top)
    px = img.load()
    for y in range(h):
        t = y / max(h - 1, 1)
        r = int(top[0] * (1 - t) + bottom[0] * t)
        g = int(top[1] * (1 - t) + bottom[1] * t)
        b = int(top[2] * (1 - t) + bottom[2] * t)
        for x in range(w):
            px[x, y] = (r, g, b)
    return img


def radial_glow(size, center, color, radius):
    """Soft additive glow centered at point."""
    w, h = size
    layer = Image.new("RGB", size, (0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(
        [center[0] - radius, center[1] - radius, center[0] + radius, center[1] + radius],
        fill=color,
    )
    return layer.filter(ImageFilter.GaussianBlur(radius // 2))


def add_glow(base, glow):
    """Screen-blend glow onto base."""
    from PIL import ImageChops
    return ImageChops.screen(base, glow)


def draw_shield_lock(draw, cx, cy, size, color=ACCENT, stroke=None):
    """Shield silhouette with a keyhole — the brand mark."""
    s = size
    pts = [
        (cx, cy - s * 0.55),
        (cx + s * 0.5, cy - s * 0.35),
        (cx + s * 0.5, cy + s * 0.05),
        (cx, cy + s * 0.6),
        (cx - s * 0.5, cy + s * 0.05),
        (cx - s * 0.5, cy - s * 0.35),
    ]
    draw.polygon(pts, fill=color, outline=stroke, width=6 if stroke else 0)
    # Keyhole: circle + tapered slot
    kh_r = int(s * 0.13)
    draw.ellipse(
        [cx - kh_r, cy - kh_r - int(s * 0.05), cx + kh_r, cy + kh_r - int(s * 0.05)],
        fill=BG,
    )
    draw.polygon(
        [
            (cx - kh_r * 0.5, cy - int(s * 0.05)),
            (cx + kh_r * 0.5, cy - int(s * 0.05)),
            (cx + kh_r * 0.8, cy + int(s * 0.25)),
            (cx - kh_r * 0.8, cy + int(s * 0.25)),
        ],
        fill=BG,
    )


def text_centered(draw, xy, text, fnt, fill):
    bbox = draw.textbbox(xy, text, font=fnt, anchor="mm")
    draw.text(xy, text, font=fnt, fill=fill, anchor="mm")
    return bbox


def draw_mini_lock(draw, cx, cy, size, color=ACCENT):
    """Tiny padlock — body + shackle. size = full height."""
    body_w = size * 0.75
    body_h = size * 0.55
    body_top = cy + size * 0.05 - body_h / 2
    draw.rounded_rectangle(
        [cx - body_w / 2, body_top, cx + body_w / 2, body_top + body_h],
        radius=int(size * 0.08),
        fill=color,
    )
    # Shackle: arc above body
    sh_r = size * 0.28
    draw.arc(
        [cx - sh_r, cy - size * 0.45, cx + sh_r, cy - size * 0.45 + sh_r * 2],
        start=180,
        end=360,
        fill=color,
        width=max(2, int(size * 0.08)),
    )
    # Keyhole dot
    kh = max(2, int(size * 0.08))
    draw.ellipse(
        [cx - kh, cy + size * 0.02, cx + kh, cy + size * 0.02 + kh * 2],
        fill=BG,
    )


def draw_eye(draw, cx, cy, size, color=ACCENT):
    """Simple eye outline + pupil — for Face ID button."""
    w = size
    h = size * 0.55
    draw.chord([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 0, 360, outline=color, width=4)
    draw.ellipse([cx - size * 0.18, cy - size * 0.18, cx + size * 0.18, cy + size * 0.18], fill=color)


# -------------------------------------------------------------- feature graphic
def make_feature_graphic():
    W, H = 1024, 500
    img = vertical_gradient((W, H), (10, 14, 26), (22, 28, 46))
    # Subtle, off-canvas glows that bleed into corners but don't dominate
    img = add_glow(img, radial_glow((W, H), (180, 250), (0, 50, 38), 280))
    img = add_glow(img, radial_glow((W, H), (980, 80), (20, 24, 60), 240))
    d = ImageDraw.Draw(img)

    # Shield mark on the left, sized so it fits within ~80px safe-zone
    draw_shield_lock(d, 220, 250, 260, color=ACCENT)

    # Right-side text block — measure first to verify it fits
    title = font(60, bold=True)
    sub = font(28)
    title_text = "Privacy Messenger"
    title_bbox = d.textbbox((0, 0), title_text, font=title)
    title_w = title_bbox[2] - title_bbox[0]
    text_x = 430
    # Sanity: ensure title ends >= 80px from right edge (Play Store safe zone)
    assert text_x + title_w <= W - 30, f"title overflow: ends at {text_x + title_w}"

    d.text((text_x, 195), title_text, font=title, fill=TEXT)
    d.text((text_x + 2, 280), "Zero tracking.", font=sub, fill=TEXT_DIM)
    d.text((text_x + 2, 320), "Military encryption.", font=sub, fill=ACCENT)
    d.rectangle([text_x + 2, 370, text_x + 162, 374], fill=ACCENT)

    img.save(OUT / "feature_graphic_1024x500.png", "PNG")


# -------------------------------------------------------------- app icon
def make_app_icon():
    W = H = 512
    img = vertical_gradient((W, H), (12, 18, 32), (28, 40, 64))
    img = add_glow(img, radial_glow((W, H), (256, 256), (0, 90, 70), 280))
    d = ImageDraw.Draw(img)

    # Rounded-square mask (Play Store auto-applies adaptive icon mask, but we
    # bake a hint so the static 512 preview looks intentional)
    radius = 96
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, W, H], radius=radius, fill=255)
    img.putalpha(mask)

    # Re-bind draw on the alpha-aware canvas
    d = ImageDraw.Draw(img)
    draw_shield_lock(d, 256, 256, 360, color=ACCENT)

    img.save(OUT / "app_icon_512x512.png", "PNG")


# -------------------------------------------------------------- screenshot frame
def screenshot_base():
    W, H = 1080, 1920
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    # Status bar
    sb = font(34, bold=True)
    d.text((60, 40), "9:41", font=sb, fill=TEXT)
    # Signal/wifi/battery — simple shapes
    d.rectangle([W - 110, 50, W - 60, 75], outline=TEXT, width=3)
    d.rectangle([W - 105, 55, W - 70, 70], fill=TEXT)
    d.rectangle([W - 60, 50, W - 55, 75], fill=TEXT)
    return img, d


def screenshot_chat_list():
    img, d = screenshot_base()
    W, _ = img.size
    # Header
    d.text((60, 130), "Chats", font=font(72, bold=True), fill=TEXT)
    draw_shield_lock(d, W - 100, 165, 70, color=ACCENT)
    draw_mini_lock(d, 75, 246, 26, color=ACCENT)
    d.text((95, 230), "End-to-end encrypted", font=font(28), fill=ACCENT)

    contacts = [
        ("Mom", "See you Sunday", "2m", True),
        ("Work Group", "Alex: pushed the fix", "14m", False),
        ("Alex Chen", "Encrypted message", "1h", True),
        ("Dad", "Call me when free", "3h", False),
        ("Book Club", "Sara: chapter 7 was wild", "Yesterday", False),
        ("Dr. Martinez", "Appointment confirmed", "Mon", True),
        ("Jordan", "Encrypted message", "Mon", True),
    ]
    y = 320
    for name, preview, when, locked in contacts:
        # Avatar circle
        d.ellipse([60, y, 180, y + 120], fill=SURFACE_HI)
        d.text((120, y + 60), name[0], font=font(54, bold=True), fill=ACCENT, anchor="mm")
        # Name + preview (with inline lock for encrypted previews)
        d.text((210, y + 18), name, font=font(40, bold=True), fill=TEXT)
        preview_x = 210
        if "Encrypted" in preview:
            draw_mini_lock(d, preview_x + 14, y + 87, 28, color=ACCENT)
            preview_x += 40
        d.text((preview_x, y + 72), preview, font=font(30), fill=TEXT_DIM)
        # Right side: time + lock
        d.text((W - 60, y + 22), when, font=font(26), fill=TEXT_DIM, anchor="rm")
        if locked:
            draw_mini_lock(d, W - 80, y + 90, 36, color=ACCENT)
        # Divider
        d.line([60, y + 150, W - 60, y + 150], fill=SURFACE, width=1)
        y += 170

    img.save(OUT / "screenshot_1_chat_list.png", "PNG")


def screenshot_message_thread():
    img, d = screenshot_base()
    W, H = img.size
    # Header bar
    d.rectangle([0, 110, W, 270], fill=SURFACE)
    d.ellipse([60, 130, 180, 250], fill=SURFACE_HI)
    d.text((120, 190), "A", font=font(54, bold=True), fill=ACCENT, anchor="mm")
    d.text((210, 158), "Alex Chen", font=font(44, bold=True), fill=TEXT)
    draw_mini_lock(d, 222, 228, 24, color=ACCENT)
    d.text((242, 215), "End-to-end encrypted", font=font(26), fill=ACCENT)

    # Encryption banner
    d.rectangle([60, 310, W - 60, 410], fill=SURFACE, outline=ACCENT_DIM, width=2)
    d.text(
        (W // 2, 360),
        "Messages are secured with X25519 + AES-256",
        font=font(26),
        fill=TEXT_DIM,
        anchor="mm",
    )

    # Message bubbles (them, me, them, me, them)
    msgs = [
        ("them", "Hey, did you get my file?", "10:24", None),
        ("me", "Yeah, decrypted fine.", "10:25", None),
        ("them", "Lifesaver. Burn it after?", "10:25", None),
        ("me", "Already on a 1-hour timer.", "10:26", None),
        ("them", "", "10:26", "lock"),
    ]
    y = 460
    for who, text, time, glyph in msgs:
        fnt = font(34)
        if glyph == "lock":
            bw = 110
        else:
            bbox = d.textbbox((0, 0), text, font=fnt)
            tw = bbox[2] - bbox[0]
            bw = min(tw + 60, W - 240)
        if who == "me":
            x1 = W - 60 - bw
            x2 = W - 60
            d.rounded_rectangle([x1, y, x2, y + 100], radius=30, fill=BUBBLE_ME)
            if glyph == "lock":
                draw_mini_lock(d, (x1 + x2) // 2, y + 50, 50, color=BG)
            else:
                d.text((x1 + 30, y + 50), text, font=fnt, fill=BG, anchor="lm")
            d.text((x2 - 10, y + 130), time, font=font(22), fill=TEXT_DIM, anchor="rm")
        else:
            x1 = 60
            x2 = 60 + bw
            d.rounded_rectangle([x1, y, x2, y + 100], radius=30, fill=BUBBLE_THEM)
            if glyph == "lock":
                draw_mini_lock(d, (x1 + x2) // 2, y + 50, 50, color=ACCENT)
            else:
                d.text((x1 + 30, y + 50), text, font=fnt, fill=TEXT, anchor="lm")
            d.text((x1 + 10, y + 130), time, font=font(22), fill=TEXT_DIM, anchor="lm")
        y += 170

    # Input bar
    d.rectangle([0, H - 180, W, H], fill=SURFACE)
    d.rounded_rectangle([60, H - 140, W - 200, H - 60], radius=40, fill=SURFACE_HI)
    d.text((100, H - 100), "Type a message…", font=font(30), fill=TEXT_DIM, anchor="lm")
    d.ellipse([W - 170, H - 145, W - 70, H - 45], fill=ACCENT)
    d.polygon(
        [(W - 145, H - 125), (W - 145, H - 65), (W - 90, H - 95)],
        fill=BG,
    )

    img.save(OUT / "screenshot_2_message_thread.png", "PNG")


def screenshot_login():
    img, d = screenshot_base()
    W, H = img.size
    # Big shield
    draw_shield_lock(d, W // 2, 520, 360, color=ACCENT)
    d.text((W // 2, 800), "Privacy Messenger", font=font(60, bold=True), fill=TEXT, anchor="mm")
    d.text((W // 2, 870), "Zero tracking. Military encryption.", font=font(30), fill=TEXT_DIM, anchor="mm")

    # Phone field
    y = 1050
    d.rounded_rectangle([90, y, W - 90, y + 130], radius=20, fill=SURFACE)
    d.text((130, y + 35), "PHONE NUMBER", font=font(22, bold=True), fill=TEXT_DIM)
    d.text((130, y + 85), "+1 (555) 0100", font=font(40), fill=TEXT)

    # Passphrase field
    y += 170
    d.rounded_rectangle([90, y, W - 90, y + 130], radius=20, fill=SURFACE)
    d.text((130, y + 35), "PASSPHRASE", font=font(22, bold=True), fill=TEXT_DIM)
    d.text((130, y + 85), "• • • • • • • • • • • •", font=font(40), fill=TEXT)

    # Sign in button
    y += 200
    d.rounded_rectangle([90, y, W - 90, y + 130], radius=20, fill=ACCENT)
    d.text((W // 2, y + 65), "Sign In Securely", font=font(40, bold=True), fill=BG, anchor="mm")

    # Biometric option
    y += 180
    d.text((W // 2, y), "or", font=font(28), fill=TEXT_DIM, anchor="mm")
    y += 70
    d.rounded_rectangle([90, y, W - 90, y + 130], radius=20, outline=ACCENT, width=3)
    draw_eye(d, W // 2 - 150, y + 65, 50, color=ACCENT)
    d.text((W // 2 - 100, y + 65), "Use Face ID", font=font(36, bold=True), fill=ACCENT, anchor="lm")

    # Footer
    d.text((W // 2, H - 100), "No phone number stored. No metadata kept.", font=font(24), fill=TEXT_DIM, anchor="mm")

    img.save(OUT / "screenshot_3_login.png", "PNG")


def screenshot_settings():
    img, d = screenshot_base()
    W, _ = img.size
    d.text((60, 130), "Privacy", font=font(72, bold=True), fill=TEXT)
    d.text((60, 220), "Your data stays on your device", font=font(28), fill=TEXT_DIM)

    sections = [
        ("ENCRYPTION", [
            ("End-to-end encryption", "Always on", True),
            ("Forward secrecy", "Per-message keys", True),
            ("Sealed sender", "Hide who you message", True),
        ]),
        ("DISAPPEARING MESSAGES", [
            ("Auto-delete after", "1 hour", False),
            ("Screenshot blocking", "Enabled", True),
        ]),
        ("METADATA", [
            ("Read receipts", "Off", False),
            ("Typing indicators", "Off", False),
            ("Block unknown senders", "Enabled", True),
        ]),
    ]

    y = 310
    for title, rows in sections:
        d.text((60, y), title, font=font(26, bold=True), fill=ACCENT)
        y += 60
        d.rounded_rectangle([60, y, W - 60, y + len(rows) * 130], radius=24, fill=SURFACE)
        for i, (label, value, on) in enumerate(rows):
            row_y = y + i * 130
            d.text((100, row_y + 35), label, font=font(34, bold=True), fill=TEXT)
            d.text((100, row_y + 85), value, font=font(26), fill=TEXT_DIM)
            # Toggle pill
            tx = W - 200
            ty = row_y + 50
            d.rounded_rectangle([tx, ty, tx + 100, ty + 50], radius=25, fill=ACCENT if on else SURFACE_HI)
            knob_x = tx + (55 if on else 5)
            d.ellipse([knob_x, ty + 5, knob_x + 40, ty + 45], fill=BG if on else TEXT_DIM)
            if i < len(rows) - 1:
                d.line([100, row_y + 128, W - 100, row_y + 128], fill=BG, width=1)
        y += len(rows) * 130 + 50

    img.save(OUT / "screenshot_4_settings.png", "PNG")


if __name__ == "__main__":
    make_feature_graphic()
    make_app_icon()
    screenshot_chat_list()
    screenshot_message_thread()
    screenshot_login()
    screenshot_settings()
    print("Generated:")
    for p in sorted(OUT.glob("*.png")):
        print(f"  {p.name}  ({p.stat().st_size // 1024} KB)")
