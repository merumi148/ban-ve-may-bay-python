from core.database_manager import db_manager

def alter_customers():
    query = "ALTER TABLE Customers ADD COLUMN PasswordHash VARCHAR(255);"
    try:
        if db_manager.execute_query(query) is not None:
            print("Thành công: Đã thêm cột PasswordHash vào bảng Customers.")
    except Exception as e:
        print(f"Bỏ qua: Cột có thể đã tồn tại. Chi tiết lỗi: {e}")

if __name__ == "__main__":
    alter_customers()
