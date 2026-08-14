import os
import pandas as pd
from fpdf import FPDF
from core.database_manager import db_manager

class ReportService:
    """
    Module chuyên xử lý các tác vụ liên quan đến báo cáo, thống kê và xuất file (PDF, Excel).
    Sử dụng FPDF2 cho PDF và Pandas + Openpyxl cho Excel.
    """

    @staticmethod
    def export_ticket_pdf(ticket_id: int, output_dir: str = "exports"):
        """Truy vấn thông tin vé từ MySQL và tạo file PDF mẫu vé máy bay."""
        # 1. Truy vấn toàn bộ thông tin (JOIN 4 bảng: Tickets, Customers, Flights, Routes)
        query = """
            SELECT 
                t.TicketID, t.TicketClass, t.BookingDate, t.TotalPrice, t.Status, t.SeatNumber,
                c.FullName, c.IDCard, c.PhoneNumber,
                f.DepartureTime, f.FlightTime,
                r.DepartureAirportCode, r.ArrivalAirportCode
            FROM Tickets t
            JOIN Customers c ON t.CustomerID = c.CustomerID
            JOIN Flights f ON t.FlightID = f.FlightID
            JOIN Routes r ON f.RouteID = r.RouteID
            WHERE t.TicketID = %s
        """
        results = db_manager.fetch_all(query, (ticket_id,))
        if not results:
            print(f">> [Error] Không tìm thấy vé với ID: {ticket_id}")
            return False
            
        ticket_data = results[0]
        
        # 2. Đảm bảo thư mục xuất tồn tại
        os.makedirs(output_dir, exist_ok=True)
        filename = os.path.join(output_dir, f"BoardingPass_{ticket_id}.pdf")
        
        # 3. Thiết kế file PDF
        # 2. Khởi tạo PDF
        pdf = FPDF(orientation='L', unit='mm', format='A5')
        
        # Đăng ký font hệ thống (Arial) để hỗ trợ Tiếng Việt trên Windows
        font_path_reg = "C:/Windows/Fonts/arial.ttf"
        font_path_bold = "C:/Windows/Fonts/arialbd.ttf"
        
        if os.path.exists(font_path_reg) and os.path.exists(font_path_bold):
            pdf.add_font("Arial", "", font_path_reg)
            pdf.add_font("Arial", "B", font_path_bold)
            font_name = "Arial"
        else:
            # Fallback nếu không phải Windows hoặc không tìm thấy Arial
            font_name = "helvetica"
            
        pdf.add_page()
        
        # -- Tiêu đề Vé
        pdf.set_fill_color(30, 35, 126) # Màu xanh đậm
        pdf.rect(0, 0, 210, 25, 'F')
        
        pdf.set_font(font_name, "B", 20)
        pdf.set_text_color(255, 255, 255)
        pdf.cell(190, 15, txt="SKY FLIGHT - BOARDING PASS", ln=1, align='C')
        
        # -- Nội dung chính
        pdf.set_text_color(0, 0, 0)
        pdf.set_font(font_name, "B", 16)
        pdf.ln(10)
        
        safe_name = str(ticket_data['FullName'])
        pdf.cell(100, 10, txt=f"NAME: {safe_name.upper()}", ln=0)
        pdf.set_font(font_name, "B", 16)
        pdf.cell(90, 10, txt=f"CLASS: {ticket_data['TicketClass']}", ln=1, align='R')
        
        pdf.set_font(font_name, "", 12)
        pdf.cell(100, 8, txt=f"ID Card: {ticket_data['IDCard']}", ln=0)
        pdf.cell(90, 8, txt=f"Ticket ID: #{ticket_data['TicketID']}", ln=1, align='R')
        
        # -- Phần hành trình
        pdf.ln(5)
        pdf.set_draw_color(200, 200, 200)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(5)
        
        pdf.set_font(font_name, "B", 14)
        pdf.cell(60, 10, txt="FROM", ln=0)
        pdf.cell(60, 10, txt="TO", ln=0)
        pdf.cell(70, 10, txt="DEPARTURE TIME", ln=1)
        
        pdf.set_font(font_name, "", 12)
        pdf.cell(60, 10, txt=str(ticket_data['DepartureAirportCode']), ln=0)
        pdf.cell(60, 10, txt=str(ticket_data['ArrivalAirportCode']), ln=0)
        pdf.cell(70, 10, txt=str(ticket_data['DepartureTime']), ln=1)
        
        # -- Phần ghế ngồi
        pdf.ln(5)
        pdf.set_fill_color(240, 240, 240)
        pdf.rect(10, pdf.get_y(), 190, 20, 'F')
        
        pdf.set_font(font_name, "B", 14)
        pdf.cell(40, 20, txt=" SEAT:", ln=0)
        pdf.set_font(font_name, "B", 24)
        pdf.set_text_color(255, 82, 82) # Màu đỏ nổi bật cho số ghế
        pdf.cell(50, 20, txt=str(ticket_data['SeatNumber']), ln=0)
        
        pdf.set_text_color(0, 0, 0)
        pdf.set_font(font_name, "B", 14)
        pdf.cell(40, 20, txt=" GATE:", ln=0)
        pdf.set_font(font_name, "B", 18)
        pdf.cell(60, 20, txt="Gate 1A", ln=1)
        
        # -- Footer
        pdf.set_font(font_name, "", 10)
        pdf.set_text_color(100, 100, 100)
        pdf.ln(10)
        pdf.cell(190, 10, txt="Please arrive at the gate 30 minutes before departure. Have a nice flight!", ln=1, align='C')

        
        # -- Lưu file
        pdf.output(filename)
        print(f">> [Log] Đã tạo thành công vé PDF tại: {filename}")
        return filename

    @staticmethod
    def export_revenue_excel(output_dir: str = "exports"):
        """Lấy dữ liệu vé, dùng Pandas tính doanh thu và xuất Excel."""
        # 1. Truy vấn các vé có doanh thu (không bị huỷ)
        query = """
            SELECT BookingDate, TicketClass, TotalPrice, Status
            FROM Tickets
            WHERE Status != 'Cancelled'
        """
        results = db_manager.fetch_all(query)
        if not results:
            print(">> [Warning] Không có dữ liệu vé để thống kê doanh thu.")
            return False
            
        # 2. Nạp dữ liệu vào DataFrame của Pandas
        df = pd.DataFrame(results)
        
        # Ép kiểu dữ liệu (Convert Decimal của MySQL sang Float để sum)
        df['TotalPrice'] = df['TotalPrice'].astype(float)
        
        # Lọc ra ngày (bỏ đi phần Giờ/Phút/Giây) để nhóm theo ngày
        df['DateOnly'] = pd.to_datetime(df['BookingDate']).dt.date
        
        # -- Phân tích 1: Tổng doanh thu theo từng ngày
        daily_revenue = df.groupby('DateOnly')['TotalPrice'].sum().reset_index()
        daily_revenue.columns = ['Ngày Giao Dịch', 'Tổng Doanh Thu (VNĐ)']
        
        # -- Phân tích 2: Tổng doanh thu theo hạng vé (Economy / Business)
        class_revenue = df.groupby('TicketClass')['TotalPrice'].sum().reset_index()
        class_revenue.columns = ['Hạng Vé', 'Tổng Doanh Thu (VNĐ)']
        
        # 3. Đảm bảo thư mục tồn tại và Ghi ra file Excel nhiều Sheet
        os.makedirs(output_dir, exist_ok=True)
        filename = os.path.join(output_dir, "BaoCao_DoanhThu_TongHop.xlsx")
        
        try:
            # Dùng ExcelWriter với engine openpyxl (yêu cầu openpyxl đã được cài)
            with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                # Ghi lịch sử thô vào Sheet 1
                df.drop(columns=['DateOnly']).to_excel(writer, sheet_name='Chi Tiết Các Vé', index=False)
                
                # Ghi phân tích theo ngày vào Sheet 2
                daily_revenue.to_excel(writer, sheet_name='Theo Ngày', index=False)
                
                # Ghi phân tích theo hạng vé vào Sheet 3
                class_revenue.to_excel(writer, sheet_name='Theo Hạng Vé', index=False)
            
            print(f">> [Log] Đã tạo thành công báo cáo Excel tại: {filename}")
            return filename
            
        except Exception as e:
            print(f">> [Error] Lỗi quá trình ghi file Excel: {e}")
            return False

# Biến toàn cục để dùng nhanh
report_service = ReportService()
