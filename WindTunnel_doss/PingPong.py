import moderngl
import numpy as np

class PingPong:
    def __init__(self, w: int, h: int, ctx: moderngl.Context, initialMatrix, components: int):
        self.ctx = ctx
        self.w = w
        self.h = h
        self.components = components
        # create two float textures and two fbos that attach them
        self.textures = [
            ctx.texture((w, h), components=components, dtype='f4'),
            ctx.texture((w, h), components=components, dtype='f4'),
        ]
        for t in self.textures:
            t.filter = (moderngl.NEAREST, moderngl.NEAREST)
            try:
                t.repeat_x = False
                t.repeat_y = False
            except Exception:
                pass

        self.fbos = [ctx.framebuffer(color_attachments=[tex]) for tex in self.textures]

        # write initial data into both textures so both sides start consistent
        if initialMatrix is not None:
            raw = initialMatrix.astype('f4').tobytes()
            self.textures[0].write(raw)
            self.textures[1].write(raw)

        # which index is the current source (sampled by shaders)
        self.src = 0

    def src_tex(self):
        """Return the texture that contains the most up-to-date data (to be sampled)."""
        return self.textures[self.src]

    def dst_fbo(self):
        """Return the framebuffer we should render into (destination)."""
        return self.fbos[1 - self.src]

    def swap(self):
        self.src = 1 - self.src

    # convenience for reading back current source (for CPU visualization)
    def read_src(self):
        data = self.src_tex().read()
        arr = np.frombuffer(data, dtype=np.float32).reshape((self.h, self.w, self.components))
        return arr.copy()