"""
views/stats_view.py
===================
Giao diện tab Thống kê & Biểu đồ cho Admin Dashboard.
Nhúng 3 biểu đồ matplotlib vào PyQt6 thông qua FigureCanvasQTAgg.
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QComboBox, QFrame, QSplitter, QSizePolicy
)
from PyQt6.QtCore import Qt
from matplotlib.figure import Figure
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
import matplotlib
matplotlib.rcParams['font.family'] = 'DejaVu Sans'
matplotlib.rcParams['axes.facecolor'] = '#1e1e2e'
matplotlib.rcParams['figure.facecolor'] = '#1e1e2e'
matplotlib.rcParams['text.color'] = '#cdd6f4'
matplotlib.rcParams['axes.labelcolor'] = '#cdd6f4'
matplotlib.rcParams['xtick.color'] = '#cdd6f4'
matplotlib.rcParams['ytick.color'] = '#cdd6f4'
matplotlib.rcParams['axes.edgecolor'] = '#45475a'
matplotlib.rcParams['grid.color'] = '#313244'


class ChartCanvas(FigureCanvas):
    """Widget matplotlib có thể nhúng vào PyQt6."""
    def __init__(self, parent=None):
        self.fig = Figure(tight_layout=True)
        super().__init__(self.fig)
        self.setParent(parent)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.updateGeometry()

    def get_ax(self, clear=True):
        if clear:
            self.fig.clear()
        return self.fig.add_subplot(111)


class StatsView(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(12)

        # ── Tiêu đề + bộ lọc ──────────────────────────────────
        header = QHBoxLayout()

        title = QLabel("THỐNG KÊ & BIỂU ĐỒ")
        title.setStyleSheet("font-size: 20px; font-weight: bold;")
        header.addWidget(title)
        header.addStretch()

        lbl_period = QLabel("Kỳ thống kê:")
        lbl_period.setStyleSheet("font-size: 13px;")
        self.combo_period = QComboBox()
        self.combo_period.addItems(["Ngày", "Tuần", "Tháng", "Quý", "Năm"])
        self.combo_period.setCurrentText("Tháng")
        self.combo_period.setMinimumWidth(110)

        self.btn_refresh = QPushButton("Tải Lại")
        self.btn_refresh.setProperty("class", "primary")
        self.btn_refresh.setMinimumHeight(34)

        header.addWidget(lbl_period)
        header.addWidget(self.combo_period)
        header.addSpacing(8)
        header.addWidget(self.btn_refresh)
        root.addLayout(header)

        # ── Hàng tóm tắt (KPI cards) ──────────────────────────
        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(12)

        self.card_total_revenue = self._make_kpi_card("Tổng Doanh Thu", "—")
        self.card_total_tickets = self._make_kpi_card("Tổng Vé Đã Bán", "—")
        self.card_avg_ticket    = self._make_kpi_card("Giá Vé Trung Bình", "—")
        self.card_top_route     = self._make_kpi_card("Tuyến Dẫn Đầu", "—")

        for card in [self.card_total_revenue, self.card_total_tickets,
                     self.card_avg_ticket, self.card_top_route]:
            kpi_row.addWidget(card)
        root.addLayout(kpi_row)

        # ── 3 biểu đồ (Splitter dọc) ──────────────────────────
        splitter = QSplitter(Qt.Orientation.Vertical)

        # Biểu đồ 1: Doanh thu theo thời gian (chiếm nhiều hơn)
        frame1 = self._chart_frame("Doanh Thu Theo Thời Gian")
        self.canvas_timeline = ChartCanvas()
        frame1.layout().addWidget(self.canvas_timeline)
        splitter.addWidget(frame1)

        # Hàng dưới: 2 biểu đồ nhỏ cạnh nhau
        bottom_row = QSplitter(Qt.Orientation.Horizontal)

        frame2 = self._chart_frame("Doanh Thu Theo Tuyến Bay (Top 10)")
        self.canvas_route = ChartCanvas()
        frame2.layout().addWidget(self.canvas_route)
        bottom_row.addWidget(frame2)

        frame3 = self._chart_frame("Tỉ Trọng Doanh Thu Theo Hạng Vé")
        self.canvas_class = ChartCanvas()
        frame3.layout().addWidget(self.canvas_class)
        bottom_row.addWidget(frame3)

        bottom_row.setSizes([600, 400])

        # Gói bottom_row vào widget để đưa vào splitter dọc
        bottom_container = QWidget()
        bl = QVBoxLayout(bottom_container)
        bl.setContentsMargins(0, 0, 0, 0)
        bl.addWidget(bottom_row)

        splitter.addWidget(bottom_container)
        splitter.setSizes([320, 300])

        root.addWidget(splitter)

    # ── Helpers ───────────────────────────────────────────────
    def _make_kpi_card(self, label: str, value: str) -> QFrame:
        card = QFrame()
        card.setStyleSheet(
            "background: #313244; border-radius: 10px; padding: 8px;"
        )
        layout = QVBoxLayout(card)
        layout.setSpacing(4)

        lbl = QLabel(label)
        lbl.setStyleSheet("color: #a6adc8; font-size: 12px;")
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        val = QLabel(value)
        val.setObjectName(f"kpi_{label}")
        val.setStyleSheet("color: #cba6f7; font-size: 18px; font-weight: bold;")
        val.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(lbl)
        layout.addWidget(val)

        # Lưu tham chiếu đến label giá trị để controller cập nhật
        card._value_label = val
        return card

    def _chart_frame(self, title: str) -> QFrame:
        frame = QFrame()
        frame.setStyleSheet("background: #181825; border-radius: 8px;")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(4)

        lbl = QLabel(title)
        lbl.setStyleSheet("font-size: 13px; font-weight: bold; color: #89b4fa;")
        layout.addWidget(lbl)
        return frame

    # ── API cho Controller ────────────────────────────────────
    def set_kpi(self, total_revenue: str, total_tickets: str,
                avg_ticket: str, top_route: str):
        self.card_total_revenue._value_label.setText(total_revenue)
        self.card_total_tickets._value_label.setText(total_tickets)
        self.card_avg_ticket._value_label.setText(avg_ticket)
        self.card_top_route._value_label.setText(top_route)
