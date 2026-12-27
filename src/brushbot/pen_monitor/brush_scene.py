"""Orthographic presentation of the same physical pose and nib in two cameras."""

import math
from functools import lru_cache
import numpy as np
from PySide6.QtCore import Qt, QPointF, QRectF, Signal
from PySide6.QtGui import (
    QBrush,
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
    QImage,
)
from PySide6.QtWidgets import QWidget

from .widgets import brush_on_paper, TIP_ROOT, PAPER_CENTER, PaperContact
from .instruments import (
    FG,
    DIM,
    STROKE,
    MINT,
    FAINT,
    AXES,
    LEFT,
    CENTER,
    RIGHT,
    text,
    glyph,
    line,
    dot,
    box,
    stroke,
    polygon,
)

_CIRCLE = np.linspace(0.0, 2 * np.pi, 145)
_DISC = np.stack([np.cos(_CIRCLE), np.sin(_CIRCLE), np.zeros_like(_CIRCLE)], axis=1)
_WOOD = [
    (0, "#311f16"),
    (0.06, "#71421e"),
    (0.15, "#af7336"),
    (0.32, "#e4ad60"),
    (0.43, "#efc17c"),
    (0.53, "#ce944b"),
    (0.72, "#a05e2b"),
    (0.93, "#59351e"),
    (1, "#955e32"),
]
_BLACK = [
    (0, "#070a0f"),
    (0.09, "#242833"),
    (0.26, "#474949"),
    (0.33, "#676660"),
    (0.41, "#403f3e"),
    (0.53, "#212424"),
    (0.8, "#0b1017"),
    (0.97, "#262936"),
    (1, "#525669"),
]
_BRASS = [
    (0, "#704629"),
    (0.1, "#d99c4b"),
    (0.23, "#ffe099"),
    (0.36, "#fff2cd"),
    (0.58, "#da9b49"),
    (0.82, "#925625"),
    (0.94, "#d99e50"),
    (1, "#704728"),
]
_JADE = [(0, "#0b524c"), (0.25, "#4bd9b5"), (0.39, "#ccfcec"), (0.66, "#22a695"), (1, "#10463d")]


def camera_axes(azimuth, elevation):
    az, el = np.radians([azimuth, elevation])
    u = np.array([np.cos(az), -np.sin(az), 0.0])
    v = np.array([np.sin(az) * np.sin(el), np.cos(az) * np.sin(el), np.cos(el)])
    return np.array([u, -v, np.cross(u, v)])


def glow(p, center, radius, color, alpha, squash=1.0, rotation=0.0):
    p.save()
    p.translate(*center)
    p.rotate(rotation)
    p.scale(1.0, squash)
    g = QRadialGradient(0.0, 0.0, radius)
    c = QColor(color)
    c.setAlpha(alpha)
    g.setColorAt(0, c)
    c.setAlpha(0)
    g.setColorAt(1.0, c)
    p.setPen(Qt.NoPen)
    p.setBrush(g)
    p.drawEllipse(QPointF(0, 0), radius, radius)
    p.restore()


