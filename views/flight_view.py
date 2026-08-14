from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit, 
    QPushButton, QTableWidget, QHeaderView, QLabel, QComboBox
)
from PyQt6.QtCore import Qt

class FlightView(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        main_layout = QHBoxLayout(self)
        
        # LEFT PANEL
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(10, 10, 20, 10)
        
        form_label = QLabel("THÔNG TIN CHUYẾN BAY")
        form_label.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 15px;")
        form_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(form_label)
        
        form_layout = QFormLayout()
        
        self.combo_route = QComboBox()
        self.combo_status = QComboBox()
        self.combo_status.addItems(['Scheduled', 'Delayed', 'Cancelled', 'Landed'])
        
        self.input_departure_time = QLineEdit()
        self.input_departure_time.setPlaceholderText("YYYY-MM-DD HH:MM:SS")
        self.input_flight_time = QLineEdit()
        self.input_flight_time.setPlaceholderText("Thời gian bay (Phút)")
        self.input_price_eco = QLineEdit()
        self.input_price_bus = QLineEdit()
        
        form_layout.addRow("Tuyến Bay:", self.combo_route)
        form_layout.addRow("Giờ Khởi Hành:", self.input_departure_time)
        form_layout.addRow("TG Bay (Phút):", self.input_flight_time)
        form_layout.addRow("Trạng Thái:", self.combo_status)
        form_layout.addRow("Giá Phổ Thông:", self.input_price_eco)
        form_layout.addRow("Giá Thương Gia:", self.input_price_bus)
        
        left_layout.addLayout(form_layout)
        
        button_layout = QHBoxLayout()
        self.btn_add = QPushButton("Thêm")
        self.btn_edit = QPushButton("Sửa")
        self.btn_delete = QPushButton("Xóa")
        self.btn_delete.setProperty("class", "danger") 
        button_layout.addWidget(self.btn_add)
        button_layout.addWidget(self.btn_edit)
        button_layout.addWidget(self.btn_delete)
        left_layout.addLayout(button_layout)
        
        self.btn_seat_map = QPushButton("Sơ Đồ Ghế")
        self.btn_seat_map.setProperty("class", "warning")
        left_layout.addWidget(self.btn_seat_map)
        
        left_layout.addStretch()
        
        # RIGHT PANEL
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        table_label = QLabel("DANH SÁCH CHUYẾN BAY")
        table_label.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 15px;")
        right_layout.addWidget(table_label)
        
        self.table_flights = QTableWidget()
        self.table_flights.setColumnCount(7)
        self.table_flights.setHorizontalHeaderLabels(["ID", "Tuyến Bay", "Khởi Hành", "TG Bay", "Trạng Thái", "Giá Eco", "Giá Bus"])
        
        header = self.table_flights.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table_flights.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table_flights.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        
        right_layout.addWidget(self.table_flights)
        
        main_layout.addWidget(left_panel, stretch=1)
        main_layout.addWidget(right_panel, stretch=2)
