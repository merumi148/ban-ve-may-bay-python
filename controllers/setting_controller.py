from PyQt6.QtWidgets import QMessageBox, QTableWidgetItem
from core.database_manager import db_manager

class SettingController:
    def __init__(self, view):
        self.view = view
        self.view.btn_update.clicked.connect(self.update_setting)
        self.view.table.itemSelectionChanged.connect(self.on_select)
        self.load_data()

    def load_data(self):
        self.view.table.setRowCount(0)
        settings = db_manager.fetch_all("SELECT SettingKey, SettingValue, Description FROM SystemSettings")
        if not settings: return
        for i, s in enumerate(settings):
            self.view.table.insertRow(i)
            self.view.table.setItem(i, 0, QTableWidgetItem(s['SettingKey']))
            self.view.table.setItem(i, 1, QTableWidgetItem(str(s['SettingValue'])))
            self.view.table.setItem(i, 2, QTableWidgetItem(s['Description']))

    def on_select(self):
        selected = self.view.table.selectedItems()
        if not selected or len(selected) < 3: return
        self.view.input_key.setText(selected[0].text())
        self.view.input_value.setText(selected[1].text())
        self.view.input_desc.setText(selected[2].text())

    def update_setting(self):
        key = self.view.input_key.text()
        value = self.view.input_value.text().strip()
        
        if not key or not value:
            QMessageBox.warning(self.view, "Cảnh báo", "Vui lòng chọn 1 tham số và nhập giá trị mới!")
            return
            
        if not value.isdigit():
            QMessageBox.warning(self.view, "Lỗi", "Giá trị cấu hình hiện tại chỉ hỗ trợ số nguyên!")
            return
            
        if db_manager.execute_query("UPDATE SystemSettings SET SettingValue=%s WHERE SettingKey=%s", (int(value), key)):
            QMessageBox.information(self.view, "Thành công", f"Đã cập nhật {key} = {value}")
            self.load_data()
            self.view.input_key.clear()
            self.view.input_value.clear()
            self.view.input_desc.clear()
