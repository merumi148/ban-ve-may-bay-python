from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, 
    QPushButton, QTableWidget, QHeaderView, QLabel, QComboBox
)
from PyQt6.QtCore import Qt

class RouteView(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        main_layout = QHBoxLayout(self)
        
        # Left Panel
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(10, 10, 20, 10)
        
        title = QLabel("QUẢN LÝ TUYẾN BAY")
        title.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 15px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(title)
        
        form_layout = QFormLayout()
        self.combo_departure = QComboBox()
        self.combo_arrival = QComboBox()
        
        form_layout.addRow("Sân Bay Đi:", self.combo_departure)
        form_layout.addRow("Sân Bay Đến:", self.combo_arrival)
        left_layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        self.btn_add = QPushButton("Thêm Tuyến Bay")
        self.btn_delete = QPushButton("Xóa")
        self.btn_delete.setProperty("class", "danger")
        btn_layout.addWidget(self.btn_add)
        btn_layout.addWidget(self.btn_delete)
        left_layout.addLayout(btn_layout)
        left_layout.addStretch()
        
        # Right Panel
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        table_label = QLabel("DANH SÁCH TUYẾN BAY")
        table_label.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 15px;")
        right_layout.addWidget(table_label)
        
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["ID Tuyến", "Sân Bay Đi", "Sân Bay Đến"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        
        right_layout.addWidget(self.table)
        
        main_layout.addWidget(left_panel, stretch=1)
        main_layout.addWidget(right_panel, stretch=2)
