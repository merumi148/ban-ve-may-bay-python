# ✈️ Sky Flight — Flight Management System

Hệ thống quản lý và đặt vé máy bay hiện đại, xây dựng bằng **Python + PyQt6 + MySQL**, áp dụng kiến trúc **MVC (Model-View-Controller)**. Phần mềm phục vụ hai luồng người dùng chính: Khách hàng đặt vé trực tuyến (B2C) và Quản trị viên/Nhân viên vận hành hệ thống (B2B).

---

## ✨ Tính năng chính

### 👤 Dành cho Khách hàng (B2C)
| Tính năng | Mô tả |
|---|---|
| Trang chủ công khai | Tra cứu chuyến bay theo điểm đi, điểm đến, ngày khởi hành |
| Bộ lọc thời gian thực | Kết quả tự động cập nhật ngay khi thay đổi tiêu chí |
| Đăng ký / Đăng nhập | Tự tạo tài khoản bằng số CCCD và mật khẩu cá nhân |
| Đặt vé tương tác | Chọn ghế trực tiếp trên sơ đồ máy bay, giá tự động theo hạng |
| Quản lý vé cá nhân | Xem lịch sử vé, in Boarding Pass định dạng PDF |

### 🛡️ Dành cho Quản trị viên & Nhân viên (B2B)
| Tính năng | Mô tả |
|---|---|
| Admin Dashboard | Sidebar điều hướng chuyên nghiệp, phân quyền rõ ràng |
| Quản lý Sân bay | CRUD danh sách sân bay (mã, tên, thành phố) |
| Quản lý Tuyến bay | Thiết lập các tuyến đi/đến giữa các sân bay |
| Quản lý Chuyến bay | Lập lịch, cập nhật trạng thái, theo dõi ghế trống |
| Quản lý Vé | Xem, sửa, hủy vé; in Boarding Pass PDF |
| Bán vé tại quầy | Nhân viên đặt vé trực tiếp cho khách |
| Quản lý Người dùng | Tạo tài khoản Admin/Staff, phân quyền chi tiết |
| Báo cáo & Thống kê | Xuất báo cáo doanh thu ra file Excel |

---

## 🛠️ Công nghệ sử dụng

| Nhóm | Thư viện | Mục đích |
|---|---|---|
| **Giao diện** | PyQt6, qt-material | GUI Desktop, Dark Theme sang trọng |
| **Cơ sở dữ liệu** | mysql-connector-python | Kết nối MySQL |
| **Bảo mật** | bcrypt, python-dotenv | Mã hóa mật khẩu, quản lý biến môi trường |
| **Xuất báo cáo** | fpdf2, pandas, openpyxl | Xuất PDF vé máy bay, báo cáo Excel |
| **Cấu hình** | python-dotenv | Đọc cấu hình DB từ file `.env` |

---

## 📁 Cấu trúc thư mục

