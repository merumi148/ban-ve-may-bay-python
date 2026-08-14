import bcrypt
from PyQt6.QtWidgets import QMessageBox, QTableWidgetItem
from core.database_manager import db_manager

class UserController:
    def __init__(self, view):
        self.view = view
        self.view.btn_add.clicked.connect(self.add_user)
        self.view.btn_edit.clicked.connect(self.update_user)
        self.view.btn_delete.clicked.connect(self.delete_user)
        self.view.table.itemSelectionChanged.connect(self.on_select)
        self.load_data()

    def load_data(self):
        self.view.table.setRowCount(0)
        users = db_manager.fetch_all("SELECT UserID, Username, FullName, Role FROM Users")
        if not users: return
        for i, u in enumerate(users):
            self.view.table.insertRow(i)
            self.view.table.setItem(i, 0, QTableWidgetItem(str(u['UserID'])))
            self.view.table.setItem(i, 1, QTableWidgetItem(u['Username']))
            self.view.table.setItem(i, 2, QTableWidgetItem(u['FullName']))
            self.view.table.setItem(i, 3, QTableWidgetItem(u['Role']))

    def on_select(self):
        selected = self.view.table.selectedItems()
        if not selected or len(selected) < 4: return
        self.current_id = selected[0].text()
        self.view.input_username.setText(selected[1].text())
        self.view.input_fullname.setText(selected[2].text())
        self.view.combo_role.setCurrentText(selected[3].text())
        self.view.input_password.clear()

    def add_user(self):
        username = self.view.input_username.text().strip()
        password = self.view.input_password.text().strip()
        fullname = self.view.input_fullname.text().strip()
        role = self.view.combo_role.currentText()
        
        if not all([username, password, fullname]):
            QMessageBox.warning(self.view, "Lỗi", "Vui lòng nhập đủ Tên Đăng Nhập, Mật khẩu và Họ tên!")
            return
            
        hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        query = "INSERT INTO Users (Username, PasswordHash, FullName, Role) VALUES (%s, %s, %s, %s)"
        if db_manager.execute_query(query, (username, hashed, fullname, role)):
            self.load_data()
            self.clear_form()
            QMessageBox.information(self.view, "Thành công", "Đã thêm người dùng mới!")
        else:
            QMessageBox.critical(self.view, "Lỗi", "Username đã tồn tại hoặc lỗi CSDL!")

    def update_user(self):
        if not hasattr(self, 'current_id'): return
        username = self.view.input_username.text().strip()
        password = self.view.input_password.text().strip()
        fullname = self.view.input_fullname.text().strip()
        role = self.view.combo_role.currentText()
        
        if password: # Cập nhật có đổi mật khẩu
            hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            query = "UPDATE Users SET Username=%s, PasswordHash=%s, FullName=%s, Role=%s WHERE UserID=%s"
            params = (username, hashed, fullname, role, self.current_id)
        else: # Không đổi mật khẩu
            query = "UPDATE Users SET Username=%s, FullName=%s, Role=%s WHERE UserID=%s"
            params = (username, fullname, role, self.current_id)
            
        if db_manager.execute_query(query, params):
            self.load_data()
            self.clear_form()
            QMessageBox.information(self.view, "Thành công", "Đã cập nhật thông tin!")

    def delete_user(self):
        if not hasattr(self, 'current_id'): return
        if self.view.input_username.text() == "admin":
            QMessageBox.warning(self.view, "Cảnh báo", "Không thể xoá tài khoản admin mặc định!")
            return
            
        if QMessageBox.question(self.view, "Xóa", "Bạn có chắc muốn xóa tài khoản này?") == QMessageBox.StandardButton.Yes:
            if db_manager.execute_query("DELETE FROM Users WHERE UserID=%s", (self.current_id,)):
                self.load_data()
                self.clear_form()
                QMessageBox.information(self.view, "Thành công", "Đã xoá!")

    def clear_form(self):
        self.view.input_username.clear()
        self.view.input_password.clear()
        self.view.input_fullname.clear()
        if hasattr(self, 'current_id'): delattr(self, 'current_id')
