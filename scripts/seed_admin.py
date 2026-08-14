import bcrypt
from core.database_manager import db_manager

def seed_admin():
    """Tạo tài khoản Admin mặc định để test đăng nhập"""
    # Mã hoá mật khẩu 'admin123'
    password = "admin123"
    hashed_pwd = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    # Kiểm tra xem đã có admin chưa
    res = db_manager.fetch_all("SELECT * FROM Users WHERE Username = 'admin'")
    if not res:
        query = "INSERT INTO Users (Username, PasswordHash, FullName, Role) VALUES (%s, %s, %s, %s)"
        db_manager.execute_query(query, ("admin", hashed_pwd, "Quản trị viên Hệ thống", "Admin"))
        print(">> [Thành công] Đã tạo tài khoản admin: Username='admin', Password='admin123'")
    else:
        print(">> [Bỏ qua] Tài khoản 'admin' đã tồn tại trong database.")

if __name__ == "__main__":
    seed_admin()
