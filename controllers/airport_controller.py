from PyQt6.QtWidgets import QMessageBox, QTableWidgetItem
from core.database_manager import db_manager

class AirportController:
    def __init__(self, view):
        self.view = view
        self.view.btn_add.clicked.connect(self.add_airport)
        self.view.btn_edit.clicked.connect(self.update_airport)
        self.view.btn_delete.clicked.connect(self.delete_airport)
        self.view.table.itemSelectionChanged.connect(self.on_select)
        self.load_data()

    def load_data(self):
        self.view.table.setRowCount(0)
        airports = db_manager.fetch_all("SELECT AirportCode, AirportName, City FROM Airports")
        if not airports: return
        
        for i, apt in enumerate(airports):
            self.view.table.insertRow(i)
            self.view.table.setItem(i, 0, QTableWidgetItem(apt['AirportCode']))
            self.view.table.setItem(i, 1, QTableWidgetItem(apt['AirportName']))
            self.view.table.setItem(i, 2, QTableWidgetItem(apt['City']))

    def on_select(self):
        selected = self.view.table.selectedItems()
        if not selected or len(selected) < 3: return
        self.current_code = selected[0].text()
        self.view.input_code.setText(selected[0].text())
        self.view.input_name.setText(selected[1].text())
        self.view.input_city.setText(selected[2].text())

    def add_airport(self):
        code = self.view.input_code.text().strip().upper()
        name = self.view.input_name.text().strip()
        city = self.view.input_city.text().strip()
        
        if not all([code, name, city]):
            QMessageBox.warning(self.view, "Lỗi", "Vui lòng nhập đầy đủ thông tin!")
            return
            
        if db_manager.execute_query("INSERT INTO Airports (AirportCode, AirportName, City) VALUES (%s, %s, %s)", (code, name, city)):
            QMessageBox.information(self.view, "Thành công", "Đã thêm sân bay mới!")
            self.load_data()
            self.clear_form()
        else:
            QMessageBox.critical(self.view, "Lỗi", "Không thể thêm. Mã sân bay có thể đã tồn tại!")

    def update_airport(self):
        if not hasattr(self, 'current_code'):
            QMessageBox.warning(self.view, "Lỗi", "Vui lòng chọn sân bay cần sửa!")
            return
            
        code = self.view.input_code.text().strip().upper()
        name = self.view.input_name.text().strip()
        city = self.view.input_city.text().strip()
        
        if db_manager.execute_query("UPDATE Airports SET AirportCode=%s, AirportName=%s, City=%s WHERE AirportCode=%s", (code, name, city, self.current_code)):
            QMessageBox.information(self.view, "Thành công", "Đã cập nhật sân bay!")
            self.load_data()
            self.clear_form()

    def delete_airport(self):
        if not hasattr(self, 'current_code'): return
        reply = QMessageBox.question(self.view, "Xác nhận", f"Xoá sân bay {self.current_code}?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            if db_manager.execute_query("DELETE FROM Airports WHERE AirportCode=%s", (self.current_code,)):
                QMessageBox.information(self.view, "Thành công", "Đã xóa!")
                self.load_data()
                self.clear_form()
            else:
                QMessageBox.critical(self.view, "Lỗi", "Không thể xoá. Sân bay này có thể đang được dùng trong tuyến bay!")

    def clear_form(self):
        self.view.input_code.clear()
        self.view.input_name.clear()
        self.view.input_city.clear()
        if hasattr(self, 'current_code'): delattr(self, 'current_code')
