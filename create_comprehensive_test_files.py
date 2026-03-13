"""
创建全面的测试文件脚本
生成视频、图片、办公文件等多种类型的测试文件，包括重复文件
"""

import os
from pathlib import Path

# 测试文件夹路径
TEST_BASE = r"c:\Users\FlyBok\WorkBuddy\20260313102940\test_folder_comprehensive"

def create_test_folders():
    """创建测试文件夹结构"""
    folders = [
        TEST_BASE,
        os.path.join(TEST_BASE, "videos"),
        os.path.join(TEST_BASE, "images"),
        os.path.join(TEST_BASE, "office"),
        os.path.join(TEST_BASE, "mixed"),
    ]

    for folder in folders:
        os.makedirs(folder, exist_ok=True)
        print(f"创建文件夹: {folder}")

def create_video_files():
    """创建视频文件（模拟）"""
    print("\n创建视频文件...")

    # 视频文件内容（模拟视频文件头）
    video_content = b"\x00\x00\x00\x20\x66\x74\x79\x70\x6d\x70\x34\x32" + b"\x00" * 1000

    # 重复组1: video1 相关
    video_files = [
        ("videos/video1.mp4", video_content),
        ("videos/video1_copy.mp4", video_content),
        ("videos/video1_backup.mp4", video_content),
    ]

    # 重复组2: video2 相关
    video_content2 = b"\x00\x00\x00\x20\x66\x74\x79\x70\x61\x76\x69\x31" + b"\x00" * 800
    video_files.extend([
        ("videos/video2.avi", video_content2),
        ("videos/video2_dup.avi", video_content2),
    ])

    # 唯一视频文件
    video_unique_content = b"\x00\x00\x00\x20\x66\x74\x79\x70\x77\x65\x62\x6d" + b"\x00" * 600
    video_files.append(("videos/unique_video.mov", video_unique_content))

    for filename, content in video_files:
        filepath = os.path.join(TEST_BASE, filename)
        with open(filepath, 'wb') as f:
            f.write(content)
        print(f"  创建: {filename}")

def create_image_files():
    """创建图片文件（模拟）"""
    print("\n创建图片文件...")

    # PNG文件头模拟
    png_header = b"\x89PNG\r\n\x1a\n" + b"\x00" * 100

    # 重复组3: image1 相关
    image_files = [
        ("images/image1.png", png_header),
        ("images/image1_copy.png", png_header),
        ("images/image1_backup.png", png_header),
    ]

    # 重复组4: image2 相关
    jpg_header = b"\xff\xd8\xff\xe0\x00\x10JFIF" + b"\x00" * 80
    image_files.extend([
        ("images/image2.jpg", jpg_header),
        ("images/image2_dup.jpg", jpg_header),
    ])

    # 唯一图片文件
    gif_header = b"GIF89a" + b"\x00" * 60
    image_files.append(("images/unique_image.gif", gif_header))

    for filename, content in image_files:
        filepath = os.path.join(TEST_BASE, filename)
        with open(filepath, 'wb') as f:
            f.write(content)
        print(f"  创建: {filename}")

def create_office_files():
    """创建办公文件"""
    print("\n创建办公文件...")

    # 文档内容
    doc_contents = {
        "word_doc": "这是一个Word文档\n包含重要信息\n" * 50,
        "excel_data": "姓名,年龄,城市\n张三,25,北京\n李四,30,上海\n" * 30,
        "presentation": "幻灯片1\n标题\n内容\n" * 40,
        "pdf_text": "PDF文档内容\n第1页\n第2页\n第3页\n" * 35,
    }

    # 重复组5: word 文档
    office_files = [
        ("office/document.doc", doc_contents["word_doc"]),
        ("office/document_copy.doc", doc_contents["word_doc"]),
    ]

    # 重复组6: excel 数据
    office_files.extend([
        ("office/data.xlsx", doc_contents["excel_data"]),
        ("office/data_backup.xlsx", doc_contents["excel_data"]),
        ("office/data_old.xlsx", doc_contents["excel_data"]),
    ])

    # 重复组7: 演示文稿
    office_files.extend([
        ("office/presentation.ppt", doc_contents["presentation"]),
        ("office/presentation.pptx", doc_contents["presentation"]),
    ])

    # 重复组8: PDF 文档
    office_files.extend([
        ("office/report.pdf", doc_contents["pdf_text"]),
        ("office/report_copy.pdf", doc_contents["pdf_text"]),
    ])

    # 唯一办公文件
    office_files.append(("office/unique_document.txt", "这是唯一的文档\n没有重复\n"))

    for filename, content in office_files:
        filepath = os.path.join(TEST_BASE, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"  创建: {filename}")

def create_mixed_files():
    """创建混合类型的重复文件（跨类型）"""
    print("\n创建混合类型文件...")

    # 创建一些在不同文件夹中的重复文件
    shared_content = "共享内容\n在不同文件夹中重复\n" * 100

    mixed_files = [
        ("mixed/shared1.txt", shared_content),
        ("mixed/shared1_copy.txt", shared_content),
        ("videos/text_in_video_folder.txt", shared_content),  # 跨文件夹重复
        ("images/text_in_image_folder.txt", shared_content),  # 跨文件夹重复
    ]

    for filename, content in mixed_files:
        filepath = os.path.join(TEST_BASE, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"  创建: {filename}")

def create_large_files():
    """创建大文件用于性能测试"""
    print("\n创建大文件用于性能测试...")

    large_content = "大文件内容\n" * 100000  # 约2MB

    # 重复组9: 大文件
    for i in range(4):
        filepath = os.path.join(TEST_BASE, f"large_file_{i}.txt")
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(large_content)
        print(f"  创建: large_file_{i}.txt")

def print_summary():
    """打印测试总结"""
    print("\n" + "="*60)
    print("[OK] 全面测试文件创建完成!")
    print("="*60)
    print(f"测试文件夹: {TEST_BASE}")
    print("\n文件类型分布:")
    print("- 视频文件: 6个 (3个重复组)")
    print("- 图片文件: 6个 (2个重复组)")
    print("- 办公文件: 9个 (4个重复组)")
    print("- 混合文件: 4个 (1个重复组)")
    print("- 大文件: 4个 (1个重复组)")
    print("\n预期扫描结果:")
    print("- 重复组总数: 11组")
    print("- 重复文件总数: 29个")
    print("- 唯一文件数: 2个")
    print("\n测试建议:")
    print("1. 测试 '视频' 复选框: 应该找到3个重复组")
    print("2. 测试 '图片' 复选框: 应该找到2个重复组")
    print("3. 测试 '办公文件' 复选框: 应该找到4个重复组")
    print("4. 测试 '所有文件' 复选框: 应该找到所有11个重复组")
    print("5. 测试多选: 可以同时选择视频、图片、办公文件")
    print("="*60)

def main():
    """主函数"""
    print("开始创建全面的测试文件...")
    print("="*60)

    create_test_folders()
    create_video_files()
    create_image_files()
    create_office_files()
    create_mixed_files()
    create_large_files()
    print_summary()

if __name__ == "__main__":
    main()
