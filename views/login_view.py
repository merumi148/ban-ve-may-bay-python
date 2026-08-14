from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLineEdit, 
    QPushButton, QLabel, QFrame, QTabWidget
)
from PyQt6.QtCore import Qt

class LoginView(QWidget):
    """
    Giao diện Đăng nhập Hệ thống (Cập nhật 2 Tab: Khách Hàng / Admin).
    """
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Đăng Nhập")
        self.resize(450, 350)
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        frame = QFrame()
        frame.setStyleSheet("background-color: #2e2e2e; border-radius: 10px;")
        frame.setFixedSize(400, 320)
        
        frame_layout = QVBoxLayout(frame)
        frame_layout.setContentsMargins(20, 20, 20, 20)
        
        title = QLabel("ĐĂNG NHẬP")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #ffffff;")
        frame_layout.addWidget(title)
        
        self.tabs = QTabWidget()
        
        # ============ TAB KHÁCH HÀNG ============
        self.tab_customer = QWidget()
        cust_layout = QVBoxLayout(self.tab_customer)
        self.input_cust_idcard = QLineEdit()
        self.input_cust_idcard.setPlaceholderText("Số CCCD / CMND")
        self.input_cust_pwd = QLineEdit()
        self.input_cust_pwd.setPlaceholderText("Mật khẩu")
        self.input_cust_pwd.setEchoMode(QLineEdit.EchoMode.Password)
        
        self.btn_login_cust = QPushButton("Đăng Nhập")
        self.btn_login_cust.setProperty("class", "primary")
        self.btn_register_cust = QPushButton("Đăng Ký Tài Khoản Mới")
        self.btn_register_cust.setStyleSheet("background-color: transparent; border: 1px solid #aaa;")
        
        cust_layout.addWidget(self.input_cust_idcard)
        cust_layout.addWidget(self.input_cust_pwd)
        cust_layout.addStretch()
        cust_layout.addWidget(self.btn_login_cust)
        cust_layout.addWidget(self.btn_register_cust)
        
        # ============ TAB QUẢN TRỊ ============
        self.tab_admin = QWidget()
        admin_layout = QVBoxLayout(self.tab_admin)
        self.input_admin_user = QLineEdit()
        self.input_admin_user.setPlaceholderText("Tên đăng nhập (Username)")
        self.input_admin_pwd = QLineEdit()
        self.input_admin_pwd.setPlaceholderText("Mật khẩu")
        self.input_admin_pwd.setEchoMode(QLineEdit.EchoMode.Password)
        
        self.btn_login_admin = QPushButton("Đăng Nhập Quản Trị")
        self.btn_login_admin.setProperty("class", "warning")
        
        admin_layout.addWidget(self.input_admin_user)
        admin_layout.addWidget(self.input_admin_pwd)
        admin_layout.addStretch()
        admin_layout.addWidget(self.btn_login_admin)
        
        self.tabs.addTab(self.tab_customer, "Khách Hàng")
        self.tabs.addTab(self.tab_admin, "Quản Trị Viên")
        
        frame_layout.addWidget(self.tabs)
        main_layout.addWidget(frame)
