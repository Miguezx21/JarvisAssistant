"""
generate_icons.py — Genera todos los iconos necesarios para Tauri.
Ejecutar: python generate_icons.py
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).parent / "frontend" / "src-tauri" / "icons"
OUT.mkdir(parents=True, exist_ok=True)


def make_icon(size: int) -> Image.Image:
    img = Image.new("RGBA", (size, size), (5, 10, 15, 255))
    d = ImageDraw.Draw(img)

    # Anillo exterior
    margin = max(2, size // 12)
    ring_w = max(1, size // 20)
    d.ellipse(
        [margin, margin, size - margin, size - margin],
        outline=(0, 229, 204, 230),
        width=ring_w,
    )

    # Relleno interior translúcido
    inner = size // 4
    d.ellipse(
        [inner, inner, size - inner, size - inner],
        fill=(0, 229, 204, 35),
    )

    # Letra "J" centrada (solo si el icono es suficientemente grande)
    if size >= 32:
        font_size = max(8, size // 3)
        try:
            font = ImageFont.truetype("C:/Windows/Fonts/courbd.ttf", font_size)
        except OSError:
            font = ImageFont.load_default()

        bbox = d.textbbox((0, 0), "J", font=font)
        tx = (size - (bbox[2] - bbox[0])) // 2 - bbox[0]
        ty = (size - (bbox[3] - bbox[1])) // 2 - bbox[1]
        d.text((tx, ty), "J", fill=(0, 229, 204, 255), font=font)

    return img


def main():
    # PNGs requeridos por tauri.conf.json
    specs = {
        "32x32.png":      32,
        "128x128.png":    128,
        "128x128@2x.png": 256,   # doble resolución
    }
    for name, px in specs.items():
        img = make_icon(px)
        img.save(OUT / name)
        print(f"  OK {name} ({px}x{px})")

    # icon.ico (multi-resolución: 16, 32, 48, 64, 128, 256)
    ico_sizes = [(s, s) for s in (16, 32, 48, 64, 128, 256)]
    frames = [make_icon(s).convert("RGBA") for s, _ in ico_sizes]
    frames[0].save(
        OUT / "icon.ico",
        format="ICO",
        sizes=ico_sizes,
        append_images=frames[1:],
    )
    print("  OK icon.ico (multi-size)")

    # icon.icns — solo necesario en macOS; en Windows se puede dejar vacío
    # Tauri lo busca pero no falla si no existe en Windows; igual lo generamos
    frames_icns = [make_icon(s) for s in (16, 32, 128, 256, 512, 1024)]
    frames_icns[0].save(
        OUT / "icon.icns",
        format="ICNS",
        append_images=frames_icns[1:],
    )
    print("  OK icon.icns")

    print(f"\nIconos generados en: {OUT}")


if __name__ == "__main__":
    main()
