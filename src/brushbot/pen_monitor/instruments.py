"""High-DPI instruments for the Windows presentation view."""

from functools import lru_cache
from math import cos, sin
import numpy as np
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (
    QColor,
    QFont,
    QIcon,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QPolygonF,
)
from PySide6.QtWidgets import QWidget
from pyqtgraph.functions import ndarray_from_qpolygonf

FG, DIM, FAINT = "#eef4fc", "#98a9bd", "#74859b"
MINT, BLUE, GOLD = "#57e3c3", "#80a8ff", "#ffb572"
AXES = (MINT, BLUE, GOLD)
PANEL, STROKE = "#131b26", "#283442"
LEFT = Qt.AlignVCenter | Qt.AlignLeft
RIGHT = Qt.AlignVCenter | Qt.AlignRight
CENTER = Qt.AlignCenter


@lru_cache(maxsize=200)
def font(size, bold=False, num=False):
    f = QFont("Segoe UI" if num else "Microsoft YaHei UI")
    f.setPixelSize(int(size))
    f.setStyleStrategy(QFont.PreferAntialias)
    f.setWeight(QFont.DemiBold if bold else QFont.Normal)
    return f


def text(p, x, y, w, h, value, size=13, color=FG, bold=False, align=LEFT, num=False):
    p.setFont(font(size, bold, num))
    p.setPen(QColor(color))
    p.drawText(QRectF(x, y, w, h), align, value)


def line(p, a, b, color=STROKE, width=1.0, style=Qt.SolidLine):
    p.setPen(QPen(QColor(color), width, style, Qt.RoundCap, Qt.RoundJoin))
    p.drawLine(QPointF(*a), QPointF(*b))


def box(p, rect, bg, radius=12, edge=None):
    p.setBrush(QColor(bg))
    p.setPen(QPen(QColor(edge), 1.0) if edge else Qt.NoPen)
    p.drawRoundedRect(rect, radius, radius)


def dot(p, x, y, c, r=3):
    p.setBrush(QColor(c))
    p.setPen(Qt.NoPen)
    p.drawEllipse(QPointF(x, y), r, r)


def polygon(points):
    poly = QPolygonF()
    poly.resize(len(points))
    ndarray_from_qpolygonf(poly)[:] = points
    return poly


def stroke(p, points, color, width=1.4):
    if len(points) < 2:
        return
    p.setBrush(Qt.NoBrush)
    p.setPen(QPen(QColor(color), width, Qt.SolidLine, Qt.FlatCap, Qt.BevelJoin))
    p.drawPolyline(polygon(points))


