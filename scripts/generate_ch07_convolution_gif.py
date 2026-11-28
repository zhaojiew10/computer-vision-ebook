"""Generate the animated 5x5 -> 3x3 convolution diagram for Chapter 7.

Run from the repository root:
    .venv/Scripts/python.exe scripts/generate_ch07_convolution_gif.py

The generated GIF is a documentation asset; Pillow is only needed to regenerate it.
"""

from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "resources" / "animations" / "ch07-convolution.gif"

WIDTH, HEIGHT = 1200, 750
X = [
    [0, 0, 1, 1, 1],
    [0, 0, 1, 1, 1],
    [0, 1, 1, 1, 0],
    [0, 1, 1, 0, 0],
    [0, 0, 0, 0, 0],
]
K = [[1, 0, -1], [1, 0, -1], [1, 0, -1]]
BIAS = 0.5
POSITIONS = [(i, j) for i in range(3) for j in range(3)]
Y = [
    [
        sum(X[i + u][j + v] * K[u][v] for u in range(3) for v in range(3)) + BIAS
        for j in range(3)
    ]
    for i in range(3)
]

COLORS = {
    "background": "#f8fafc",
    "panel": "#ffffff",
    "border": "#cbd5e1",
    "text": "#0f172a",
    "muted": "#475569",
    "light": "#64748b",
    "blue": "#2563eb",
    "blue_dark": "#1d4ed8",
    "blue_light": "#eff6ff",
    "blue_mid": "#dbeafe",
    "purple": "#7c3aed",
    "purple_light": "#f5f3ff",
    "purple_mid": "#ede9fe",
    "orange": "#c2410c",
    "orange_light": "#fff7ed",
    "orange_mid": "#ffedd5",
    "teal": "#0f766e",
    "teal_light": "#f0fdfa",
    "teal_mid": "#ccfbf1",
}


@lru_cache(maxsize=None)
def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    """Use a CJK-capable font so all labels render in the GIF itself."""
    if Path("C:/Windows/Fonts").is_dir():
        candidates = [
            Path("C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc"),
            Path("C:/Windows/Fonts/simhei.ttf"),
        ]
    else:
        candidates = [
            Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc" if bold else "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
            Path("/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"),
        ]
    for candidate in candidates:
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size=size)
    return ImageFont.load_default(size=size)


def text(draw: ImageDraw.ImageDraw, xy, value, size=18, fill=None, bold=False, anchor="lt"):
    draw.text(
        xy,
        str(value),
        font=font(size, bold),
        fill=fill or COLORS["text"],
        anchor=anchor,
    )


def panel(draw: ImageDraw.ImageDraw, box, title, subtitle, color):
    draw.rounded_rectangle(box, radius=16, fill=COLORS["panel"], outline=COLORS["border"], width=2)
    cx = (box[0] + box[2]) // 2
    text(draw, (cx, 151), title, 21, color, True, "mm")
    text(draw, (cx, 185), subtitle, 16, COLORS["light"], anchor="mm")


def fmt(value) -> str:
    if float(value).is_integer():
        return str(int(value))
    return f"{value:.1f}"


def signed_expression(values) -> str:
    result = fmt(values[0])
    for value in values[1:]:
        result += (" + " if value >= 0 else " - ") + fmt(abs(value))
    return result.replace("-", "−")


