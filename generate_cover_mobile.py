"""
生成移动端公众号封面图片
适合手机查看，更简洁
"""

from PIL import Image, ImageDraw, ImageFont
import os

# 创建画布（更适合手机的比例）
width, height = 900, 383
image = Image.new('RGB', (width, height), color='#1a1a2e')
draw = ImageDraw.Draw(image)

# 尝试使用系统字体
def get_font(size, bold=False):
    """获取字体，优先使用微软雅黑"""
    font_paths = [
        'C:\\Windows\\Fonts\\msyh.ttc',  # 微软雅黑
        'C:\\Windows\\Fonts\\msyhbd.ttc',  # 微软雅黑粗体
        'C:\\Windows\\Fonts\\simhei.ttf',  # 黑体
        'C:\\Windows\\Fonts\\arial.ttf',  # Arial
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

# 绘制分隔线（中间VS）
draw.line([(width//2, 40), (width//2, height-40)], fill='#4a4a6a', width=3)

# 左侧：Cursor区域
draw.rectangle([25, 40, width//2 - 25, height-40], outline='#3b82f6', width=3)

# Cursor标题
font_title = get_font(32, bold=True)
draw.text((width//4 - 70, 65), 'Cursor', fill='#3b82f6', font=font_title, anchor='mm')

# Cursor特点（精简）
font_text = get_font(16)
cursor_features = [
    '⚡ AI辅助IDE',
    '⏰ 耗时：1天',
    '❌ 需要反复调试'
]

y_pos = 100
for feature in cursor_features:
    draw.text((width//4, y_pos), feature, fill='#a0aec0', font=font_text, anchor='mm')
    y_pos += 35

# 右侧：OpenClaw区域
draw.rectangle([width//2 + 25, 40, width - 25, height-40], outline='#e53e3e', width=3)

# OpenClaw标题
draw.text((3*width//4 + 70, 65), 'OpenClaw 🦞', fill='#e53e3e', font=font_title, anchor='mm')

# OpenClaw特点（精简）
openclaw_features = [
    '🦞 腾讯云自研',
    '⏰ 耗时：15分钟',
    '✅ 开箱即用'
]

y_pos = 100
for feature in openclaw_features:
    draw.text((3*width//4, y_pos), feature, fill='#a0aec0', font=font_text, anchor='mm')
    y_pos += 35

# 中间VS
font_vs = get_font(50, bold=True)
draw.text((width//2, height//2 - 20), 'VS', fill='#ffd700', font=font_vs, anchor='mm')

# 底部对比
draw.line([(40, height-70), (width-40, height-70)], fill='#4a4a6a', width=2)
font_bottom = get_font(24, bold=True)
draw.text((width//2, height-35), '效率提升40倍！', fill='#ffd700', font=font_bottom, anchor='mm')

# 保存图片
output_path = r'c:\Users\FlyBok\WorkBuddy\20260313102940\公众号封面_手机版.png'
image.save(output_path, 'PNG', quality=100)

print(f"手机版封面图片已生成: {output_path}")
print("图片尺寸: 900x383（适合手机查看）")
