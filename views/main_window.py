from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QPushButton, QStackedWidget, QLabel, QFrame
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

# Import các View con
from views.flight_view import FlightView
from views.user_view import UserView
from views.airport_view import AirportView
from views.setting_view import SettingView
from views.route_view import RouteView
from views.booking_view import BookingView
from views.ticket_view import TicketView
from views.stats_view import StatsView

class MainWindow(QMainWindow):
    """
    Cửa sổ chính của ứng dụng, chứa Sidebar bên trái và QStackedWidget bên phải
    để chuyển đổi giữa các màn hình chức năng.
    """
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Hệ Thống Quản Lý Bán Vé Máy Bay")
        self.resize(1200, 700)
        self.init_ui()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # =================================================================
        # 1. SIDEBAR BÊN TRÁI
        # =================================================================
        self.sidebar = QFrame()
        self.sidebar.setFixedWidth(250)
        self.sidebar.setStyleSheet("background-color: #1e1e1e; border-right: 1px solid #333;")
        
        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(10, 20, 10, 20)
        sidebar_layout.setSpacing(15)

        title = QLabel("QUẢN LÝ VÉ")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 20px; font-weight: bold; margin-bottom: 20px; color: #fff;")
        sidebar_layout.addWidget(title)

        # Tạo các nút điều hướng
        self.btn_nav_booking = QPushButton("Bán Vé Máy Bay")
        self.btn_nav_booking.setProperty("class", "success") # Đổi màu cho nổi bật
        self.btn_nav_tickets = QPushButton("Quản lý Danh Sách Vé")
        
        self.btn_nav_flights = QPushButton("Quản lý Chuyến Bay")
        self.btn_nav_routes = QPushButton("Quản lý Tuyến Bay")
        self.btn_nav_users = QPushButton("Quản lý Người Dùng")
        self.btn_nav_airports = QPushButton("Quản lý Sân Bay")
        self.btn_nav_stats = QPushButton("Thống Kê & Biểu Đồ")
        self.btn_nav_settings = QPushButton("Cấu Hình Hệ Thống")
        self.btn_nav_logout = QPushButton("Đăng Xuất")
        
        self.btn_nav_logout.setProperty("class", "danger")

        # Cấu hình các nút để nó hoạt động như nút chuyển Tab (Checkable)
        self.nav_buttons = [
            self.btn_nav_booking, self.btn_nav_tickets,
            self.btn_nav_flights, self.btn_nav_routes, self.btn_nav_users, 
            self.btn_nav_airports, self.btn_nav_stats, self.btn_nav_settings
        ]
        
        for btn in self.nav_buttons:
            btn.setCheckable(True)
            btn.setStyleSheet("text-align: left; padding-left: 15px; font-size: 14px; border: none;")
            btn.setMinimumHeight(40)
            sidebar_layout.addWidget(btn)
        
        sidebar_layout.addStretch()
        sidebar_layout.addWidget(self.btn_nav_logout)

        # =================================================================
        # 2. VÙNG NỘI DUNG CHÍNH (QStackedWidget)
        # =================================================================
        self.content_area = QStackedWidget()
        
        # Khởi tạo các View con
        self.booking_view = BookingView()
        self.ticket_view = TicketView()
        self.flight_view = FlightView()
        self.route_view = RouteView()
        self.user_view = UserView()
        self.airport_view = AirportView()
        self.stats_view = StatsView()
        self.setting_view = SettingView()

        # Thêm các View vào Stack (Thứ tự phải khớp với chỉ mục index)
        self.content_area.addWidget(self.booking_view)  # Index 0
        self.content_area.addWidget(self.ticket_view)   # Index 1
        self.content_area.addWidget(self.flight_view)   # Index 2
        self.content_area.addWidget(self.route_view)    # Index 3
        self.content_area.addWidget(self.user_view)     # Index 4
        self.content_area.addWidget(self.airport_view)  # Index 5
        self.content_area.addWidget(self.stats_view)    # Index 6
        self.content_area.addWidget(self.setting_view)  # Index 7

        # Gắn sự kiện click cho các nút Sidebar để đổi màn hình
        self.btn_nav_booking.clicked.connect(lambda: self.switch_tab(0))
        self.btn_nav_tickets.clicked.connect(lambda: self.switch_tab(1))
        self.btn_nav_flights.clicked.connect(lambda: self.switch_tab(2))
        self.btn_nav_routes.clicked.connect(lambda: self.switch_tab(3))
        self.btn_nav_users.clicked.connect(lambda: self.switch_tab(4))
        self.btn_nav_airports.clicked.connect(lambda: self.switch_tab(5))
        self.btn_nav_stats.clicked.connect(lambda: self.switch_tab(6))
        self.btn_nav_settings.clicked.connect(lambda: self.switch_tab(7))

        # Mặc định chọn màn hình đầu tiên
        self.switch_tab(0)

        # Thêm Sidebar và Content vào Layout chính
        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(self.content_area)

    def switch_tab(self, index):
        """Đổi màn hình trong QStackedWidget và cập nhật trạng thái nút bấm"""
        self.content_area.setCurrentIndex(index)
        
        # Uncheck tất cả các nút, chỉ check nút đang được chọn
        for i, btn in enumerate(self.nav_buttons):
            if i == index:
                btn.setChecked(True)
            else:
                btn.setChecked(False)
