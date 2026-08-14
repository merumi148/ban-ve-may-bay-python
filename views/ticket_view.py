from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
    QTableWidget, QHeaderView, QLabel
)
from PyQt6.QtCore import Qt

class TicketView(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        
        # Header
        header_layout = QHBoxLayout()
        title = QLabel("DANH SÁCH VÉ ĐÃ BÁN")
        title.setStyleSheet("font-size: 20px; font-weight: bold;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        self.btn_refresh = QPushButton("Làm Mới")
        self.btn_edit = QPushButton("Sửa Vé")
        self.btn_edit.setProperty("class", "warning")
        self.btn_cancel = QPushButton("Hủy Vé")
        self.btn_cancel.setProperty("class", "danger")
        self.btn_print = QPushButton("In Vé PDF")
        self.btn_print.setProperty("class", "success")
        
        header_layout.addWidget(self.btn_refresh)
        header_layout.addWidget(self.btn_edit)
        header_layout.addWidget(self.btn_cancel)
        header_layout.addWidget(self.btn_print)
        
        main_layout.addLayout(header_layout)
        
        # Table
        self.table_tickets = QTableWidget()
        self.table_tickets.setColumnCount(8)
        self.table_tickets.setHorizontalHeaderLabels([
            "ID Vé", "Chuyến Bay", "Khách Hàng", "SĐT", "Ghế", "Hạng", "Tổng Tiền", "Trạng Thái"
        ])
        
        self.table_tickets.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table_tickets.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table_tickets.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        
        main_layout.addWidget(self.table_tickets)
