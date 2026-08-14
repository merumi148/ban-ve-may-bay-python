from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit, 
    QPushButton, QTableWidget, QHeaderView, QLabel, QComboBox, QGroupBox
)
from PyQt6.QtCore import Qt

class BookingView(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        main_layout = QHBoxLayout(self)
        
        # ================= LEFT PANEL: TÌM KIẾM =================
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(10, 10, 20, 10)
        
        lbl_search = QLabel("1. TÌM KIẾM CHUYẾN BAY")
        lbl_search.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 10px;")
        lbl_search.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(lbl_search)
        
        search_form = QFormLayout()
        self.combo_dep = QComboBox()
        self.combo_arr = QComboBox()
        self.input_date = QLineEdit()
        self.input_date.setPlaceholderText("VD: 2024-12-25 (Bỏ trống để tìm tất cả)")
        
        search_form.addRow("Từ (Sân bay Đi):", self.combo_dep)
        search_form.addRow("Đến (Sân bay Đến):", self.combo_arr)
        search_form.addRow("Ngày Bay:", self.input_date)
        left_layout.addLayout(search_form)
        
        self.btn_search = QPushButton("Tìm Chuyến Bay")
        self.btn_search.setProperty("class", "primary")
        left_layout.addWidget(self.btn_search)
        
        self.table_search = QTableWidget()
        self.table_search.setColumnCount(5)
        self.table_search.setHorizontalHeaderLabels(["ID", "Ngày Giờ", "TG Bay", "Giá Eco", "Giá Bus"])
        self.table_search.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table_search.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table_search.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        left_layout.addWidget(self.table_search)
        
        # ================= RIGHT PANEL: ĐẶT VÉ =================
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        lbl_book = QLabel("2. CHI TIẾT ĐẶT VÉ")
        lbl_book.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 10px;")
        lbl_book.setAlignment(Qt.AlignmentFlag.AlignCenter)
        right_layout.addWidget(lbl_book)
        
        # Thông tin Chuyến bay đã chọn
        group_flight = QGroupBox("Chuyến Bay Đang Chọn")
        flight_layout = QVBoxLayout(group_flight)
        self.lbl_selected_flight = QLabel("Chưa chọn chuyến bay nào.")
        self.lbl_selected_flight.setStyleSheet("color: #4caf50; font-weight: bold; font-size: 14px;")
        flight_layout.addWidget(self.lbl_selected_flight)
        
        self.btn_choose_seat = QPushButton("Mở Sơ Đồ Chọn Ghế")
        self.btn_choose_seat.setProperty("class", "warning")
        self.btn_choose_seat.setEnabled(False) # Chỉ bật khi đã chọn chuyến bay
        flight_layout.addWidget(self.btn_choose_seat)
        
        self.lbl_selected_seat = QLabel("Ghế đã chọn: Chưa có")
        self.lbl_selected_seat.setStyleSheet("color: #f57c00; font-weight: bold;")
        flight_layout.addWidget(self.lbl_selected_seat)
        right_layout.addWidget(group_flight)
        
        # Thông tin Khách hàng
        group_customer = QGroupBox("Thông Tin Khách Hàng")
        cust_form = QFormLayout(group_customer)
        self.input_cccd = QLineEdit()
        self.input_cccd.setPlaceholderText("Nhập CCCD để tự động tải thông tin")
        self.input_name = QLineEdit()
        self.input_phone = QLineEdit()
        self.input_email = QLineEdit()
        
        cust_form.addRow("CCCD/CMND (*):", self.input_cccd)
        cust_form.addRow("Họ và Tên (*):", self.input_name)
        cust_form.addRow("Số Điện Thoại (*):", self.input_phone)
        cust_form.addRow("Email:", self.input_email)
        right_layout.addWidget(group_customer)
        
        # Hạng vé & Thanh toán
        group_payment = QGroupBox("Hạng Vé & Thanh Toán")
        pay_form = QFormLayout(group_payment)
        self.combo_ticket_class = QComboBox()
        self.combo_ticket_class.addItems(["Phổ thông", "Thương gia"])
        
        self.lbl_total_price = QLabel("0 VND")
        self.lbl_total_price.setStyleSheet("font-size: 20px; color: #ff5252; font-weight: bold;")
        
        pay_form.addRow("Hạng Vé:", self.combo_ticket_class)
        pay_form.addRow("Tổng Tiền:", self.lbl_total_price)
        right_layout.addWidget(group_payment)
        
        self.btn_book = QPushButton("TẠO VÉ & THANH TOÁN")
        self.btn_book.setProperty("class", "success")
        self.btn_book.setMinimumHeight(50)
        self.btn_book.setStyleSheet("font-size: 16px; font-weight: bold;")
        right_layout.addWidget(self.btn_book)
        
        main_layout.addWidget(left_panel, stretch=1)
        main_layout.addWidget(right_panel, stretch=1)
