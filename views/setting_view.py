from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit, 
    QPushButton, QTableWidget, QHeaderView, QLabel, QTextEdit
)
from PyQt6.QtCore import Qt

class SettingView(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        main_layout = QHBoxLayout(self)
        
        # LEFT PANEL
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(10, 10, 20, 10)
        
        title = QLabel("CẬP NHẬT CẤU HÌNH")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 15px;")
        left_layout.addWidget(title)
        
        form_layout = QFormLayout()
        
        self.input_key = QLineEdit()
        self.input_key.setReadOnly(True) # Không cho sửa tên cấu hình
        self.input_key.setStyleSheet("background-color: #333; color: #aaa;")
        
        self.input_value = QLineEdit()
        self.input_value.setPlaceholderText("Nhập giá trị số nguyên mới")
        
        self.input_desc = QTextEdit()
        self.input_desc.setReadOnly(True)
        self.input_desc.setMaximumHeight(80)
        self.input_desc.setStyleSheet("background-color: #333; color: #aaa;")
        
        form_layout.addRow("Khoá (Key):", self.input_key)
        form_layout.addRow("Mô tả:", self.input_desc)
        form_layout.addRow("Giá trị (Value):", self.input_value)
        left_layout.addLayout(form_layout)
        
        self.btn_update = QPushButton("Cập Nhật Giá Trị")
        self.btn_update.setProperty("class", "primary")
        left_layout.addWidget(self.btn_update)
        left_layout.addStretch()
        
        # RIGHT PANEL
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        table_label = QLabel("DANH SÁCH THAM SỐ")
        table_label.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 15px;")
        right_layout.addWidget(table_label)
        
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Tham Số (Key)", "Giá Trị", "Mô Tả"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        # Cột mô tả có thể dài nên cho giãn nhiều hơn
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        
        right_layout.addWidget(self.table)
        
        main_layout.addWidget(left_panel, stretch=1)
        main_layout.addWidget(right_panel, stretch=2)
