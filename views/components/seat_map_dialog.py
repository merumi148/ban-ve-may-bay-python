from PyQt6.QtWidgets import QDialog, QVBoxLayout, QGridLayout, QPushButton, QLabel, QHBoxLayout, QScrollArea, QWidget, QMessageBox
from PyQt6.QtCore import Qt
from core.database_manager import db_manager

class SeatMapDialog(QDialog):
    def __init__(self, flight_id, mode="view", parent=None):
        super().__init__(parent)
        self.flight_id = flight_id
        self.mode = mode # "view" hoặc "select"
        self.selected_seat = None
        self.selected_seat_class = None  # 'Business' hoặc 'Economy'
        self.buttons = {} # Lưu trữ danh sách nút để đổi màu khi chọn
        
        title = f"Sơ Đồ Ghế - Chuyến Bay #{flight_id}"
        if mode == "select":
            title += " (CHẾ ĐỘ CHỌN GHẾ)"
            
        self.setWindowTitle(title)
        self.setFixedSize(650, 750)
        
        self.load_data()
        self.init_ui()

    def load_data(self):
        flight = db_manager.fetch_all("SELECT TotalSeats_Economy, TotalSeats_Business FROM Flights WHERE FlightID=%s", (self.flight_id,))
        if not flight:
            self.total_eco = 100
            self.total_bus = 50
        else:
            self.total_eco = flight[0]['TotalSeats_Economy']
            self.total_bus = flight[0]['TotalSeats_Business']
            
        tickets = db_manager.fetch_all("SELECT SeatNumber FROM Tickets WHERE FlightID=%s AND Status != 'Cancelled'", (self.flight_id,))
        self.booked_seats = [t['SeatNumber'] for t in tickets if t['SeatNumber']] if tickets else []

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        
        # Chú thích
        legend_layout = QHBoxLayout()
        legend_layout.addWidget(QLabel("Màu Vàng: Thương Gia"))
        legend_layout.addWidget(QLabel("Màu Xanh: Phổ Thông (Trống)"))
        legend_layout.addWidget(QLabel("Màu Đỏ: Đã Đặt/Bán"))
        if self.mode == "select":
            legend_layout.addWidget(QLabel("Màu Cam: Đang Chọn"))
        main_layout.addLayout(legend_layout)
        
        # Vùng cuộn (ScrollArea) do sơ đồ ghế rất dài
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content_widget = QWidget()
        layout = QVBoxLayout(content_widget)
        
        # 1. Hạng Thương Gia
        layout.addWidget(QLabel("--- HẠNG THƯƠNG GIA ---", alignment=Qt.AlignmentFlag.AlignCenter, styleSheet="font-weight: bold; margin-top: 10px;"))
        bus_layout = QGridLayout()
        bus_rows = self.total_bus // 4 + (1 if self.total_bus % 4 != 0 else 0)
        self.draw_grid(bus_layout, start_row=1, num_rows=bus_rows, cols=['A', 'B', 'C', 'D'], is_business=True)
        layout.addLayout(bus_layout)
        
        # 2. Hạng Phổ Thông
        layout.addWidget(QLabel("--- HẠNG PHỔ THÔNG ---", alignment=Qt.AlignmentFlag.AlignCenter, styleSheet="font-weight: bold; margin-top: 20px;"))
        eco_layout = QGridLayout()
        eco_rows = self.total_eco // 6 + (1 if self.total_eco % 6 != 0 else 0)
        self.draw_grid(eco_layout, start_row=bus_rows + 1, num_rows=eco_rows, cols=['A', 'B', 'C', 'D', 'E', 'F'], is_business=False)
        layout.addLayout(eco_layout)
        
        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)
        
        # Nếu ở chế độ chọn ghế, thêm nút Xác nhận
        if self.mode == "select":
            self.btn_confirm = QPushButton("Xác Nhận Chọn Ghế: Chưa chọn")
            self.btn_confirm.setProperty("class", "primary")
            self.btn_confirm.setMinimumHeight(45)
            self.btn_confirm.clicked.connect(self.confirm_selection)
            main_layout.addWidget(self.btn_confirm)

    def draw_grid(self, grid_layout, start_row, num_rows, cols, is_business):
        for r in range(num_rows):
            row_num = start_row + r
            for c_idx, col_letter in enumerate(cols):
                seat_id = f"{row_num}{col_letter}"
                
                btn = QPushButton(seat_id)
                btn.setFixedSize(55, 45)
                
                # Cài đặt màu cơ bản
                self.set_seat_style(btn, seat_id, is_business)
                
                # Bắt sự kiện click nếu ở chế độ "select"
                if self.mode == "select" and seat_id not in self.booked_seats:
                    # Gắn sự kiện (Dùng lambda = False để tránh trễ biến vòng lặp)
                    btn.clicked.connect(lambda checked, s_id=seat_id, b_btn=btn, is_bus=is_business: self.on_seat_click(s_id, b_btn, is_bus))
                
                # Tính toán vị trí cột trên Grid để tạo Lối đi ở giữa
                grid_col = c_idx
                if is_business and c_idx >= 2: grid_col += 1
                if not is_business and c_idx >= 3: grid_col += 1
                
                grid_layout.addWidget(btn, r, grid_col)
                self.buttons[seat_id] = {'button': btn, 'is_business': is_business}

    def set_seat_style(self, btn, seat_id, is_business, is_selected=False):
        if seat_id in self.booked_seats:
            btn.setStyleSheet("background-color: #d32f2f; color: white; border-radius: 5px;")
            btn.setEnabled(False)
        elif is_selected:
            btn.setStyleSheet("background-color: #f57c00; color: white; border-radius: 5px; font-weight: bold;") # Màu Cam
        elif is_business:
            btn.setStyleSheet("background-color: #fbc02d; color: black; border-radius: 5px;") # Vàng
        else:
            btn.setStyleSheet("background-color: #388e3c; color: white; border-radius: 5px;") # Xanh

    def on_seat_click(self, seat_id, btn, is_business):
        # Reset màu ghế đang chọn trước đó
        if self.selected_seat:
            prev_data = self.buttons[self.selected_seat]
            self.set_seat_style(prev_data['button'], self.selected_seat, prev_data['is_business'], is_selected=False)
            
        # Chọn ghế mới
        self.selected_seat = seat_id
        self.selected_seat_class = 'Thương gia' if is_business else 'Phổ thông'
        self.set_seat_style(btn, seat_id, is_business, is_selected=True)
        
        # Cập nhật Text nút
        class_label = "Thương Gia" if is_business else "Phổ Thông"
        self.btn_confirm.setText(f"Xác Nhận Chọn Ghế: {seat_id} ({class_label})")

    def confirm_selection(self):
        if not self.selected_seat:
            QMessageBox.warning(self, "Chú ý", "Vui lòng click chọn 1 ghế trống trước khi xác nhận!")
            return
        # Đóng dialog và trả về Kết quả Thành công
        self.accept()
