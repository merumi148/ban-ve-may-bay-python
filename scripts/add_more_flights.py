from core.database_manager import db_manager

def add_comprehensive_data():
    # 1. Thêm thêm Tuyến bay (Khứ hồi)
    routes = [
        ('PQC', 'SGN'), # Phú Quốc -> Sài Gòn
        ('CXR', 'DAD'), # Nha Trang -> Đà Nẵng
        ('SGN', 'HAN'),
        ('HAN', 'DAD')
    ]
    for dep, arr in routes:
        # Kiểm tra xem đã có chưa
        check = db_manager.fetch_all("SELECT RouteID FROM Routes WHERE DepartureAirportCode=%s AND ArrivalAirportCode=%s", (dep, arr))
        if not check:
            db_manager.execute_query("INSERT INTO Routes (DepartureAirportCode, ArrivalAirportCode) VALUES (%s, %s)", (dep, arr))
    
    # Lấy IDs của các tuyến mới
    all_routes = db_manager.fetch_all("SELECT RouteID, DepartureAirportCode, ArrivalAirportCode FROM Routes")
    
    # 2. Thêm Chuyến bay cho các tuyến này
    # Giả sử dùng Hãng hàng không ID=1 (Vietnam Airlines)
    import datetime
    base_date = datetime.date(2026, 6, 2)
    
    for r in all_routes:
        route_id = r['RouteID']
        # Tạo 2 chuyến bay mỗi tuyến vào các khung giờ khác nhau
        times = ["09:00:00", "15:30:00"]
        for t in times:
            dep_time = f"{base_date} {t}"
            # Check tồn tại
            check_f = db_manager.fetch_all("SELECT FlightID FROM Flights WHERE RouteID=%s AND DepartureTime=%s", (route_id, dep_time))
            if not check_f:
                db_manager.execute_query("""
                    INSERT INTO Flights (RouteID, DepartureTime, FlightTime, TotalSeats_Economy, TotalSeats_Business, RemainingSeats_Economy, RemainingSeats_Business, Price_Economy, Price_Business, Status)
                    VALUES (%s, %s, 90, 150, 20, 150, 20, 1200000, 2500000, 'Scheduled')
                """, (route_id, dep_time))
    
    print("Thành công: Đã bổ sung dữ liệu chuyến bay khứ hồi phong phú hơn.")

if __name__ == "__main__":
    add_comprehensive_data()