```
ban_ve_may_bay_python/
│
├── main.py                         # Điểm khởi chạy — khởi tạo App, kết nối View↔Controller
├── requirements.txt                # Danh sách thư viện cần cài đặt
├── README.md                       # Tài liệu dự án (file này)
├── .env                            # Cấu hình kết nối DB (KHÔNG commit lên Git)
├── .gitignore
│
│   ════════════════════════════════════════
│   TẦNG HẠ TẦNG (Infrastructure Layer)
│   ════════════════════════════════════════
│
├── core/                           # Hạ tầng & cấu hình hệ thống
│   ├── config.py                   # Đọc .env → cung cấp DB_CONFIG, APP_CONFIG cho toàn app
│   └── database_manager.py        # Singleton DatabaseManager: kết nối MySQL, execute/fetch
│
│   ════════════════════════════════════════
│   TẦNG NGHIỆP VỤ (Business Layer)
│   ════════════════════════════════════════
│
├── models/                         # Định nghĩa cấu trúc dữ liệu (Data Models)
│   ├── base.py                     # Lớp Model gốc (BaseModel)
│   ├── flight.py                   # Model Chuyến bay
│   ├── ticket.py                   # Model Vé
│   └── user.py                     # Model Người dùng / Khách hàng
│
├── services/                       # Dịch vụ độc lập (không phụ thuộc vào View)
│   ├── report_service.py           # Tổng hợp: gọi export_pdf và export_excel
│   ├── export_pdf.py               # Logic xuất file PDF (Boarding Pass)
│   └── export_excel.py             # Logic xuất file Excel (báo cáo doanh thu)
│
│   ════════════════════════════════════════
│   TẦNG MVC (Presentation Layer)
│   ════════════════════════════════════════
│
├── controllers/                    # Xử lý logic, kết nối View ↔ Database
│   ├── auth_controller.py          # Đăng nhập, đăng ký, phân quyền, session
│   ├── home_controller.py          # Tìm kiếm chuyến bay, điều hướng trang chủ
│   ├── booking_controller.py       # Bán vé tại quầy (Admin/Staff)
│   ├── ticket_controller.py        # Quản lý danh sách vé: xem, sửa, hủy, in PDF
│   ├── flight_controller.py        # CRUD chuyến bay, cập nhật trạng thái
│   ├── route_controller.py         # CRUD tuyến bay
│   ├── airport_controller.py       # CRUD sân bay
│   ├── user_controller.py          # CRUD tài khoản nhân viên/admin
│   ├── setting_controller.py       # Đọc/ghi SystemSettings (quy định hệ thống)
│   └── report_controller.py        # (Đang phát triển) Thống kê & báo cáo
│
├── views/                          # Giao diện người dùng (PyQt6 Widgets)
│   ├── home_view.py                # Trang chủ công khai — tìm kiếm chuyến bay
│   ├── login_view.py               # Form đăng nhập 2 tab (Khách hàng / Quản trị)
│   ├── main_window.py              # Admin Dashboard — Sidebar + StackedWidget
│   ├── booking_view.py             # Giao diện bán vé tại quầy
│   ├── ticket_view.py              # Bảng danh sách vé đã bán (Admin)
│   ├── flight_view.py              # Bảng quản lý chuyến bay
│   ├── route_view.py               # Bảng quản lý tuyến bay
│   ├── airport_view.py             # Bảng quản lý sân bay
│   ├── user_view.py                # Bảng quản lý tài khoản người dùng
│   ├── setting_view.py             # Form cài đặt tham số hệ thống
│   ├── checkout_dialog.py          # Popup đặt vé nhanh cho khách hàng
│   ├── customer_tickets_dialog.py  # Popup xem lịch sử vé của khách hàng
│   ├── report_view.py              # (Đang phát triển) Giao diện báo cáo
│   └── components/                 # Widget dùng chung
│       ├── seat_map_dialog.py      # Sơ đồ ghế máy bay tương tác (xem/chọn ghế)
│       ├── edit_ticket_dialog.py   # Popup sửa thông tin vé (Admin)
│       └── message_box.py          # Dialog thông báo tùy chỉnh
│
│   ════════════════════════════════════════
│   SCRIPTS & TÀI LIỆU
│   ════════════════════════════════════════
│
├── scripts/                        # Scripts quản trị Database (chạy 1 lần khi setup)
│   ├── seed_admin.py               # Tạo tài khoản Admin mặc định
│   ├── add_more_flights.py         # Bổ sung dữ liệu chuyến bay mẫu
│   ├── alter_customers.py          # Migration: thêm cột PasswordHash vào Customers
│   └── alter_db.py                 # Migration: thêm cột Status, SeatNumber
│
├── exports/                        # Thư mục lưu file PDF/Excel được xuất ra
│
├── resources/                      # Tài nguyên tĩnh
│   ├── icons/                      # Biểu tượng ứng dụng
│   ├── styles/                     # File CSS/QSS tùy chỉnh
│   └── templates/                  # Mẫu PDF/Excel
│
└── docs/                           # Tài liệu kỹ thuật
    ├── database.txt                # Schema SQL đầy đủ (CREATE TABLE, INDEX...)
    └── infor.txt                   # Thông tin chi tiết tech stack & tính năng
```