def shaft(p, start, root, depth, scale, spin, macro=False):
    """Turn the barrel profile around its projected axis, including foreshortened bands."""
    d = root - start
    length = max(0.01, np.linalg.norm(d))
    p.save()
    p.translate(*start)
    p.rotate(math.degrees(math.atan2(d[1], d[0])) - 90)
    k = length / 201

    def band(lo, hi, r, stops):
        # End faces are ellipses whose aspect is the view component of the shaft.
        r *= scale
        y = (lo + 115) * k
        bottom = (hi + 115) * k
        lip = depth * r
        shape = QPainterPath()
        shape.moveTo(-r, y)
        shape.cubicTo(-r, y - 1.32 * lip, r, y - 1.32 * lip, r, y)
        shape.lineTo(r, bottom)
        shape.cubicTo(r, bottom - 1.32 * lip, -r, bottom - 1.32 * lip, -r, bottom)
        shape.closeSubpath()
        g = QLinearGradient(-r, 0, r, 0)
        for a, c in stops:
            g.setColorAt(a, QColor(c))
        p.setPen(QPen(QBrush(g), 0.75))
        p.setBrush(g)
        p.drawPath(shape)

    if not macro:
        band(-115, 83, 6.15, _WOOD)
        # Longitudinal bamboo grain rotates with the physical barrel.
        for i in range(54):
            phi = spin + i * 2.39996
            if math.cos(phi) < 0:
                continue
            x = math.sin(phi) * scale * 6
            y1 = k * (6 + 30 * (i % 7) / 7)
            y2 = k * (180 - 13 * (i % 9) / 9)
            line(
                p,
                (x, y1),
                (x + 0.15 * math.sin(4 * i), y2),
                "#41814c21" if i % 3 else "#46ffe7ae",
                scale * (0.09 + 0.14 * (i % 5) / 4),
            )
        band(-115, -95, 6.4, _BLACK)
        band(-115, -113.2, 6.25, _BRASS)
        band(-108, -106.7, 6.6, _BRASS)
        band(-100, -98.4, 6.6, _JADE)
        band(-96, -94.1, 6.5, _BRASS)
        band(-91.8, -91.25, 6.35, _BRASS)
        band(42, 42.55, 6.25, _BLACK)
        band(44, 45, 6.34, _BRASS)
        # Thin inlaid mark follows the pen's twist, making axial rotation visible.
        a = spin + 0.12
        if math.cos(a) > 0:
            p.save()
            p.translate(5.95 * scale * math.sin(a), k * 128)
            p.scale(scale * max(0.06, math.cos(a)), k)
            stroke(p, [(0, -7), (-1.45, -2), (0, 4), (1.45, -2), (0, -7)], "#88562c", 0.55)
            line(p, (0, 4), (0, 13), "#88562c", 0.46)
            p.restore()
    band(49, 84, 6.45, _BLACK)
    band(48, 50, 6.58, _BRASS)
    band(52, 52.65, 6.55, _BRASS)
    band(67.6, 69.6, 6.56, _JADE)
    band(71.3, 71.9, 6.6, _BRASS)
    band(80, 81.4, 6.5, _BRASS)
    band(83.4, 85.6, 6.35, _BRASS)
    band(85.6, 86, 5.5, _BLACK)
    if depth < 0 and not macro:
        p.setPen(QPen(QColor("#c99851"), max(0.7, scale * 0.55)))
        p.setBrush(QColor("#191d22"))
        p.drawEllipse(QPointF(0, 0), 6.13 * scale, 6.13 * scale * abs(depth))
    p.restore()


@lru_cache(maxsize=96)
def bristle_colors(shade):
    # Pale hair carrying a dark, inked tip.
    colors = ("#b7a685", "#f7ead0", "#dcccb1", "#9e8e7b", "#514a46", "#25262c", "#11151d")
    return [QColor(c).lighter(shade) for c in colors]


def tuft(p, view, origin, scale, macro):
    """Render longitudinal strips from the 3-D deformed cross sections."""
    n = 56 if macro else 24
    a = np.arange(n) * view.shape[1] / n
    i = a.astype(int)
    mesh = view[:, i] + (view[:, (i + 1) % view.shape[1]] - view[:, i]) * (a - i)[None, :, None]
    mid = mesh.mean(axis=1)
    depths = mesh[:, :, 2].mean(axis=0)
    normals = mesh[4] - mid[4]
    norm = np.linalg.norm(normals, axis=1)
    light = (normals @ [-0.6, -0.29, 0.63]) / np.maximum(norm, 0.001)
    xy = mesh[:, :, :2] * scale + origin
    grad = QLinearGradient(
        QPointF(*(origin + scale * mid[0, :2])), QPointF(*(origin + scale * mid[-1, :2]))
    )
    mean_depth = mid[:, 2].mean()
    for j in np.argsort(depths):
        noise = 9 * math.sin(15.713 * j) + 4 * math.cos(31.1 * j)
        shade = int(np.clip(78 + 27 * light[j] + noise, 51, 116))
        for t, c in zip((0.0, 0.08, 0.37, 0.57, 0.72, 0.88, 1.0), bristle_colors(shade)):
            grad.setColorAt(t, c)
        f = xy[:, j]
        b = xy[:, (j + 1) % n]
        p.setPen(QPen(QBrush(grad), 0.9))
        p.setBrush(grad)
        p.drawPolygon(polygon(np.concatenate([f, b[::-1]])))
        if macro and depths[j] > mean_depth:
            strand = (0.5 + 0.16 * math.sin(10.1 * j)) * f + (0.5 - 0.16 * math.sin(10.1 * j)) * b
            stroke(p, strand, "#55fff2cf" if j % 3 else "#63312119", 0.62)


