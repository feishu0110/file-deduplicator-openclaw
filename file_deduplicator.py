"""
文件去重工具
功能：
1. 扫描指定文件夹下的所有文件
2. 通过哈希值检测重复文件
3. 可视化展示重复文件列表
4. 支持多选删除重复文件，保留一个
"""

import os
import hashlib
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from pathlib import Path
from collections import defaultdict
import threading
from typing import Dict, List, Tuple, Set
from concurrent.futures import ThreadPoolExecutor, as_completed
import multiprocessing


class FileScanner:
    """文件扫描和哈希计算类"""

    # 文件类型扩展名定义
    VIDEO_EXTENSIONS = {'.mp4', '.avi', '.mov', '.wmv', '.flv', '.mkv', '.webm', '.m4v', '.3gp'}
    IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp', '.svg', '.ico'}
    OFFICE_EXTENSIONS = {'.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx', '.pdf', '.txt', '.odt', '.ods', '.odp'}

    def __init__(self):
        self.file_hashes: Dict[str, List[str]] = defaultdict(list)  # 哈希值 -> 文件路径列表
        self.max_workers = multiprocessing.cpu_count()  # 最大线程数基于CPU核心数

    @staticmethod
    def calculate_file_hash(file_path: str, chunk_size: int = 8192) -> str:
        """
        计算文件的 SHA256 哈希值

        Args:
            file_path: 文件路径
            chunk_size: 每次读取的块大小

        Returns:
            文件的哈希值
        """
        hasher = hashlib.sha256()
        try:
            with open(file_path, 'rb') as f:
                for chunk in iter(lambda: f.read(chunk_size), b''):
                    hasher.update(chunk)
            return hasher.hexdigest()
        except (IOError, OSError) as e:
            print(f"无法读取文件 {file_path}: {e}")
            return ""

    @staticmethod
    def get_file_extension(file_path: str) -> str:
        """获取文件扩展名（小写）"""
        return os.path.splitext(file_path)[1].lower()

    def scan_directory(self, directory: str, callback=None, file_types: Set[str] = None) -> Dict[str, List[str]]:
        """
        扫描目录下的所有文件并计算哈希值（多线程版本）

        Args:
            directory: 要扫描的目录路径
            callback: 进度回调函数 (current, total, message)
            file_types: 要过滤的文件类型集合 {'video', 'image', 'office'}

        Returns:
            哈希值到文件路径列表的字典
        """
        self.file_hashes.clear()
        all_files = []

        # 确定要扫描的文件扩展名
        extensions_to_scan = None
        if file_types and file_types != {'all'}:
            extensions_to_scan = set()
            if 'video' in file_types:
                extensions_to_scan.update(self.VIDEO_EXTENSIONS)
            if 'image' in file_types:
                extensions_to_scan.update(self.IMAGE_EXTENSIONS)
            if 'office' in file_types:
                extensions_to_scan.update(self.OFFICE_EXTENSIONS)

        # 收集所有文件
        try:
            for root, dirs, files in os.walk(directory):
                for file in files:
                    try:
                        file_path = os.path.join(root, file)
                        # 过滤文件类型
                        if extensions_to_scan:
                            ext = self.get_file_extension(file_path)
                            if ext not in extensions_to_scan:
                                continue
                        all_files.append(file_path)
                    except Exception as e:
                        print(f"跳过文件: {e}")
        except Exception as e:
            print(f"扫描目录错误: {e}")
            return {}

        total = len(all_files)
        if total == 0:
            return {}

        # 使用线程池计算哈希值（多线程）
        results = {}
        completed_count = 0
        lock = threading.Lock()

        def hash_file(file_path):
            """计算单个文件的哈希值"""
            file_hash = self.calculate_file_hash(file_path)
            return file_path, file_hash

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_path = {executor.submit(hash_file, path): path for path in all_files}

            for future in as_completed(future_to_path):
                file_path, file_hash = future.result()

                with lock:
                    completed_count += 1
                    if callback:
                        callback(completed_count, total, f"正在扫描: {os.path.basename(file_path)}")

                    if file_hash:
                        self.file_hashes[file_hash].append(file_path)

        # 只返回有重复的文件
        duplicates = {h: files for h, files in self.file_hashes.items() if len(files) > 1}
        return duplicates

    @staticmethod
    def get_file_size(file_path: str) -> str:
        """获取可读的文件大小"""
        try:
            size = os.path.getsize(file_path)
            for unit in ['B', 'KB', 'MB', 'GB']:
                if size < 1024.0:
                    return f"{size:.2f} {unit}"
                size /= 1024.0
            return f"{size:.2f} TB"
        except:
            return "未知"


