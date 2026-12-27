"""Small QPainter instruments: no OpenGL driver is required."""
from functools import lru_cache
import math
import numpy as np
from brushbot.simulation.tactile.antenna_model import bent_centerline
from PySide6.QtCore import Qt, QLineF, QPointF, QRectF
from PySide6.QtGui import QColor, QFont, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QWidget
from pyqtgraph.functions import ndarray_from_qpolygonf

from .paper import PAPER_AXES, PAPER_CENTER, PAPER_HALF, PAPER_NORMAL, PaperContact, compass_to_paper

BG = '#111e30'
MUTED = '#91a5bd'
CYAN = '#46dfcb'
AXES = ['#46dfcb', '#a799ff', '#ffbe70']


class OrbitView(QWidget):
    def __init__(self):
        super().__init__()
        self.setAttribute(Qt.WA_OpaquePaintEvent)
        self.oblique = False
        self.camera = np.eye(3)
        self.drag_pos = None
        self.setCursor(Qt.OpenHandCursor)
        self.setToolTip('按住左键拖动，或用触控板滚动，可 360° 环绕查看')

    def reset_view(self, oblique=False):
        self.oblique = oblique
        self.camera = np.eye(3)
        self.update()

    def orbit(self, dx, dy):
        yaw, pitch = np.radians([dx*.6, dy*.6])
        c,s = math.cos(yaw), math.sin(yaw)
        horizontal = np.array([[c,0,s],[0,1,0],[-s,0,c]])
        c,s = math.cos(pitch), math.sin(pitch)
        vertical = np.array([[1,0,0],[0,c,-s],[0,s,c]])
        self.camera = vertical @ horizontal @ self.camera
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_pos = event.position()
            self.setCursor(Qt.ClosedHandCursor)
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.drag_pos is not None and event.buttons() & Qt.LeftButton:
            delta = event.position()-self.drag_pos
            self.drag_pos = event.position()
            self.orbit(delta.x(), delta.y())
            event.accept()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_pos = None
            self.setCursor(Qt.OpenHandCursor)
            event.accept()
        else:
            super().mouseReleaseEvent(event)

    def wheelEvent(self, event):
        delta = event.pixelDelta()
        if delta.isNull():
            delta = event.angleDelta() / 4
        self.orbit(delta.x(), delta.y())
        event.accept()


class DirectionDial(OrbitView):
    def __init__(self):
        super().__init__()
        self.setMinimumSize(250, 100)
        self.vector = np.zeros(2)
        self.usb_heading = None
        self.full_scale = 150.
        self.active = False

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(BG))
        p.setRenderHint(QPainter.Antialiasing)
        cx, cy = self.width()/2, self.height()/2
        radius = min(cx-40, cy-28)
        p.setFont(QFont('Arial', 10))
        origin = np.array([cx,cy])
        vector = self.vector if self.active else np.zeros(2)
        fraction = min(1., np.linalg.norm(vector) / self.full_scale)
        local_tip = brush_tip_rings(vector, self.full_scale) - [0,TIP_ROOT,0]
        apex = TIP_FRONT_VIEW @ local_tip[-1].mean(axis=0)
        reach = np.linalg.norm(apex[:2])
        scale = radius*fraction/reach if reach > 1e-7 else 2*radius/(TIP_LENGTH*MAX_BEND)
        # The nib is viewed end-on. Mirror the paper's horizontal coordinate
        # after brush yaw and before the independent mouse-orbit camera.
        paper_to_dial = self.camera @ np.diag([-1., 1., 1.])
        front = paper_to_dial @ TIP_FRONT_VIEW
        extent = np.max(np.abs((local_tip @ front.T)[:,:,:2])*scale)
        zoom = min(1., radius/max(extent,1.))
        screen = np.array([zoom,-zoom])
        # Raw magnetic angles, the USB mark and the tuft share the same view.
        turn = math.radians(self.usb_heading - 270.) if self.usb_heading is not None else 0.
        c, s = math.cos(turn), math.sin(turn)
        sensor_axes = np.array([[-c, -s], [-s, c]])
        projected_axes = paper_to_dial[:2, :2] @ sensor_axes

        def on_ring(x, y, padding=0.):
            pos = projected_axes @ [x, y]
            return QPointF(*(origin + screen * (radius + padding) * pos))

        ring = (DIAL_RING @ paper_to_dial.T)[:,:2] * (radius*screen)
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor('#2b4058'),1))
        outline = QPolygonF()
        outline.resize(len(ring))
        outline_xy = ndarray_from_qpolygonf(outline)
        for f in (.33,.67,1):
            outline_xy[:] = origin + f*ring
            p.drawPolygon(outline)
        p.setPen(QPen(QColor('#314960'),1,Qt.DashLine))
        p.drawLine(on_ring(-1,0),on_ring(1,0))
        p.drawLine(on_ring(0,-1),on_ring(0,1))
        p.setPen(QColor(MUTED))
        for x,y,deg in [(1,0,0),(0,1,90),(-1,0,180),(0,-1,270)]:
            point = on_ring(x, y, padding=15.)
            p.drawText(QRectF(point.x()-18,point.y()-10,36,20),Qt.AlignCenter,f'{deg}°')
        if self.usb_heading is not None:
            p.setPen(QPen(QColor('#ffbe70'), 3))
            p.drawLine(on_ring(0, -.87), on_ring(0, -1))
        colors = TIP_COLORS if self.active else ['#607080']*len(TIP_COLORS)
        draw_surface(p,[local_tip],[colors],front,scale*zoom,origin)
        end = QPointF(*(origin + (paper_to_dial @ apex)[:2]*scale*screen))
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(CYAN if self.active else '#8999a9'))
        p.drawEllipse(end,3.5,3.5)
        p.end()


