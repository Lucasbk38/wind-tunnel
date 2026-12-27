import pytest
from unittest.mock import Mock
from .UI import UI, NACA4Airfoil_UI, Waterdrop_UI
import tkinter

def test_ui_update_sets_current_drawing(monkeypatch):
    root = tkinter.Tk()
    ui = UI(root)
    
    called = {}
    def dummy_draw():
        called['ok'] = True
    
    ui.set_current_drawing(dummy_draw, [])
    ui.run()
    
    assert called.get('ok', False)

def test_airfoil_code():
    airfoil = NACA4Airfoil_UI()
    
    # Simuler des sliders avec des Mock
    class DummyScale:
        def __init__(self, value):
            self._value = value
            
        def get(self):
            return self._value
    
    airfoil.cambrure = DummyScale(2) # pyright: ignore[reportAttributeAccessIssue]
    airfoil.pos_cambrure = DummyScale(4) # pyright: ignore[reportAttributeAccessIssue]
    airfoil.epaisseur = DummyScale(1) # pyright: ignore[reportAttributeAccessIssue]
    
    assert airfoil.code() == "241"  # code attendu

def test_airfoil_draw_does_not_fail():
    airfoil = NACA4Airfoil_UI()
    
    # Slider simulés
    class DummyScale:
        def __init__(self, value):
            self._value = value
        def get(self):
            return self._value
    
    airfoil.cambrure = DummyScale(2) # pyright: ignore[reportAttributeAccessIssue]
    airfoil.pos_cambrure = DummyScale(4) # pyright: ignore[reportAttributeAccessIssue]
    airfoil.epaisseur = DummyScale(1) # pyright: ignore[reportAttributeAccessIssue]
    root=tkinter.Tk()
    # Canvas simulé
    canvas = Mock()
    canvas.winfo_width.return_value = 600
    canvas.winfo_height.return_value = 400
    canvas.update_idletasks = Mock()
    
    # draw ne doit pas lever d'exception
    airfoil.draw(canvas,UI(root))

def testwater_drop_draw_does_not_fail():
    water_drop = Waterdrop_UI()
    
    # Slider simulés
    class DummyScale:
        def __init__(self, value):
            self._value = value
        def get(self):
            return self._value
    
    water_drop.slendering = DummyScale(0.1) # pyright: ignore[reportAttributeAccessIssue]
    water_drop.water_drop_width = DummyScale(0.1) # pyright: ignore[reportAttributeAccessIssue]
    water_drop.arrondi_bas=DummyScale(0.1) # pyright: ignore[reportAttributeAccessIssue]
    root=tkinter.Tk()
    # Canvas simulé
    canvas = Mock()
    canvas.winfo_width.return_value = 600
    canvas.winfo_height.return_value = 400
    canvas.update_idletasks = Mock()
    
    # draw ne doit pas lever d'exception
    water_drop.draw(canvas,UI(root))