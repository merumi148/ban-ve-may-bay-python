from PyQt6.QtWidgets import QMessageBox, QTableWidgetItem
from PyQt6.QtCore import Qt
from core.database_manager import db_manager
from views.components.seat_map_dialog import SeatMapDialog

class FlightController:
    def __init__(self, view):
        self.view = view
        self.view.btn_add.clicked.connect(self.add_flight)
        self.view.btn_edit.clicked.connect(self.update_flight)
        self.view.btn_delete.clicked.connect(self.delete_flight)
        self.view.btn_seat_map.clicked.connect(self.show_seat_map)
        self.view.table_flights.itemSelectionChanged.connect(self.on_table_select)

        self.load_routes_into_combo()
        self.load_flights()

    def load_routes_into_combo(self):
        self.view.combo_route.clear()
        query = """
            SELECT r.RouteID, a1.City AS DepCity, a2.City AS ArrCity 
            FROM Routes r
            JOIN Airports a1 ON r.DepartureAirportCode = a1.AirportCode
            JOIN Airports a2 ON r.ArrivalAirportCode = a2.AirportCode
        """
        routes = db_manager.fetch_all(query)
        if not routes: return
        for r in routes:
            text = f"{r['DepCity']} ✈ {r['ArrCity']}"
            self.view.combo_route.addItem(text, r['RouteID'])

    def load_flights(self):
        self.view.table_flights.setRowCount(0)
        query = """
            SELECT f.FlightID, f.RouteID, f.DepartureTime, f.FlightTime, f.Status, f.Price_Economy, f.Price_Business,
                   a1.City AS DepCity, a2.City AS ArrCity 
            FROM Flights f
            JOIN Routes r ON f.RouteID = r.RouteID
            JOIN Airports a1 ON r.DepartureAirportCode = a1.AirportCode
            JOIN Airports a2 ON r.ArrivalAirportCode = a2.AirportCode
        """
        flights = db_manager.fetch_all(query)
        if not flights: return

        for row_idx, flight in enumerate(flights):
            self.view.table_flights.insertRow(row_idx)
            def create_item(value): return QTableWidgetItem(str(value) if value is not None else "")
            
            route_display = f"{flight['DepCity']} -> {flight['ArrCity']}"
            
            self.view.table_flights.setItem(row_idx, 0, create_item(flight['FlightID']))
            
            # Cột 1 chứa tên đường bay, nhưng phải lưu ẩn RouteID để dùng khi chọn dòng
            item_route = create_item(route_display)
            item_route.setData(Qt.ItemDataRole.UserRole, flight['RouteID'])
            self.view.table_flights.setItem(row_idx, 1, item_route)
            
            self.view.table_flights.setItem(row_idx, 2, create_item(flight['DepartureTime']))
            self.view.table_flights.setItem(row_idx, 3, create_item(flight['FlightTime']))
            self.view.table_flights.setItem(row_idx, 4, create_item(flight['Status']))
            self.view.table_flights.setItem(row_idx, 5, create_item(flight['Price_Economy']))
            self.view.table_flights.setItem(row_idx, 6, create_item(flight['Price_Business']))

    def on_table_select(self):
        selected_items = self.view.table_flights.selectedItems()
        if not selected_items or len(selected_items) < 7: return
        
        self.current_flight_id = selected_items[0].text()
        
        # Lấy RouteID đang ẩn ở cột 1 và chọn giá trị tương ứng trong Combobox
        route_id = selected_items[1].data(Qt.ItemDataRole.UserRole)
        idx = self.view.combo_route.findData(route_id)
        if idx >= 0: 
            self.view.combo_route.setCurrentIndex(idx)
            
        self.view.input_departure_time.setText(selected_items[2].text())
        self.view.input_flight_time.setText(selected_items[3].text())
        self.view.combo_status.setCurrentText(selected_items[4].text())
        self.view.input_price_eco.setText(selected_items[5].text())
        self.view.input_price_bus.setText(selected_items[6].text())

    def add_flight(self):
        route_id = self.view.combo_route.currentData()
        if not route_id:
            QMessageBox.warning(self.view, "Lỗi", "Chưa có tuyến bay, vui lòng thêm tuyến bay trước!")
            return
            
        departure_time = self.view.input_departure_time.text().strip()
        flight_time = self.view.input_flight_time.text().strip()
        status = self.view.combo_status.currentText()
        price_eco = self.view.input_price_eco.text().strip()
        price_bus = self.view.input_price_bus.text().strip()

        if not all([departure_time, flight_time, price_eco, price_bus]):
            QMessageBox.warning(self.view, "Lỗi", "Vui lòng nhập đầy đủ!")
            return

        query = """
            INSERT INTO Flights (RouteID, DepartureTime, FlightTime, Status, Price_Economy, Price_Business, 
                                 TotalSeats_Economy, TotalSeats_Business, RemainingSeats_Economy, RemainingSeats_Business)
            VALUES (%s, %s, %s, %s, %s, %s, 100, 50, 100, 50)
        """
        params = (route_id, departure_time, flight_time, status, price_eco, price_bus)
        
        try:
            if db_manager.execute_query(query, params):
                QMessageBox.information(self.view, "Thành công", "Đã thêm chuyến bay mới!")
                self.load_flights()
        except Exception as e:
            QMessageBox.critical(self.view, "Lỗi", f"Có lỗi xảy ra: {e}")

    def update_flight(self):
        if not hasattr(self, 'current_flight_id'): return
        route_id = self.view.combo_route.currentData()
        departure_time = self.view.input_departure_time.text().strip()
        flight_time = self.view.input_flight_time.text().strip()
        status = self.view.combo_status.currentText()
        price_eco = self.view.input_price_eco.text().strip()
        price_bus = self.view.input_price_bus.text().strip()

        query = """
            UPDATE Flights 
            SET RouteID=%s, DepartureTime=%s, FlightTime=%s, Status=%s, Price_Economy=%s, Price_Business=%s
            WHERE FlightID=%s
        """
        params = (route_id, departure_time, flight_time, status, price_eco, price_bus, self.current_flight_id)
        if db_manager.execute_query(query, params):
            QMessageBox.information(self.view, "Thành công", "Đã cập nhật chuyến bay!")
            self.load_flights()

    def delete_flight(self):
        if not hasattr(self, 'current_flight_id'): return
        if QMessageBox.question(self.view, 'Xóa', "Chắc chắn xoá chuyến bay này?") == QMessageBox.StandardButton.Yes:
            if db_manager.execute_query("DELETE FROM Flights WHERE FlightID=%s", (self.current_flight_id,)):
                delattr(self, 'current_flight_id')
                self.load_flights()

    def show_seat_map(self):
        if not hasattr(self, 'current_flight_id'):
            QMessageBox.warning(self.view, "Chú ý", "Vui lòng chọn 1 chuyến bay trên bảng để xem sơ đồ!")
            return
        # Mở cửa sổ popup xem sơ đồ ghế
        dialog = SeatMapDialog(self.current_flight_id, self.view)
        dialog.exec()
