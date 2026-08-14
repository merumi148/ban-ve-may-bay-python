from PyQt6.QtWidgets import QMessageBox, QTableWidgetItem, QDialog
from PyQt6.QtCore import Qt
from core.database_manager import db_manager
from views.components.seat_map_dialog import SeatMapDialog

class BookingController:
    def __init__(self, view):
        self.view = view
        
        # State
        self.current_flight = None
        self.selected_seat = None
        self.selected_seat_class = None
        
        # Events
        self.view.btn_search.clicked.connect(self.search_flights)
        self.view.table_search.itemSelectionChanged.connect(self.on_flight_select)
        self.view.btn_choose_seat.clicked.connect(self.open_seat_map)
        self.view.combo_ticket_class.currentTextChanged.connect(self.update_price)
        self.view.input_cccd.editingFinished.connect(self.auto_fill_customer) # Nhập xong CCCD tự động tìm khách cũ
        self.view.btn_book.clicked.connect(self.book_ticket)
        
        self.load_airports()

    def load_airports(self):
        airports = db_manager.fetch_all("SELECT AirportCode, City FROM Airports")
        self.view.combo_dep.addItem("Tất cả", "")
        self.view.combo_arr.addItem("Tất cả", "")
        if airports:
            for apt in airports:
                text = f"{apt['City']} ({apt['AirportCode']})"
                self.view.combo_dep.addItem(text, apt['AirportCode'])
                self.view.combo_arr.addItem(text, apt['AirportCode'])

    def search_flights(self):
        dep = self.view.combo_dep.currentData()
        arr = self.view.combo_arr.currentData()
        date = self.view.input_date.text().strip()
        
        query = """
            SELECT f.FlightID, f.DepartureTime, f.FlightTime, f.Price_Economy, f.Price_Business,
                   r.DepartureAirportCode, r.ArrivalAirportCode
            FROM Flights f
            JOIN Routes r ON f.RouteID = r.RouteID
            WHERE f.Status = 'Scheduled' 
              AND f.RemainingSeats_Economy > 0 
              AND f.RemainingSeats_Business > 0
        """
        params = []
        if dep:
            query += " AND r.DepartureAirportCode = %s"
            params.append(dep)
        if arr:
            query += " AND r.ArrivalAirportCode = %s"
            params.append(arr)
        if date:
            query += " AND f.DepartureTime LIKE %s"
            params.append(f"{date}%")
            
        flights = db_manager.fetch_all(query, tuple(params))
        
        self.view.table_search.setRowCount(0)
        if not flights:
            QMessageBox.information(self.view, "Kết quả", "Không tìm thấy chuyến bay phù hợp!")
            return
            
        for i, f in enumerate(flights):
            self.view.table_search.insertRow(i)
            self.view.table_search.setItem(i, 0, QTableWidgetItem(str(f['FlightID'])))
            self.view.table_search.setItem(i, 1, QTableWidgetItem(str(f['DepartureTime'])))
            self.view.table_search.setItem(i, 2, QTableWidgetItem(str(f['FlightTime'])))
            self.view.table_search.setItem(i, 3, QTableWidgetItem(str(f['Price_Economy'])))
            self.view.table_search.setItem(i, 4, QTableWidgetItem(str(f['Price_Business'])))

    def on_flight_select(self):
        selected = self.view.table_search.selectedItems()
        if not selected: return
        
        flight_id = selected[0].text()
        dep_time = selected[1].text()
        price_eco = float(selected[3].text())
        price_bus = float(selected[4].text())
        
        self.current_flight = {
            'FlightID': flight_id,
            'DepartureTime': dep_time,
            'Price_Economy': price_eco,
            'Price_Business': price_bus
        }
        
        self.view.lbl_selected_flight.setText(f"Chuyến bay: #{flight_id} | Khởi hành: {dep_time}")
        self.view.btn_choose_seat.setEnabled(True)
        
        # Reset ghế đã chọn
        self.selected_seat = None
        self.selected_seat_class = None
        self.view.lbl_selected_seat.setText("Ghế đã chọn: Chưa có")
        self.view.combo_ticket_class.setEnabled(True) # Mở khóa combo khi đổi chuyến
        self.update_price()

    def open_seat_map(self):
        if not self.current_flight: return
        dialog = SeatMapDialog(self.current_flight['FlightID'], mode="select", parent=self.view)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.selected_seat = dialog.selected_seat
            self.selected_seat_class = dialog.selected_seat_class # 'Business' hoặc 'Economy'
            seat_class = self.selected_seat_class
            
            # 1. Hiển thị ghế
            class_label = self.selected_seat_class
            self.view.lbl_selected_seat.setText(f"Ghế đã chọn: {self.selected_seat} ({class_label})")
            
            # 2. Đồng bộ hạng vé và Khóa combo
            self.view.combo_ticket_class.blockSignals(True)
            self.view.combo_ticket_class.setCurrentText(seat_class)
            self.view.combo_ticket_class.blockSignals(False)
            self.view.combo_ticket_class.setEnabled(False) # Hạng vé phải khớp với ghế
            
            # 3. Cập nhật giá
            self.update_price()

    def update_price(self):
        if not self.current_flight: return
        ticket_class = self.view.combo_ticket_class.currentText()
        if ticket_class == "Phổ thông":
            price = self.current_flight['Price_Economy']
        else:
            price = self.current_flight['Price_Business']
            
        # Format tiền tệ
        self.view.lbl_total_price.setText(f"{price:,.0f} VND")

    def auto_fill_customer(self):
        cccd = self.view.input_cccd.text().strip()
        if not cccd: return
        customer = db_manager.fetch_all("SELECT FullName, PhoneNumber, Email FROM Customers WHERE IDCard = %s", (cccd,))
        if customer:
            self.view.input_name.setText(customer[0]['FullName'])
            self.view.input_phone.setText(customer[0]['PhoneNumber'])
            self.view.input_email.setText(customer[0]['Email'] if customer[0]['Email'] else "")

    def book_ticket(self):
        if not self.current_flight:
            QMessageBox.warning(self.view, "Lỗi", "Vui lòng chọn 1 chuyến bay!")
            return
        if not self.selected_seat:
            QMessageBox.warning(self.view, "Lỗi", "Vui lòng Mở sơ đồ và chọn 1 ghế trống!")
            return
            
        cccd = self.view.input_cccd.text().strip()
        name = self.view.input_name.text().strip()
        phone = self.view.input_phone.text().strip()
        email = self.view.input_email.text().strip()
        ticket_class = self.view.combo_ticket_class.currentText()
        
        if not cccd or not name or not phone:
            QMessageBox.warning(self.view, "Lỗi", "Vui lòng điền đủ thông tin Khách hàng (CCCD, Họ tên, SĐT)!")
            return
            
        price = self.current_flight['Price_Economy'] if self.selected_seat_class == "Phổ thông" else self.current_flight['Price_Business']
        
        try:
            # 1. Xử lý Khách Hàng
            customer_query = "SELECT CustomerID FROM Customers WHERE IDCard = %s"
            customer_res = db_manager.fetch_all(customer_query, (cccd,))
            
            if customer_res:
                customer_id = customer_res[0]['CustomerID']
                # Cập nhật thông tin lỡ khách đổi sđt
                db_manager.execute_query("UPDATE Customers SET FullName=%s, PhoneNumber=%s, Email=%s WHERE CustomerID=%s", 
                                         (name, phone, email, customer_id))
            else:
                db_manager.execute_query("INSERT INTO Customers (FullName, IDCard, PhoneNumber, Email) VALUES (%s, %s, %s, %s)", 
                                         (name, cccd, phone, email))
                # Lấy ID vừa insert
                customer_id = db_manager.fetch_all("SELECT LAST_INSERT_ID() AS id")[0]['id']
                
            # 2. Xử lý Tạo Vé (Sử dụng self.selected_seat_class đã được đồng bộ từ sơ đồ ghế)
            ticket_query = """
                INSERT INTO Tickets (FlightID, CustomerID, TicketClass, TotalPrice, Status, SeatNumber)
                VALUES (%s, %s, %s, %s, 'Paid', %s)
            """
            db_manager.execute_query(ticket_query, (self.current_flight['FlightID'], customer_id, self.selected_seat_class, price, self.selected_seat))
            
            # 3. Trừ đi 1 ghế
            if self.selected_seat_class == "Phổ thông":
                db_manager.execute_query("UPDATE Flights SET RemainingSeats_Economy = RemainingSeats_Economy - 1 WHERE FlightID=%s", (self.current_flight['FlightID'],))
            else:
                db_manager.execute_query("UPDATE Flights SET RemainingSeats_Business = RemainingSeats_Business - 1 WHERE FlightID=%s", (self.current_flight['FlightID'],))
                
            QMessageBox.information(self.view, "Thành công", f"Đã thanh toán thành công!\nGhế: {self.selected_seat}\nTổng tiền: {price:,.0f} VND")
            
            # Reset Form
            self.selected_seat = None
            self.view.lbl_selected_seat.setText("Ghế đã chọn: Chưa có")
            self.view.input_cccd.clear()
            self.view.input_name.clear()
            self.view.input_phone.clear()
            self.view.input_email.clear()
            self.search_flights() # Refresh lại để cập nhật số lượng ghế
            
        except Exception as e:
            QMessageBox.critical(self.view, "Lỗi Hệ Thống", f"Không thể tạo vé: {e}")
