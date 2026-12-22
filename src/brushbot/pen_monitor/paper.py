"""Relative tip compression against the reference plane."""
import numpy as np

PAPER_AXES = np.array([[-1., 0., 0.], [0., 1., 0.]])
PAPER_NORMAL = -np.cross(*PAPER_AXES)
PAPER_CENTER = np.array([0., 98., 0.])
PAPER_HALF = np.array([250., 230.])
CONTACT_SETTLE = .03
STRONG_CONTACT_SETTLE = .008  # two distinct frames at 100 Hz


def compass_to_paper(vector):
    """Convert compass right/up to paper right/down."""
    return np.array([vector[0], -vector[1]])


class PaperContact:
    def __init__(self):
        self.lift()

    def lift(self):
        self.down = False
        self.pressure = 0.
        self.contact_since = None
        self.strong_since = None
        self.last_t = None

    def update(self, t, delta, sigma, full_scale, *, ambient_change=0.):
        if self.last_t is not None and not 0 < t - self.last_t <= .15:
            self.lift()
        # Axial compression can occur without a lateral bend. Use each
        # channel's unloaded noise so a noisy Z cannot hide a light XY press.
        load = np.array([np.linalg.norm(delta[:2]), abs(delta[2])]) - ambient_change
        noise = np.maximum(8., 4. * np.array([np.linalg.norm(sigma[:2]), sigma[2]]))
        if np.all(load <= (.7 if self.down else 1.) * noise):
            self.lift()
            return
        if self.contact_since is None:
            self.contact_since = t
        self.last_t = t
        if not self.down:
            if np.any(load >= 2. * noise):
                if self.strong_since is None:
                    self.strong_since = t
            else:
                self.strong_since = None
            strong = self.strong_since is not None and t - self.strong_since >= STRONG_CONTACT_SETTLE
            if not strong and t - self.contact_since < CONTACT_SETTLE:
                return
        self.down = True
        response = np.maximum(0., load - .7 * noise) / np.maximum(1., full_scale - .7 * noise)
        self.pressure = min(1., float(np.linalg.norm(response)))
