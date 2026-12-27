import tkinter
from collections import deque
from tkinter import filedialog
from tkinter import ttk
from time import time
from typing import Optional
import os

from Draw.trace_polyg import DrawingApp, Grid
from Draw.Predefined_drawings import naca4, water_drop
from Draw.image_processing import contours_image

from WindTunnel_doss.WindTunnel import WindTunnel
from WindTunnel_doss.PingPong import *

#Class for setting and showing NACA4
class NACA4Airfoil_UI:
    def __init__(self):
        self.cambrure: Optional[tkinter.Scale] = None
        self.pos_cambrure: Optional[tkinter.Scale] = None
        self.epaisseur: Optional[tkinter.Scale] = None

    def create_controls(self, parent, on_validate, on_return):
        widgets = []

        # Centrage
        for i in range(3):
            parent.columnconfigure(i, weight=1)

        self.cambrure = tkinter.Scale(parent, label="Maximum camber",resolution=1, from_=0, to=9, orient="horizontal")
        self.cambrure.grid(row=0, column=1, pady=10)
        widgets.append(self.cambrure)

        self.pos_cambrure = tkinter.Scale(parent, label="Maximum camber point",resolution=1, from_=0, to=9, orient="horizontal",)
        self.pos_cambrure.grid(row=1, column=1, pady=10)
        widgets.append(self.pos_cambrure)

        self.epaisseur = tkinter.Scale(parent, label="Thickness", resolution=1, from_=10, to=30, orient="horizontal")
        self.epaisseur.grid(row=2, column=1, pady=10)
        widgets.append(self.epaisseur)
        
        return_button = ttk.Button(parent, text="Back", command=on_return)
        return_button.grid(row=4, column=1, pady=10)
        widgets.append(return_button)

        def validate():
            on_validate(self)

        validate_button = ttk.Button(parent, text="Create", command=validate)
        validate_button.grid(row=3, column=1, pady=10)
        widgets.append(validate_button)

        return widgets

    def code(self):
        return f"{self.cambrure.get()}{self.pos_cambrure.get()}{self.epaisseur.get()}" # pyright: ignore[reportOptionalMemberAccess]

    def draw(self, canvas, interface):
        naca4(canvas, self.code(), 1000, interface.drawing_app)

#Class for setting and showing Waterdrop
class Waterdrop_UI:
    def __init__(self):
        self.slendering = None
        self.water_drop_width = None

    def create_controls(self, parent, on_validate,on_return):
        widgets = []

        # Centrage
        for i in range(3):
            parent.columnconfigure(i, weight=1)

        self.slendering = tkinter.Scale(parent, label="Slendering",resolution=0.1, from_=0, to=1, orient="horizontal")
        self.slendering.grid(row=0, column=1, pady=10)
        widgets.append(self.slendering)

        self.water_drop_width = tkinter.Scale(parent, label="Water drop width",resolution=0.05, from_=0, to=0.5, orient="horizontal")
        self.water_drop_width.grid(row=1, column=1, pady=10)
        widgets.append(self.water_drop_width)
        
        self.arrondi_bas = tkinter.Scale(parent, label="Bottom rounding",
                                              resolution=0.5, from_=0, to=5, orient="horizontal")
        self.arrondi_bas.grid(row=2, column=1, pady=10)
        widgets.append(self.arrondi_bas)

        def validate(): 
            on_validate(self)

        validate_button = ttk.Button(parent, text="Create", command=validate)
        validate_button.grid(row=3, column=1, pady=10)
        widgets.append(validate_button)
        
        return_button = ttk.Button(parent, text="Back", command=on_return)
        return_button.grid(row=4, column=1, pady=10)
        widgets.append(return_button)

        return widgets

    def draw(self, canvas, interface):
        water_drop(canvas, resserrement_pointe=self.slendering.get(),largeur_goutte=self.water_drop_width.get(),arrondi_bas=self.arrondi_bas.get(), N=1000, drawing_app=interface.drawing_app) # pyright: ignore[reportOptionalMemberAccess]


