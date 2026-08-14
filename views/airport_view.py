from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit, 
    QPushButton, QTableWidget, QHeaderView, QLabel, QTableWidgetItem
)
from PyQt6.QtCore import Qt

class AirportView(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        main_layout = QHBoxLayout(self)
        
        # LEFT PANEL
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(10, 10, 20, 10)
        
        title = QLabel("QUẢN LÝ SÂN BAY")
        title.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 15px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(title)
        
        form_layout = QFormLayout()
        self.input_code = QLineEdit()
        self.input_code.setPlaceholderText("Ví dụ: HAN, SGN...")
        self.input_name = QLineEdit()
        self.input_name.setPlaceholderText("Tên sân bay")
        self.input_city = QLineEdit()
        self.input_city.setPlaceholderText("Thành phố/Tỉnh")
        
        form_layout.addRow("Mã Sân Bay:", self.input_code)
        form_layout.addRow("Tên Sân Bay:", self.input_name)
        form_layout.addRow("Thành Phố:", self.input_city)
        left_layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        self.btn_add = QPushButton("Thêm")
        self.btn_edit = QPushButton("Sửa")
        self.btn_delete = QPushButton("Xóa")
        self.btn_delete.setProperty("class", "danger")
        btn_layout.addWidget(self.btn_add)
        btn_layout.addWidget(self.btn_edit)
        btn_layout.addWidget(self.btn_delete)
        left_layout.addLayout(btn_layout)
        left_layout.addStretch()
        
        # RIGHT PANEL
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        table_label = QLabel("DANH SÁCH SÂN BAY")
        table_label.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 15px;")
        right_layout.addWidget(table_label)
        
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Mã Sân Bay", "Tên Sân Bay", "Thành Phố"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        
        right_layout.addWidget(self.table)
        
        main_layout.addWidget(left_panel, stretch=1)
        main_layout.addWidget(right_panel, stretch=2)