def board_projection(matrix, oblique=False):
    """Reference pose: U1 face up and USB toward the top of the screen."""
    az, el = math.radians(-28), math.radians(48)
    camera = np.array([[math.cos(az), -math.sin(az), 0],
                       [math.sin(az)*math.sin(el), math.cos(az)*math.sin(el), math.cos(el)],
                       [-math.sin(az)*math.cos(el), -math.cos(az)*math.cos(el), math.sin(el)]])
    reference = np.diag([-1., -1., 1.])
    return (camera if oblique else np.eye(3)) @ reference @ matrix


# Body +Y points from USB to tip.
# The barrel dimensions follow the 200 mm print; tip dimensions are illustrative.
TIP_ROOT = 86.
TIP_LENGTH = 28.
MAX_BEND = math.radians(72)
BEND_AXES = np.array([[0., 0., 1.], [-1., 0., 0.]])
TIP_STATIONS = np.linspace(0., 1., 13)
TIP_RADII = np.interp(TIP_STATIONS, [0,.18,.37,.60,.83,1], [4.9,5.3,5.,3.8,1.9,.12])
TIP_COLORS = ['#ede2c8']*4 + ['#d0bea0']*3 + ['#9c897a']*2 + ['#786b64']*3
# Look from the tip toward the ferrule. Match the dial's handedness on screen:
# body +Z points right, -X points up, and +Y (the tip) draws nearest.
TIP_FRONT_VIEW = np.vstack((BEND_AXES, [0., 1., 0.]))
_DIAL_PHASE = np.linspace(0, 2*math.pi, 97)
DIAL_RING = np.column_stack((np.cos(_DIAL_PHASE), np.sin(_DIAL_PHASE), np.zeros_like(_DIAL_PHASE)))
_AZ = np.linspace(0., 2*math.pi, 16, endpoint=False)
_COS, _SIN = np.cos(_AZ), np.sin(_AZ)


def brush_tip_rings(vector, full_scale):
    """Map the dial press to the observed tuft bend: +u toward +Z, +v toward -X."""
    u, v = np.asarray(vector, dtype=float) / full_scale
    bend = MAX_BEND * min(1., math.hypot(u, v))
    # The simulation uses a -Z shaft and an XY bend plane. Convert to brush XYZ.
    lateral_x, _, lateral_z = np.array([u, v]) @ BEND_AXES
    azimuth = math.degrees(math.atan2(lateral_z, lateral_x))
    pos, tan = bent_centerline(bend, L=TIP_LENGTH, N=len(TIP_STATIONS), azimuth_deg=azimuth)
    center = np.column_stack((pos[:, 0], TIP_ROOT-pos[:, 2], pos[:, 1]))
    tangent = np.column_stack((tan[:, 0], -tan[:, 2], tan[:, 1]))
    # Carry each circular section with the tangent, fixing the root to the ferrule.
    axis = np.array([math.sin(math.radians(azimuth)), 0., -math.cos(math.radians(azimuth))])
    lateral = np.cross(tangent, axis)
    angles = _AZ + math.radians(azimuth)
    offsets = -np.sin(angles)[:,None]*axis + np.cos(angles)[:,None]*lateral[:,None,:]
    return center[:,None,:] + TIP_RADII[:,None,None]*offsets


