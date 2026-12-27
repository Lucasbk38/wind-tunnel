import numpy as np
from tkinter import Event, Canvas

class MouseHandler:
    """
    Gere la fonction 'drag and drop' pour modifier la taille des fleches avec la souris.
    """
    def __init__(self, wt, canvas: Canvas):
        self.wt = wt
        self.canvas = canvas
        self.selected_arrow = None
        canvas.bind("<Button-1>", self.on_press)
        canvas.bind("<B1-Motion>", self.on_drag)

    def on_press(self, event: Event):
        """Selection d'une fleche au clic."""
        items = self.canvas.find_closest(event.x, event.y)
        if not items:
            return
        tags = self.canvas.gettags(items[0])
        for t in tags:
            if t.startswith("h_") or t.startswith("v_"):
                self.selected_arrow = t
                break
        else:
            self.selected_arrow = None

    def on_drag(self, event: Event):
        """
        Met a jour la taille de la fleche lorsque qu'elle est etiree avec la souris.

        Args:
            event (Event[Canvas]): coordonnees du cic
        """
        if self.selected_arrow is None:
            return
        typ, xs, ys = self.selected_arrow.split("_")
        xs = int(xs)
        ys = int(ys)

        data_bytes = self.wt.ppVelocities.src_tex().read()
        arr = np.frombuffer(data_bytes, dtype=np.float32).reshape((self.wt.h + 1, self.wt.w + 1, 2))
        ac = arr.copy()

        if typ == "h":
            start_x = xs * self.wt.cellSize
            velocity = (event.x - start_x) / self.wt.speedScale
            ac[ys, xs, 0] = velocity
        else:
            start_y = ys * self.wt.cellSize
            velocity = (event.y - start_y) / self.wt.speedScale
            ac[ys, xs, 1] = velocity

        raw = ac.astype('f4').tobytes()
        for t in self.wt.ppVelocities.textures:
            t.write(raw)

        self.wt.renderArrows()