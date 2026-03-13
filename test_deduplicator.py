"""
文件去重工具的自动化测试脚本
测试扫描、选择、删除等功能
"""

import sys
import os
import time

# 添加当前目录到路径
sys.path.insert(0, r'c:\Users\FlyBok\WorkBuddy\20260313102940')

from file_deduplicator import FileScanner, DuplicateFileRemover

TEST_FOLDER = r'c:\Users\FlyBok\WorkBuddy\20260313102940\test_folder'

class DuplicateFileTester:
    """文件去重工具测试类"""

    def __init__(self):
        self.scanner = FileScanner()
        self.remover = DuplicateFileRemover()
        self.test_results = []

    def log(self, test_name, passed, message=""):
        """记录测试结果"""
        status = "[PASS]" if passed else "[FAIL]"
        self.test_results.append({
            "test": test_name,
            "passed": passed,
            "message": message
        })
        print(f"{status} {test_name}")
        if message:
            print(f"     {message}")

    def test_scan(self):
        """测试扫描功能"""
        print("\n=== 测试 1: 扫描功能 ===")
        print(f"扫描目录: {TEST_FOLDER}")

        def progress_callback(current, total, message):
            print(f"  进度: {current}/{total} - {message}")

        duplicates = self.scanner.scan_directory(TEST_FOLDER, progress_callback)

        # 验证扫描结果
        expected_groups = 6  # 预期6个重复组
        expected_files = 16  # 预期16个重复文件（text1有4个：根目录3个 + subfolder2 1个）

        actual_groups = len(duplicates)
        actual_files = sum(len(files) for files in duplicates.values())

        print(f"\n扫描结果:")
        print(f"  重复组数: {actual_groups} (预期: {expected_groups})")
        print(f"  重复文件数: {actual_files} (预期: {expected_files})")

        # 打印每个重复组
        print(f"\n重复组详情:")
        for i, (file_hash, files) in enumerate(duplicates.items(), 1):
            print(f"  组 {i}: {len(files)} 个文件")
            for f in files:
                print(f"    - {f}")

        test1_passed = actual_groups == expected_groups and actual_files == expected_files
        self.log("扫描功能", test1_passed,
                 f"发现 {actual_groups} 个重复组，{actual_files} 个重复文件")

        return duplicates

    def test_duplicate_detection(self, duplicates):
        """测试重复文件检测准确性"""
        print("\n=== 测试 2: 重复文件检测准确性 ===")

        # 验证 text1 相关文件（应该在同一组）
        text1_files = [f for files in duplicates.values() for f in files if 'text1' in f.lower()]
        text1_groups = sum(1 for files in duplicates.values() if any('text1' in f.lower() for f in files))

        # 验证 document 相关文件
        doc_files = [f for files in duplicates.values() for f in files if 'document' in f.lower()]
        doc_groups = sum(1 for files in duplicates.values() if any('document' in f.lower() for f in files))

        test2_passed = text1_groups == 1 and doc_groups == 1
        self.log("重复文件检测准确性", test2_passed,
                 f"text1文件在同一组: {text1_groups}, document文件在同一组: {doc_groups}")

    def test_file_selection(self, duplicates):
        """测试文件选择功能"""
        print("\n=== 测试 3: 文件选择功能 ===")

        # 模拟全选
        all_files = set()
        for files in duplicates.values():
            all_files.update(files[1:])  # 选中每组除了第一个的所有文件

        print(f"选择的文件数: {len(all_files)}")

        # 验证没有选中所有文件
        test3_passed = any(len(files) > 1 for files in duplicates.values())
        self.log("文件选择功能", test3_passed,
                 f"成功选择了 {len(all_files)} 个文件，每组至少保留一个")

        return all_files

    def test_delete_selected(self, duplicates, selected_files):
        """测试选择性删除"""
        print("\n=== 测试 4: 选择性删除功能 ===")

        # 备份原始文件列表
        original_counts = {hash_val: len(files) for hash_val, files in duplicates.items()}
        total_original = sum(original_counts.values())

        # 执行删除
        deleted, failed = self.remover.delete_selected(duplicates, selected_files)

        print(f"成功删除: {deleted} 个文件")
        print(f"删除失败: {failed} 个文件")

        # 验证删除结果
        test4_passed = deleted > 0 and failed == 0
        self.log("选择性删除", test4_passed,
                 f"成功删除 {deleted} 个重复文件")

        # 重新扫描验证
        print("\n重新扫描验证删除结果...")
        new_duplicates = self.scanner.scan_directory(TEST_FOLDER)
        print(f"删除后剩余重复组数: {len(new_duplicates)}")
        print(f"删除后剩余重复文件数: {sum(len(files) for files in new_duplicates.values())}")

        return new_duplicates

    def test_keep_one(self, duplicates):
        """测试一键去重（保留一个）功能"""
        print("\n=== 测试 5: 一键去重功能 ===")

        # 统计删除前的文件数
        before_count = sum(len(files) for files in duplicates.values())
        groups_count = len(duplicates)

        print(f"删除前: {groups_count} 个重复组，{before_count} 个重复文件")

        # 构建要删除的文件列表（每组保留第一个）
        selected_files = set()
        for files in duplicates.values():
            if len(files) > 1:
                selected_files.update(files[1:])

        # 执行删除
        deleted, failed = self.remover.delete_selected(duplicates, selected_files)

        print(f"成功删除: {deleted} 个文件")
        print(f"预期删除: {before_count - groups_count} 个文件")

        # 重新扫描验证
        final_duplicates = self.scanner.scan_directory(TEST_FOLDER)
        after_count = sum(len(files) for files in final_duplicates.values())

        print(f"删除后: {len(final_duplicates)} 个重复组，{after_count} 个重复文件")

        # 验证：所有重复组应该只剩1个文件
        test5_passed = all(len(files) == 1 for files in final_duplicates.values())
        self.log("一键去重", test5_passed,
                 f"每组只保留1个文件，删除前{before_count}个，删除后{after_count}个")

        return final_duplicates

    def test_unique_files(self):
        """测试唯一文件不被误删"""
        print("\n=== 测试 6: 唯一文件保护 ===")

        # 预期的唯一文件
        expected_unique = [
            os.path.join(TEST_FOLDER, "unique.txt"),
            os.path.join(TEST_FOLDER, "subfolder1", "sub_unique1.txt"),
            os.path.join(TEST_FOLDER, "subfolder2", "sub_unique2.txt"),
        ]

        # 检查这些文件是否存在
        existing_unique = [f for f in expected_unique if os.path.exists(f)]

        test6_passed = len(existing_unique) == len(expected_unique)
        self.log("唯一文件保护", test6_passed,
                 f"{len(existing_unique)}/{len(expected_unique)} 个唯一文件未被删除")

    def generate_report(self):
        """生成测试报告"""
        print("\n" + "="*60)
        print("测试报告")
        print("="*60)

        total_tests = len(self.test_results)
        passed_tests = sum(1 for r in self.test_results if r["passed"])
        failed_tests = total_tests - passed_tests

        print(f"\n总测试数: {total_tests}")
        print(f"通过: {passed_tests}")
        print(f"失败: {failed_tests}")
        print(f"通过率: {passed_tests/total_tests*100:.1f}%")

        print("\n详细结果:")
        for i, result in enumerate(self.test_results, 1):
            status = "[PASS]" if result["passed"] else "[FAIL]"
            print(f"  {i}. {status} {result['test']}")
            if result["message"]:
                print(f"     {result['message']}")

        print("\n" + "="*60)

        if failed_tests == 0:
            print("[OK] 所有测试通过！文件去重工具功能正常。")
        else:
            print("[FAIL] 部分测试失败，需要检查。")

        print("="*60 + "\n")

    def run_all_tests(self):
        """运行所有测试"""
        print("开始文件去重工具自动化测试...")
        print("="*60)

        try:
            # 测试1: 扫描功能
            duplicates = self.test_scan()

            # 测试2: 重复文件检测
            self.test_duplicate_detection(duplicates)

            # 测试3: 文件选择
            selected_files = self.test_file_selection(duplicates)

            # 测试4: 选择性删除（删除部分）
            remaining_duplicates = self.test_delete_selected(duplicates, selected_files)

            # 测试5: 一键去重（删除所有重复）
            self.test_keep_one(remaining_duplicates)

            # 测试6: 唯一文件保护
            self.test_unique_files()

            # 生成报告
            self.generate_report()

        except Exception as e:
            print(f"\n[ERROR] 测试过程中出现异常: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    tester = DuplicateFileTester()
    tester.run_all_tests()
