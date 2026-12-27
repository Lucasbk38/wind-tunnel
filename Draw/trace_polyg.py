import tkinter as tk
from math import sqrt
import numpy as np
from abc import ABC,abstractmethod

# ----------- GRID ----------------------
class Grid:
    def __init__(self, canvas_width, canvas_height, n_pixels_x, n_pixels_y):
        self.canvas_width = canvas_width
        self.canvas_height = canvas_height
        self.nx = n_pixels_x
        self.ny = n_pixels_y
        self.dx = canvas_width / n_pixels_x
        self.dy = canvas_height / n_pixels_y
        self.xmin = 0
        self.ymin = 0
    def set_pix(self,n_pixels_y):
        self.nx = int(n_pixels_y*16/9)
        self.ny = n_pixels_y
        self.dx = self.canvas_width / self.nx
        self.dy =self.canvas_height / n_pixels_y
        
    
    def coords_to_index(self, x, y):
        i = int((x - self.xmin) / self.dx)
        j = int((y - self.ymin) / self.dy)
        i = max(0, min(self.nx - 1, i))
        j = max(0, min(self.ny - 1, j))
        return (i, j)


# ----------- SHAPES ----------------------

class Shape(ABC):
    def __init__(self, figtype, pos_arg, app):
        self.figtype = figtype
        self.pos_arg = pos_arg
        self.app = app
        self.frontier = []
    
    def to_pixels(self, grid):
        pixels = set()
        frontier = self.frontier

        for (xA, yA), (xB, yB) in zip(frontier[:-1], frontier[1:]):
            pix = grid.segment_to_pixels(xA, yA, xB, yB)
            pixels.update(pix)

        return pixels

    @abstractmethod
    def calc_frontier(self, npoints):
        pass
    
    @abstractmethod
    def draw(self):
        pass
    
    @abstractmethod
    def calc_pos_arg(self):
        pass

class Line(Shape):
    def __init__(self, pos_arg, app):
        super().__init__("line", pos_arg, app)
        self.app.points = []
        self.calc_frontier((self.app.precision))
    
    def calc_pos_arg(self):
        self.pos_arg = self.pos_arg
        
    def calc_frontier(self, npoints):
        p1 = np.array([self.pos_arg[0],self.pos_arg[1]])
        p2 = np.array([self.pos_arg[2],self.pos_arg[3]])
        vec = (p2 - p1)/npoints
        for k in range(npoints+1):
            self.frontier.append(p1 + vec*k)
        
    def draw(self):
        self.app.canvas.create_line(self.pos_arg, width = 2)

class Polygon(Shape):
    def __init__(self, pos_arg, app):
        super().__init__("polygon", pos_arg, app)
        self.app.points = []
        self.calc_frontier(self.app.precision)

    def calc_frontier(self, npoints):
        sommets = [np.array([p[0], p[1]]) for p in self.pos_arg]
        vecs = [(sommets[i+1] - sommets[i]) / npoints for i in range(len(sommets)-1)]
        vecs.append((sommets[0] - sommets[-1]) / npoints)
        for i in range(len(sommets)):
            for k in range(npoints):
                self.frontier.append(sommets[i] + vecs[i] * k)

    def calc_pos_arg(self):
        self.pos_arg = self.pos_arg

    def draw(self):
        self.app.canvas.create_polygon(self.pos_arg, outline="black", fill="black")


class Rectangle(Shape):
    def __init__(self, pos_arg, app):
        super().__init__("rectangle", pos_arg, app)
        self.calc_pos_arg()
        self.calc_frontier(self.app.precision)

    def calc_frontier(self, npoints):
        sommets = [np.array([p[0], p[1]]) for p in self.pos_arg]
        vecs = [(sommets[i+1] - sommets[i]) / npoints for i in range(len(sommets)-1)]
        vecs.append((sommets[0] - sommets[-1]) / npoints)
        for i in range(len(sommets)):
            for k in range(npoints):
                self.frontier.append(sommets[i] + vecs[i] * k)

    def calc_pos_arg(self):
        x0, y0 = self.pos_arg[0]
        x1, y1 = self.pos_arg[1]
        xp, yp = self.pos_arg[2]
        vect1 = np.array([x1-x0, y1-y0])
        vectp = np.array([xp-x0, yp-y0])
        scal = np.dot(vectp, vect1) / np.dot(vect1, vect1)
        proj = np.array([x0, y0]) + scal * vect1
        vecorth = np.array([xp, yp]) - proj
        x2, y2 = np.array([x1, y1]) + vecorth
        x3, y3 = np.array([x0, y0]) + vecorth
        self.app.points = []
        self.pos_arg = [(x0,y0),(x1,y1),(x2,y2),(x3,y3)]

    def draw(self):
        self.app.canvas.create_polygon(self.pos_arg, outline="black", fill="black")


