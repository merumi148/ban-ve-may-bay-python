from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLabel, QPushButton, QComboBox, QLineEdit,
    QMessageBox, QFrame
)
from PyQt6.QtCore import Qt
from core.database_manager import db_manager


class EditTicketDialog(QDialog):
    """
    Dialog cho phép Admin chỉnh sửa thông tin vé:
    - Hạng vé (Economy / Business)
    - Số ghế
    - Trạng thái vé (Booked / Paid / Cancelled)
    - Tổng tiền (có thể chỉnh tay hoặc tự động theo hạng)
    """
    def __init__(self, ticket_id, parent=None):
        super().__init__(parent)
        self.ticket_id = ticket_id
        self.flight_data = None  # Sẽ lấy giá từ DB
        self.original_class = None  # Hạng vé gốc để tính hoàn ghế

        self.setWindowTitle(f"Sửa Vé #{ticket_id} - Sky Flight Admin")
        self.setFixedSize(460, 420)
        self.setModal(True)

        self.load_ticket_data()
        self.init_ui()

    def load_ticket_data(self):
        """Tải thông tin vé và chuyến bay từ DB."""
        query = """
            SELECT t.TicketID, t.FlightID, t.TicketClass, t.SeatNumber,
                   t.TotalPrice, t.Status,
                   c.FullName, c.PhoneNumber,
                   f.Price_Economy, f.Price_Business,
                   CONCAT(da.City, ' → ', aa.City) AS Route,
                   t.CustomerID
            FROM Tickets t
            JOIN Customers c ON t.CustomerID = c.CustomerID
            JOIN Flights f ON t.FlightID = f.FlightID
            JOIN Routes r ON f.RouteID = r.RouteID
            JOIN Airports da ON r.DepartureAirportCode = da.AirportCode
            JOIN Airports aa ON r.ArrivalAirportCode = aa.AirportCode
            WHERE t.TicketID = %s
        """
        results = db_manager.fetch_all(query, (self.ticket_id,))
        if results:
            self.ticket_data = results[0]
            self.original_class = results[0]['TicketClass']
        else:
            self.ticket_data = None

    def init_ui(self):
        if not self.ticket_data:
            layout = QVBoxLayout(self)
            layout.addWidget(QLabel("❌ Không tìm thấy thông tin vé!"))
            btn = QPushButton("Đóng")
            btn.clicked.connect(self.reject)
            layout.addWidget(btn)
            return

        td = self.ticket_data
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        # ─── Tiêu đề ───────────────────────────────────────────
        lbl_title = QLabel(f"✏️  CHỈNH SỬA VÉ #{self.ticket_id}")
        lbl_title.setStyleSheet("font-size: 17px; font-weight: bold; margin-bottom: 4px;")
        layout.addWidget(lbl_title)

        # ─── Thông tin chỉ đọc ─────────────────────────────────
        info_frame = QFrame()
        info_frame.setStyleSheet("background: rgba(255,255,255,0.05); border-radius: 6px; padding: 6px;")
        info_layout = QVBoxLayout(info_frame)
        info_layout.setSpacing(2)

        def info_row(label, value):
            lbl = QLabel(f"<b>{label}:</b>  {value}")
            lbl.setStyleSheet("font-size: 12px; color: #aaa;")
            info_layout.addWidget(lbl)

        info_row("Khách hàng", td['FullName'])
        info_row("SĐT", td['PhoneNumber'] or "—")
        info_row("Tuyến bay", td['Route'])
        info_row("Chuyến bay #", str(td['FlightID']))
        layout.addWidget(info_frame)

        # ─── Form chỉnh sửa ────────────────────────────────────
        form = QFormLayout()
        form.setVerticalSpacing(10)

        # Hạng vé
        self.combo_class = QComboBox()
        self.combo_class.addItems(["Phổ thông", "Thương gia"])
        self.combo_class.setCurrentText(td['TicketClass'])
        self.combo_class.currentTextChanged.connect(self._on_class_changed)
        form.addRow("Hạng Vé:", self.combo_class)

        # Số ghế
        self.input_seat = QLineEdit(td['SeatNumber'] or "")
        self.input_seat.setPlaceholderText("Ví dụ: 5A, 12C ...")
        form.addRow("Số Ghế:", self.input_seat)

        # Trạng thái
        self.combo_status = QComboBox()
        self.combo_status.addItems(["Booked", "Paid", "Cancelled"])
        self.combo_status.setCurrentText(td['Status'])
        form.addRow("Trạng Thái:", self.combo_status)

        # Tổng tiền
        price_row = QHBoxLayout()
        self.input_price = QLineEdit(str(td['TotalPrice']))
        self.input_price.setPlaceholderText("Nhập số tiền (VND)...")
        self.btn_auto_price = QPushButton("⚡ Tự động")
        self.btn_auto_price.setFixedWidth(100)
        self.btn_auto_price.setToolTip("Tính lại giá theo hạng vé hiện tại của chuyến bay")
        self.btn_auto_price.clicked.connect(self._auto_fill_price)
        price_row.addWidget(self.input_price)
        price_row.addWidget(self.btn_auto_price)

        price_widget_container = QFrame()
        price_widget_container.setLayout(price_row)
        form.addRow("Tổng Tiền (VND):", price_widget_container)

        # Label giá gốc tham khảo
        eco_fmt = f"{float(td['Price_Economy']):,.0f}"
        bus_fmt = f"{float(td['Price_Business']):,.0f}"
        self.lbl_ref_price = QLabel(
            f"<i>Giá gốc chuyến bay — Phổ Thông: {eco_fmt} VND | Thương Gia: {bus_fmt} VND</i>"
        )
        self.lbl_ref_price.setStyleSheet("color: #888; font-size: 11px;")
        form.addRow("", self.lbl_ref_price)

        layout.addLayout(form)
        layout.addStretch()

        # ─── Nút hành động ─────────────────────────────────────
        btn_layout = QHBoxLayout()
        btn_save = QPushButton("💾 Lưu Thay Đổi")
        btn_save.setProperty("class", "success")
        btn_save.setMinimumHeight(42)
        btn_save.clicked.connect(self.save_changes)

        btn_cancel_dialog = QPushButton("Hủy")
        btn_cancel_dialog.setMinimumHeight(42)
        btn_cancel_dialog.clicked.connect(self.reject)

        btn_layout.addWidget(btn_cancel_dialog)
        btn_layout.addWidget(btn_save)
        layout.addLayout(btn_layout)

    # ───────────────────────────────────────────────────────────
    def _on_class_changed(self, new_class):
        """Khi đổi hạng, gợi ý tự động cập nhật giá."""
        self._auto_fill_price()

    def _auto_fill_price(self):
        """Điền tự động giá theo hạng vé được chọn."""
        if not self.ticket_data:
            return
        cls = self.combo_class.currentText()
        if cls == "Phổ thông":
            price = float(self.ticket_data['Price_Economy'])
        else:
            price = float(self.ticket_data['Price_Business'])
        self.input_price.setText(f"{price:.2f}")

    # ───────────────────────────────────────────────────────────
    def save_changes(self):
        """Validate và lưu thay đổi vào DB."""
        new_class = self.combo_class.currentText()
        new_seat = self.input_seat.text().strip()
        new_status = self.combo_status.currentText()

        # Validate giá
        try:
            new_price = float(self.input_price.text().replace(",", "").replace(" ", ""))
            if new_price < 0:
                raise ValueError
        except ValueError:
            QMessageBox.warning(self, "Lỗi nhập liệu", "Tổng tiền không hợp lệ! Vui lòng nhập số dương.")
            return

        # Validate số ghế
        if not new_seat:
            QMessageBox.warning(self, "Lỗi nhập liệu", "Số ghế không được để trống!")
            return

        # ── Xử lý thay đổi số ghế còn lại nếu đổi hạng ───────
        old_class = self.original_class
        flight_id = self.ticket_data['FlightID']
        old_status = self.ticket_data['Status']

        try:
            # 1. Cập nhật thông tin vé
            db_manager.execute_query(
                """UPDATE Tickets
                   SET TicketClass=%s, SeatNumber=%s, Status=%s, TotalPrice=%s
                   WHERE TicketID=%s""",
                (new_class, new_seat, new_status, new_price, self.ticket_id)
            )

            # 2. Điều chỉnh RemainingSeats nếu hạng thay đổi
            #    (Chỉ khi vé không bị cancelled — ghế đó đang được giữ)
            if old_class != new_class and old_status != 'Cancelled':
                # Hoàn ghế hạng cũ
                if old_class == 'Phổ thông':
                    db_manager.execute_query(
                        "UPDATE Flights SET RemainingSeats_Economy = RemainingSeats_Economy + 1 WHERE FlightID=%s",
                        (flight_id,)
                    )
                else:
                    db_manager.execute_query(
                        "UPDATE Flights SET RemainingSeats_Business = RemainingSeats_Business + 1 WHERE FlightID=%s",
                        (flight_id,)
                    )
                # Trừ ghế hạng mới
                if new_class == 'Phổ thông':
                    db_manager.execute_query(
                        "UPDATE Flights SET RemainingSeats_Economy = RemainingSeats_Economy - 1 WHERE FlightID=%s",
                        (flight_id,)
                    )
                else:
                    db_manager.execute_query(
                        "UPDATE Flights SET RemainingSeats_Business = RemainingSeats_Business - 1 WHERE FlightID=%s",
                        (flight_id,)
                    )

            # 3. Xử lý nếu trạng thái chuyển thành Cancelled (hoàn ghế)
            if old_status != 'Cancelled' and new_status == 'Cancelled':
                if new_class == 'Phổ thông':
                    db_manager.execute_query(
                        "UPDATE Flights SET RemainingSeats_Economy = RemainingSeats_Economy + 1 WHERE FlightID=%s",
                        (flight_id,)
                    )
                else:
                    db_manager.execute_query(
                        "UPDATE Flights SET RemainingSeats_Business = RemainingSeats_Business + 1 WHERE FlightID=%s",
                        (flight_id,)
                    )

            # 4. Xử lý nếu trạng thái chuyển từ Cancelled về active (trừ ghế)
            if old_status == 'Cancelled' and new_status != 'Cancelled':
                if new_class == 'Phổ thông':
                    db_manager.execute_query(
                        "UPDATE Flights SET RemainingSeats_Economy = RemainingSeats_Economy - 1 WHERE FlightID=%s",
                        (flight_id,)
                    )
                else:
                    db_manager.execute_query(
                        "UPDATE Flights SET RemainingSeats_Business = RemainingSeats_Business - 1 WHERE FlightID=%s",
                        (flight_id,)
                    )

            QMessageBox.information(
                self, "Thành công",
                f"✅ Đã cập nhật vé #{self.ticket_id} thành công!\n"
                f"Ghế: {new_seat} | Hạng: {new_class} | "
                f"Trạng thái: {new_status} | Giá: {new_price:,.0f} VND"
            )
            self.accept()

        except Exception as e:
            QMessageBox.critical(self, "Lỗi hệ thống", f"Không thể cập nhật vé: {e}")