def glyph(p, name, x, y, size=18, color=MINT):
    p.save()
    p.translate(x, y)
    p.scale(size / 24, size / 24)
    paths = {
        "wave": [[(2, 12), (6, 12), (9, 4), (14, 20), (17, 12), (22, 12)]],
        "cube": [
            [(12, 2), (21, 7), (21, 17), (12, 22), (3, 17), (3, 7), (12, 2)],
            [(3, 7), (12, 12), (21, 7)],
            [(12, 12), (12, 22)],
        ],
        "usb": [
            [(12, 19), (12, 3)],
            [(9, 6), (12, 3), (15, 6)],
            [(12, 16), (6, 12), (6, 9)],
            [(12, 13), (18, 9), (18, 6)],
            [(16, 6), (20, 6)],
        ],
        "play": [[(7, 4), (20, 12), (7, 20), (7, 4)]],
        "pause": [[(8, 5), (8, 19)], [(16, 5), (16, 19)]],
        "folder": [
            [(2, 6), (2, 19), (22, 19), (22, 7), (12, 7), (10, 4), (2, 4), (2, 6)],
            [(2, 10), (22, 10)],
        ],
        "reset": [[(4, 4), (4, 10), (10, 10)]],
        "full": [
            [(3, 9), (3, 3), (9, 3)],
            [(15, 3), (21, 3), (21, 9)],
            [(3, 15), (3, 21), (9, 21)],
            [(15, 21), (21, 21), (21, 15)],
        ],
        "exit": [
            [(9, 3), (9, 9), (3, 9)],
            [(15, 3), (15, 9), (21, 9)],
            [(3, 15), (9, 15), (9, 21)],
            [(21, 15), (15, 15), (15, 21)],
        ],
        "down": [[(6, 9), (12, 15), (18, 9)]],
        "repeat": [
            [(3, 11), (3, 8), (5, 6), (20, 6), (17, 3)],
            [(17, 9), (20, 6)],
            [(21, 13), (21, 16), (19, 18), (4, 18), (7, 21)],
            [(7, 15), (4, 18)],
        ],
        "nib": [
            [(16, 2), (22, 8), (18, 12), (12, 6), (16, 2)],
            [(13, 7), (6, 9), (2, 22), (15, 18), (17, 11)],
            [(3, 21), (10, 14)],
        ],
        "clock": [[(12, 6), (12, 12), (16, 15)]],
        "sliders": [[(2, 7), (7, 7)], [(11, 7), (22, 7)], [(2, 17), (13, 17)], [(17, 17), (22, 17)]],
        "step": [[(5, 5), (16, 12), (5, 19), (5, 5)], [(19, 5), (19, 19)]],
    }
    for path in paths[name]:
        stroke(p, path, color, 3.6 if name == "pause" else 1.85)
    p.setPen(QPen(QColor(color), 1.8))
    p.setBrush(Qt.NoBrush)
    if name == "reset":
        p.drawArc(QRectF(4, 4, 16, 16), -167 * 16, 320 * 16)
    if name == "clock":
        p.drawEllipse(QRectF(3, 3, 18, 18))
    if name == "usb":
        dot(p, 12, 20, color, 2.3)
        dot(p, 6, 8, color, 1.8)
    if name == "sliders":
        for a, b in [(9, 7), (15, 17)]:
            p.drawEllipse(QPointF(a, b), 2.4, 2.4)
    p.restore()


def icon(name, color=FG):
    pix = QPixmap(64, 64)
    pix.fill(Qt.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.Antialiasing)
    glyph(p, name, 0, 0, 64, color)
    p.end()
    return QIcon(pix)


class Mark(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedSize(38, 38)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(MINT))
        path = QPainterPath(QPointF(4, 34))
        path.cubicTo(12, 26, 3, 18, 23, 9)
        path.lineTo(29, 15)
        path.cubicTo(22, 34, 13, 29, 4, 34)
        p.drawPath(path)
        line(p, (5, 33), (18, 20), "#0c141e", 2.3)
        dot(p, 18, 20, "#0c141e", 2.5)
        stroke(p, [(26, 6), (29, 3), (35, 9), (32, 12)], MINT, 3)
        p.end()


class Trends:
    """Keep a time window of raw values. Store NaN at missing samples, never zero."""

    span = 6.0

    def __init__(self):
        self.clear()

    def clear(self):
        self.times = []
        self.values = []
        self.seq = None
        self.last = None

    def append(self, s, pressure):
        if self.times and s.t <= self.times[-1]:
            self.clear()
        if self.seq is not None and (s.seq != self.seq + 1 or s.t - self.times[-1] > 0.15):
            self.times.append(s.t - 0.0001)
            self.values.append(np.full(13, np.nan))
        self.seq = s.seq
        self.last = s
        a = np.concatenate((s.pen, s.board, s.accel, s.gyro, [pressure]))
        if not s.pen_ok:
            a[:3] = np.nan
        if not s.board_ok:
            a[3:6] = np.nan
        if not s.imu_ok:
            a[6:12] = np.nan
        self.times.append(s.t)
        self.values.append(a)
        if len(self.times) > 2300:
            del self.times[:250]
            del self.values[:250]

    def series(self):
        if not self.times:
            return np.empty(0), np.empty((0, 13))
        import bisect

        start = bisect.bisect_left(self.times, self.times[-1] - self.span)
        t = np.asarray(self.times[start:])
        return 1 + (t - t[-1]) / self.span, np.asarray(self.values[start:])


