import os
from PyQt6.QtWidgets import QMessageBox, QTableWidgetItem
from PyQt6.QtCore import Qt
from core.database_manager import db_manager
from services.report_service import report_service
from views.components.edit_ticket_dialog import EditTicketDialog

class TicketController:
    def __init__(self, view):
        self.view = view
        self.view.btn_refresh.clicked.connect(self.load_data)
        self.view.btn_edit.clicked.connect(self.edit_ticket)
        self.view.btn_cancel.clicked.connect(self.cancel_ticket)
        self.view.btn_print.clicked.connect(self.print_ticket)
        self.view.table_tickets.itemSelectionChanged.connect(self.on_select)
        
        self.load_data()

    def load_data(self):
        self.view.table_tickets.setRowCount(0)
        query = """
            SELECT t.TicketID, t.FlightID, c.FullName, c.PhoneNumber, t.SeatNumber, 
                   t.TicketClass, t.TotalPrice, t.Status
            FROM Tickets t
            JOIN Customers c ON t.CustomerID = c.CustomerID
            ORDER BY t.TicketID DESC
        """
        tickets = db_manager.fetch_all(query)
        if not tickets: return
        
        for i, tk in enumerate(tickets):
            self.view.table_tickets.insertRow(i)
            def create_item(value): return QTableWidgetItem(str(value) if value is not None else "")
            
            self.view.table_tickets.setItem(i, 0, create_item(tk['TicketID']))
            self.view.table_tickets.setItem(i, 1, create_item(tk['FlightID']))
            self.view.table_tickets.setItem(i, 2, create_item(tk['FullName']))
            self.view.table_tickets.setItem(i, 3, create_item(tk['PhoneNumber']))
            self.view.table_tickets.setItem(i, 4, create_item(tk['SeatNumber']))
            self.view.table_tickets.setItem(i, 5, create_item(tk['TicketClass']))
            
            # Format Price
            price_str = f"{float(tk['TotalPrice']):,.0f}" if tk['TotalPrice'] else "0"
            self.view.table_tickets.setItem(i, 6, create_item(price_str))
            
            # Format status
            status_item = create_item(tk['Status'])
            if tk['Status'] == 'Cancelled':
                status_item.setForeground(Qt.GlobalColor.red)
            elif tk['Status'] == 'Paid':
                status_item.setForeground(Qt.GlobalColor.green)
            self.view.table_tickets.setItem(i, 7, status_item)

    def on_select(self):
        selected = self.view.table_tickets.selectedItems()
        if not selected or len(selected) < 8: return
        self.current_ticket_id = selected[0].text()
        self.current_flight_id = selected[1].text()
        self.current_class = selected[5].text()
        self.current_status = selected[7].text()

    def edit_ticket(self):
        """Mở dialog sửa thông tin vé đang chọn."""
        if not hasattr(self, 'current_ticket_id'):
            QMessageBox.warning(self.view, "Chú ý", "Vui lòng chọn 1 vé từ danh sách trước!")
            return
        
        dialog = EditTicketDialog(int(self.current_ticket_id), parent=self.view)
        if dialog.exec():
            self.load_data()  # Làm mới bảng sau khi sửa thành công

    def cancel_ticket(self):
        if not hasattr(self, 'current_ticket_id'): return
        
        if self.current_status == 'Cancelled':
            QMessageBox.warning(self.view, "Cảnh báo", "Vé này đã bị huỷ trước đó!")
            return
            
        reply = QMessageBox.question(self.view, "Xác nhận", "Chắc chắn huỷ vé này? (Ghế sẽ được hoàn lại)", 
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
                                     
        if reply == QMessageBox.StandardButton.Yes:
            try:
                # Cập nhật trạng thái vé
                db_manager.execute_query("UPDATE Tickets SET Status='Cancelled' WHERE TicketID=%s", (self.current_ticket_id,))
                
                # Hoàn lại ghế cho chuyến bay
                if self.current_class == 'Phổ thông':
                    db_manager.execute_query("UPDATE Flights SET RemainingSeats_Economy = RemainingSeats_Economy + 1 WHERE FlightID=%s", (self.current_flight_id,))
                else:
                    db_manager.execute_query("UPDATE Flights SET RemainingSeats_Business = RemainingSeats_Business + 1 WHERE FlightID=%s", (self.current_flight_id,))
                    
                QMessageBox.information(self.view, "Thành công", "Đã huỷ vé thành công và hoàn trả ghế!")
                self.load_data()
            except Exception as e:
                QMessageBox.critical(self.view, "Lỗi", f"Lỗi hệ thống: {e}")

    def print_ticket(self):
        if not hasattr(self, 'current_ticket_id'): return
        
        if self.current_status == 'Cancelled':
            QMessageBox.warning(self.view, "Lỗi", "Không thể in vé đã bị huỷ!")
            return
            
        file_path = report_service.export_ticket_pdf(int(self.current_ticket_id))
        if file_path:
            QMessageBox.information(self.view, "Thành công", f"Đã xuất vé ra file PDF tại:\n{file_path}")
            # Mở file tự động trên Windows
            try:
                os.startfile(file_path)
            except Exception:
                pass
        else:
            QMessageBox.critical(self.view, "Lỗi", "Không thể tạo file PDF.")
