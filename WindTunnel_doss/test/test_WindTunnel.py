import pytest
from WindTunnel_doss.WindTunnel import WindTunnel

class DummyCanvas:
    def create_line(self, *args, **kwargs):
        return 1
    def create_image(self, *args, **kwargs):
        return 1
    def tag_raise(self, *args, **kwargs):
        pass
    def coords(self, *args, **kwargs):
        pass

class DummyVar:
    def __init__(self, val):
        self._val = val

    def get(self):
        return self._val

    def set(self, val):
        self._val = val

@pytest.fixture
def dummy_wt():
    canvas = DummyCanvas()
    bool_smoke = DummyVar(True)
    bool_div = DummyVar(False)
    bool_white_arrow = DummyVar(True)
    bool_blue_arrow = DummyVar(True)
    bool_running = DummyVar(True)
    initialSpeed = DummyVar(5)
    
    wt = WindTunnel(
        canvas=canvas, # pyright: ignore[reportArgumentType]
        w=4, h=3, cellSize=10, speedScale=1.0, # pyright: ignore[reportArgumentType]
        bool_smoke=bool_smoke, # pyright: ignore[reportArgumentType]
        bool_div=bool_div, # pyright: ignore[reportArgumentType]
        bool_white_arrow=bool_white_arrow, # pyright: ignore[reportArgumentType]
        bool_blue_arrow=bool_blue_arrow, # pyright: ignore[reportArgumentType]
        bool_running=bool_running, # pyright: ignore[reportArgumentType]
        initialSpeed=initialSpeed # pyright: ignore[reportArgumentType]
    )
    return wt

def test_arrow_creation(dummy_wt):
    assert len(dummy_wt.arrows) == (dummy_wt.w + 1) * dummy_wt.h + dummy_wt.w * (dummy_wt.h + 1)
    assert len(dummy_wt.blue_arrows) == (dummy_wt.w + 1) * (dummy_wt.h + 1)

def test_render_arrows(dummy_wt):
    dummy_wt.renderArrows(realValues=False)
    dummy_wt.renderBlueArrows(realValues=False)

def test_update_methods(dummy_wt):
    dummy_wt.updatePressures()
    dummy_wt.updateSpeeds()
    dummy_wt.advectSpeeds()
    dummy_wt.updateBlue()
    dummy_wt.updateDivergence()
    dummy_wt.advectSmoke()

def test_render_methods(dummy_wt):
    dummy_wt.renderPressures()
    dummy_wt.renderDivergence()
    dummy_wt.renderSmoke()

def test_update(dummy_wt):
    dummy_wt.update()

def test_render(dummy_wt):
    dummy_wt.render()
