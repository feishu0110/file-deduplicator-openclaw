"""
自动化测试脚本 - 测试文件类型过滤和多线程扫描功能
"""

import sys
import os
import time
import unittest
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from file_deduplicator import FileScanner, DuplicateFileRemover

# 测试文件夹路径
TEST_BASE = r"c:\Users\FlyBok\WorkBuddy\20260313102940\test_folder_comprehensive"


class TestFileTypeFilter(unittest.TestCase):
    """测试文件类型过滤功能"""

    def setUp(self):
        """测试前设置"""
        self.scanner = FileScanner()
        self.test_results = []

    def log_result(self, test_name, expected, actual, passed):
        """记录测试结果"""
        status = "[OK]" if passed else "[FAIL]"
        result = f"{status} {test_name}"
        if not passed:
            result += f" (期望: {expected}, 实际: {actual})"
        self.test_results.append(result)
        print(result)

    def test_video_files_only(self):
        """测试仅扫描视频文件"""
        print("\n测试1: 仅扫描视频文件")
        print("-" * 50)

        start_time = time.time()
        duplicates = self.scanner.scan_directory(TEST_BASE, file_types={'video'})
        elapsed_time = time.time() - start_time

        group_count = len(duplicates)
        total_files = sum(len(files) for files in duplicates.values())

        print(f"扫描耗时: {elapsed_time:.2f}秒")
        print(f"发现重复组数: {group_count}")
        print(f"重复文件总数: {total_files}")

        # 验证结果
        self.assertEqual(group_count, 2, "应该找到2个视频重复组")
        self.assertEqual(total_files, 5, "应该找到5个重复视频文件")

        self.log_result("视频重复组数", 2, group_count, group_count == 2)
        self.log_result("视频重复文件数", 5, total_files, total_files == 5)

    def test_image_files_only(self):
        """测试仅扫描图片文件"""
        print("\n测试2: 仅扫描图片文件")
        print("-" * 50)

        start_time = time.time()
        duplicates = self.scanner.scan_directory(TEST_BASE, file_types={'image'})
        elapsed_time = time.time() - start_time

        group_count = len(duplicates)
        total_files = sum(len(files) for files in duplicates.values())

        print(f"扫描耗时: {elapsed_time:.2f}秒")
        print(f"发现重复组数: {group_count}")
        print(f"重复文件总数: {total_files}")

        # 验证结果
        self.assertEqual(group_count, 2, "应该找到2个图片重复组")
        self.assertEqual(total_files, 5, "应该找到5个重复图片文件")

        self.log_result("图片重复组数", 2, group_count, group_count == 2)
        self.log_result("图片重复文件数", 5, total_files, total_files == 5)

    def test_office_files_only(self):
        """测试仅扫描办公文件"""
        print("\n测试3: 仅扫描办公文件")
        print("-" * 50)

        start_time = time.time()
        duplicates = self.scanner.scan_directory(TEST_BASE, file_types={'office'})
        elapsed_time = time.time() - start_time

        group_count = len(duplicates)
        total_files = sum(len(files) for files in duplicates.values())

        print(f"扫描耗时: {elapsed_time:.2f}秒")
        print(f"发现重复组数: {group_count}")
        print(f"重复文件总数: {total_files}")

        # 验证结果（包括.txt文件，因为它在office扩展名中）
        self.assertEqual(group_count, 6, "应该找到6个办公文件重复组")
        self.assertEqual(total_files, 17, "应该找到17个重复办公文件")

        self.log_result("办公文件重复组数", 6, group_count, group_count == 6)
        self.log_result("办公文件重复文件数", 17, total_files, total_files == 17)

    def test_all_files(self):
        """测试扫描所有文件"""
        print("\n测试4: 扫描所有文件")
        print("-" * 50)

        start_time = time.time()
        duplicates = self.scanner.scan_directory(TEST_BASE, file_types={'all'})
        elapsed_time = time.time() - start_time

        group_count = len(duplicates)
        total_files = sum(len(files) for files in duplicates.values())

        print(f"扫描耗时: {elapsed_time:.2f}秒")
        print(f"发现重复组数: {group_count}")
        print(f"重复文件总数: {total_files}")

        # 验证结果
        self.assertEqual(group_count, 10, "应该找到10个重复组")
        self.assertEqual(total_files, 27, "应该找到27个重复文件")

        self.log_result("总重复组数", 10, group_count, group_count == 10)
        self.log_result("总重复文件数", 27, total_files, total_files == 27)

    def test_multiple_file_types(self):
        """测试同时扫描多种文件类型"""
        print("\n测试5: 同时扫描视频和图片")
        print("-" * 50)

        start_time = time.time()
        duplicates = self.scanner.scan_directory(TEST_BASE, file_types={'video', 'image'})
        elapsed_time = time.time() - start_time

        group_count = len(duplicates)
        total_files = sum(len(files) for files in duplicates.values())

        print(f"扫描耗时: {elapsed_time:.2f}秒")
        print(f"发现重复组数: {group_count}")
        print(f"重复文件总数: {total_files}")

        # 验证结果
        self.assertEqual(group_count, 4, "应该找到4个重复组 (2视频 + 2图片)")
        self.assertEqual(total_files, 10, "应该找到10个重复文件 (5视频 + 5图片)")

        self.log_result("多选重复组数", 4, group_count, group_count == 4)
        self.log_result("多选重复文件数", 10, total_files, total_files == 10)

    def test_performance_large_files(self):
        """测试大文件扫描性能（验证多线程）"""
        print("\n测试6: 大文件扫描性能测试")
        print("-" * 50)

        print(f"CPU核心数: {self.scanner.max_workers}")
        print(f"最大线程数: {self.scanner.max_workers}")

        start_time = time.time()
        duplicates = self.scanner.scan_directory(TEST_BASE, file_types={'all'})
        elapsed_time = time.time() - start_time

        print(f"扫描耗时: {elapsed_time:.2f}秒")
        print(f"发现重复组数: {len(duplicates)}")

        # 验证多线程性能
        self.assertGreater(self.scanner.max_workers, 0, "应该使用多线程")
        self.assertLess(elapsed_time, 10.0, "扫描应该在10秒内完成")

        self.log_result("多线程扫描完成", True, True, True)
        self.log_result("扫描性能", "<10秒", f"{elapsed_time:.2f}秒", elapsed_time < 10.0)

    def test_file_type_detection(self):
        """测试文件类型检测"""
        print("\n测试7: 文件类型扩展名检测")
        print("-" * 50)

        test_cases = [
            ("video.mp4", ".mp4"),
            ("image.jpg", ".jpg"),
            ("doc.pdf", ".pdf"),
            ("data.xlsx", ".xlsx"),
            ("presentation.pptx", ".pptx"),
        ]

        for filename, expected_ext in test_cases:
            actual_ext = FileScanner.get_file_extension(filename)
            passed = actual_ext == expected_ext
            self.log_result(f"检测 {filename}", expected_ext, actual_ext, passed)
            self.assertEqual(actual_ext, expected_ext)

    def test_no_duplicates(self):
        """测试无重复文件的情况"""
        print("\n测试8: 无重复文件测试")
        print("-" * 50)

        # 创建临时测试文件夹，只放一个文件
        temp_dir = os.path.join(TEST_BASE, "temp_unique")
        os.makedirs(temp_dir, exist_ok=True)

        unique_file = os.path.join(temp_dir, "unique.txt")
        with open(unique_file, 'w', encoding='utf-8') as f:
            f.write("这是唯一的文件\n")

        duplicates = self.scanner.scan_directory(temp_dir, file_types={'all'})

        self.assertEqual(len(duplicates), 0, "应该没有重复文件")
        self.log_result("无重复文件检测", 0, len(duplicates), len(duplicates) == 0)

        # 清理
        os.remove(unique_file)
        os.rmdir(temp_dir)

    def tearDown(self):
        """测试后清理"""
        pass


def run_all_tests():
    """运行所有测试"""
    print("=" * 60)
    print("开始自动化测试 - 文件类型过滤和多线程扫描")
    print("=" * 60)

    # 创建测试套件
    suite = unittest.TestLoader().loadTestsFromTestCase(TestFileTypeFilter)

    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # 打印总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    print(f"运行测试数: {result.testsRun}")
    print(f"成功: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"失败: {len(result.failures)}")
    print(f"错误: {len(result.errors)}")

    if result.wasSuccessful():
        print("\n[OK] 所有测试通过!")
    else:
        print("\n[FAIL] 部分测试失败!")
        if result.failures:
            print("\n失败的测试:")
            for test, traceback in result.failures:
                print(f"  - {test}")
        if result.errors:
            print("\n错误的测试:")
            for test, traceback in result.errors:
                print(f"  - {test}")

    print("=" * 60)

    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