class BrushScene(QWidget):
    home_requested = Signal()

    def __init__(self):
        super().__init__()
        self.setMinimumSize(340, 270)
        self.reset_camera()
        self.pose = np.eye(3)
        self.active = False
        self.valid_nib = False
        self.bend = np.zeros(2)
        self.paper_bend = np.zeros(2)
        self.contact = PaperContact()
        self.full_scale = 400.0
        self.air_gap = 6.0
        self.waiting = "等待有效 IMU 数据"
        self.background_key = None
        self.setMouseTracking(True)
        self.setCursor(Qt.OpenHandCursor)
        self.setToolTip("拖动旋转视角，滚轮缩放，双击复位。右侧放大图和整笔使用同一套三维笔锋几何。")

    def reset_camera(self, index=0):
        self.az, self.el = ((51.0, 23.0), (78.0, 4.0), (0.0, 89.0))[index]
        self.zoom = 1.0
        self.prev = None
        self.update()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.prev = e.position()
            self.setCursor(Qt.ClosedHandCursor)

    def mouseMoveEvent(self, e):
        if self.prev is not None and e.buttons() & Qt.LeftButton:
            d = e.position() - self.prev
            self.prev = e.position()
            self.az = (self.az - d.x() * 0.5) % 360
            self.el = max(2.0, min(89.0, self.el + d.y() * 0.4))
            self.update()

    def mouseReleaseEvent(self, e):
        self.prev = None
        self.setCursor(Qt.OpenHandCursor)

    def mouseDoubleClickEvent(self, e):
        self.reset_camera()
        self.home_requested.emit()

    def wheelEvent(self, e):
        self.zoom = max(0.65, min(2.8, self.zoom * 1.12 ** (e.angleDelta().y() / 120)))
        self.update()

    def _grid(self, p, w, h, cam, o, k):
        # The sheet stays fixed. The brush may rise from it, but no XY is inferred.
        dx, dy = cam[:2, 0] * k, cam[:2, 1] * k
        for i in range(-20, 21):
            c = QColor("#59738c")
            c.setAlpha(int((21 if i % 5 else 33) * max(0.0, 1 - (i / 23) ** 2)))
            for u, v in ((dx, dy), (dy, dx)):
                line(p, o + i * 20 * u - 400 * v, o + i * 20 * u + 400 * v, c, 0.85)
        circle = _DISC @ cam[:2].T
        for r in (25, 50, 76, 101):
            stroke(p, o + circle * (r * k), "#38588091" if r != 50 else "#58668298", 1.0)
        for i in range(72):
            u = math.cos(i * math.pi / 36) * dx + math.sin(i * math.pi / 36) * dy
            line(p, o + u * 76, o + u * (80 if i % 6 == 0 else 77.5), "#6667899b", 1.0)
        fade = QLinearGradient(0, h * 0.20, 0, h * 0.8)
        for r, c in ((0, "#ff111b28"), (0.38, "#c4111b28"), (1, "#00111b28")):
            fade.setColorAt(r, QColor(c))
        p.fillRect(QRectF(0, 0, w, h), fade)
        glow(p, o, 137 * k, "#309b9e", 29, 0.56)

    def _macro(self, p, cx, cy, r, cam, tip, tail, root, spin, depth):
        # Constant magnification in local root coordinates, with an extended
        # ferrule and a contact plane. Never enlarge the finished 2-D image.
        center = np.array([cx, cy])
        p.save()
        p.setPen(QPen(QColor("#3b5266"), 1.35))
        p.setBrush(QColor("#101b26"))
        p.drawEllipse(QPointF(cx, cy), r, r)
        path = QPainterPath()
        path.addEllipse(QPointF(cx, cy), r - 1, r - 1)
        p.setClipPath(path, Qt.IntersectClip)
        glow(p, (cx, cy + 10), r, "#638499", 50)
        k = r / 21.8
        tip_local = tip - (root @ cam.T)
        pos = center - 0.36 * k * tip_local[-1, :, :2].mean(0)
        gap = 0 if self.contact.down else self.air_gap
        end = pos + tip_local[-1, :, :2].mean(0) * k
        if self.el < 72:
            floor_y = end[1] + gap * k * math.cos(math.radians(self.el))
            p.fillRect(QRectF(cx - r, floor_y, 2 * r, r), QColor("#a2263b48"))
            line(p, (cx - r, floor_y), (cx + r, floor_y), "#7e66969c", 1.0)
            glow(p, (end[0], floor_y), 0.54 * r, "#3ce3be" if self.contact.down else "#0c1016", 95, 0.14)
        if depth < 0:
            tuft(p, tip_local, pos, k, True)
        shaft(p, pos + ((tail - root) @ cam.T)[:2] * k, pos, depth, k, spin, False)
        if depth >= 0:
            tuft(p, tip_local, pos, k, True)
        p.restore()
        for i in range(64):
            phi = math.pi * i / 32
            d = np.array([math.cos(phi), math.sin(phi)])
            line(
                p,
                center + (r + 3) * d,
                center + (r + (9 if i % 8 == 0 else 5)) * d,
                "#608695" if i % 8 == 0 else "#374958",
                1.05,
            )
        text(
            p,
            cx - r - 12,
            cy + r + 12,
            r * 2 + 24,
            23,
            "笔锋特写" if self.valid_nib else "等待笔头归零",
            12,
            DIM,
            False,
            CENTER,
        )

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        frame = QRectF(0.5, 0.5, w - 1, h - 1)
        clip = QPainterPath()
        clip.addRoundedRect(frame, 14, 14)
        p.setClipPath(clip)
        cam = camera_axes(self.az, self.el)
        k = min(w * 0.66 / 232, (h - 73) / 207) * self.zoom
        top_factor = np.clip((self.el - 35) / 48, 0.0, 1.0)
        o = np.array([w * 0.392, h * (0.805 - 0.30 * top_factor)])
        dpr = self.devicePixelRatioF()
        key = (w, h, self.az, self.el, self.zoom, dpr)
        if self.background_key != key:
            self.background = QImage(round(w * dpr), round(h * dpr), QImage.Format_RGB32)
            self.background.setDevicePixelRatio(dpr)
            self.background.fill(QColor("#111b28"))
            bp = QPainter(self.background)
            bp.setRenderHint(QPainter.Antialiasing)
            self._grid(bp, w, h, cam, o, k)
            glow(bp, (w * 0.51, h * 0.4), min(w * 0.48, h * 0.68), "#436b83", 49)
            bp.end()
            self.background_key = key
        p.drawImage(QPointF(0, 0), self.background)
        if self.active:
            self._render(p, w, h, cam, o, k)
        else:
            text(p, 0, h * 0.46, w, 32, self.waiting, 16, DIM, False, CENTER)
        glyph(p, "cube", 20, 19, 21)
        text(p, 50, 14, 100, 30, "毛笔姿态", 16, FG, True)
        if self.active:
            status = ("落笔" if self.contact.down else "悬空") if self.valid_nib else "未归零"
            color = MINT if self.valid_nib and self.contact.down else DIM
            box(p, QRectF(130, 17, 67, 24), "#193833" if color == MINT else "#263342", 12)
            dot(p, 143, 29, color, 3)
            text(p, 152, 16, 42, 25, status, 12, color, True)
        # Miniature triad follows the orbit camera.
        center = np.array([57.0, h - 48])
        for axis in np.argsort(cam[2]):
            d = cam[:2, axis]
            line(p, center, center + d * 24, AXES[axis], 1.8)
            dot(p, *(center + d * 24), AXES[axis], 2.5)
            x, y = center + 35 * d
            text(p, x - 9, y - 9, 18, 18, "XYZ"[axis], 11, AXES[axis], True, CENTER, True)
        dot(p, *center, FG, 2.4)
        text(
            p,
            w * 0.19,
            h - 34,
            w * 0.58,
            20,
            "拖动旋转    ·    滚轮缩放    ·    双击复位",
            11,
            FAINT,
            False,
            CENTER,
        )
        p.setPen(QPen(QColor(STROKE), 1))
        p.setBrush(Qt.NoBrush)
        p.drawPath(clip)
        p.end()

    def _render(self, p, w, h, cam, o, k):
        from .core import matrix_angles

        pose = self.pose
        down = self.contact.down
        shift, mesh = brush_on_paper(pose, self.bend, self.paper_bend, self.full_scale, self.contact)
        if not down and self.air_gap < 6.0:
            # The demo knows stroke timing. USB mode uses the original fixed hover.
            offset = (self.air_gap - 6.0) * (1 if pose[2, 1] <= 0 else -1)
            shift[2] += offset
            mesh[:, :, 2] += offset
        tail = shift - PAPER_CENTER - 115 * pose[:, 1]
        root = shift - PAPER_CENTER + TIP_ROOT * pose[:, 1]
        tip = (mesh - PAPER_CENTER) @ cam.T
        depth = float(cam[2] @ pose[:, 1])
        spin = math.atan2(pose[0, 2], pose[0, 0])
        # Keep the tip anchored during near-vertical poses and allow free zoom.
        if self.zoom <= 1.01:
            u, v = tail @ cam[:2].T
            k = min(
                k,
                (o[1] - 54) / max(1.0, -v),
                (h - 48 - o[1]) / max(1.0, v),
                (o[0] - w * 0.18) / max(1.0, -u),
                (w * 0.88 - o[0]) / max(1.0, u),
            )
        a = o + tail @ cam[:2].T * k
        b = o + root @ cam[:2].T * k
        end = o + tip[-1, :, :2].mean(0) * k
        pt = mesh[-1].mean(0) - PAPER_CENTER
        floor = o + cam[:2, :2] @ pt[:2] * k
        # Soft directional shadow, projected onto the paper.
        sh = o + cam[:2, :2] @ (tail[:2] + np.array([-0.5, 0.21]) * tail[2]) * k
        for width, alpha in [(18, 20), (12, 21), (7, 24)]:
            c = QColor("#020609")
            c.setAlpha(alpha)
            line(p, floor, floor + 0.64 * (sh - floor), c, k * width)
        glow(p, floor, 23 * k, "#02070c", 169, 0.38)
        if self.valid_nib and down:
            glow(p, floor, (16 + 14 * self.contact.pressure) * k, MINT, 124, 0.32)
            ring = _DISC @ cam[:2].T
            stroke(p, floor + ring * ((6 + 8 * self.contact.pressure) * k), "#c259e2c3", 1.35)
            stroke(p, floor + ring * ((10 + 10 * self.contact.pressure) * k), "#5459e2c3", 1.0)
        # Gravity line and tilted pen share a physical axis reference.
        vert = cam[:2, 2]
        if self.el < 74:
            line(p, b, b + vert * min(134, 88 * k), "#6b80a6b6", 1.0, Qt.DashLine)
            if np.linalg.norm(a - b) > 45:
                theta = math.atan2(*(a - b)[::-1])
                arc = np.linspace(
                    -math.pi / 2, theta if theta < math.pi / 2 else theta - 2 * math.pi, 36
                )
                stroke(
                    p, b + np.stack([np.cos(arc), np.sin(arc)], 1) * min(69, 42 * k), "#9a53c8bc", 1.7
                )
        r = min(h * 0.176, w * 0.113)
        cx, cy = w - r - 36, h - r - 56
        if w > 580 and end[0] < cx - r - 24:
            q = (end[0] + max(14.0, k * 13), end[1] + 2)
            xmid = cx - r - 28
            stroke(p, [q, (xmid - abs(cy - q[1]), q[1]), (xmid, cy), (cx - r - 6, cy)], "#857697a9", 1.0)
            dot(p, *q, MINT if down else DIM, 2.25)
        if depth < 0:
            tuft(p, tip, o, k, False)
        shaft(p, a, b, depth, k, spin)
        if depth >= 0:
            tuft(p, tip, o, k, False)
        if w > 520:
            self._macro(p, cx, cy, r, cam, tip, tail, root, spin, depth)
        tilt = math.degrees(math.acos(float(np.clip(-pose[2, 1], -1, 1))))
        compact = w < 675 or h < 422
        x = 20
        y = 62 if compact else 78
        text(p, x, y, 120, 20, "笔杆倾角", 12, DIM)
        text(p, x - 2, y + 18, 150, 49, f"{tilt:.1f}°", 31 if compact else 39, FG, True, LEFT, True)
        for i, (title, value) in enumerate(zip(("Roll", "Pitch", "Yaw"), matrix_angles(pose))):
            yy = y + 75 + i * (23 if compact else 27)
            text(p, x, yy, 46, 22, title, 13, DIM, False, LEFT, True)
            text(p, x + 42, yy, 62, 22, f"{value:+.1f}°", 14, FG, True, RIGHT, True)
