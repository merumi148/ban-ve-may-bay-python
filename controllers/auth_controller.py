import bcrypt
from PyQt6.QtWidgets import QMessageBox, QDialog, QVBoxLayout, QFormLayout, QLineEdit, QPushButton
from core.database_manager import db_manager

# Biến toàn cục lưu phiên đăng nhập hiện tại
CURRENT_USER = None
USER_TYPE = None # 'Customer' or 'Admin'

class AuthController:
    """
    Xử lý logic Đăng nhập/Đăng ký cho cả Khách hàng và Admin.
    """
    def __init__(self, login_view, on_login_success_callback):
        self.view = login_view
        self.on_login_success = on_login_success_callback
        
        # Sự kiện Admin
        self.view.btn_login_admin.clicked.connect(self.handle_login_admin)
        self.view.input_admin_pwd.returnPressed.connect(self.handle_login_admin)
        
        # Sự kiện Khách hàng
        self.view.btn_login_cust.clicked.connect(self.handle_login_cust)
        self.view.input_cust_pwd.returnPressed.connect(self.handle_login_cust)
        self.view.btn_register_cust.clicked.connect(self.open_register_dialog)

    def handle_login_admin(self):
        username = self.view.input_admin_user.text().strip()
        password = self.view.input_admin_pwd.text().strip()
        
        if not username or not password:
            QMessageBox.warning(self.view, "Lỗi", "Vui lòng nhập tên đăng nhập và mật khẩu!")
            return
            
        query = "SELECT UserID, Username, PasswordHash, FullName, Role FROM Users WHERE Username = %s"
        results = db_manager.fetch_all(query, (username,))
        
        if not results:
            QMessageBox.critical(self.view, "Thất bại", "Tài khoản không tồn tại!")
            return
            
        user = results[0]
        if bcrypt.checkpw(password.encode('utf-8'), user['PasswordHash'].encode('utf-8')):
            global CURRENT_USER, USER_TYPE
            CURRENT_USER = {
                'UserID': user['UserID'],
                'Username': user['Username'],
                'FullName': user['FullName'],
                'Role': user['Role']
            }
            USER_TYPE = 'Admin'
            self.on_login_success(USER_TYPE)
        else:
            QMessageBox.critical(self.view, "Thất bại", "Sai mật khẩu!")

    def handle_login_cust(self):
        idcard = self.view.input_cust_idcard.text().strip()
        password = self.view.input_cust_pwd.text().strip()
        
        if not idcard or not password:
            QMessageBox.warning(self.view, "Lỗi", "Vui lòng nhập CCCD và mật khẩu!")
            return
            
        query = "SELECT CustomerID, FullName, IDCard, PhoneNumber, Email, PasswordHash FROM Customers WHERE IDCard = %s"
        results = db_manager.fetch_all(query, (idcard,))
        
        if not results:
            QMessageBox.critical(self.view, "Thất bại", "Tài khoản không tồn tại. Vui lòng đăng ký mới!")
            return
            
        user = results[0]
        if not user['PasswordHash']:
            QMessageBox.warning(self.view, "Lỗi", "Tài khoản của bạn được tạo từ hệ thống cũ chưa có mật khẩu. Vui lòng ấn Đăng Ký để thiết lập mật khẩu!")
            return
            
        if bcrypt.checkpw(password.encode('utf-8'), user['PasswordHash'].encode('utf-8')):
            global CURRENT_USER, USER_TYPE
            CURRENT_USER = user
            USER_TYPE = 'Customer'
            self.on_login_success(USER_TYPE)
        else:
            QMessageBox.critical(self.view, "Thất bại", "Sai mật khẩu!")

    def open_register_dialog(self):
        dialog = QDialog(self.view)
        dialog.setWindowTitle("Đăng Ký Khách Hàng")
        dialog.setFixedSize(350, 300)
        
        layout = QVBoxLayout(dialog)
        form = QFormLayout()
        
        input_name = QLineEdit()
        input_idcard = QLineEdit()
        input_phone = QLineEdit()
        input_email = QLineEdit()
        input_pwd = QLineEdit()
        input_pwd.setEchoMode(QLineEdit.EchoMode.Password)
        
        form.addRow("Họ Tên (*):", input_name)
        form.addRow("CCCD (*):", input_idcard)
        form.addRow("SĐT (*):", input_phone)
        form.addRow("Email:", input_email)
        form.addRow("Mật Khẩu (*):", input_pwd)
        layout.addLayout(form)
        
        btn_reg = QPushButton("Hoàn Tất Đăng Ký")
        btn_reg.setProperty("class", "success")
        btn_reg.setMinimumHeight(40)
        layout.addWidget(btn_reg)
        
        def do_register():
            name = input_name.text().strip()
            idcard = input_idcard.text().strip()
            phone = input_phone.text().strip()
            email = input_email.text().strip()
            pwd = input_pwd.text().strip()
            
            if not name or not idcard or not phone or not pwd:
                QMessageBox.warning(dialog, "Lỗi", "Vui lòng điền đủ các trường bắt buộc (*)!")
                return
                
            hashed = bcrypt.hashpw(pwd.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            
            check = db_manager.fetch_all("SELECT CustomerID FROM Customers WHERE IDCard=%s", (idcard,))
            if check:
                # Đã có trong CSDL (Mua vé tại quầy trước đây), giờ update Password
                db_manager.execute_query("UPDATE Customers SET PasswordHash=%s, FullName=%s, PhoneNumber=%s, Email=%s WHERE IDCard=%s", 
                                         (hashed, name, phone, email, idcard))
            else:
                db_manager.execute_query("INSERT INTO Customers (FullName, IDCard, PhoneNumber, Email, PasswordHash) VALUES (%s, %s, %s, %s, %s)", 
                                         (name, idcard, phone, email, hashed))
                
            QMessageBox.information(dialog, "Thành công", "Đăng ký thành công! Bạn có thể đăng nhập ngay.")
            self.view.input_cust_idcard.setText(idcard)
            dialog.accept()
            
        btn_reg.clicked.connect(do_register)
        dialog.exec()

    @staticmethod
    def get_current_user():
        return CURRENT_USER

    @staticmethod
    def get_user_type():
        return USER_TYPE

    @staticmethod
    def logout():
        global CURRENT_USER, USER_TYPE
        CURRENT_USER = None
        USER_TYPE = None