def contact_tip_rings(vector, full_scale, pressure, pose, normal):
    """Shorten the tuft along its shaft and spread its distal hairs on the sheet."""
    shaft = pose[:, 1]
    magnitude = np.linalg.norm(vector)
    lateral = compass_to_paper(vector) @ PAPER_AXES / max(magnitude, 1e-12)
    bend = MAX_BEND * min(1., magnitude / full_scale)
    reach = TIP_LENGTH * np.sinc(bend / np.pi) * (1. - .44 * pressure)
    sweep = .5 * TIP_LENGTH * bend * np.sinc(bend / (2. * np.pi))**2
    drop = max(0., 6.5 - reach * abs(shaft @ normal))
    t = TIP_STATIONS[:, None]
    u = np.minimum(t / TIP_STATIONS[-2], 1.)
    centers = (TIP_ROOT * shaft + reach * u * (2. - u) * shaft + sweep * t*t * lateral
               - drop * u*u * (3. - 2.*u) * normal)

    # Transport the round ferrule section onto the paper by the shortest
    # rotation from shaft to -normal. This also works for a purely axial load.
    ring = _COS[:, None] * pose[:, 0] + _SIN[:, None] * pose[:, 2]
    flat_ring = ring + (ring @ normal)[:, None] * (shaft - normal) / (1. - shaft @ normal)
    flat = np.clip((t - .45) / .45, 0., 1.)
    flat = (flat*flat * (3. - 2.*flat))[:, :, None]
    offsets = (1. - flat) * ring + flat * flat_ring
    radii = TIP_RADII + pressure * np.interp(TIP_STATIONS, [0., .45, .78, 1.], [0., .5, 1.8, 3.2])
    return centers[:, None, :] + radii[:, None, None] * offsets


def brush_on_paper(pose, vector, paper_vector, full_scale, contact):
    """Return the body translation and world-space nib for this sensor sample."""
    shaft = pose[:, 1]
    normal = PAPER_NORMAL if shaft @ PAPER_NORMAL <= 0 else -PAPER_NORMAL
    if contact.down:
        tip = contact_tip_rings(paper_vector, full_scale, contact.pressure, pose, normal)
    else:
        tip = brush_tip_rings(vector, full_scale) @ pose.T
    # Fix the tangential position of the ferrule. Changing the load can move
    # the tip sideways by bending it, but cannot translate the pen along the page.
    shift = PAPER_CENTER - (TIP_ROOT + TIP_LENGTH) * shaft
    heights = (tip + shift - PAPER_CENTER) @ normal
    if contact.down:
        shift -= np.mean(heights[-1]) * normal
    else:
        shift += (6. - np.min(heights)) * normal
    tip = tip + shift
    if contact.down:
        heights = (tip - PAPER_CENTER) @ normal
        tip -= np.minimum(heights, 0.)[:, :, None] * normal
    return shift, tip


def _round_sections(profile):
    return np.array([np.column_stack((r*_COS, np.full_like(_COS,y), r*_SIN)) for y,r in profile])


@lru_cache(maxsize=32)
def surface_palette(bands):
    # A face has only a finite number of integer lightness levels. Reuse
    # Qt brush/pen objects for both the surface and its longitudinal fiber.
    materials = np.repeat(np.arange(len(bands)), len(_AZ)).reshape(len(bands), -1)
    colors = list(bands)
    if '#99643c' in bands:
        materials[bands.index('#99643c'), 3] = len(colors)
        colors.append('#dfb97a')
    palette = []
    for color in colors:
        row = []
        for light in range(44, 110):
            fill = QColor(color).lighter(light)
            row.append((fill, QPen(fill, .65), QPen(fill.darker(118), .55)))
        palette.append(row)
    return materials.ravel(), palette