def trace(p, xs, ys, c, width=1.6, fill=False, base=0.0):
    valid = np.isfinite(ys)
    edges = np.flatnonzero(np.diff(np.r_[False, valid, False]))
    for i, j in edges.reshape(-1, 2):
        if j - i < 2:
            continue
        # Keep the extrema of short bins at high rates. Never bridge invalid data.
        step = int((j - i) / max(60, (xs[j - 1] - xs[i]) * 0.32))
        if step >= 3:
            n = (j - i) // step
            bins = ys[i : i + n * step].reshape(n, step)
            start = i + np.arange(n) * step
            ix = np.sort(
                np.r_[
                    i, start + bins.argmin(1), start + bins.argmax(1), np.arange(i + n * step, j), j - 1
                ]
            )
            xy = np.column_stack((xs[ix], ys[ix]))
        else:
            xy = np.column_stack((xs[i:j], ys[i:j]))
        if fill:
            grad = QLinearGradient(0, np.min(ys[i:j]), 0, base)
            grad.setColorAt(0, QColor("#5057e3c3"))
            grad.setColorAt(1, QColor("#0557e3c3"))
            p.setPen(Qt.NoPen)
            p.setBrush(grad)
            p.drawPolygon(polygon(np.vstack(([xs[i], base], xy, [xs[j - 1], base]))))
        stroke(p, xy, c, width)
    if len(xs) and valid[-1]:
        dot(p, xs[-1], ys[-1], c, 2.7)


class Signals(QWidget):
    rows = (
        ("笔头磁场", "MLX90393", "µT", 1),
        ("板载磁场", "MLX90393", "µT", 2),
        ("加速度", "LSM6DSOX", "g", 3),
        ("角速度", "LSM6DSOX", "°/s", 1),
    )

    def __init__(self):
        super().__init__()
        self.data = Trends()
        self.fresh = False
        self.setToolTip(
            "显示 12 路传感器原始值。每张图共用一个纵向比例，各轴曲线分别减去窗口内均值。断线处留空。"
        )

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        compact = h < 590 or w < 365
        m = 16 if compact else 21
        head = 43 if compact else 54
        box(p, QRectF(0.5, 0.5, w - 1, h - 1), PANEL, 14, STROKE)
        glyph(p, "wave", m, (head - 21) / 2, 21)
        text(p, m + 30, 0, 150, head, "传感器读数", 15 if compact else 16, FG, True)
        text(
            p, w - m - 135, 0, 135, head, "去均值曲线  ·  6 s", 11 if compact else 12, DIM, False, RIGHT
        )
        row = (h - head - 1) / 4.0
        ts, values = self.data.series()
        xs = m + ts * (w - 2 * m - 3)
        for i, (name, device, unit, precision) in enumerate(self.rows):
            y = head + i * row
            line(p, (m, y), (w - m, y))
            bh = 32 if row < 134 else 42
            block = values[:, i * 3 : i * 3 + 3]
            live = self.fresh and len(block) and np.all(np.isfinite(block[-1]))
            dot(p, m + 3, y + bh / 2, MINT if live else FAINT, 3.2)
            text(p, m + 15, y, 80, bh, name, 13 if compact else 14, FG, True)
            text(
                p,
                m + 85,
                y,
                w - 2 * m - 126,
                bh,
                device,
                11 if compact else 12,
                FAINT,
                False,
                LEFT,
                True,
            )
            text(p, w - m - 52, y, 52, bh, unit, 13, DIM, False, RIGHT, True)
            col = (w - 2 * m) / 3
            num_h = 23 if row < 134 else 29
            for k, c in enumerate(AXES):
                x = m + k * col
                text(p, x, y + bh - 2, 16, num_h, "XYZ"[k], 12, c, True, LEFT, True)
                v = f"{block[-1, k]:+.{precision}f}" if live else "—"
                text(
                    p,
                    x + 17,
                    y + bh - 3,
                    col - 17,
                    num_h,
                    v,
                    min(21, max(14, int(col / 6.3))),
                    FG,
                    True,
                    LEFT,
                    True,
                )
            top = y + bh + num_h + 6
            bot = y + row - (12 if compact else 17)
            mid = (top + bot) / 2
            for k in range(7):
                a = m + (w - 2 * m - 3) * k / 6
                line(p, (a, top), (a, bot), "#222e3b", 0.9)
            for a in (top, mid, bot):
                line(p, (m, a), (w - m - 3, a), "#2c3948" if a == mid else "#202b38", 0.9)
            if not live:
                text(p, m, top, w - 2 * m, bot - top, "等待数据", 12, FAINT, False, CENTER)
                continue
            centered = block - np.nanmean(block, 0)
            peak = max((15.0, 2.0, 0.05, 4.0)[i], np.nanmax(np.abs(centered)))
            for k, c in enumerate(AXES):
                trace(p, xs, mid - centered[:, k] * (bot - top) * 0.46 / peak, c, 1.5)
        p.end()


