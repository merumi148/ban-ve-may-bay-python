from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QLineEdit, QComboBox, QTableWidget, QHeaderView, QFrame, QGridLayout,
    QDateEdit
)
from PyQt6.QtCore import Qt

class HomeView(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sky Flight - Trang Chủ")
        self.resize(1100, 800)
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # ============ HEADER ============
        header = QFrame()
        header.setObjectName("Header")
        header.setStyleSheet("""
            #Header {
                background-color: #1a237e; 
                border-bottom: 2px solid #303f9f;
            }
        """)
        header.setFixedHeight(80)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(30, 0, 30, 0)
        
        lbl_logo = QLabel("✈️ SKY FLIGHT")
        lbl_logo.setStyleSheet("font-size: 28px; font-weight: bold; color: #ffffff;")
        header_layout.addWidget(lbl_logo)
        
        header_layout.addStretch()
        
        self.lbl_welcome = QLabel("")
        self.lbl_welcome.setStyleSheet("font-size: 16px; font-weight: bold; color: #ffffff; margin-right: 20px;")
        header_layout.addWidget(self.lbl_welcome)
        
        self.btn_my_tickets = QPushButton("Vé Của Tôi")
        self.btn_my_tickets.setVisible(False)
        self.btn_my_tickets.setFixedSize(130, 40)
        self.btn_my_tickets.setProperty("class", "success")
        header_layout.addWidget(self.btn_my_tickets)
        
        self.btn_admin_panel = QPushButton("Trang Quản Trị")
        self.btn_admin_panel.setVisible(False)
        self.btn_admin_panel.setFixedSize(120, 40)
        self.btn_admin_panel.setProperty("class", "warning")
        header_layout.addWidget(self.btn_admin_panel)
        
        self.btn_login = QPushButton("Đăng Nhập")
        self.btn_login.setFixedSize(120, 40)
        self.btn_login.setProperty("class", "primary")
        header_layout.addWidget(self.btn_login)
        
        self.btn_logout = QPushButton("Đăng Xuất")
        self.btn_logout.setFixedSize(120, 40)
        self.btn_logout.setProperty("class", "danger")
        self.btn_logout.setVisible(False)
        header_layout.addWidget(self.btn_logout)
        
        main_layout.addWidget(header)
        
        # ============ CONTENT AREA ============
        content_frame = QFrame()
        content_frame.setStyleSheet("background-color: #121212;")
        content_layout = QVBoxLayout(content_frame)
        content_layout.setContentsMargins(50, 30, 50, 30)
        content_layout.setSpacing(20)
        
        # Hero text
        lbl_hero = QLabel("KHÁM PHÁ THẾ GIỚI CÙNG SKY FLIGHT")
        lbl_hero.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_hero.setStyleSheet("font-size: 36px; font-weight: 800; color: #ffffff; letter-spacing: 2px;")
        content_layout.addWidget(lbl_hero)
        
        lbl_subhero = QLabel("Hệ thống đặt vé máy bay trực tuyến hiện đại - An toàn - Nhanh chóng")
        lbl_subhero.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_subhero.setStyleSheet("font-size: 18px; color: #b0bec5; margin-bottom: 20px;")
        content_layout.addWidget(lbl_subhero)
        
        # ============ SEARCH PANEL ============
        search_panel = QFrame()
        search_panel.setStyleSheet("""
            background-color: #1c1c1c; 
            border: 1px solid #333; 
            border-radius: 15px; 
            padding: 25px;
        """)
        search_grid = QGridLayout(search_panel)
        search_grid.setSpacing(15)
        
        lbl_dep = QLabel("Từ (Sân bay Đi):")
        lbl_dep.setStyleSheet("color: #90a4ae; font-weight: bold;")
        self.combo_dep = QComboBox()
        self.combo_dep.setMinimumHeight(40)
        
        lbl_arr = QLabel("Đến (Sân bay Đến):")
        lbl_arr.setStyleSheet("color: #90a4ae; font-weight: bold;")
        self.combo_arr = QComboBox()
        self.combo_arr.setMinimumHeight(40)
        
        lbl_date = QLabel("Ngày Khởi Hành:")
        lbl_date.setStyleSheet("color: #90a4ae; font-weight: bold;")
        self.input_date = QDateEdit()
        self.input_date.setCalendarPopup(True)
        self.input_date.setDisplayFormat("yyyy-MM-dd")
        self.input_date.setMinimumHeight(40)
        self.input_date.setStyleSheet("""
            QDateEdit {
                background-color: #263238;
                color: #ffffff;
                border: 1px solid #333;
                border-radius: 5px;
                padding-left: 10px;
            }
            QCalendarWidget QAbstractItemView:enabled {
                color: #ffffff;
                background-color: #263238;
                selection-background-color: #00796b;
                selection-color: #ffffff;
            }
        """)
        
        self.btn_search = QPushButton("Tìm Chuyến Bay")
        self.btn_search.setProperty("class", "primary")
        self.btn_search.setMinimumHeight(45)
        self.btn_search.setCursor(Qt.CursorShape.PointingHandCursor)
        
        search_grid.addWidget(lbl_dep, 0, 0)
        search_grid.addWidget(self.combo_dep, 1, 0)
        search_grid.addWidget(lbl_arr, 0, 1)
        search_grid.addWidget(self.combo_arr, 1, 1)
        search_grid.addWidget(lbl_date, 0, 2)
        search_grid.addWidget(self.input_date, 1, 2)
        search_grid.addWidget(self.btn_search, 1, 3)
        
        content_layout.addWidget(search_panel)
        
        # ============ RESULTS TABLE ============
        lbl_title_table = QLabel("Lịch Trình Bay Gợi Ý")
        lbl_title_table.setStyleSheet("font-size: 22px; font-weight: bold; color: #ffffff; margin-top: 10px;")
        content_layout.addWidget(lbl_title_table)
        
        self.table_search = QTableWidget()
        self.table_search.setColumnCount(6)
        self.table_search.setHorizontalHeaderLabels(["Điểm Đi", "Điểm Đến", "Ngày Giờ Cất Cánh", "Thời Gian Bay", "Giá Phổ Thông", "Giá Thương Gia"])
        self.table_search.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table_search.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table_search.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table_search.verticalHeader().setDefaultSectionSize(55) # Tăng độ cao của hàng
        self.table_search.verticalHeader().setVisible(False) # Ẩn cột số hàng bên trái
        self.table_search.setStyleSheet("""
            QTableWidget {
                background-color: #1e1e1e;
                border: 1px solid #444;
                border-radius: 12px;
                gridline-color: #333;
                color: #e0e0e0;
                font-size: 14px;
            }
            QTableWidget::item {
                padding: 10px;
            }
            QTableWidget::item:selected {
                background-color: #004d40;
                color: #4db6ac;
                font-weight: bold;
                border-left: 5px solid #4db6ac;
            }
            QHeaderView::section {
                background-color: #263238;
                color: #81d4fa;
                font-weight: bold;
                font-size: 15px;
                padding: 12px;
                border: none;
                border-bottom: 2px solid #37474f;
            }
        """)
        content_layout.addWidget(self.table_search)
        
        # ============ BOOKING BUTTON ============
        self.btn_book = QPushButton("Tiến Hành Đặt Vé")
        self.btn_book.setProperty("class", "success")
        self.btn_book.setMinimumHeight(60)
        self.btn_book.setStyleSheet("font-size: 20px; font-weight: 900; border-radius: 10px;")
        self.btn_book.setEnabled(False)
        self.btn_book.setCursor(Qt.CursorShape.PointingHandCursor)
        content_layout.addWidget(self.btn_book)
        
        main_layout.addWidget(content_frame, stretch=1)
