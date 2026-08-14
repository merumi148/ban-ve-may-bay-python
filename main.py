import sys
from PyQt6.QtWidgets import QApplication, QStackedWidget, QDialog
from qt_material import apply_stylesheet

# Import Views
from views.login_view import LoginView
from views.main_window import MainWindow
from views.home_view import HomeView
from views.checkout_dialog import CheckoutDialog

# Import Controllers
from controllers.auth_controller import AuthController
from controllers.flight_controller import FlightController
from controllers.route_controller import RouteController
from controllers.user_controller import UserController
from controllers.airport_controller import AirportController
from controllers.setting_controller import SettingController
from controllers.booking_controller import BookingController
from controllers.ticket_controller import TicketController
from controllers.home_controller import HomeController
from controllers.stats_controller import StatsController

class AppManager:
    """
    Quản lý luồng khởi động và điều hướng (Routing) toàn bộ ứng dụng.
    Hiện tại sử dụng QStackedWidget để chuyển đổi giữa Trang Chủ, Đăng nhập và Trang Quản trị.
    """
    def __init__(self, app):
        self.app = app
        
        # Thiết lập style Material (Dark)
        apply_stylesheet(self.app, theme='dark_teal.xml')

        # Main Root Container
        self.root = QStackedWidget()
        self.root.setWindowTitle("Flight Management System")
        self.root.resize(1100, 750)
        
        # 1. Khởi tạo Views
        self.home_view = HomeView()
        self.login_view = LoginView()
        self.main_window = MainWindow()
        
        # Thêm vào Root Stack
        self.root.addWidget(self.home_view)   # Index 0
        self.root.addWidget(self.login_view)  # Index 1
        self.root.addWidget(self.main_window) # Index 2
        
        # 2. Khởi tạo Controllers
        self.auth_controller = AuthController(self.login_view, self.on_login_success)
        self.home_controller = HomeController(self.home_view, self.open_login, self.open_checkout, self.open_admin_panel)
        
        # Khởi tạo các Controller con bên trong MainWindow (Admin Dashboard)
        self.booking_controller = BookingController(self.main_window.booking_view)
        self.ticket_controller = TicketController(self.main_window.ticket_view)
        self.flight_controller = FlightController(self.main_window.flight_view)
        self.route_controller = RouteController(self.main_window.route_view)
        self.user_controller = UserController(self.main_window.user_view)
        self.airport_controller = AirportController(self.main_window.airport_view)
        self.stats_controller = StatsController(self.main_window.stats_view)
        self.setting_controller = SettingController(self.main_window.setting_view)
        
        # Bắt sự kiện Đăng xuất
        self.main_window.btn_nav_logout.clicked.connect(self.logout)

    def start(self):
        # Bắt đầu tại Trang Chủ
        self.root.setCurrentIndex(0)
        self.root.show()

    def open_login(self):
        self.root.setCurrentIndex(1)
        
    def open_checkout(self, flight_data):
        dialog = CheckoutDialog(flight_data, parent=self.root)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            # Refresh home search sau khi mua thành công để cập nhật ghế trống
            self.home_controller.search_flights()

    def open_admin_panel(self):
        # Ẩn các nút nhạy cảm nếu là Staff
        user = AuthController.get_current_user()
        if user and user.get('Role') == 'Staff':
            self.main_window.btn_nav_users.setVisible(False)
            self.main_window.btn_nav_settings.setVisible(False)
            self.main_window.btn_nav_stats.setVisible(False)
        else:
            self.main_window.btn_nav_users.setVisible(True)
            self.main_window.btn_nav_settings.setVisible(True)
            self.main_window.btn_nav_stats.setVisible(True)
            
        self.root.setCurrentIndex(2)

    def on_login_success(self, user_type):
        """
        Callback khi đăng nhập thành công.
        - Khách hàng -> Về lại Trang chủ
        - Admin/Staff -> Vào Admin Dashboard
        """
        self.home_controller.update_auth_ui()
        if user_type == 'Customer':
            self.root.setCurrentIndex(0) # Trở về Home
        else:
            self.open_admin_panel()

    def logout(self):
        # Đăng xuất, xóa mật khẩu và đưa về Trang chủ
        AuthController.logout()
        self.home_controller.update_auth_ui()
        self.login_view.input_admin_pwd.clear()
        self.login_view.input_cust_pwd.clear()
        self.root.setCurrentIndex(0)

def main():
    app = QApplication(sys.argv)
    manager = AppManager(app)
    manager.start()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
