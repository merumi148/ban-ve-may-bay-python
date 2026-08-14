"""
controllers/stats_controller.py
================================
Controller cho tab Thống kê.
Thực hiện 3 truy vấn tổng hợp (aggregation) từ DB, tính KPI
và vẽ 3 biểu đồ matplotlib tương ứng.
"""
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
from core.database_manager import db_manager


# ── Bảng màu Catppuccin Mocha (hài hoà với dark theme) ────────
COLORS = [
    "#cba6f7",  # mauve
    "#89b4fa",  # blue
    "#a6e3a1",  # green
    "#fab387",  # peach
    "#f38ba8",  # red
    "#94e2d5",  # teal
    "#f9e2af",  # yellow
    "#89dceb",  # sky
    "#b4befe",  # lavender
    "#eba0ac",  # maroon
]

# ── SQL GROUP BY cho từng kỳ ──────────────────────────────────
PERIOD_FORMAT = {
    "Ngày":  ("DATE(t.BookingDate)",         "%d/%m/%Y"),
    "Tuần":  ("YEARWEEK(t.BookingDate,1)",   "Tuần %s"),
    "Tháng": ("DATE_FORMAT(t.BookingDate,'%Y-%m')", "%Y-%m"),
    "Quý":   ("CONCAT(YEAR(t.BookingDate),'-Q',QUARTER(t.BookingDate))", "%s"),
    "Năm":   ("YEAR(t.BookingDate)",         "%s"),
}


