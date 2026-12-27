import pytest
import numpy as np
from Draw.trace_polyg import Grid, Line, Polygon, Rectangle, Circle, DrawingApp

#Initialisation
@pytest.fixture
def dummy_app():
    #Pour ne pas avoir à declarer un canva, un UI etc...
    class DummyCanvas:
        def create_line(self, *args, **kwargs): 
            pass
        def create_polygon(self, *args, **kwargs): 
            pass
        def create_oval(self, *args, **kwargs): 
            pass
        def bind(self, *args, **kwargs): 
            pass
        def unbind(self, *args, **kwargs): 
            pass
        def delete(self, *args, **kwargs): 
            pass
    return DrawingApp(canvas=DummyCanvas(), front_precision=10)

#Grid tests
def test_grid_coords_to_index():
    g = Grid(160, 90, 16, 9)
    assert g.coords_to_index(0, 0) == (0, 0)
    assert g.coords_to_index(160, 90) == (15, 8)
    assert g.coords_to_index(-10, -10) == (0, 0)
    assert g.coords_to_index(200, 200) == (15, 8)

def test_grid_set_pix():
    g = Grid(160, 90, 16, 9)
    g.set_pix(18)
    assert g.ny == 18
    assert g.nx == int(18*16/9)
    assert g.dx == g.canvas_width / g.nx
    assert g.dy == g.canvas_height / g.ny

#Shape tests
def test_line_frontier(dummy_app):
    line = Line([0, 0, 10, 0], dummy_app)
    assert len(line.frontier) == dummy_app.precision + 1
    assert np.allclose(line.frontier[0], [0, 0])
    assert np.allclose(line.frontier[-1], [10, 0])

def test_polygon_frontier(dummy_app):
    poly = Polygon([[0,0],[10,0],[10,10]], dummy_app)
    assert len(poly.frontier) == 3 * dummy_app.precision
    assert np.allclose(poly.frontier[0], [0,0])

def test_rectangle_frontier(dummy_app):
    rect = Rectangle([[0,0],[10,0],[5,5]], dummy_app)
    assert len(rect.frontier) == 4 * dummy_app.precision
    assert np.allclose(rect.frontier[0], rect.pos_arg[0])


# Test Drawing app
def test_add_line(dummy_app):
    dummy_app.mode = "line"
    dummy_app.last_point = (0, 0)
    class Event: x, y = 10, 0
    dummy_app.draw_line(Event())
    assert len(dummy_app.shapes) == 1
    assert isinstance(dummy_app.shapes[0], Line)
    assert len(dummy_app.shapes[0].frontier) == dummy_app.precision + 1

def test_add_polygon(dummy_app):
    dummy_app.mode = "polygon"
    dummy_app.points = [(0,0), (10,0), (10,10)]
    dummy_app.polygon()
    assert len(dummy_app.shapes) == 1
    poly = dummy_app.shapes[0]
    assert isinstance(poly, Polygon)
    assert len(poly.frontier) == 3 * dummy_app.precision

def test_add_rectangle(dummy_app):
    dummy_app.mode = "rectangle"
    dummy_app.points = [(0,0), (10,0), (5,5)]
    dummy_app.shapes.append(Rectangle(dummy_app.points, dummy_app))
    rect = dummy_app.shapes[0]
    assert isinstance(rect, Rectangle)
    assert len(rect.frontier) == 4 * dummy_app.precision

def test_add_circle(dummy_app):
    dummy_app.mode = "circle"
    dummy_app.points = [(0,0),(10,0)]
    dummy_app.shapes.append(Circle(dummy_app.points, dummy_app))
    circle = dummy_app.shapes[0]
    assert isinstance(circle, Circle)
    assert len(circle.frontier) == dummy_app.precision

def test_get_frontiers(dummy_app):
    dummy_app.shapes.append(Line([0,0,10,0], dummy_app))
    dummy_app.shapes.append(Line([0,0,0,10], dummy_app))
    frontiers = dummy_app.get_frontiers()
    assert len(frontiers) == 2 * (dummy_app.precision + 1)

def test_reset(dummy_app):
    dummy_app.shapes.append(Line([0,0,10,0], dummy_app))
    dummy_app.points.append((0,0))
    dummy_app.linepoints.append((1,1))
    dummy_app.reset()
    assert dummy_app.shapes == []
    assert dummy_app.points == []
    assert dummy_app.linepoints == []
