"""A manually started pair of raw USB and event files."""
from contextlib import ExitStack
from datetime import datetime
import json
from pathlib import Path
import sys


def default_recording_dir():
    if getattr(sys, 'frozen', False):
        return Path.home() / 'Documents/PenScope/recordings'
    return Path(__file__).resolve().parents[3] / 'recordings/pen_monitor'


class Recording:
    def __init__(self, directory):
        directory.mkdir(parents=True, exist_ok=True)
        self.path = directory / (datetime.now().strftime('%Y%m%d_%H%M%S_%f') + '_usb.csv')
        self.frames = 0
        with ExitStack() as files:
            self.csv = files.enter_context(self.path.open('x', buffering=1, encoding='utf-8'))
            try:
                self.events = files.enter_context(self.path.with_suffix('.jsonl').open('x', buffering=1, encoding='utf-8'))
            except OSError:
                files.close()
                self.path.unlink()
                raise
            self.files = files.pop_all()

    def sample(self, raw):
        self.csv.write(raw + '\n')
        self.frames += 1

    def event(self, kind, **data):
        payload = dict(event=kind, wall_time=datetime.now().isoformat(), **data)
        self.events.write(json.dumps(payload, ensure_ascii=False) + '\n')

    def close(self):
        self.files.close()
