from PyQt6.QtWidgets import QMessageBox, QTableWidgetItem
from PyQt6.QtCore import Qt, QDate
from core.database_manager import db_manager
from controllers.auth_controller import AuthController
from views.customer_tickets_dialog import CustomerTicketsDialog

class HomeController:
    """
    Controller cho Trang Chủ Khách Hàng. Xử lý tìm kiếm và điều hướng sang Đặt vé hoặc Login.
    """
    def __init__(self, view, on_login_request, on_book_request, on_admin_panel_request):
        self.view = view
        self.on_login_request = on_login_request
        self.on_book_request = on_book_request
        self.on_admin_panel_request = on_admin_panel_request
        
        self.current_flight = None
        
        # Xử lý Header
        self.view.btn_login.clicked.connect(self.on_login_request)
        self.view.btn_logout.clicked.connect(self.handle_logout)
        self.view.btn_admin_panel.clicked.connect(self.on_admin_panel_request)
        self.view.btn_my_tickets.clicked.connect(self.open_my_tickets)
        
        # Xử lý Form - Tìm kiếm thời gian thực
        self.view.combo_dep.currentIndexChanged.connect(lambda: self.search_flights())
        self.view.combo_arr.currentIndexChanged.connect(lambda: self.search_flights())
        self.view.input_date.dateChanged.connect(lambda: self.search_flights())
        self.view.btn_search.clicked.connect(lambda: self.search_flights())
        
        self.view.table_search.itemSelectionChanged.connect(self.on_flight_select)
        self.view.btn_book.clicked.connect(self.handle_booking)
        
        self.load_airports()
        self.view.input_date.setDate(QDate.currentDate()) # Mặc định là hôm nay
        self.search_flights(ignore_date=True) # Lần đầu load toàn bộ chuyến bay tương lai
        self.update_auth_ui()

    def update_auth_ui(self):
        user = AuthController.get_current_user()
        user_type = AuthController.get_user_type()
        
        if user:
            self.view.btn_login.setVisible(False)
            self.view.btn_logout.setVisible(True)
            self.view.lbl_welcome.setText(f"Chào, {user['FullName']}!")
            
            if user_type == 'Admin':
                self.view.btn_admin_panel.setVisible(True)
                self.view.btn_my_tickets.setVisible(False)
            else:
                self.view.btn_admin_panel.setVisible(False)
                self.view.btn_my_tickets.setVisible(True)
        else:
            self.view.btn_login.setVisible(True)
            self.view.btn_logout.setVisible(False)
            self.view.btn_admin_panel.setVisible(False)
            self.view.btn_my_tickets.setVisible(False)
            self.view.lbl_welcome.setText("")

    def handle_logout(self):
        AuthController.logout()
        self.update_auth_ui()

    def load_airports(self):
        airports = db_manager.fetch_all("SELECT AirportCode, City FROM Airports")
        self.view.combo_dep.addItem("Tất cả", "")
        self.view.combo_arr.addItem("Tất cả", "")
        if airports:
            for apt in airports:
                text = f"{apt['City']} ({apt['AirportCode']})"
                self.view.combo_dep.addItem(text, apt['AirportCode'])
                self.view.combo_arr.addItem(text, apt['AirportCode'])

    def search_flights(self, ignore_date=False):
        dep = self.view.combo_dep.currentData()
        arr = self.view.combo_arr.currentData()
        date = self.view.input_date.date().toString("yyyy-MM-dd")
        
        query = """
            SELECT f.FlightID, f.DepartureTime, f.FlightTime, f.Price_Economy, f.Price_Business,
                   a1.City AS DepCity, a2.City AS ArrCity
            FROM Flights f
            JOIN Routes r ON f.RouteID = r.RouteID
            JOIN Airports a1 ON r.DepartureAirportCode = a1.AirportCode
            JOIN Airports a2 ON r.ArrivalAirportCode = a2.AirportCode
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
            
        if not ignore_date:
            # Tìm các chuyến bay từ ngày này trở đi (Thay vì đúng chóc ngày đó)
            query += " AND f.DepartureTime >= %s"
            params.append(f"{date} 00:00:00")
            
        # Sắp xếp theo thời gian sớm nhất
        query += " ORDER BY f.DepartureTime ASC"
            
        flights = db_manager.fetch_all(query, tuple(params))
        
        self.view.table_search.setRowCount(0)
        self.view.btn_book.setEnabled(False)
        self.current_flight = None
        
        if not flights:
            print(">> [Log] Không tìm thấy chuyến bay nào khớp với tìm kiếm.")
            return
            
        print(f">> [Log] Tìm thấy {len(flights)} chuyến bay phù hợp.")
        for i, f in enumerate(flights):
            self.view.table_search.insertRow(i)
            
            # Cột 0: Điểm đi (Thêm icon 📍)
            item_dep = QTableWidgetItem(f"{f['DepCity']}")
            item_dep.setData(Qt.ItemDataRole.UserRole, str(f['FlightID']))
            self.view.table_search.setItem(i, 0, item_dep)
            
            # Cột 1: Điểm đến (Thêm icon 🏁)
            self.view.table_search.setItem(i, 1, QTableWidgetItem(f"{f['ArrCity']}"))
            
            # Cột 2: Ngày giờ (In đậm)
            item_time = QTableWidgetItem(str(f['DepartureTime']))
            item_time.setForeground(Qt.GlobalColor.white)
            self.view.table_search.setItem(i, 2, item_time)
            
            # Cột 3: Thời gian bay
            self.view.table_search.setItem(i, 3, QTableWidgetItem(f"{f['FlightTime']} phút"))
            
            # Cột 4: Giá Eco (Màu xanh lá)
            item_eco = QTableWidgetItem(f"{float(f['Price_Economy']):,.0f} VND")
            item_eco.setData(Qt.ItemDataRole.UserRole, float(f['Price_Economy']))
            item_eco.setForeground(Qt.GlobalColor.green)
            self.view.table_search.setItem(i, 4, item_eco)
            
            # Cột 5: Giá Bus (Màu vàng)
            item_bus = QTableWidgetItem(f"{float(f['Price_Business']):,.0f} VND")
            item_bus.setData(Qt.ItemDataRole.UserRole, float(f['Price_Business']))
            item_bus.setForeground(Qt.GlobalColor.yellow)
            self.view.table_search.setItem(i, 5, item_bus)

    def on_flight_select(self):
        selected = self.view.table_search.selectedItems()
        if not selected or len(selected) < 6: return
        
        # Lấy FlightID ẩn ở cột 0
        flight_id = selected[0].data(Qt.ItemDataRole.UserRole)
        dep_time = selected[2].text()
        # Lấy giá trị raw từ UserRole đã lưu ở cột 4 và 5
        price_eco = selected[4].data(Qt.ItemDataRole.UserRole)
        price_bus = selected[5].data(Qt.ItemDataRole.UserRole)
        
        self.current_flight = {
            'FlightID': flight_id,
            'DepartureTime': dep_time,
            'Price_Economy': price_eco,
            'Price_Business': price_bus
        }
        self.view.btn_book.setEnabled(True)

    def handle_booking(self):
        user = AuthController.get_current_user()
        if not user:
            QMessageBox.information(self.view, "Yêu cầu Đăng nhập", "Vui lòng Đăng nhập hoặc Đăng ký tài khoản để Đặt vé!")
            self.on_login_request()
            return
            
        if AuthController.get_user_type() == 'Admin':
            QMessageBox.warning(self.view, "Chú ý", "Tài khoản Quản trị viên xin hãy vào Trang Quản Trị -> Mục Bán Vé để thực hiện chức năng bán vé tại quầy.")
            return
            
        # Nếu là khách hàng
        self.on_book_request(self.current_flight)

    def open_my_tickets(self):
        dialog = CustomerTicketsDialog(self.view)
        dialog.exec()
