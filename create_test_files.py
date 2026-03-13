"""
创建测试文件的脚本
生成多种类型的测试文件，包括重复文件
"""

import os
from pathlib import Path

# 测试文件夹路径
TEST_BASE = r"c:\Users\FlyBok\WorkBuddy\20260313102940\test_folder"

def create_test_files():
    """创建各种测试文件"""

    # 测试数据
    test_contents = {
        "text1.txt": "这是一个测试文件\n" * 100,
        "text2.txt": "这是另一个测试文件\n" * 50,
        "document.txt": "这是一份重要文档\n内容很丰富\n" * 30,
        "data.txt": "1,2,3,4,5\n6,7,8,9,10\n" * 20,
        "config.txt": "[settings]\nkey=value\nenabled=true\n",
    }

    # 在根目录创建文件
    root_files = [
        ("text1.txt", test_contents["text1.txt"]),
        ("text1_copy.txt", test_contents["text1.txt"]),  # text1的重复
        ("text1_backup.txt", test_contents["text1.txt"]),  # text1的重复
        ("document.txt", test_contents["document.txt"]),
        ("document_dup.txt", test_contents["document.txt"]),  # document的重复
        ("unique.txt", "这是唯一的文件\n没有重复\n"),
    ]

    for filename, content in root_files:
        filepath = os.path.join(TEST_BASE, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"创建: {filepath}")

    # 在 subfolder1 创建文件
    sub1_files = [
        ("text2.txt", test_contents["text2.txt"]),
        ("text2_v2.txt", test_contents["text2.txt"]),  # text2的重复
        ("data.txt", test_contents["data.txt"]),
        ("data_backup.txt", test_contents["data.txt"]),  # data的重复
        ("sub_unique1.txt", "子文件夹1的唯一文件\n"),
    ]

    for filename, content in sub1_files:
        filepath = os.path.join(TEST_BASE, "subfolder1", filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"创建: {filepath}")

    # 在 subfolder2 创建文件（包含跨文件夹重复）
    sub2_files = [
        ("text1.txt", test_contents["text1.txt"]),  # 与根目录重复
        ("document.txt", test_contents["document.txt"]),  # 与根目录重复
        ("config.txt", test_contents["config.txt"]),
        ("config_backup.txt", test_contents["config.txt"]),  # config的重复
        ("sub_unique2.txt", "子文件夹2的唯一文件\n"),
    ]

    for filename, content in sub2_files:
        filepath = os.path.join(TEST_BASE, "subfolder2", filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"创建: {filepath}")

    # 创建一些大文件测试（相同内容）
    large_content = "这是大文件的内容\n" * 10000
    for i in range(3):
        filepath = os.path.join(TEST_BASE, f"large_file_{i}.txt")
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(large_content)
        print(f"创建: {filepath}")

    print("\n[OK] 测试文件创建完成!")
    print(f"测试文件夹: {TEST_BASE}")
    print("\n预期结果：")
    print("- 重复组1: text1 相关文件 (3个)")
    print("- 重复组2: document 相关文件 (3个)")
    print("- 重复组3: text2 相关文件 (2个)")
    print("- 重复组4: data 相关文件 (2个)")
    print("- 重复组5: config 相关文件 (2个)")
    print("- 重复组6: large_file 相关文件 (3个)")
    print("- 唯一文件: 3个")
    print(f"\n总重复组数: 6")
    print(f"总重复文件数: 15")
    print(f"唯一文件数: 3")

if __name__ == "__main__":
    create_test_files()
