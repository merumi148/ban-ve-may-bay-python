from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel, QPushButton, QComboBox, QMessageBox
from core.database_manager import db_manager
from controllers.auth_controller import AuthController
from views.components.seat_map_dialog import SeatMapDialog

class CheckoutDialog(QDialog):
    """
    Giao diện Đặt vé siêu tốc dành cho Khách hàng đã Đăng nhập.
    """
    def __init__(self, flight_data, parent=None):
        super().__init__(parent)
        self.flight_data = flight_data
        self.selected_seat = None
        self.selected_seat_class = None
        
        self.setWindowTitle("Xác Nhận Đặt Vé - Sky Flight")
        self.setFixedSize(400, 390)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        
        lbl_title = QLabel("CHI TIẾT ĐẶT VÉ")
        lbl_title.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 10px;")
        layout.addWidget(lbl_title)
        
        self.lbl_flight = QLabel(f"Chuyến bay: #{self.flight_data['FlightID']} | Khởi hành: {self.flight_data['DepartureTime']}")
        layout.addWidget(self.lbl_flight)
        
        self.btn_seat = QPushButton("Mở Sơ Đồ & Chọn Ghế")
        self.btn_seat.setProperty("class", "warning")
        self.btn_seat.clicked.connect(self.open_seat_map)
        layout.addWidget(self.btn_seat)
        
        seat_row_layout = QHBoxLayout()
        self.lbl_seat = QLabel("Ghế đã chọn: Chưa có")
        self.lbl_seat.setStyleSheet("color: #f57c00; font-weight: bold;")
        self.btn_reset_seat = QPushButton("↺ Đổi ghế")
        self.btn_reset_seat.setProperty("class", "flat")
        self.btn_reset_seat.setVisible(False)
        self.btn_reset_seat.clicked.connect(self.reset_seat)
        seat_row_layout.addWidget(self.lbl_seat)
        seat_row_layout.addWidget(self.btn_reset_seat)
        layout.addLayout(seat_row_layout)
        
        form = QFormLayout()
        self.combo_class = QComboBox()
        self.combo_class.addItems(["Phổ thông", "Thương gia"])
        self.combo_class.currentTextChanged.connect(self.update_price)
        self.combo_class.setToolTip("Hạng vé sẽ được tự động cập nhật khi bạn chọn ghế")
        
        self.lbl_price = QLabel("0 VND")
        self.lbl_price.setStyleSheet("font-size: 18px; color: #ff5252; font-weight: bold;")
        
        self.lbl_price_note = QLabel("")
        self.lbl_price_note.setStyleSheet("color: #888; font-size: 11px;")
        
        form.addRow("Hạng Vé:", self.combo_class)
        form.addRow("Tổng Tiền:", self.lbl_price)
        form.addRow("", self.lbl_price_note)
        layout.addLayout(form)
        
        layout.addStretch()
        
        self.btn_pay = QPushButton("Xác Nhận & Thanh Toán")
        self.btn_pay.setProperty("class", "success")
        self.btn_pay.setMinimumHeight(45)
        self.btn_pay.clicked.connect(self.process_payment)
        layout.addWidget(self.btn_pay)
        
        self.update_price()

    def update_price(self):
        cls = self.combo_class.currentText()
        price = self.flight_data['Price_Economy'] if cls == 'Economy' else self.flight_data['Price_Business']
        self.lbl_price.setText(f"{price:,.0f} VND")
        
        # Hiển thị giá tham khảo của hạng còn lại
        if cls == 'Phổ thông':
            other_price = self.flight_data['Price_Business']
            self.lbl_price_note.setText(f"(Hạng Thương gia: {other_price:,.0f} VND)")
        else:
            other_price = self.flight_data['Price_Economy']
            self.lbl_price_note.setText(f"(Hạng Phổ thông: {other_price:,.0f} VND)")

    def open_seat_map(self):
        dialog = SeatMapDialog(self.flight_data['FlightID'], mode="select", parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.selected_seat = dialog.selected_seat
            self.selected_seat_class = dialog.selected_seat_class  # 'Business' hoặc 'Economy'
            seat_class = self.selected_seat_class
            
            # Hiển thị ghế đã chọn
            class_label = self.selected_seat_class
            self.lbl_seat.setText(f"Ghế đã chọn: {self.selected_seat} ({class_label})")
            
            # Tự động đồng bộ hạng vé theo ghế đã chọn
            self.combo_class.blockSignals(True)  # Tạm ngừng signal để tránh gọi update_price 2 lần
            self.combo_class.setCurrentText(seat_class)
            self.combo_class.blockSignals(False)
            self.combo_class.setEnabled(False)  # Khóa combo — hạng vé do ghế quyết định
            
            # Hiển thị nút đổi ghế
            self.btn_reset_seat.setVisible(True)
            self.btn_seat.setText("🗺️ Xem lại & Đổi Ghế")
            
            # Cập nhật giá theo hạng ghế đã chọn
            self.update_price()

    def process_payment(self):
        if not self.selected_seat:
            QMessageBox.warning(self, "Lỗi", "Vui lòng click nút 'Mở Sơ Đồ' để chọn 1 ghế trống!")
            return
            
        user = AuthController.get_current_user()
        cls = self.combo_class.currentText()
        price = self.flight_data['Price_Economy'] if cls == 'Economy' else self.flight_data['Price_Business']
        
        try:
            # 1. Tạo Vé (Dùng giá trị chuẩn từ sơ đồ ghế)
            ticket_query = """
                INSERT INTO Tickets (FlightID, CustomerID, TicketClass, TotalPrice, Status, SeatNumber)
                VALUES (%s, %s, %s, %s, 'Paid', %s)
            """
            db_manager.execute_query(ticket_query, (self.flight_data['FlightID'], user['CustomerID'], self.selected_seat_class, price, self.selected_seat))
            
            # 2. Trừ ghế
            if self.selected_seat_class == "Phổ thông":
                db_manager.execute_query("UPDATE Flights SET RemainingSeats_Economy = RemainingSeats_Economy - 1 WHERE FlightID=%s", (self.flight_data['FlightID'],))
            else:
                db_manager.execute_query("UPDATE Flights SET RemainingSeats_Business = RemainingSeats_Business - 1 WHERE FlightID=%s", (self.flight_data['FlightID'],))
                
            QMessageBox.information(self, "Thành công", f"Cảm ơn bạn đã đặt vé!\nGhế: {self.selected_seat}\nTổng thanh toán: {price:,.0f} VND")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Không thể hoàn tất giao dịch: {e}")

    def reset_seat(self):
        """Reset lựa chọn ghế để người dùng chọn lại từ đầu."""
        self.selected_seat = None
        self.selected_seat_class = None
        self.lbl_seat.setText("Ghế đã chọn: Chưa có")
        self.combo_class.setEnabled(True)  # Mở khóa combo
        self.btn_reset_seat.setVisible(False)
        self.btn_seat.setText("🗺️ Mở Sơ Đồ & Chọn Ghế")
        self.update_price()