---

## 🏗️ Kiến trúc MVC — Luồng dữ liệu

```
┌─────────────────────────────────────────────────────────┐
│                    main.py (AppManager)                 │
│          Khởi tạo App, điều hướng giữa các màn hình    │
└───────────────────────┬─────────────────────────────────┘
                        │ tạo & kết nối
          ┌─────────────▼─────────────┐
          │         Controller        │  ← Xử lý toàn bộ logic
          │  (vd: HomeController)     │  ← Lắng nghe sự kiện từ View
          └──────┬──────────┬─────────┘  ← Gọi DB, cập nhật View
                 │          │
    ┌────────────▼──┐   ┌───▼──────────────┐
    │     View      │   │  DatabaseManager  │
    │  (home_view)  │   │   (core/db_mgr)  │
    │  Hiển thị UI  │   │  Singleton MySQL  │
    └───────────────┘   └──────────────────┘
                                │ đọc config từ
                        ┌───────▼──────┐
                        │  core/config │
                        │  (.env file) │
                        └──────────────┘
```

**Nguyên tắc:** View **không bao giờ** gọi thẳng vào DB. Mọi truy vấn đều đi qua Controller → DatabaseManager.

---

## 🚀 Hướng dẫn cài đặt

### Bước 1 — Chuẩn bị môi trường
```bash
# Tạo môi trường ảo
python -m venv venv

# Kích hoạt (Windows)
.\venv\Scripts\activate

# Cài đặt thư viện
pip install -r requirements.txt
```

### Bước 2 — Cấu hình Database
1. Cài đặt **XAMPP** hoặc **MySQL Server**.
2. Tạo database từ schema trong `docs/database.txt`.
3. Mở file **`.env`** ở thư mục gốc và điền thông tin kết nối:

```dotenv
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=        # Để trống nếu dùng XAMPP mặc định
DB_NAME=FlightManagementSystem
DB_PORT=3306
```

### Bước 3 — Khởi tạo dữ liệu mẫu
```bash
# Tạo tài khoản Admin mặc định
python scripts/seed_admin.py

# Thêm dữ liệu chuyến bay mẫu
python scripts/add_more_flights.py

# Chạy migrations (nếu cần)
python scripts/alter_customers.py
python scripts/alter_db.py
```

### Bước 4 — Chạy ứng dụng
```bash
python main.py
```

---

## 🔐 Tài khoản thử nghiệm

| Vai trò | Tên đăng nhập | Mật khẩu | Quyền hạn |
|---|---|---|---|
| Admin | `admin` | `admin123` | Toàn quyền hệ thống |
| Staff | `staff1` | `staff123` | Bán vé, xem chuyến bay |
| Khách hàng | *(tự đăng ký)* | *(tự đặt)* | Đặt vé, xem vé cá nhân |

---

## 🔒 Phân quyền chi tiết

```
Admin  → Tất cả tính năng (bao gồm Quản lý User & Cài đặt hệ thống)
Staff  → Bán vé tại quầy, xem/hủy vé, quản lý chuyến bay
         ✗ Không thấy: Quản lý Người dùng, Cài đặt hệ thống
Customer → Tìm kiếm chuyến bay, đặt vé, xem vé cá nhân, in PDF
```

---

## 📐 Design Patterns áp dụng

| Pattern | Nơi áp dụng | Mục đích |
|---|---|---|
| **Singleton** | `core/DatabaseManager` | Chỉ 1 kết nối MySQL trong toàn bộ vòng đời app |
| **MVC** | Toàn bộ app | Tách biệt UI (View), Logic (Controller), Dữ liệu |
| **Observer** | PyQt6 Signals/Slots | View tự động phản ứng khi dữ liệu thay đổi |
| **Service Layer** | `services/report_service.py` | Đóng gói logic xuất PDF/Excel độc lập với View |

---

*Phiên bản: 1.0.0 | Ngôn ngữ: Python 3.12+ | GUI: PyQt6 | DB: MySQL*