def draw_input(draw: ImageDraw.ImageDraw, current, final=False):
    panel(draw, (30, 118, 360, 538), "① 完整输入 X：5×5", "蓝框为当前 3×3 局部窗口", COLORS["blue_dark"])
    cell = 50
    x0, y0 = 65, 216
    ci, cj = current
    for i in range(5):
        for j in range(5):
            active = ci <= i < ci + 3 and cj <= j < cj + 3
            fill = COLORS["blue_light"] if active else COLORS["background"]
            if active and j == cj + 2:
                fill = COLORS["blue_mid"]
            box = (x0 + j * cell, y0 + i * cell, x0 + (j + 1) * cell, y0 + (i + 1) * cell)
            draw.rectangle(box, fill=fill, outline=COLORS["border"], width=1)
            text(draw, ((box[0] + box[2]) // 2, (box[1] + box[3]) // 2), X[i][j], 21, anchor="mm")
    draw.rectangle(
        (x0 + cj * cell, y0 + ci * cell, x0 + (cj + 3) * cell, y0 + (ci + 3) * cell),
        outline=COLORS["blue"],
        width=4,
    )
    note = "9 个窗口已全部遍历" if final else f"当前窗口左上角：({ci}, {cj})"
    text(draw, (195, 492), note, 16, COLORS["muted"], anchor="mm")
    text(draw, (195, 520), "按从左到右、从上到下滑动", 16, COLORS["muted"], anchor="mm")


def draw_kernel(draw: ImageDraw.ImageDraw):
    panel(draw, (390, 118, 590, 538), "② 卷积核 K", "与蓝框逐项对齐", COLORS["purple"])
    cell = 54
    x0, y0 = 409, 260
    for i in range(3):
        for j in range(3):
            box = (x0 + j * cell, y0 + i * cell, x0 + (j + 1) * cell, y0 + (i + 1) * cell)
            fill = COLORS["purple_mid"] if j == 2 else COLORS["purple_light"]
            draw.rectangle(box, fill=fill, outline=COLORS["border"], width=1)
            value = fmt(K[i][j]).replace("-", "−")
            text(draw, ((box[0] + box[2]) // 2, (box[1] + box[3]) // 2), value, 21, anchor="mm")
    text(draw, (490, 459), "每个输出通道一个偏置", 16, COLORS["muted"], anchor="mm")
    text(draw, (490, 491), "本例 b = 0.5", 18, COLORS["purple"], True, "mm")
    text(draw, (490, 520), "滑动时复用同一组权重", 16, COLORS["muted"], anchor="mm")


def draw_products(draw: ImageDraw.ImageDraw, current, products, product_sum):
    ci, cj = current
    panel(draw, (640, 118, 870, 538), "③ 当前窗口乘积", f"窗口 ({ci}, {cj}) ⊙ K", COLORS["orange"])
    cell = 54
    x0, y0 = 674, 260
    for i in range(3):
        for j in range(3):
            box = (x0 + j * cell, y0 + i * cell, x0 + (j + 1) * cell, y0 + (i + 1) * cell)
            fill = COLORS["orange_mid"] if products[i][j] else COLORS["orange_light"]
            draw.rectangle(box, fill=fill, outline=COLORS["border"], width=1)
            value = fmt(products[i][j]).replace("-", "−")
            color = COLORS["orange"] if products[i][j] else COLORS["text"]
            text(draw, ((box[0] + box[2]) // 2, (box[1] + box[3]) // 2), value, 21, color, anchor="mm")
    text(draw, (755, 459), "九个乘积全部相加", 16, COLORS["muted"], anchor="mm")
    text(draw, (755, 491), f"Σ = {fmt(product_sum).replace('-', '−')}", 22, COLORS["orange"], True, "mm")
    text(draw, (755, 520), "再加偏置 0.5", 16, COLORS["muted"], anchor="mm")


def draw_output(draw: ImageDraw.ImageDraw, step: int, final=False):
    panel(draw, (920, 118, 1170, 538), "④ 完整输出 Y：3×3", "每个窗口填入一个位置", COLORS["teal"])
    cell = 60
    x0, y0 = 955, 250
    for index, (i, j) in enumerate(POSITIONS):
        known = index <= step
        current = index == step and not final
        box = (x0 + j * cell, y0 + i * cell, x0 + (j + 1) * cell, y0 + (i + 1) * cell)
        fill = COLORS["teal_mid"] if current else COLORS["teal_light"] if known else COLORS["background"]
        draw.rectangle(box, fill=fill, outline=COLORS["border"], width=1)
        if known:
            value = fmt(Y[i][j]).replace("-", "−")
            text(draw, ((box[0] + box[2]) // 2, (box[1] + box[3]) // 2), value, 19, COLORS["teal"] if current else COLORS["text"], current, "mm")
        else:
            text(draw, ((box[0] + box[2]) // 2, (box[1] + box[3]) // 2), "·", 22, COLORS["border"], anchor="mm")
        if current:
            draw.rectangle(box, outline=COLORS["teal"], width=4)
    i, j = POSITIONS[step]
    label = "完整结果：9 / 9 个位置" if final else f"y({i}, {j}) = {fmt(Y[i][j]).replace('-', '−')} 已写入"
    text(draw, (1045, 461), label, 18, COLORS["teal"], True, "mm")
    text(draw, (1045, 493), "已算位置保留，待算位置留空", 16, COLORS["muted"], anchor="mm")
    text(draw, (1045, 520), "5 − 3 + 1 = 3", 16, COLORS["muted"], anchor="mm")


def make_frame(step: int, final=False) -> Image.Image:
    image = Image.new("RGB", (WIDTH, HEIGHT), COLORS["background"])
    draw = ImageDraw.Draw(image)
    current = POSITIONS[step]
    ci, cj = current
    products = [[X[ci + u][cj + v] * K[u][v] for v in range(3)] for u in range(3)]
    flat_products = [value for row in products for value in row]
    product_sum = sum(flat_products)
    result = product_sum + BIAS
    assert result == Y[ci][cj]

    title = "完整卷积结果：9 个窗口全部计算完成" if final else f"滑动卷积：第 {step + 1} / 9 步"
    subtitle = "所有结果已填入 3×3 输出矩阵" if final else f"窗口左上角 ({ci}, {cj}) → 计算局部乘加 → 写入 y({ci}, {cj})"
    text(draw, (36, 30), title, 32, bold=True)
    text(draw, (36, 72), subtitle, 18, COLORS["muted"])

    draw_input(draw, current, final)
    draw_kernel(draw)
    draw_products(draw, current, products, product_sum)
    draw_output(draw, step, final)

    text(draw, (375, 330), "⊙", 32, COLORS["light"], True, "mm")
    text(draw, (615, 330), "=", 32, COLORS["light"], True, "mm")
    draw.line((879, 330, 902, 330), fill=COLORS["teal"], width=3)
    draw.polygon(((902, 323), (915, 330), (902, 337)), fill=COLORS["teal"])

    draw.rounded_rectangle((30, 562, 1170, 720), radius=14, fill=COLORS["blue_light"], outline="#bfdbfe", width=2)
    expression = signed_expression(flat_products)
    text(draw, (600, 596), f"当前窗口：{expression} = {fmt(product_sum).replace('-', '−')}", 20, COLORS["muted"], anchor="mm")
    equation = f"y({ci}, {cj}) = {fmt(product_sum).replace('-', '−')} + 0.5 = {fmt(result).replace('-', '−')}  →  写入输出第 {ci + 1} 行、第 {cj + 1} 列"
    text(draw, (600, 638), equation, 24, COLORS["blue_dark"], True, "mm")
    footer = "完整输出尺寸：(5 − 3 + 1) × (5 − 3 + 1) = 3 × 3；9 次局部计算共同组成最终结果"
    text(draw, (600, 684), footer, 18, COLORS["muted"], anchor="mm")

    # A compact progress indicator makes the scan order explicit.
    for index in range(9):
        color = COLORS["blue"] if index <= step else COLORS["border"]
        draw.rounded_rectangle((480 + index * 27, 96, 500 + index * 27, 102), radius=3, fill=color)
    return image


def main():
    assert Y == [[-2.5, -1.5, 1.5], [-2.5, 0.5, 2.5], [-1.5, 1.5, 2.5]]
    frames = [make_frame(step) for step in range(9)]
    frames.append(make_frame(8, final=True))

    # Use one shared palette to prevent flicker and keep the asset small.
    palette = frames[-1].quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    indexed = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    indexed[0].save(
        OUTPUT,
        save_all=True,
        append_images=indexed[1:],
        duration=[1300] * 9 + [4000],
        loop=0,
        optimize=True,
        disposal=2,
    )
    print(f"Generated {OUTPUT.relative_to(ROOT)}: {len(frames)} frames, {OUTPUT.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
