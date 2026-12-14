"""Генерация простой иконки FlowSort."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

def create_icon():
    size = 256
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Круглый градиентный фон
    for i in range(size // 2, 0, -1):
        ratio = i / (size // 2)
        r = int(30 + (100 - 30) * (1 - ratio))
        g = int(100 + (180 - 100) * (1 - ratio))
        b = int(200 + (255 - 200) * (1 - ratio))
        draw.ellipse(
            [size // 2 - i, size // 2 - i, size // 2 + i, size // 2 + i],
            fill=(r, g, b, 255)
        )

    # Буква "F"
    try:
        font = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSans-Bold.ttf", 140)
    except:
        font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), "F", font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(
        ((size - tw) // 2 - bbox[0], (size - th) // 2 - bbox[1] - 10),
        "F", fill="white", font=font
    )

    out_dir = Path("assets")
    out_dir.mkdir(exist_ok=True)
    img.save(out_dir / "icon.png")
    # Для Windows — конвертируем в ICO
    img.save(out_dir / "icon.ico", format="ICO", sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
    print("✓ Иконки созданы: assets/icon.png, assets/icon.ico")

if __name__ == "__main__":
    create_icon()