class DuplicateFileRemover:
    """重复文件删除工具类"""

    @staticmethod
    def delete_files(file_paths: List[str], keep_first: bool = True) -> Tuple[int, List[str]]:
        """
        删除指定文件

        Args:
            file_paths: 要删除的文件路径列表
            keep_first: 是否保留第一个文件

        Returns:
            (成功删除的文件数, 失败的文件路径列表)
        """
        if not file_paths:
            return 0, []

        files_to_delete = file_paths[1:] if keep_first else file_paths
        deleted_count = 0
        failed_files = []

        for file_path in files_to_delete:
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
                    deleted_count += 1
            except Exception as e:
                print(f"删除文件失败 {file_path}: {e}")
                failed_files.append(file_path)

        return deleted_count, failed_files

    @staticmethod
    def delete_selected(duplicates: Dict[str, List[str]], selected_files: Set[str]) -> Tuple[int, int]:
        """
        删除选中的重复文件，每组保留一个

        Args:
            duplicates: 重复文件字典 {hash: [files]}
            selected_files: 用户选择要删除的文件集合

        Returns:
            (成功删除数, 失败删除数)
        """
        deleted = 0
        failed = 0

        for file_hash, files in duplicates.items():
            # 找出这组中被选中的文件
            to_delete = [f for f in files if f in selected_files]
            if len(to_delete) >= len(files):
                # 如果选中了全部文件，保留第一个
                to_delete = files[1:]

            success_count, failed_list = DuplicateFileRemover.delete_files(to_delete, keep_first=False)
            deleted += success_count
            failed += len(failed_list)

        return deleted, failed


