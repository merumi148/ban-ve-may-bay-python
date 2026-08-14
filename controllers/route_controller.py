from PyQt6.QtWidgets import QMessageBox, QTableWidgetItem
from core.database_manager import db_manager

class RouteController:
    def __init__(self, view):
        self.view = view
        self.view.btn_add.clicked.connect(self.add_route)
        self.view.btn_delete.clicked.connect(self.delete_route)
        self.view.table.itemSelectionChanged.connect(self.on_select)
        
        self.load_airports()
        self.load_routes()

    def load_airports(self):
        """Lấy danh sách sân bay đổ vào 2 Combobox"""
        self.view.combo_departure.clear()
        self.view.combo_arrival.clear()
        airports = db_manager.fetch_all("SELECT AirportCode, AirportName FROM Airports")
        if not airports: return
        for apt in airports:
            display_text = f"{apt['AirportCode']} - {apt['AirportName']}"
            # Lưu kèm AirportCode như một UserData ẩn phía sau Text
            self.view.combo_departure.addItem(display_text, apt['AirportCode'])
            self.view.combo_arrival.addItem(display_text, apt['AirportCode'])

    def load_routes(self):
        """Lấy danh sách tuyến bay và hiển thị kèm tên sân bay thay vì chỉ mã"""
        self.view.table.setRowCount(0)
        query = """
            SELECT r.RouteID, 
                   CONCAT(a1.AirportCode, ' - ', a1.AirportName) AS Departure,
                   CONCAT(a2.AirportCode, ' - ', a2.AirportName) AS Arrival
            FROM Routes r
            JOIN Airports a1 ON r.DepartureAirportCode = a1.AirportCode
            JOIN Airports a2 ON r.ArrivalAirportCode = a2.AirportCode
        """
        routes = db_manager.fetch_all(query)
        if not routes: return
        
        for i, r in enumerate(routes):
            self.view.table.insertRow(i)
            self.view.table.setItem(i, 0, QTableWidgetItem(str(r['RouteID'])))
            self.view.table.setItem(i, 1, QTableWidgetItem(r['Departure']))
            self.view.table.setItem(i, 2, QTableWidgetItem(r['Arrival']))

    def on_select(self):
        selected = self.view.table.selectedItems()
        if not selected: return
        self.current_id = selected[0].text()

    def add_route(self):
        # currentData() sẽ lấy ra AirportCode mà ta đã set ở addItem
        dep_code = self.view.combo_departure.currentData()
        arr_code = self.view.combo_arrival.currentData()
        
        if dep_code == arr_code:
            QMessageBox.warning(self.view, "Lỗi", "Sân bay đi và đến không được trùng nhau!")
            return
            
        # Kiểm tra trùng lặp (Tuy trong CSDL có CONSTRAINT UNIQUE nhưng kiểm tra ở đây mượt hơn)
        check_query = "SELECT RouteID FROM Routes WHERE DepartureAirportCode = %s AND ArrivalAirportCode = %s"
        if db_manager.fetch_all(check_query, (dep_code, arr_code)):
            QMessageBox.warning(self.view, "Lỗi", "Tuyến bay này đã tồn tại!")
            return
            
        if db_manager.execute_query("INSERT INTO Routes (DepartureAirportCode, ArrivalAirportCode) VALUES (%s, %s)", (dep_code, arr_code)):
            QMessageBox.information(self.view, "Thành công", "Đã thêm tuyến bay mới!")
            self.load_routes()

    def delete_route(self):
        if not hasattr(self, 'current_id'):
            QMessageBox.warning(self.view, "Lỗi", "Vui lòng chọn 1 tuyến bay để xóa!")
            return
            
        reply = QMessageBox.question(self.view, "Xác nhận", "Xoá tuyến bay này?", QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            if db_manager.execute_query("DELETE FROM Routes WHERE RouteID=%s", (self.current_id,)):
                QMessageBox.information(self.view, "Thành công", "Đã xóa tuyến bay!")
                self.load_routes()
                delattr(self, 'current_id')
            else:
                QMessageBox.critical(self.view, "Lỗi", "Không thể xoá. Có thể tuyến bay đang có chuyến bay hoạt động!")
