from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit, 
    QPushButton, QTableWidget, QHeaderView, QLabel, QComboBox
)
from PyQt6.QtCore import Qt

class UserView(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        main_layout = QHBoxLayout(self)
        
        # LEFT PANEL
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(10, 10, 20, 10)
        
        title = QLabel("THÔNG TIN NHÂN VIÊN")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 15px;")
        left_layout.addWidget(title)
        
        form_layout = QFormLayout()
        self.input_username = QLineEdit()
        self.input_username.setPlaceholderText("Tên đăng nhập")
        
        self.input_password = QLineEdit()
        self.input_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.input_password.setPlaceholderText("Bỏ trống nếu không đổi")
        
        self.input_fullname = QLineEdit()
        self.input_fullname.setPlaceholderText("Họ và Tên")
        
        self.combo_role = QComboBox()
        self.combo_role.addItems(["Staff", "Admin"])
        
        form_layout.addRow("Tài Khoản:", self.input_username)
        form_layout.addRow("Mật Khẩu:", self.input_password)
        form_layout.addRow("Họ Tên:", self.input_fullname)
        form_layout.addRow("Quyền:", self.combo_role)
        left_layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        self.btn_add = QPushButton("Thêm")
        self.btn_edit = QPushButton("Sửa")
        self.btn_delete = QPushButton("Xóa")
        self.btn_delete.setProperty("class", "danger")
        btn_layout.addWidget(self.btn_add)
        btn_layout.addWidget(self.btn_edit)
        btn_layout.addWidget(self.btn_delete)
        left_layout.addLayout(btn_layout)
        left_layout.addStretch()
        
        # RIGHT PANEL
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        table_label = QLabel("DANH SÁCH NHÂN VIÊN")
        table_label.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 15px;")
        right_layout.addWidget(table_label)
        
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["ID", "Tài Khoản", "Họ Tên", "Phân Quyền"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        
        right_layout.addWidget(self.table)
        
        main_layout.addWidget(left_panel, stretch=1)
        main_layout.addWidget(right_panel, stretch=2)