class Circle(Shape):
    def __init__(self, pos_arg, app):
        super().__init__("circle", pos_arg, app)
        self.calc_pos_arg()
        self.calc_frontier(self.app.precision)

    def calc_frontier(self, npoints):
        r = abs(self.pos_arg[0][0] - self.pos_arg[1][0]) / 2
        cx, cy = self.pos_arg[0][0] + r, self.pos_arg[0][1] + r
        delta = (2 * np.pi) / npoints

        for k in range(npoints):
            point = (cx + r*np.cos(delta*k), cy + r*np.sin(delta*k))
            self.frontier.append(point)

    def calc_pos_arg(self):
        dist = np.hypot(self.pos_arg[0][0] - self.pos_arg[1][0], self.pos_arg[0][1] - self.pos_arg[1][1])
        x0 = self.pos_arg[0][0] - dist
        y0 = self.pos_arg[0][1] - dist
        x1 = self.pos_arg[0][0] + dist
        y1 = self.pos_arg[0][1] + dist
        self.app.points = []
        self.pos_arg = [(x0,y0),(x1,y1)]

    def draw(self):
        self.app.canvas.create_oval(self.pos_arg, outline="black", fill="black")


# --------------- DRAWING APP ---------------------

class DrawingApp:
    """ Version minimalement modifiée pour fonctionner dans l'UI. """

    def __init__(self, root=None, front_precision=1000, canvas=None):
        self.precision = front_precision
        self.root = root
        self.canvas = canvas

        self.mode = "line"
        self.shapes = []
        self.polygonlist = []
        self.circlelist = []
        self.rectlist = []
        self.linepoints = []
        self.points = [] 
        self.last_point = None
        if self.canvas is not None:
            self.bind_events()

    def bind_events(self):
        self.canvas.bind("<Button-1>", self.start_draw)
        self.canvas.bind("<B1-Motion>", self.draw_line)

    def change_mode(self, mode, create_polyg):
        self.create_polyg=create_polyg
        self.mode = mode
        if mode != "polygon":
            create_polyg.grid_remove()
        else:
            create_polyg.grid()
        self.points = []
        self.linepoints = []
        self.clear_graph()
        self.show()
        if mode == "line":
            self.canvas.bind("<B1-Motion>", self.draw_line)
        else:
            self.canvas.unbind("<B1-Motion>")

    def draw_last_point(self):
        x, y = self.points[-1]
        self.canvas.create_oval(x-5, y-5, x+5, y+5, tags="helper")

    def draw_line(self, event):
        if self.last_point is None:
            return
        new_point = (event.x, event.y)
        self.linepoints.append(new_point)
        self.shapes.append(Line([self.last_point[0], self.last_point[1],new_point[0], new_point[1]],self))
        self.shapes[-1].draw()
        self.last_point = new_point

    def start_draw(self, event):
        self.last_point = (event.x, event.y)

        if self.mode == "circle":
            #self.create_polyg.grid_remove()
            self.points.append(self.last_point)
            self.draw_last_point()
            if len(self.points) == 2:
                self.shapes.append(Circle(self.points, self))
                self.clear_graph()
                self.show()

        elif self.mode == "rectangle":
            #self.create_polyg.grid_remove()
            self.points.append(self.last_point)
            self.draw_last_point()
            if len(self.points) == 3:
                self.shapes.append(Rectangle(self.points, self))
                self.clear_graph()
                self.show()

        elif self.mode == "polygon":
            #self.create_polyg.grid()
            self.points.append(self.last_point)
            self.draw_last_point()

        else:
            #self.create_polyg.grid_remove()
            self.linepoints.append(self.last_point)

    def reset(self):
        self.canvas.delete("all")
        self.points = []
        self.linepoints = []
        self.shapes = []

    def clear_graph(self):
        self.canvas.delete("helper")

    def show(self):
        for sha in self.shapes:
            sha.draw()
        # for i in range(len(self.linepoints)-1):
        #     self.canvas.create_line(self.linepoints[i][0], self.linepoints[i][1],
        #                             self.linepoints[i+1][0], self.linepoints[i+1][1], width=2)

    def polygon(self):
        if len(self.points) >= 3:
            #self.create_polyg.grid()
            self.shapes.append(Polygon(self.points, self))
            self.clear_graph()
            self.show()
    def showfront(self):
        print(self.get_frontiers())
    def get_frontiers(self):
        frontlist = []
        for sha in self.shapes :
            frontlist.append(sha.frontier)
        return [x for xs in frontlist for x in xs]

if __name__ == '__main__':
    root = tk.Tk()
    canvas = tk.Canvas(root)
    app = DrawingApp(root,canvas=canvas)
    root.mainloop()