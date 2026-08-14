import mysql.connector
from mysql.connector import Error
import os
from core.config import DB_CONFIG

class DatabaseManager:
    """
    Lớp quản lý kết nối cơ sở dữ liệu sử dụng Singleton Pattern.
    Đảm bảo chỉ có MỘT instance và MỘT kết nối duy nhất được tạo ra trong toàn bộ vòng đời ứng dụng.
    """
    _instance = None
    _connection = None

    def __new__(cls):
        # [1] Singleton Pattern: Kiểm tra xem instance đã tồn tại chưa
        # Nếu chưa có thì tạo mới, nếu có rồi thì trả về instance cũ.
        if cls._instance is None:
            cls._instance = super(DatabaseManager, cls).__new__(cls)
        return cls._instance

    def connect(self):
        """
        Hàm khởi tạo hoặc trả về kết nối đến MySQL.
        Cấu hình được đọc từ core/config.py (tải từ file .env).
        """
        if self._connection is None or not self._connection.is_connected():
            try:
                self._connection = mysql.connector.connect(**DB_CONFIG)
                print(">> [Log] Đã kết nối thành công đến MySQL")
            except Error as e:
                print(f">> [Error] Lỗi kết nối CSDL: {e}")
        return self._connection

    def execute_query(self, query, params=None):
        """
        Dùng cho các câu lệnh thay đổi dữ liệu: INSERT, UPDATE, DELETE.
        Tham số params dạng tuple, ví dụ: execute_query("DELETE FROM Users WHERE id = %s", (user_id,))
        """
        cursor = None
        try:
            conn = self.connect()
            if conn:
                cursor = conn.cursor()
                # Thực thi câu lệnh SQL với tham số an toàn (tránh SQL Injection)
                cursor.execute(query, params)
                # Quan trọng: Phải commit() thì dữ liệu mới thực sự được lưu vào DB
                conn.commit()
                print(f">> [Log] Truy vấn thực thi thành công. Bị ảnh hưởng: {cursor.rowcount} dòng.")
                return cursor.rowcount
        except Error as e:
            # Nếu xảy ra lỗi (ví dụ trùng khoá chính), in ra màn hình
            print(f">> [Error] Lỗi khi thực thi (INSERT/UPDATE/DELETE): {e}")
            return None
        finally:
            # Luôn luôn đóng cursor sau khi dùng xong để giải phóng bộ nhớ
            if cursor:
                cursor.close()

    def fetch_all(self, query, params=None):
        """
        Dùng cho câu lệnh lấy dữ liệu: SELECT.
        Sẽ trả về kết quả dưới dạng danh sách các Dictionary.
        """
        cursor = None
        try:
            conn = self.connect()
            if conn:
                # dictionary=True: Kết quả trả về sẽ là [{"Tên Cột": "Giá Trị"}, ...] thay vì tuple
                # Điều này giúp cho việc lấy dữ liệu bên View hoặc Controller dễ dàng hơn
                cursor = conn.cursor(dictionary=True)
                cursor.execute(query, params)
                results = cursor.fetchall()
                print(f">> [Log] Đã lấy được {len(results)} dòng dữ liệu.")
                return results
        except Error as e:
            print(f">> [Error] Lỗi khi lấy dữ liệu (SELECT): {e}")
            return None
        finally:
            if cursor:
                cursor.close()

    def close_connection(self):
        """
        Đóng kết nối khi tắt ứng dụng.
        """
        if self._connection and self._connection.is_connected():
            self._connection.close()
            print(">> [Log] Đã đóng kết nối cơ sở dữ liệu.")

# Khởi tạo đối tượng toàn cục (sẽ là singleton) để dùng chung ở mọi nơi
db_manager = DatabaseManager()
