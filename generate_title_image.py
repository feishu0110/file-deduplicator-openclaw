"""
生成醒目的标题图
适合文章顶部使用
"""

from PIL import Image, ImageDraw, ImageFont
import os

# 创建画布
width, height = 1080, 192
image = Image.new('RGB', (width, height), color='#1a1a2e')
draw = ImageDraw.Draw(image)

# 尝试使用系统字体
def get_font(size, bold=False):
    """获取字体，优先使用微软雅黑"""
    font_paths = [
        'C:\\Windows\\Fonts\\msyh.ttc',
        'C:\\Windows\\Fonts\\msyhbd.ttc',
        'C:\\Windows\\Fonts\\simhei.ttf',
    ]

    if bold:
        font_paths = [
            'C:\\Windows\\Fonts\\msyhbd.ttc',
            'C:\\Windows\\Fonts\\simhei.ttf',
        ]

    for font_path in font_paths:
        if os.path.exists(font_path):
            try:
                return ImageFont.truetype(font_path, size)
            except:
                continue

    return ImageFont.load_default()

# 绘制背景渐变
for y in range(height):
    r = int(26 + (60 - 26) * y / height)
    g = int(26 + (44 - 26) * y / height)
    b = int(46 + (91 - 46) * y / height)
    draw.line([(0, y), (width, y)], fill=(r, g, b))

# 绘制装饰线条
draw.line([(40, 96), (width-40, 96)], fill='#4a4a6a', width=2)

# 主标题
font_title = get_font(48, bold=True)
title_text = "OpenClaw vs Cursor"
draw.text((width//2, 60), title_text, fill='#ffffff', font=font_title, anchor='mm')

# 副标题
font_subtitle = get_font(32, bold=True)
subtitle_text = "效率提升40倍！15分钟 vs 1天"
draw.text((width//2, 140), subtitle_text, fill='#ffd700', font=font_subtitle, anchor='mm')

# OpenClaw标签
font_label = get_font(24)
draw.text((width//2 + 200, 140), " 🦞", fill='#e53e3e', font=font_label, anchor='mm')

# 保存图片
output_path = r'c:\Users\FlyBok\WorkBuddy\20260313102940\文章标题图.png'
image.save(output_path, 'PNG', quality=100)

print(f"标题图已生成: {output_path}")
print("图片尺寸: 1080x192（适合文章顶部使用）")