class UI:
    """
    Interface principale avec ajout d'un onglet "Dessin libre".
    """

    def __init__(self, root, taille=450):
        self.root = root
        self.taille=taille
        self.taille_grid=tkinter.DoubleVar(value=9)
        self.initial_speed=tkinter.DoubleVar(value=5)

        # Theme
        theme_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../Themes/tkBreeze-master"))
        root.tk.call('lappend', 'auto_path', theme_path)
        self.style = ttk.Style()
        self.style.theme_use('breeze')

        # Frames
        self.frame1 = ttk.Frame(root)
        self.frame1.grid(row=0, column=0, sticky='wns', padx=5, pady=5)

        self.frame2 = ttk.Frame(root)
        self.frame2.grid(row=0, column=1, sticky='ens', padx=5, pady=5)

        # Canvas principal
        self.canvas = tkinter.Canvas(self.frame1, width=taille * 16/9, height=taille)
        self.canvas.pack()
        self.grid = Grid(taille*16/9, taille, int(self.taille_grid.get()*16/9) ,self.taille_grid.get())
        self.notebook = ttk.Notebook(self.frame2)
        self.drawing_app = DrawingApp(canvas=self.canvas, front_precision=400)

        # ---------------- PAGE ACCUEIL ----------------
        self.frame_page_1 = ttk.Frame(self.notebook)
        
        # Centrage
        for i in range(3):
            self.frame_page_1.columnconfigure(i, weight=1)

        label_valeur = ttk.Label(self.frame_page_1, text=f"Size: {self.taille_grid.get()*16/9:.0f} x {self.taille_grid.get():.0f}")
        label_valeur.grid(row=0, column=1)

        self.size = tkinter.Scale(self.frame_page_1, from_=9, to=180, resolution=9, orient="horizontal",variable=self.taille_grid)
        self.size.grid(row=1, column=1, pady=10)
        
        initialSpeedLabel = ttk.Label(self.frame_page_1, text=f"Initial speed: {int(self.initial_speed.get())}")
        initialSpeedLabel.grid(row=2, column=1)
        initialSpeed = tkinter.Scale(self.frame_page_1, from_=0, to=15, resolution=1, orient="horizontal",variable=self.initial_speed)
        initialSpeed.grid(row=3, column=1, pady=10)

        def updateSizeLabel(*_):
            label_valeur.config(text=f"Size: {self.taille_grid.get()*16/9:.0f} x {self.taille_grid.get():.0f}")

        def updateInitialSpeedLabel(*_):
            initialSpeedLabel.config(text=f"Initial speed: {int(self.initial_speed.get())}")

        self.taille_grid.trace_add("write", updateSizeLabel)
        self.initial_speed.trace_add("write", updateInitialSpeedLabel)

        self.bool_started = tkinter.BooleanVar(value=False)
        self.bool_running = tkinter.BooleanVar(value=False)
        self.bool_reset = tkinter.BooleanVar(value=False)

        #Options : choix des flèches
        self.bool_white_arrow = tkinter.BooleanVar(value=False)
        self.bool_blue_arrow = tkinter.BooleanVar(value=False)

        #Options : choix de l'affichage
        self.bool_div = tkinter.BooleanVar(value=True)
        self.bool_smoke = tkinter.BooleanVar(value=False)

        choices = ttk.Frame(self.frame_page_1)
        choices.grid(row=4, column=1, pady=10)

        choicesRendering = ttk.Frame(choices)
        choicesRendering.grid(row=1, column=1)

        ttk.Checkbutton(choicesRendering,text="Show divergence",variable=self.bool_div, command=lambda: self.bool_smoke.set(not self.bool_div.get())).pack(side="left")
        ttk.Checkbutton(choicesRendering,text="Show smoke",variable=self.bool_smoke,    command=lambda: self.bool_div.set(not self.bool_smoke.get())).pack(side="left")

        choicesArrows = ttk.Frame(choices)
        choicesArrows.grid(row=2, column=1)

        ttk.Checkbutton(choicesArrows,text="White arrows",variable=self.bool_white_arrow).pack(side="left")
        ttk.Checkbutton(choicesArrows,text="Blue arrows",variable=self.bool_blue_arrow).pack(side="left")


        self.b_start = ttk.Button(self.frame_page_1, text="Start", command=self.run)
        self.b_start.grid(row=5, column=1, pady=10)

        b_previs=ttk.Button(self.frame_page_1, text="Visualise", command=self.convert_draw)
        b_previs.grid(row=6, column=1, pady=10)
        
        b_reset=ttk.Button(self.frame_page_1, text="Reset", command=self.reset)
        b_reset.grid(row=7, column=1, pady=10)
        
        self.darkmode = tkinter.BooleanVar(value=False)
        toggle = ttk.Checkbutton(self.frame_page_1, variable=self.darkmode, command=self.switch_theme)
        toggle.grid(row=9, column=1)
        ttk.Label(self.frame_page_1, text="Dark mode").grid(row=8, column=1)        


        # -------- PAGE PREDEFINIS ----------- 
        self.frame_page_predef = ttk.Frame(self.notebook)
        self.predefine = []

        # Centrage
        for i in range(3):
            self.frame_page_predef.columnconfigure(i, weight=1)

        plane_wing = ttk.Button(self.frame_page_predef, text="Plane wing", command=self.plane_wing_page)
        plane_wing.grid(row=0, column=1, pady=10)
        self.predefine.append(plane_wing)

        water_drop_button = ttk.Button(self.frame_page_predef, text="Water drop",command=self.water_drop_page)
        water_drop_button.grid(row=1, column=1, pady=10)
        self.predefine.append(water_drop_button)

        def image():
            filename = filedialog.askopenfilename(initialdir="/",title="Select File",filetypes=(("JPEG files", "*.jpg"), ("PNG files", "*.png"), ("All files", "*.*")))
            contours_image(self, filename, self.drawing_app)

        image_button = ttk.Button(self.frame_page_predef, text="Select image",
                                  command=image)
        image_button.grid(row=2, column=1, pady=10)
        self.predefine.append(image_button)

        # ---------- PAGE DESSIN LIBRE ----------
        self.frame_page_draw = ttk.Frame(self.notebook)

        # Centrage
        for i in range(3):
            self.frame_page_draw.columnconfigure(i, weight=1)

        
        # modes (sur une ligne chacun)
        style_create_polyg = ttk.Style()
        style_create_polyg.configure("My.TButton", background="#0fa147", foreground='green')
        create_polyg=ttk.Button(self.frame_page_draw, text="Create polygon", command=self.drawing_app.polygon,style="My.TButton")
        create_polyg.grid(row=5,column=1, pady=5)
        create_polyg.grid_remove()
        ttk.Button(self.frame_page_draw, text="Line", command=lambda: self.drawing_app.change_mode("line",create_polyg )).grid(row=0,column=1, pady=5)
        ttk.Button(self.frame_page_draw, text="Polygon", command=lambda: self.drawing_app.change_mode("polygon",create_polyg)).grid(row=1,column=1, pady=5)
        ttk.Button(self.frame_page_draw, text="Rectangle", command=lambda: self.drawing_app.change_mode("rectangle",create_polyg)).grid(row=2,column=1, pady=5)
        ttk.Button(self.frame_page_draw, text="Circle", command=lambda: self.drawing_app.change_mode("circle",create_polyg)).grid(row=3,column=1, pady=5)
        ttk.Button(self.frame_page_draw, text="Reset", command=self.drawing_app.reset).grid(row=4,column=1, pady=5)

        # Ajout onglets
        self.notebook.grid(row=0, column=0)
        self.notebook.add(self.frame_page_1, text="Home")
        self.notebook.add(self.frame_page_predef, text="Predefined")
        self.notebook.add(self.frame_page_draw, text="Free drawing")

    # -------- LOGIQUE DES ONGLETs ------------

    def plane_wing_page(self):
        for widget in self.predefine:
            widget.grid_remove()

        self.airfoil = NACA4Airfoil_UI()

        def on_validate(airfoil_obj):
            self.set_current_drawing(lambda: airfoil_obj.draw(self.canvas,self), self.plane_wing_spec)
        def on_return():
            for w in self.plane_wing_spec:
                w.grid_remove()
            for w in self.predefine:
                w.grid()
            

        self.plane_wing_spec = self.airfoil.create_controls(self.frame_page_predef, on_validate, on_return)

    def water_drop_page(self):
        for widget in self.predefine:
            widget.grid_remove()

        self.water_drop = Waterdrop_UI()

        def on_validate_water_drop(water_obj):
            self.set_current_drawing(lambda: water_obj.draw(self.canvas, self), self.water_drop_spec)
        
        def on_return():
            for w in self.water_drop_spec:
                w.grid_remove()
            for w in self.predefine:
                w.grid()

        self.water_drop_spec = self.water_drop.create_controls(self.frame_page_predef, on_validate_water_drop, on_return)

    def set_current_drawing(self, drawing_func, page):
        self.current_drawing = drawing_func
        drawing_func()

        for w in page:
            w.grid_remove()
        for w in self.predefine:
            w.grid()

    def fillPixels (self, pixels: list[tuple[int, int]]):
        emptyCells = set()
        height = self.taille_grid.get()
        width = height * 16/9
        visited = set(pixels)

        q = deque([(0, 0)])

        while q:
            e = q.popleft()

            if e in visited:
                continue

            emptyCells.add(e)
            visited.add(e)
            x, y = e

            if not (0 <= x < width and 0 <= y < height):
                continue

            for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0)]:
                q.append((x + dx, y + dy))
        
        return set([ (x, y) for x in range(int(width)) for y in range(int(height)) ]) - emptyCells


    # ---------------- THEME ET UPDATE -------------------

    def run(self):
        if self.bool_started.get():
            willBeRunning = not self.bool_running.get()
            self.b_start.config(text="Pause" if willBeRunning else "Resume")
            self.bool_running.set(willBeRunning)
            return

        self.bool_started.set(True)
        self.bool_running.set(True)
        self.b_start.config(text="Pause")

        self.grid.set_pix(int(self.taille_grid.get()))
        speedFactor = 1/2
        
        w, h = int(self.taille_grid.get()*16/9), int(self.taille_grid.get())
        cellSize = int(self.taille/self.taille_grid.get())
        fps = 30

        self.canvas.delete("all")
        frontieres=self.drawing_app.get_frontiers()
        pixel_fig = self.fillPixels([self.grid.coords_to_index(x,y) for (x,y) in frontieres])

        self.wt = WindTunnel(self.canvas, w=w, h=h, cellSize=cellSize, speedScale=speedFactor * cellSize / 3, pixel_fig=pixel_fig, bool_white_arrow=self.bool_white_arrow, bool_blue_arrow=self.bool_blue_arrow, bool_div=self.bool_div, bool_smoke=self.bool_smoke, bool_running=self.bool_running, initialSpeed=self.initial_speed)
        self.wt.createMouseHandler()

        def loop():
            if self.bool_reset.get():
                self.bool_reset.set(False)
                return

            st = time()

            self.wt.update()
            self.wt.render()

            elapsed = time() - st
            print(f"Frame time: {elapsed:.4f}s")
            self.root.after(max(1, int(1000 / fps - elapsed * 1000)), loop)

        loop()
    


    def update_specific_theme(self):
        bg = ttk.Style().lookup("TFrame", "background")
        self.canvas.configure(bg=bg, highlightbackground=bg)
        self.root.configure(bg=bg)

    def switch_theme(self):
        if self.darkmode.get():
            self.style.theme_use("breeze-dark")
        else:
            self.style.theme_use("breeze")
        self.update_specific_theme()
    
    # ---------------- Button fct -------------------
    def reset(self):
        self.canvas.delete("all")
        self.drawing_app.bind_events()
        self.b_start.config(text="Start")
        self.drawing_app.show()
        
        self.bool_reset.set(True)
        self.bool_started.set(False)

    def convert_draw(self):
        self.canvas.delete("all")
        self.grid.set_pix(int(self.taille_grid.get()))
        frontieres=self.drawing_app.get_frontiers()
        pixels = self.fillPixels([self.grid.coords_to_index(x,y) for (x,y) in frontieres])
        draw_grid_pixels(self.canvas, self.grid, pixels, color='black')
        
            

#Previsualise fct (anfd debog)
def draw_grid_pixels(canvas, grid, pixels, color="black"):
    for (i, j) in pixels:
        # Convert indices grid -> coord canvas
        x0 = i * grid.dx
        y0 = j * grid.dy
        x1 = x0 + grid.dx
        y1 = y0 + grid.dy

        # Draw a filled rectangle
        canvas.create_rectangle(x0, y0, x1, y1, fill=color, outline="")

def main():
    root = tkinter.Tk()
    UI(root)
    tkinter.mainloop()


if __name__ == "__main__":
    main()