def draw_surface(p, rings, colors, matrix, scale, origin):
    # Compute all face coordinates and their depth order in arrays; the only
    # per-face work at the Python/Qt boundary is submitting a filled polygon.
    polygons, depths, styles, hairs = [], [], [], []
    for mesh, bands in zip(rings, colors):
        view = mesh @ matrix.T
        nxt = np.roll(view, -1, axis=1)
        faces = np.stack((view[:-1], nxt[:-1], nxt[1:], view[1:]), axis=2).reshape(-1, 4, 3)
        normals = np.cross(faces[:,1]-faces[:,0], faces[:,3]-faces[:,0])
        normals /= np.maximum(1e-9, np.linalg.norm(normals, axis=1, keepdims=True))
        normals *= np.where(normals[:,2:] < 0, -1., 1.)
        shade = np.clip((76 + 32*(normals @ [-.45,.25,.86])).astype(int), 44, 109) - 44
        materials, palette = surface_palette(tuple(bands))
        styles.extend(palette[m][k] for m, k in zip(materials, shade))
        polygons.append(faces[:,:,:2] * [scale, -scale] + origin)
        depths.append(faces[:,:,2].mean(axis=1))
        hairs.extend([mesh is rings[-1] and scale > 1.] * len(faces))
    xy = np.concatenate(polygons)
    order = np.argsort(np.concatenate(depths))
    fibers = .7*xy[:,[0,3]] + .3*xy[:,[1,2]]
    quad = QPolygonF()
    quad.resize(4)
    vertices = ndarray_from_qpolygonf(quad)
    for idx in order:
        fill, edge, fiber_pen = styles[idx]
        p.setBrush(fill)
        p.setPen(edge)
        vertices[:] = xy[idx]
        p.drawPolygon(quad)
        if hairs[idx]:
            p.setPen(fiber_pen)
            start, end = fibers[idx]
            p.drawLine(QLineF(start[0], start[1], end[0], end[1]))


class BrushView(OrbitView):
    def __init__(self):
        super().__init__()
        self.setMinimumSize(250, 100)
        self.matrix = np.eye(3)
        self.oblique = True
        self.active = False
        self.tip_active = False
        self.vector = np.zeros(2)
        self.full_scale = 400.
        self.paper = PaperContact()
        self.paper_vector = np.zeros(2)
        self.shaft = _round_sections([
            (-115,.1),(-115,5.6),(-113,6.5),(-109,6.5),(-108,6.3),
            (65,6.3),(67,6.3),(69,6.5),(81,6.1),(83,6.2),(86,5.1)])
        self.shaft_colors = ['#a8b8c3','#afbdc3','#55433a','#c99d52','#99643c',
                             '#e0b678','#503c33','#514039','#d5a85c','#392e29']
    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(BG))
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        pose = self.matrix
        camera = self.camera @ board_projection(np.eye(3), self.oblique)
        vector = self.vector if self.tip_active else (0., 0.)
        shift, tip = brush_on_paper(pose, vector, self.paper_vector, self.full_scale, self.paper)
        shaft = self.shaft @ pose.T + shift
        corners = PAPER_CENTER + (PAPER_HALF * [[-1,-1],[1,-1],[1,1],[-1,1]]) @ PAPER_AXES
        # Frame the full brush at a readable size. Use its unloaded length
        # for framing so pressing harder cannot pan or zoom the paper.
        projected = (corners @ camera.T)[:,:2]
        brush_length = TIP_ROOT + TIP_LENGTH + 115.
        scale = min(w-80., h-64.) / brush_length
        screen = np.array([scale,-scale])
        tail_offset = (camera @ (-brush_length * pose[:, 1]))[:2] * screen
        anchor = np.clip([w/2, h/2], [24,24] - np.minimum(tail_offset, 0.),
                         [w-48,h-30] - np.maximum(tail_offset, 0.))
        center = anchor - projected.mean(axis=0)*screen
        xy = projected*screen + center
        p.setBrush(QColor('#f1e7d4'))
        p.setPen(QPen(QColor('#aa9b82'), 1))
        p.drawPolygon(QPolygonF([QPointF(*pt) for pt in xy]))
        shaft_colors = self.shaft_colors if self.active else ['#536475']*len(self.shaft_colors)
        tip_colors = TIP_COLORS if self.tip_active else ['#71818c']*len(TIP_COLORS)
        draw_surface(p,[shaft,tip],[shaft_colors,tip_colors],camera,scale,center)
        tail = camera @ (pose @ [0,-108.,0]+shift)
        p.setFont(QFont('Arial',9)); p.setPen(QColor(MUTED))
        p.drawText(QPointF(*(center + tail[:2]*screen + [9,5])), 'USB')
        p.end()