class DuplicateFileApp:
    """文件去重工具 GUI 应用"""

    def __init__(self, root):
        self.root = root
        self.root.title("文件去重工具")
        self.root.geometry("1200x800")

        # 数据模型
        self.scanner = FileScanner()
        self.remover = DuplicateFileRemover()
        self.duplicates: Dict[str, List[str]] = {}
        self.all_duplicate_files: List[str] = []
        self.selected_directory = ""
        self.active_threads = 0  # 当前活动线程数
        self.file_type_vars = {}  # 文件类型复选框变量
        self.file_type_var_video = tk.BooleanVar(value=True)
        self.file_type_var_image = tk.BooleanVar(value=True)
        self.file_type_var_office = tk.BooleanVar(value=True)
        self.file_type_var_all = tk.BooleanVar(value=False)

        # 创建 UI
        self._create_widgets()
        self._setup_layout()
        self._setup_file_type_bindings()

    def _create_widgets(self):
        """创建界面组件"""
        # 顶部控制面板
        self.control_frame = ttk.LabelFrame(self.root, text="操作面板", padding="10")

        # 目录选择
        self.dir_label = ttk.Label(self.control_frame, text="扫描目录:")
        self.dir_entry = ttk.Entry(self.control_frame, width=60)
        self.browse_button = ttk.Button(self.control_frame, text="浏览...", command=self._browse_directory)
        self.scan_button = ttk.Button(self.control_frame, text="开始扫描", command=self._start_scan)

        # 文件类型过滤
        self.filter_frame = ttk.LabelFrame(self.control_frame, text="文件类型过滤", padding="5")
        self.check_video = ttk.Checkbutton(self.filter_frame, text="视频", variable=self.file_type_var_image, onvalue=True, offvalue=False)
        self.check_image = ttk.Checkbutton(self.filter_frame, text="图片", variable=self.file_type_var_office, onvalue=True, offvalue=False)
        self.check_office = ttk.Checkbutton(self.filter_frame, text="办公文件", variable=self.file_type_var_video, onvalue=True, offvalue=False)
        self.check_all = ttk.Checkbutton(self.filter_frame, text="所有文件", variable=self.file_type_var_all, onvalue=True, offvalue=False)

        # 进度条
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(self.control_frame, variable=self.progress_var, maximum=100)

        # 状态标签
        self.status_label = ttk.Label(self.control_frame, text="就绪", foreground="blue")
        self.thread_label = ttk.Label(self.control_frame, text=f"线程数: 0/{self.scanner.max_workers}", foreground="green")

        # 分隔线
        self.separator1 = ttk.Separator(self.root, orient='horizontal')

        # 结果面板
        self.result_frame = ttk.LabelFrame(self.root, text="重复文件列表", padding="10")

        # 左侧：重复文件列表（树形视图）
        self.tree_frame = ttk.Frame(self.result_frame)

        self.tree = ttk.Treeview(self.tree_frame, columns=('size', 'path'), show='tree headings')
        self.tree.heading('#0', text='文件名')
        self.tree.heading('size', text='大小')
        self.tree.heading('path', text='完整路径')

        self.tree.column('#0', width=200)
        self.tree.column('size', width=100)
        self.tree.column('path', width=600)

        # 滚动条
        self.tree_scroll_y = ttk.Scrollbar(self.tree_frame, orient='vertical', command=self.tree.yview)
        self.tree_scroll_x = ttk.Scrollbar(self.tree_frame, orient='horizontal', command=self.tree.xview)
        self.tree.configure(yscrollcommand=self.tree_scroll_y.set, xscrollcommand=self.tree_scroll_x.set)

        # 右侧：操作按钮
        self.action_frame = ttk.Frame(self.result_frame, width=200)

        self.select_all_button = ttk.Button(self.action_frame, text="全选", command=self._select_all)
        self.deselect_all_button = ttk.Button(self.action_frame, text="取消全选", command=self._deselect_all)
        self.invert_selection_button = ttk.Button(self.action_frame, text="反选", command=self._invert_selection)

        ttk.Separator(self.action_frame, orient='horizontal').pack(fill='x', pady=10)

        self.delete_button = ttk.Button(
            self.action_frame,
            text="删除选中的重复文件",
            command=self._delete_selected,
            state='disabled'
        )

        self.delete_keep_one_button = ttk.Button(
            self.action_frame,
            text="每组只保留一个（删除其他）",
            command=self._delete_keep_one,
            state='disabled'
        )

        ttk.Separator(self.action_frame, orient='horizontal').pack(fill='x', pady=10)

        self.refresh_button = ttk.Button(self.action_frame, text="刷新扫描", command=self._refresh_scan)

        # 底部统计信息
        self.stats_frame = ttk.LabelFrame(self.root, text="统计信息", padding="10")

        self.total_groups_label = ttk.Label(self.stats_frame, text="重复组数: 0")
        self.total_files_label = ttk.Label(self.stats_frame, text="重复文件总数: 0")
        self.can_free_label = ttk.Label(self.stats_frame, text="可释放空间: 0 B")
        self.cpu_cores_label = ttk.Label(self.stats_frame, text=f"CPU核心数: {self.scanner.max_workers}")

    def _setup_layout(self):
        """设置布局"""
        # 控制面板
        self.control_frame.pack(fill='x', padx=10, pady=5)

        # 目录选择行
        self.dir_label.grid(row=0, column=0, sticky='w', padx=5)
        self.dir_entry.grid(row=0, column=1, sticky='ew', padx=5)
        self.browse_button.grid(row=0, column=2, padx=5)
        self.scan_button.grid(row=0, column=3, padx=5)

        # 文件类型过滤行
        self.filter_frame.grid(row=1, column=0, columnspan=4, sticky='ew', pady=5)
        self.check_video.pack(side='left', padx=10)
        self.check_image.pack(side='left', padx=10)
        self.check_office.pack(side='left', padx=10)
        self.check_all.pack(side='left', padx=10)

        # 进度行
        self.progress_bar.grid(row=2, column=0, columnspan=4, sticky='ew', pady=10)
        self.status_label.grid(row=3, column=0, columnspan=2, sticky='w')
        self.thread_label.grid(row=3, column=2, columnspan=2, sticky='e')

        self.control_frame.grid_columnconfigure(1, weight=1)

        # 分隔线
        self.separator1.pack(fill='x', padx=10, pady=5)

        # 结果面板
        self.result_frame.pack(fill='both', expand=True, padx=10, pady=5)

        # 左侧树形视图
        self.tree_frame.pack(side='left', fill='both', expand=True)
        self.tree.pack(side='left', fill='both', expand=True)
        self.tree_scroll_y.pack(side='right', fill='y')
        self.tree_scroll_x.pack(side='bottom', fill='x')

        # 右侧操作按钮
        self.action_frame.pack(side='right', fill='y', padx=10)

        self.select_all_button.pack(fill='x', pady=2)
        self.deselect_all_button.pack(fill='x', pady=2)
        self.invert_selection_button.pack(fill='x', pady=2)

        self.delete_button.pack(fill='x', pady=10)
        self.delete_keep_one_button.pack(fill='x', pady=2)

        self.refresh_button.pack(fill='x', pady=10)

        # 底部统计
        self.stats_frame.pack(fill='x', padx=10, pady=5)

        self.total_groups_label.pack(side='left', padx=20)
        self.total_files_label.pack(side='left', padx=20)
        self.can_free_label.pack(side='left', padx=20)
        self.cpu_cores_label.pack(side='left', padx=20)

    def _setup_file_type_bindings(self):
        """设置文件类型复选框的互斥逻辑"""
        def on_video_changed():
            if self.file_type_var_video.get():
                self.file_type_var_all.set(False)

        def on_image_changed():
            if self.file_type_var_image.get():
                self.file_type_var_all.set(False)

        def on_office_changed():
            if self.file_type_var_office.get():
                self.file_type_var_all.set(False)

        def on_all_changed():
            if self.file_type_var_all.get():
                self.file_type_var_video.set(False)
                self.file_type_var_image.set(False)
                self.file_type_var_office.set(False)

        self.file_type_var_video.trace_add('write', lambda *args: on_video_changed())
        self.file_type_var_image.trace_add('write', lambda *args: on_image_changed())
        self.file_type_var_office.trace_add('write', lambda *args: on_office_changed())
        self.file_type_var_all.trace_add('write', lambda *args: on_all_changed())

    def _get_selected_file_types(self) -> Set[str]:
        """获取选中的文件类型"""
        selected_types = set()
        if self.file_type_var_video.get():
            selected_types.add('video')
        if self.file_type_var_image.get():
            selected_types.add('image')
        if self.file_type_var_office.get():
            selected_types.add('office')
        if self.file_type_var_all.get():
            selected_types.add('all')
        return selected_types

    def _browse_directory(self):
        """浏览目录"""
        directory = filedialog.askdirectory(title="选择要扫描的文件夹")
        if directory:
            self.dir_entry.delete(0, tk.END)
            self.dir_entry.insert(0, directory)

    def _update_progress(self, current: int, total: int, message: str):
        """更新进度"""
        progress = (current / total) * 100 if total > 0 else 0
        self.progress_var.set(progress)
        self.status_label.config(text=f"{message} ({current}/{total})")
        self.root.update_idletasks()

    def _update_thread_count(self, active_threads: int):
        """更新线程数显示"""
        self.active_threads = active_threads
        self.thread_label.config(text=f"线程数: {active_threads}/{self.scanner.max_workers}")
        self.root.update_idletasks()

    def _start_scan(self):
        """开始扫描（在新线程中执行）"""
        directory = self.dir_entry.get().strip()
        if not directory or not os.path.isdir(directory):
            messagebox.showerror("错误", "请选择有效的目录！")
            return

        # 检查是否选择了至少一种文件类型
        file_types = self._get_selected_file_types()
        if not file_types:
            messagebox.showerror("错误", "请至少选择一种文件类型！")
            return

        self.selected_directory = directory
        self.scan_button.config(state='disabled')
        self._clear_results()

        def scan_thread():
            try:
                self._update_thread_count(self.scanner.max_workers)
                self.duplicates = self.scanner.scan_directory(directory, self._update_progress, file_types)
                self.root.after(0, self._display_results)
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("错误", f"扫描失败: {str(e)}"))
            finally:
                self.root.after(0, self._scan_complete)
                self.root.after(0, lambda: self._update_thread_count(0))

        thread = threading.Thread(target=scan_thread, daemon=True)
        thread.start()

    def _clear_results(self):
        """清除结果"""
        self.tree.delete(*self.tree.get_children())
        self.duplicates.clear()
        self.all_duplicate_files.clear()
        self.delete_button.config(state='disabled')
        self.delete_keep_one_button.config(state='disabled')
        self.progress_var.set(0)
        self.status_label.config(text="扫描中...")

    def _scan_complete(self):
        """扫描完成"""
        self.scan_button.config(state='normal')
        if not self.duplicates:
            self.status_label.config(text="未发现重复文件")
        else:
            self.status_label.config(text="扫描完成")

    def _display_results(self):
        """显示扫描结果"""
        self.tree.delete(*self.tree.get_children())
        self.all_duplicate_files.clear()

        total_groups = len(self.duplicates)
        total_files = sum(len(files) for files in self.duplicates.values())

        # 统计可释放空间
        can_free_bytes = 0

        for group_idx, (file_hash, files) in enumerate(self.duplicates.items()):
            # 创建父节点（重复组）
            group_name = f"重复组 {group_idx + 1} ({len(files)} 个文件)"
            group_node = self.tree.insert('', 'end', text=group_name, open=True)

            # 计算这组文件的大小
            if files:
                try:
                    file_size = os.path.getsize(files[0])
                    # 可释放空间 = (文件数 - 1) * 文件大小
                    can_free_bytes += (len(files) - 1) * file_size
                except:
                    pass

            # 添加子节点（每个重复文件）
            for file_path in files:
                file_size = FileScanner.get_file_size(file_path)
                self.tree.insert(
                    group_node,
                    'end',
                    text=os.path.basename(file_path),
                    values=(file_size, file_path),
                    tags=(file_path,)
                )
                self.all_duplicate_files.append(file_path)

        # 更新统计信息
        self.total_groups_label.config(text=f"重复组数: {total_groups}")
        self.total_files_label.config(text=f"重复文件总数: {total_files}")

        # 格式化可释放空间
        free_size = can_free_bytes
        for unit in ['B', 'KB', 'MB', 'GB']:
            if free_size < 1024.0:
                self.can_free_label.config(text=f"可释放空间: {free_size:.2f} {unit}")
                break
            free_size /= 1024.0
        else:
            self.can_free_label.config(text=f"可释放空间: {free_size:.2f} TB")

        # 启用删除按钮
        self.delete_button.config(state='normal')
        self.delete_keep_one_button.config(state='normal')

        if total_groups == 0:
            messagebox.showinfo("结果", "未发现重复文件！")

    def _get_selected_files(self) -> Set[str]:
        """获取选中的文件"""
        selected_items = self.tree.selection()
        selected_files = set()

        for item in selected_items:
            tags = self.tree.item(item, 'tags')
            if tags:
                selected_files.add(tags[0])

        return selected_files

    def _select_all(self):
        """全选"""
        self.tree.selection_set(self.tree.get_children())

    def _deselect_all(self):
        """取消全选"""
        self.tree.selection_remove(self.tree.get_children())

    def _invert_selection(self):
        """反选"""
        current_selection = set(self.tree.selection())
        all_items = self.tree.get_children()

        for item in all_items:
            if item in current_selection:
                self.tree.selection_remove(item)
            else:
                self.tree.selection_add(item)

    def _delete_selected(self):
        """删除选中的重复文件"""
        selected_files = self._get_selected_files()
        if not selected_files:
            messagebox.showwarning("提示", "请先选择要删除的文件！")
            return

        confirm = messagebox.askyesno(
            "确认删除",
            f"确定要删除选中的 {len(selected_files)} 个文件吗？\n\n此操作不可恢复！"
        )

        if not confirm:
            return

        # 检查是否每组至少保留一个文件
        for file_hash, files in self.duplicates.items():
            selected_in_group = [f for f in files if f in selected_files]
            if len(selected_in_group) == len(files):
                messagebox.showerror(
                    "错误",
                    "每组重复文件至少要保留一个！\n请取消选择部分文件。"
                )
                return

        # 执行删除
        deleted, failed = self.remover.delete_selected(self.duplicates, selected_files)

        if deleted > 0:
            messagebox.showinfo(
                "删除结果",
                f"成功删除 {deleted} 个文件！\n{f'失败 {failed} 个文件' if failed > 0 else ''}"
            )
            # 刷新显示
            self._refresh_scan()
        else:
            messagebox.showerror("错误", "删除失败！")

    def _delete_keep_one(self):
        """每组只保留一个，删除其他"""
        total_files = sum(len(files) for files in self.duplicates.values())
        total_to_delete = total_files - len(self.duplicates)

        if total_to_delete <= 0:
            messagebox.showinfo("提示", "没有需要删除的文件。")
            return

        confirm = messagebox.askyesno(
            "确认删除",
            f"确定要删除 {total_to_delete} 个重复文件吗？\n\n每组重复文件将只保留第一个。\n此操作不可恢复！"
        )

        if not confirm:
            return

        # 构建要删除的文件列表（每组保留第一个）
        selected_files = set()
        for files in self.duplicates.values():
            selected_files.update(files[1:])

        # 执行删除
        deleted, failed = self.remover.delete_selected(self.duplicates, selected_files)

        if deleted > 0:
            messagebox.showinfo(
                "删除结果",
                f"成功删除 {deleted} 个文件！\n{f'失败 {failed} 个文件' if failed > 0 else ''}"
            )
            # 刷新显示
            self._refresh_scan()
        else:
            messagebox.showerror("错误", "删除失败！")

    def _refresh_scan(self):
        """刷新扫描"""
        if not self.selected_directory:
            messagebox.showwarning("提示", "请先选择目录并扫描！")
            return
        self._start_scan()


def main():
    """主函数"""
    root = tk.Tk()
    app = DuplicateFileApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