class Response(QWidget):
    def __init__(self, signals):
        super().__init__()
        self.signals = signals
        self.delta = None
        self.contact = None
        self.setToolTip(
            "挤压由补偿后的横向与轴向变化估算，随显示量程变化。方向为笔头坐标中的 atan2(ΔBy, ΔBx)。"
        )

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        box(p, QRectF(0.5, 0.5, w - 1, h - 1), PANEL, 14, STROKE)
        small = w < 696 or h < 124
        m = 15 if small else 22
        v = self.delta
        ang = np.arctan2(v[1], v[0]) if v is not None and np.linalg.norm(v[:2]) >= 1.0 else None
        a = w * 0.315
        b = w * 0.60
        for x in (a, b):
            line(p, (x, 18), (x, h - 18))
        y = h * 0.5
        cx = m + min(h * 0.32, w * 0.058)
        radius = cx - m - 2
        for i in range(48):
            u = i * np.pi / 24
            q = np.array([cos(u), sin(u)])
            line(
                p,
                (cx, y) + q * (radius - (6 if i % 6 == 0 else 3)),
                (cx, y) + q * radius,
                DIM if i % 6 == 0 else "#455667",
                1.25,
            )
        p.setPen(QPen(QColor("#2b4150"), 1))
        p.setBrush(QColor("#101a25"))
        p.drawEllipse(QPointF(cx, y), radius * 0.74, radius * 0.74)
        if ang is not None:
            p.save()
            p.translate(cx, y)
            p.rotate(-float(np.degrees(ang)))
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(MINT))
            p.drawPolygon(
                polygon(np.array([[0.81, 0], [-0.39, -0.24], [-0.2, 0], [-0.39, 0.24]]) * radius)
            )
            p.restore()
        else:
            dot(p, cx, y, DIM)
        x = cx + radius + (10 if small else 18)
        text(p, x, y - 29, a - x - 2, 21, "偏转方向", 12 if small else 13, DIM)
        value = f"{round(np.degrees(ang) % 360, 1) % 360:.1f}°" if ang is not None else "—"
        text(p, x, y - 8, a - x, 37, value, 21 if small else 27, FG, True, LEFT, True)
        for i, c in enumerate(AXES):
            yy = y + (i - 1) * min(30, h * 0.242) - 11
            text(p, a + m, yy, 45, 22, "ΔB" + "xyz"[i], 13, c, True, LEFT, True)
            value = f"{v[i]:+.1f}" if v is not None else "—"
            text(
                p,
                a + m + 33,
                yy,
                b - a - 2 * m - 59,
                22,
                value,
                15 if small else 17,
                FG,
                True,
                RIGHT,
                True,
            )
            text(p, b - m - 21, yy, 21, 22, "µT", 12, DIM, False, RIGHT, True)
        x = b + m
        text(p, x, 11, w - x - m, 26, "相对挤压", 13, DIM)
        value = f"{self.contact:.0%}" if self.contact is not None else "—"
        text(p, x, 8, w - x - m, 31, value, 21 if small else 24, MINT, True, RIGHT, True)
        ts, raw = self.signals.data.series()
        bottom = h - 17
        line(p, (x, bottom), (w - m, bottom), "#334553")
        if len(raw) and self.contact is not None:
            trace(p, x + ts * (w - m - x - 3), bottom - raw[:, -1] * (h - 64), MINT, 1.9, True, bottom)
        p.end()
