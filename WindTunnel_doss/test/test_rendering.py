import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import numpy as np
import WindTunnel as wt_module
from WindTunnel import WindTunnel


def test_create_arrows_count(fake_canvas):
    w, h = 16, 9
    wt = WindTunnel(fake_canvas, cellSize=40, w=w, h=h)

    expected = (w + 1) * h + w * (h + 1)

    assert len(wt.arrows) == expected



def test_render_divergence_creates_image(fake_canvas, monkeypatch):
    class DummyPhoto:
        def __init__(self, img):
            self.img = img

        def paste (*_):
            pass

    # On remplace ImageTk.PhotoImage pour ne pas dépendre de Tk
    monkeypatch.setattr(wt_module.ImageTk, "PhotoImage", DummyPhoto)

    wt = WindTunnel(fake_canvas, cellSize=40, w=4, h=3)
    wt.renderDivergence()

    # Une image doit avoir été créée dans le canvas
    assert len(fake_canvas.images) == 1
    x, y, anchor, image = fake_canvas.images[0]
    assert anchor == "nw"
    assert isinstance(image, DummyPhoto)
