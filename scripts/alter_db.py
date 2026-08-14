from core.database_manager import db_manager

def run_migration():
    queries = [
        "ALTER TABLE Flights ADD COLUMN Status ENUM('Scheduled', 'Delayed', 'Cancelled', 'Landed') DEFAULT 'Scheduled';",
        "ALTER TABLE Tickets ADD COLUMN SeatNumber VARCHAR(10);"
    ]
    
    print(">> Đang chạy cập nhật CSDL...")
    for q in queries:
        try:
            # execute_query in DatabaseManager uses try-except, if it fails it returns None
            res = db_manager.execute_query(q)
            if res is not None:
                print(f"Thành công: Đã thêm cột vào bảng.")
        except Exception as e:
            print(f"Lỗi hoặc cột đã tồn tại: {e}")

if __name__ == "__main__":
    run_migration()
