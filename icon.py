from PIL import Image, ImageDraw

img = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)

# 蓝色圆角背景
draw.rounded_rectangle(
    (12, 12, 244, 244),
    radius=48,
    fill="#4169D5"
)

# 白色文件
draw.rounded_rectangle(
    (65, 45, 166, 190),
    radius=12,
    fill="white"
)

# 文件横线
draw.line((88, 85, 143, 85), fill="#4169D5", width=8)
draw.line((88, 112, 143, 112), fill="#4169D5", width=8)
draw.line((88, 139, 125, 139), fill="#4169D5", width=8)

# 放大镜
draw.ellipse(
    (125, 120, 207, 202),
    outline="white",
    width=13
)
draw.line(
    (190, 188, 222, 220),
    fill="white",
    width=15
)

# 保存 ICO
img.save(
    "app.ico",
    format="ICO",
    sizes=[(16, 16), (32, 32), (48, 48),
           (64, 64), (128, 128), (256, 256)]
)

print("图标生成成功！")