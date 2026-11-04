"""生成 exe 图标 icon.ico：和托盘图标（main.make_icon）同款，蓝色圆角底 + 白色「译」。需要 Pillow，只在打包前运行。"""
import os

from PIL import Image, ImageDraw, ImageFont

S = 1024  # 大尺寸画好再缩小，边缘更平滑
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icon.ico")
FONT = r"C:\Windows\Fonts\msyhbd.ttc"  # 微软雅黑粗体


def draw():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([32, 32, S - 32, S - 32], radius=230, fill=(0x1f, 0x6f, 0xeb, 255))
    font = ImageFont.truetype(FONT, 640)
    d.text((S / 2, S / 2), "译", font=font, fill="white", anchor="mm")
    return img


if __name__ == "__main__":
    draw().resize((256, 256), Image.LANCZOS).save(
        OUT, sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    print("saved", OUT)