class StatsController:
    def __init__(self, view):
        self.view = view
        self.view.btn_refresh.clicked.connect(self.load_all)
        self.view.combo_period.currentTextChanged.connect(self.load_all)
        self.load_all()

    # ═══════════════════════════════════════════════════════════
    def load_all(self, *args):
        """Tải lại toàn bộ KPI và 3 biểu đồ."""
        print(">> [Log] Đang làm mới dữ liệu thống kê...")
        period = self.view.combo_period.currentText()
        self._draw_timeline(period)
        self._draw_by_route()
        self._draw_by_class()
        self._update_kpi(period)
        print(">> [Log] Đã cập nhật xong toàn bộ biểu đồ.")

    # ── KPI Cards ─────────────────────────────────────────────
    def _update_kpi(self, period: str):
        group_expr = PERIOD_FORMAT[period][0]

        # Tổng doanh thu (tất cả thời gian, không cancelled)
        rev = db_manager.fetch_all(
            "SELECT SUM(TotalPrice) AS total FROM Tickets WHERE Status != 'Cancelled'"
        )
        total_rev = float(rev[0]['total'] or 0) if rev else 0

        # Tổng vé
        cnt = db_manager.fetch_all(
            "SELECT COUNT(*) AS cnt FROM Tickets WHERE Status != 'Cancelled'"
        )
        total_cnt = int(cnt[0]['cnt'] or 0) if cnt else 0

        # Giá trung bình
        avg = total_rev / total_cnt if total_cnt else 0

        # Tuyến dẫn đầu
        top = db_manager.fetch_all("""
            SELECT CONCAT(r.DepartureAirportCode,' → ',r.ArrivalAirportCode) AS route,
                   SUM(t.TotalPrice) AS rev
            FROM Tickets t
            JOIN Flights f ON t.FlightID = f.FlightID
            JOIN Routes r ON f.RouteID = r.RouteID
            WHERE t.Status != 'Cancelled'
            GROUP BY r.RouteID
            ORDER BY rev DESC
            LIMIT 1
        """)
        top_route = top[0]['route'] if top else "—"

        self.view.set_kpi(
            total_revenue=f"{total_rev:,.0f} VND",
            total_tickets=f"{total_cnt:,} vé",
            avg_ticket=f"{avg:,.0f} VND",
            top_route=top_route,
        )

    # ── Biểu đồ 1: Doanh thu theo thời gian (Line + Bar) ──────
    def _draw_timeline(self, period: str):
        group_expr, _ = PERIOD_FORMAT[period]

        query = f"""
            SELECT {group_expr} AS period_key,
                   SUM(TotalPrice) AS revenue,
                   COUNT(*) AS ticket_count
            FROM Tickets t
            WHERE t.Status != 'Cancelled'
            GROUP BY period_key
            ORDER BY period_key
        """
        rows = db_manager.fetch_all(query)

        ax = self.view.canvas_timeline.get_ax()

        if not rows:
            ax.text(0.5, 0.5, "Chưa có dữ liệu",
                    ha='center', va='center', color='#6c7086', fontsize=13)
            self.view.canvas_timeline.draw_idle()
            return

        labels = [str(r['period_key']) for r in rows]
        revenues = [float(r['revenue'] or 0) for r in rows]
        counts = [int(r['ticket_count'] or 0) for r in rows]

        x = np.arange(len(labels))

        # Cột doanh thu
        bars = ax.bar(x, revenues, color='#89b4fa', alpha=0.75, width=0.55,
                      label='Doanh thu (VND)', zorder=2)

        # Đường số lượng vé (trục phụ)
        ax2 = ax.twinx()
        ax2.plot(x, counts, color='#f38ba8', marker='o', linewidth=2,
                 markersize=5, label='Số vé', zorder=3)
        ax2.tick_params(axis='y', colors='#f38ba8')
        ax2.set_ylabel('Số vé bán', color='#f38ba8', fontsize=10)
        ax2.yaxis.set_major_formatter(mticker.FuncFormatter(
            lambda v, _: f"{int(v):,}"))

        ax.set_xticks(x)
        ax.set_xticklabels(labels, rotation=35, ha='right', fontsize=9)
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(
            lambda v, _: f"{v/1_000_000:.1f}M" if v >= 1_000_000 else f"{v/1_000:.0f}K"))
        ax.set_ylabel('Doanh thu', fontsize=10)
        ax.grid(axis='y', linestyle='--', alpha=0.35, zorder=1)
        ax.set_facecolor('#1e1e2e')

        # Legend hợp nhất
        lines1, labels1 = ax.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax.legend(lines1 + lines2, labels1 + labels2,
                  loc='upper left', fontsize=9,
                  facecolor='#313244', edgecolor='#45475a', labelcolor='#cdd6f4')

        self.view.canvas_timeline.fig.tight_layout()
        self.view.canvas_timeline.draw_idle()

    # ── Biểu đồ 2: Top 10 tuyến bay (Horizontal Bar) ──────────
    def _draw_by_route(self):
        rows = db_manager.fetch_all("""
            SELECT CONCAT(r.DepartureAirportCode,' → ',r.ArrivalAirportCode) AS route,
                   SUM(t.TotalPrice) AS revenue
            FROM Tickets t
            JOIN Flights f ON t.FlightID = f.FlightID
            JOIN Routes r ON f.RouteID = r.RouteID
            WHERE t.Status != 'Cancelled'
            GROUP BY r.RouteID
            ORDER BY revenue DESC
            LIMIT 10
        """)

        ax = self.view.canvas_route.get_ax()

        if not rows:
            ax.text(0.5, 0.5, "Chưa có dữ liệu",
                    ha='center', va='center', color='#6c7086', fontsize=12)
            self.view.canvas_route.draw_idle()
            return

        labels = [r['route'] for r in rows][::-1]
        revenues = [float(r['revenue'] or 0) for r in rows][::-1]

        colors = [COLORS[i % len(COLORS)] for i in range(len(labels))]
        bars = ax.barh(labels, revenues, color=colors, height=0.55)

        # Nhãn giá trị
        for bar, val in zip(bars, revenues):
            ax.text(bar.get_width() * 1.01, bar.get_y() + bar.get_height() / 2,
                    f"{val/1_000_000:.1f}M" if val >= 1_000_000 else f"{val/1_000:.0f}K",
                    va='center', fontsize=8, color='#cdd6f4')

        ax.xaxis.set_major_formatter(mticker.FuncFormatter(
            lambda v, _: f"{v/1_000_000:.1f}M" if v >= 1_000_000 else f"{v/1_000:.0f}K"))
        ax.set_xlabel("Doanh thu (VND)", fontsize=9)
        ax.grid(axis='x', linestyle='--', alpha=0.35)
        ax.set_facecolor('#1e1e2e')

        self.view.canvas_route.fig.tight_layout()
        self.view.canvas_route.draw_idle()

    # ── Biểu đồ 3: Tỉ trọng theo hạng vé (Donut) ─────────────
    def _draw_by_class(self):
        rows = db_manager.fetch_all("""
            SELECT TicketClass,
                   SUM(TotalPrice) AS revenue,
                   COUNT(*) AS ticket_count
            FROM Tickets
            WHERE Status != 'Cancelled'
            GROUP BY TicketClass
        """)

        ax = self.view.canvas_class.get_ax()

        if not rows:
            ax.text(0.5, 0.5, "Chưa có dữ liệu",
                    ha='center', va='center', color='#6c7086', fontsize=12)
            self.view.canvas_class.draw_idle()
            return

        labels_raw = [r['TicketClass'] for r in rows]
        revenues = [float(r['revenue'] or 0) for r in rows]
        counts = [int(r['ticket_count'] or 0) for r in rows]
        total_rev = sum(revenues)

        # Nhãn đẹp (Dữ liệu đã là Tiếng Việt từ DB)
        labels = labels_raw
        color_map = {"Phổ thông": "#89b4fa", "Thương gia": "#cba6f7"}
        colors = [color_map.get(l, COLORS[i % len(COLORS)]) for i, l in enumerate(labels)]

        # Donut chart
        wedges, texts, autotexts = ax.pie(
            revenues,
            labels=None,
            colors=colors,
            autopct=lambda pct: f"{pct:.1f}%\n({pct/100*total_rev/1_000_000:.1f}M)",
            startangle=90,
            wedgeprops=dict(width=0.55, edgecolor='#1e1e2e', linewidth=2),
            pctdistance=0.78,
        )

        for at in autotexts:
            at.set_fontsize(9)
            at.set_color('#1e1e2e')
            at.set_fontweight('bold')

        # Legend với số vé
        legend_labels = [
            f"{lbl}  ({cnt:,} vé)"
            for lbl, cnt in zip(labels, counts)
        ]
        ax.legend(wedges, legend_labels, loc='lower center',
                  bbox_to_anchor=(0.5, -0.12), ncol=2, fontsize=9,
                  facecolor='#313244', edgecolor='#45475a', labelcolor='#cdd6f4')

        # Chữ ở giữa donut
        ax.text(0, 0,
                f"{total_rev/1_000_000:.1f}M\nVND",
                ha='center', va='center', fontsize=11,
                color='#cdd6f4', fontweight='bold')

        # Tối ưu khoảng cách
        self.view.canvas_class.fig.tight_layout()
        self.view.canvas_class.draw_idle()
