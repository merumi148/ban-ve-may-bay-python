from PyQt6.QtWidgets import QDialog, QVBoxLayout, QTableWidget, QTableWidgetItem, QHeaderView, QPushButton, QLabel, QMessageBox
from PyQt6.QtCore import Qt
from core.database_manager import db_manager
from controllers.auth_controller import AuthController
from services.report_service import report_service
import os

class CustomerTicketsDialog(QDialog):
    """
    Cửa sổ hiển thị danh sách vé của riêng Khách hàng đang đăng nhập.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Vé Của Tôi - Sky Flight")
        self.resize(800, 400)
        self.init_ui()
        self.load_data()

    def init_ui(self):
        layout = QVBoxLayout(self)
        
        lbl_title = QLabel("DANH SÁCH VÉ ĐÃ ĐẶT")
        lbl_title.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 10px;")
        layout.addWidget(lbl_title)
        
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["Mã Vé", "Chuyến Bay", "Khởi Hành", "Ghế", "Giá Vé", "Trạng Thái"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table)
        
        self.btn_print = QPushButton("In Vé PDF (Boarding Pass)")
        self.btn_print.setProperty("class", "success")
        self.btn_print.setMinimumHeight(40)
        self.btn_print.clicked.connect(self.print_ticket)
        layout.addWidget(self.btn_print)

    def load_data(self):
        user = AuthController.get_current_user()
        if not user: return
        
        query = """
            SELECT t.TicketID, f.FlightID, f.DepartureTime, t.SeatNumber, t.TotalPrice, t.Status
            FROM Tickets t
            JOIN Flights f ON t.FlightID = f.FlightID
            WHERE t.CustomerID = %s
            ORDER BY t.BookingDate DESC
        """
        tickets = db_manager.fetch_all(query, (user['CustomerID'],))
        
        self.table.setRowCount(0)
        if not tickets: return
        
        for i, tk in enumerate(tickets):
            self.table.insertRow(i)
            self.table.setItem(i, 0, QTableWidgetItem(str(tk['TicketID'])))
            self.table.setItem(i, 1, QTableWidgetItem(f"#{tk['FlightID']}"))
            self.table.setItem(i, 2, QTableWidgetItem(str(tk['DepartureTime'])))
            self.table.setItem(i, 3, QTableWidgetItem(str(tk['SeatNumber'])))
            self.table.setItem(i, 4, QTableWidgetItem(f"{float(tk['TotalPrice']):,.0f} VND"))
            
            status_item = QTableWidgetItem(tk['Status'])
            if tk['Status'] == 'Paid':
                status_item.setForeground(Qt.GlobalColor.green)
            elif tk['Status'] == 'Cancelled':
                status_item.setForeground(Qt.GlobalColor.red)
            self.table.setItem(i, 5, status_item)

    def print_ticket(self):
        selected = self.table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "Chú ý", "Vui lòng chọn 1 vé trong bảng để in!")
            return
            
        ticket_id = selected[0].text()
        status = selected[5].text()
        
        if status == 'Cancelled':
            QMessageBox.warning(self, "Lỗi", "Không thể in vé đã bị hủy!")
            return
            
        file_path = report_service.export_ticket_pdf(int(ticket_id))
        if file_path:
            QMessageBox.information(self, "Thành công", f"Đã xuất vé tại:\n{file_path}")
            try:
                os.startfile(file_path)
            except:
                pass
