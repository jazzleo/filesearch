import sys
from PySide6.QtGui import QDesktopServices
from PySide6.QtCore import QUrl
from PySide6.QtWidgets import QMenu
from pathlib import Path

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QPushButton, QLineEdit, QFrame,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QListWidget, QFileDialog, QMessageBox,
    QStackedWidget
)
from PySide6.QtCore import Qt, QStandardPaths, QSettings

from core.scanner import scan_dir
from core.indexer import save_index, load_index
from core.search import search
from core.pinyin_helper import (
    get_pinyin_full,
    get_pinyin_head
)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("文件搜索工具")
        self.resize(1100, 700)
        self.setMinimumSize(850, 550)

        # 文件记录
        self.records = []

        # 索引保存位置
        app_data = Path(
            QStandardPaths.writableLocation(
                QStandardPaths.StandardLocation.AppDataLocation
            )
        )
        app_data.mkdir(parents=True, exist_ok=True)

        # 使用 QSettings 保存扫描目录
        self.settings = QSettings("FileSearch", "FileSearch")
        saved_path = self.settings.value("index_path", "")

        if saved_path:
             self.index_path = Path(saved_path)
        else:
            self.index_path = app_data / "index.json"

        # 读取扫描目录
        self.scan_dirs = self.settings.value("scan_dirs", [], type=list)

        self.init_ui()
        self.set_style()
        self.load_existing_index()

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # 左侧导航栏
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(220)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(20, 25, 20, 20)
        sidebar_layout.setSpacing(12)

        logo = QLabel("FileSearch")
        logo.setObjectName("logo")
        sidebar_layout.addWidget(logo)

        subtitle = QLabel("本地文件搜索工具")
        subtitle.setObjectName("subtitle")
        sidebar_layout.addWidget(subtitle)

        sidebar_layout.addSpacing(30)

        self.search_btn = self.create_nav_button("文件搜索")
        self.folder_btn = self.create_nav_button("目录管理")
        self.index_btn = self.create_nav_button("索引管理")

        sidebar_layout.addWidget(self.search_btn)
        sidebar_layout.addWidget(self.folder_btn)
        sidebar_layout.addWidget(self.index_btn)
        sidebar_layout.addStretch()

        # 页面切换
        self.pages = QStackedWidget()

        self.search_page = self.create_search_page()
        self.folder_page = self.create_folder_page()
        self.index_page = self.create_index_page()

        self.pages.addWidget(self.search_page)
        self.pages.addWidget(self.folder_page)
        self.pages.addWidget(self.index_page)

        self.search_btn.clicked.connect(
            lambda: self.pages.setCurrentIndex(0)
        )
        self.folder_btn.clicked.connect(
            lambda: self.pages.setCurrentIndex(1)
        )
        self.index_btn.clicked.connect(
            lambda: self.pages.setCurrentIndex(2)
        )

        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.pages)

    def create_nav_button(self, text):
        button = QPushButton(text)
        button.setObjectName("nav_button")
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setMinimumHeight(42)
        return button

    # ---------------- 搜索页面 ----------------

    def create_search_page(self):
        page = QWidget()
        page.setObjectName("content")

        layout = QVBoxLayout(page)
        layout.setContentsMargins(35, 30, 35, 30)
        layout.setSpacing(20)

        title = QLabel("文件搜索")
        title.setObjectName("page_title")
        layout.addWidget(title)

        description = QLabel(
            "支持中文、拼音全拼和拼音首字母搜索"
        )
        description.setObjectName("description")
        layout.addWidget(description)

        search_layout = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "输入文件名或拼音进行搜索……"
        )
        self.search_input.setMinimumHeight(45)

        self.search_button = QPushButton("搜索")
        self.search_button.setObjectName("search_button")
        self.search_button.setFixedSize(90, 45)

        self.search_button.clicked.connect(self.do_search)
        self.search_input.returnPressed.connect(self.do_search)

        search_layout.addWidget(self.search_input)
        search_layout.addWidget(self.search_button)

        layout.addLayout(search_layout)

        self.result_label = QLabel("等待搜索")
        self.result_label.setObjectName("description")
        layout.addWidget(self.result_label)

        self.result_table = QTableWidget(0, 4)
        self.result_table.setHorizontalHeaderLabels(
            ["文件名称", "文件类型", "修改时间", "文件大小"]
        )

        self.result_table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.Stretch
        )

        header = self.result_table.horizontalHeader()

        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)

        self.result_table.setColumnWidth(1, 100)
        self.result_table.setColumnWidth(2, 200)
        self.result_table.setColumnWidth(3, 120)

        self.result_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.result_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.result_table.setAlternatingRowColors(True)
        self.result_table.verticalHeader().setVisible(False)
        # 双击打开文件
        self.result_table.cellDoubleClicked.connect(self.open_file)

        # 启用右键菜单
        self.result_table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.result_table.customContextMenuRequested.connect(self.show_context_menu)

        layout.addWidget(self.result_table)

        return page

    # ---------------- 目录管理页面 ----------------

    def create_folder_page(self):
        page = QWidget()
        page.setObjectName("content")

        layout = QVBoxLayout(page)
        layout.setContentsMargins(35, 30, 35, 30)
        layout.setSpacing(20)

        title = QLabel("目录管理")
        title.setObjectName("page_title")
        layout.addWidget(title)

        description = QLabel(
            "添加需要扫描的文件夹，可以同时管理多个目录"
        )
        description.setObjectName("description")
        layout.addWidget(description)

        self.folder_list = QListWidget()
        layout.addWidget(self.folder_list)

        # 恢复之前保存的目录
        for folder in self.scan_dirs:
            self.folder_list.addItem(folder)

        button_layout = QHBoxLayout()

        self.add_folder_btn = QPushButton("添加目录")
        self.remove_folder_btn = QPushButton("删除目录")
        self.scan_button = QPushButton("开始扫描")

        self.scan_button.setObjectName("search_button")

        self.add_folder_btn.clicked.connect(self.add_folder)
        self.remove_folder_btn.clicked.connect(
            self.remove_folder
        )
        self.scan_button.clicked.connect(self.scan_all)

        button_layout.addWidget(self.add_folder_btn)
        button_layout.addWidget(self.remove_folder_btn)
        button_layout.addStretch()
        button_layout.addWidget(self.scan_button)

        layout.addLayout(button_layout)

        self.scan_status = QLabel("尚未开始扫描")
        self.scan_status.setObjectName("description")
        layout.addWidget(self.scan_status)

        return page

    # ---------------- 索引管理页面 ----------------
    def create_index_page(self):
        page = QWidget()
        page.setObjectName("content")

        layout = QVBoxLayout(page)
        layout.setContentsMargins(35, 30, 35, 30)
        layout.setSpacing(20)

        title = QLabel("索引管理")
        title.setObjectName("page_title")
        layout.addWidget(title)

        description = QLabel("查看和管理当前文件索引")
        description.setObjectName("description")
        layout.addWidget(description)

        self.index_count_label = QLabel()
        self.index_count_label.setObjectName("description")
        layout.addWidget(self.index_count_label)

        self.index_folder_label = QLabel()
        self.index_folder_label.setObjectName("description")
        layout.addWidget(self.index_folder_label)

        self.index_path_label = QLabel()
        self.index_path_label.setObjectName("description")
        self.index_path_label.setWordWrap(True)
        layout.addWidget(self.index_path_label)

        layout.addSpacing(20)

        self.change_path_btn = QPushButton("修改保存位置")
        self.delete_index_btn = QPushButton("删除索引文件")

        self.change_path_btn.clicked.connect(self.change_index_path)
        self.delete_index_btn.clicked.connect(self.delete_index_file)

        layout.addWidget(self.change_path_btn)
        layout.addWidget(self.delete_index_btn)

        layout.addStretch()

        self.update_index_info()

        return page

    # ---------------- 目录操作 ----------------

    def add_folder(self):
        folder = QFileDialog.getExistingDirectory(
            self, "选择扫描目录"
        )

        if not folder:
            return

        if folder in self.scan_dirs:
            QMessageBox.information(
                self, "提示", "该目录已经添加"
            )
            return

        self.scan_dirs.append(folder)
        self.folder_list.addItem(folder)

        self.settings.setValue(
            "scan_dirs", self.scan_dirs
        )
        self.update_index_info()

    def remove_folder(self):
        row = self.folder_list.currentRow()

        if row < 0:
            QMessageBox.information(
                self, "提示", "请先选择一个目录"
            )
            return

        self.scan_dirs.pop(row)
        self.folder_list.takeItem(row)

        self.settings.setValue(
            "scan_dirs", self.scan_dirs
        )
        self.update_index_info()

    # ---------------- 扫描与索引 ----------------

    def scan_all(self):
        if not self.scan_dirs:
            QMessageBox.warning(
                self, "提示", "请先添加扫描目录"
            )
            return

        records_by_path = {}
        errors = []

        self.scan_button.setEnabled(False)
        self.scan_status.setText("正在扫描，请稍候……")

        try:
            for folder in self.scan_dirs:
                try:
                    records = scan_dir(folder)

                    for record in records:
                        # 生成拼音
                        record.pinyin_full = get_pinyin_full(
                            record.name
                        )
                        record.pinyin_head = get_pinyin_head(
                            record.name
                        )

                        # 按绝对路径去重
                        key = str(record.path.resolve())
                        records_by_path[key] = record

                except Exception as e:
                    errors.append(f"{folder}:{e}")

            self.records = list(records_by_path.values())

            self.index_path.parent.mkdir(parents=True,exist_ok=True)
            save_index(self.records, self.index_path)
            self.update_index_info()

            self.scan_status.setText(
                f"扫描完成，共找到 {len(self.records)} 个文件"
            )

            QMessageBox.information(
                self,
                "扫描完成",
                f"共找到 {len(self.records)} 个文件。\n"
                f"索引已保存到：\n{self.index_path}"
                + (
                    "\n\n部分目录扫描失败：\n"
                    + "\n".join(errors)
                    if errors else ""
                )
            )

        except Exception as e:
            QMessageBox.critical(
                self, "扫描失败", str(e)
            )
            self.scan_status.setText("扫描失败")

        finally:
            self.scan_button.setEnabled(True)

    def load_existing_index(self):
        try:
            self.records = load_index(self.index_path)
            self.scan_status.setText(
                f"已加载 {len(self.records)} 个文件的索引"
            )
            self.update_index_info()
        except FileNotFoundError:
            self.records = []
        except Exception as e:
            self.records = []
            QMessageBox.warning(
                self, "索引加载失败", str(e)
            )

    def update_index_info(self):
        """更新索引管理页面的信息"""
        if not hasattr(self, "index_count_label"):
            return

        self.index_count_label.setText(
            f"当前已为{len(self.records)}个文件建立索引"
        )

        self.index_folder_label.setText(
            f"已添加扫描目录数量：{len(self.scan_dirs)}"
        )

        self.index_path_label.setText(
            f"当前索引保存位置：{self.index_path}"
        )

    def change_index_path(self):
        path, _ = QFileDialog.getSaveFileName(
            self,
            "选择索引保存位置",
            str(self.index_path),
            "JSON 文件 (*.json)"
        )

        if not path:
            return

        new_path = Path(path)

        if new_path.suffix.lower() != ".json":
            new_path = new_path.with_suffix(".json")

        if new_path.resolve() == self.index_path.resolve():
            return

        self.index_path = new_path

        settings = QSettings("FileSearch", "FileSearch")
        settings.setValue("index_path", str(self.index_path))

        self.update_index_info()

        QMessageBox.information(
            self,
            "修改成功",
            f"新的索引保存位置：\n{self.index_path}\n\n"
            "注意：原索引文件未删除"
        )

    def delete_index_file(self):
        if not self.index_path.exists():
            QMessageBox.warning(
                self,
                "提示",
                "当前索引文件不存在。"
            )
            return

        reply = QMessageBox.question(
            self,
            "确认删除",
            f"确定删除当前索引文件吗？\n\n"
            f"{self.index_path}\n\n"
            "这不会删除目录中的原始文件和扫描目录。",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            self.index_path.unlink()

            self.records = []

            if hasattr(self, "result_table"):
                self.result_table.setRowCount(0)

            self.update_index_info()

            QMessageBox.information(
                self,
                "删除成功",
                "索引文件已删除。"
            )

        except Exception as e:
            QMessageBox.critical(
                self,
                "删除失败",
                str(e)
            )

    # ---------------- 搜索操作 ----------------

    def do_search(self):
        query = self.search_input.text().strip()

        if not query:
            self.result_label.setText("请输入搜索内容")
            return

        if not self.records:
            self.result_label.setText(
                "当前没有索引，请先到目录管理页面扫描文件"
            )
            return

        results = search(self.records, query)
        self.displayed_records = [result.record for result in results]

        self.result_table.setRowCount(0)

        for result in results:
            record = result.record
            row = self.result_table.rowCount()
            self.result_table.insertRow(row)

            values = [
                record.name,
                record.fmt,
                record.datetime.strftime("%Y-%m-%d %H:%M:%S"),
                self.format_size(record.size)
            ]

            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setToolTip(str(value))
                self.result_table.setItem(row, column, item)

        self.result_label.setText(
            f"找到 {len(results)} 个匹配文件"
        )

    # ---------------- 双击打开+右键菜单功能 ----------------

    def open_file(self, row, column):
        if row >= len(self.displayed_records):
            return

        record = self.displayed_records[row]
        path = record.path

        if not path.exists():
            QMessageBox.warning(
                self, "文件不存在",
                f"找不到文件：\n{path}"
            )
            return

        QDesktopServices.openUrl(QUrl.fromLocalFile(str(path)))

    def show_context_menu(self, pos):
        row = self.result_table.indexAt(pos).row()

        if row < 0:
            return

        menu = QMenu(self)

        open_action = menu.addAction("打开文件")
        folder_action = menu.addAction("打开所在目录")
        copy_action = menu.addAction("复制文件路径")

        action = menu.exec(self.result_table.viewport().mapToGlobal(pos))

        record = self.displayed_records[row]
        path = record.path

        if action == open_action:
            self.open_file(row, 0)

        elif action == folder_action:
            if not path.exists():
                QMessageBox.warning(
                    self, "文件不存在",
                    f"找不到文件：\n{path}"
                )
                return

            QDesktopServices.openUrl(QUrl.fromLocalFile(str(path.parent)))

        elif action == copy_action:
            from PySide6.QtWidgets import QApplication

            QApplication.clipboard().setText(str(path))


    @staticmethod
    def format_size(size):
        if size < 1024:
            return f"{size} B"
        elif size < 1024 ** 2:
            return f"{size / 1024:.2f} KB"
        elif size < 1024 ** 3:
            return f"{size / 1024 ** 2:.2f} MB"
        else:
            return f"{size / 1024 ** 3:.2f} GB"

    # ---------------- 样式 ----------------

    def set_style(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #F5F7FB;
            }

            #sidebar {
                background-color: #182235;
            }

            #logo {
                color: white;
                font-size: 25px;
                font-weight: bold;
            }

            #subtitle {
                color: #9AA7BA;
                font-size: 12px;
            }

            #nav_button {
                background-color: transparent;
                color: #C4CDDA;
                border: none;
                border-radius: 8px;
                text-align: left;
                padding-left: 15px;
                font-size: 14px;
            }

            #nav_button:hover {
                background-color: #2A3A53;
                color: white;
            }

            #content {
                background-color: #F5F7FB;
            }

            #page_title {
                color: #182235;
                font-size: 27px;
                font-weight: bold;
            }

            #description {
                color: #8490A2;
                font-size: 13px;
            }

            #search_button {
                background-color: #4778E8;
                color: white;
                border: none;
                border-radius: 9px;
                font-size: 14px;
                font-weight: bold;
                padding: 10px 18px;
            }

            #search_button:hover {
                background-color: #3566D6;
            }

            QLineEdit {
                background-color: white;
                border: 1px solid #DCE2EA;
                border-radius: 9px;
                padding: 0 15px;
                font-size: 14px;
                color: #263449;
            }

            QLineEdit:focus {
                border: 1px solid #4778E8;
            }

            QListWidget {
                background-color: white;
                border: 1px solid #E3E8EF;
                border-radius: 10px;
                padding: 8px;
                color: #263449;
            }

            QTableWidget {
                background-color: white;
                border: 1px solid #E3E8EF;
                border-radius: 10px;
                gridline-color: #EDF0F5;
                color: #263449;
                font-size: 13px;
            }

            QHeaderView::section {
                background-color: #F0F3F8;
                color: #526176;
                border: none;
                padding: 12px;
                font-weight: bold;
            }

            /* 普通按钮默认状态 */
            QPushButton {
                background-color: #FFFFFF;
                color: #344054;
                border: 1px solid #DCE2EA;
                border-radius: 8px;
                padding: 9px 16px;
                font-size: 14px;
            }

            /* 鼠标悬停 */
            QPushButton:hover {
                background-color: #EAF0FC;
                border: 1px solid #4778E8;
                color: #3566D6;
            }

            /* 鼠标按下 */
            QPushButton:pressed {
                background-color: #D8E4FA;
                border: 1px solid #3566D6;
            }

            /* 禁用状态 */
            QPushButton:disabled {
                background-color: #F0F2F5;
                color: #A0A8B5;
                border: 1px solid #E3E6EB;
            }
        """)