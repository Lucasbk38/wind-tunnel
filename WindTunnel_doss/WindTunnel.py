from typing import Optional
from PIL import Image, ImageTk
from tkinter import Tk, Canvas
from time import time
import numpy as np
import tkinter
import moderngl

from WindTunnel_doss.MouseHandler import MouseHandler
from WindTunnel_doss.PingPong import PingPong



class WindTunnel:
    density = 1/3200
    dt = .010

    def __init__(self, canvas: Canvas, cellSize=40, w=16, h=9, speedScale=15., pixel_fig: Optional[set] = None, bool_smoke: Optional[tkinter.BooleanVar] = None, bool_div: Optional[tkinter.BooleanVar] = None, bool_white_arrow: Optional[tkinter.BooleanVar] = None, bool_blue_arrow: Optional[tkinter.BooleanVar] = None, bool_running: Optional[tkinter.BooleanVar] = None, initialSpeed: Optional[tkinter.DoubleVar] = None):
        self.speedScale = speedScale
        self.w = w
        self.h = h
        self.cellSize = cellSize
        self.canvas = canvas
        self.k = self.dt / (self.density * self.cellSize)

        self.arrows = []
        
        self.createArrows()

        self.blue_arrows = []
        self.createBlueArrows()

        self.initialSpeed=initialSpeed
        self.bool_running=bool_running

        self.bool_div=bool_div
        self.bool_smoke=bool_smoke

        self.bool_white_arrow=bool_white_arrow
        self.bool_blue_arrow=bool_blue_arrow

        self.ctx = moderngl.create_standalone_context()

        pressures = np.zeros((h, w, 3))

        for x in range(w):
            for y in range(h):
                if 0 < y < h - 1:
                    pressures[y][x][1] = 1 - ((x,y) in pixel_fig if pixel_fig else 0)

        self.ppPressures   = PingPong(w,     h,     self.ctx, pressures,                   3)
        self.ppRendered = PingPong(w,     h,     self.ctx, np.zeros((h,     w,     3)), 3)
        self.ppVelocities  = PingPong(w + 1, h + 1, self.ctx, np.zeros((h + 1, w + 1, 2)), 2)
        self.ppBlueSpeeds  = PingPong(w + 1, h + 1, self.ctx, np.zeros((h + 1, w + 1, 3)), 3)
        self.ppSmoke       = PingPong(w,     h,     self.ctx, np.zeros((h,     w,     3)), 3)

        vertexShader = """
            #version 330
            in vec2 in_vert;
            out vec2 uv;
            void main() {
                uv = in_vert * 0.5 + 0.5;
                gl_Position = vec4(in_vert, 0.0, 1.0);
            }
        """

        self.updatePressureShader = self.ctx.program(
            vertex_shader=vertexShader,
            fragment_shader="""
                #version 330
                in vec2 uv;
                out vec4 f_color;

                uniform float k;

                uniform sampler2D pressTex;
                uniform sampler2D velTex;

                void main() {
                    ivec2 p = ivec2(gl_FragCoord.xy);

                    ivec2 velSize = textureSize(velTex, 0);
                    float vL = texelFetch(velTex, ivec2(clamp(p.x,   0, velSize.x-1), clamp(p.y,   0, velSize.y-1)), 0).x;
                    float vR = texelFetch(velTex, ivec2(clamp(p.x+1, 0, velSize.x-1), clamp(p.y,   0, velSize.y-1)), 0).x;
                    float vB = texelFetch(velTex, ivec2(clamp(p.x,   0, velSize.x-1), clamp(p.y,   0, velSize.y-1)), 0).y;
                    float vT = texelFetch(velTex, ivec2(clamp(p.x,   0, velSize.x-1), clamp(p.y+1, 0, velSize.y-1)), 0).y;

                    ivec2 posL = ivec2(max(p.x - 1, 0), p.y);
                    ivec2 posR = ivec2(min(p.x + 1, textureSize(pressTex, 0).x - 1), p.y);
                    ivec2 posB = ivec2(p.x, max(p.y - 1, 0));
                    ivec2 posT = ivec2(p.x, min(p.y + 1, textureSize(pressTex, 0).y - 1));

                    float pressCurrent = texelFetch(pressTex, p,  0).r;
                    float pressL = texelFetch(pressTex, posL, 0).r;
                    float pressR = texelFetch(pressTex, posR, 0).r;
                    float pressB = texelFetch(pressTex, posB, 0).r;
                    float pressT = texelFetch(pressTex, posT, 0).r;

                    float pressSum = (pressR + pressL + pressT + pressB);
                    float div =  (vR - vL) + (vT - vB);

                    float pressNew = (pressSum - div / k) / 4;

                    f_color = vec4(pressNew, texelFetch(pressTex, p, 0).g, 0, 1.0);
                }
            """,
        )
        self.updatePressureShader['k'] = self.k

        self.updateVelocitiesShader = self.ctx.program(
            vertex_shader=vertexShader,
            fragment_shader=f"""
                #version 330
                in vec2 uv;
                out vec4 f_color;

                uniform float k;
                uniform float initialSpeed;
                uniform sampler2D pressTex;
                uniform sampler2D velTex;

                void main() {{
                    ivec2 p = ivec2(gl_FragCoord.xy);

                    vec2 current = texelFetch(velTex, ivec2(p.x, p.y), 0).xy;

                    vec2 pRight  = texelFetch(pressTex, ivec2(min(p.x,     textureSize(pressTex,0).x - 1), p.y), 0).rg;
                    vec2 pLeft   = texelFetch(pressTex, ivec2(max(p.x - 1, 0                            ), p.y), 0).rg;
                    vec2 pTop    = texelFetch(pressTex, ivec2(p.x, min(p.y,     textureSize(pressTex,0).y - 1)), 0).rg;
                    vec2 pBottom = texelFetch(pressTex, ivec2(p.x, max(p.y - 1, 0                            )), 0).rg;

                    vec2 gradP = vec2(pRight.r - pLeft.r, pTop.r - pBottom.r);

                    vec2 newVel = current - k * gradP;

                    if (pRight.g == 0 || pLeft.g == 0)
                        newVel.x = 0;

                    if (pTop.g == 0 || pBottom.g == 0)
                        newVel.y = 0;
    
    
                    if (p.x == 0 && pRight.g != 0)
                        newVel.x = initialSpeed;

                    f_color = vec4(newVel, 0.0, 1.0);
                }}
            """,
        )
        self.updateVelocitiesShader['k'].value = self.k # pyright: ignore[reportAttributeAccessIssue]

        self.advectSpeedShader = self.ctx.program(
            vertex_shader=vertexShader,
            fragment_shader="""
                #version 330
                in vec2 uv;
                out vec4 f_color;

                uniform float dt;
                uniform sampler2D velTex;

                void main() {
                    ivec2 p = ivec2(gl_FragCoord.xy);
                    ivec2 size = textureSize(velTex, 0);

                    vec2 v = texelFetch(velTex, p, 0).xy;

                    vec2 prevPos = vec2(p) - v * dt;

                    prevPos = clamp(prevPos, vec2(0.0), vec2(size - 1));

                    ivec2 i0 = ivec2(floor(prevPos));
                    ivec2 i1 = ivec2(min(i0.x + 1, size.x - 1), min(i0.y + 1, size.y - 1));

                    vec2 f = prevPos - vec2(i0);

                    vec2 v00 = texelFetch(velTex, i0, 0).xy;
                    vec2 v10 = texelFetch(velTex, ivec2(i1.x, i0.y), 0).xy;
                    vec2 v01 = texelFetch(velTex, ivec2(i0.x, i1.y), 0).xy;
                    vec2 v11 = texelFetch(velTex, i1, 0).xy;

                    vec2 advected = mix(mix(v00, v10, f.x), mix(v01, v11, f.x), f.y);

                    f_color = vec4(advected, 0.0, 1.0);
                }

            """,
        )
        self.advectSpeedShader['dt'].value = self.dt # pyright: ignore[reportAttributeAccessIssue]

        self.divergenceShader = self.ctx.program(
            vertex_shader=vertexShader,
            fragment_shader="""
                #version 330
                in vec2 uv;
                out vec4 f_color;

                uniform sampler2D pressTex;
                uniform sampler2D velTex;

                void main() {
                    ivec2 p = ivec2(gl_FragCoord.xy);

                    float vL = texelFetch(velTex, ivec2(p.x,   p.y),   0).x;
                    float vR = texelFetch(velTex, ivec2(p.x+1, p.y),   0).x;
                    float vB = texelFetch(velTex, ivec2(p.x,   p.y),   0).y;
                    float vT = texelFetch(velTex, ivec2(p.x,   p.y+1), 0).y;

                    float div = (vR - vL) + (vT - vB);

                    float scaled_div = clamp((div + 1.0) / 2.0, 0.0, 1.0);
                    vec3 color = scaled_div * vec3(1, 0, 0) + (1.0 - scaled_div) * vec3(0, 0, 1);

                    if (texelFetch(pressTex, ivec2(p.x, p.y), 0).g == 0)
                        color = vec3(0);

                    f_color = vec4(color, 1.0);
                }
            """,
        )

        self.updateBlueShader = self.ctx.program(
            vertex_shader=vertexShader,
            fragment_shader="""
                #version 330
                in vec2 uv;
                out vec4 f_color;

                uniform sampler2D velTex;

                void main() {
                    ivec2 p = ivec2(gl_FragCoord.xy);
                    ivec2 srcSize = textureSize(velTex, 0);
                    
                    float fx = float(p.x);
                    float fy = float(p.y);
                    
                    int x0 = int(fx);
                    int y0 = int(fy);
                    int x1 = min(x0 + 1, srcSize.x - 1);
                    int y1 = min(y0 + 1, srcSize.y - 1);
                    
                    float tx = (x0 < srcSize.x - 1) ? (fx - float(x0)) : 0.0;
                    float ty = (y0 < srcSize.y - 1) ? (fy - float(y0)) : 0.0;
                    
                    vec2 v00 = texelFetch(velTex, ivec2(x0, y0), 0).xy;
                    vec2 v10 = texelFetch(velTex, ivec2(x1, y0), 0).xy;
                    vec2 v01 = texelFetch(velTex, ivec2(x0, y1), 0).xy;
                    vec2 v11 = texelFetch(velTex, ivec2(x1, y1), 0).xy;
                    
                    vec2 v = (1.0 - tx) * (1.0 - ty) * v00 +
                                    tx  * (1.0 - ty) * v10 +
                             (1.0 - tx) *        ty  * v01 +
                                    tx  *        ty  * v11;
                    
                    f_color = vec4(v, length(v), 1.0);
                }
            """
        )

        self.advectSmokeShader = self.ctx.program(
            vertex_shader=vertexShader,
            fragment_shader="""
                #version 330
                in vec2 uv;
                out vec4 f_color;

                uniform float dt;

                uniform sampler2D smokeTex;
                uniform sampler2D velTex;
                uniform sampler2D pressTex;

                vec3 hsl2rgb(vec3 hsl) {
                    vec3 rgb = clamp(
                        abs(mod(hsl.x*6.0 + vec3(0.0,4.0,2.0), 6.0) - 3.0) - 1.0,
                        0.0, 1.0
                    );

                    float c = (1.0 - abs(2.0*hsl.z - 1.0)) * hsl.y;
                    return (rgb - 0.5) * c + hsl.z;
                }



                void main() {
                    ivec2 p = ivec2(gl_FragCoord.xy);
                    ivec2 size = textureSize(smokeTex, 0);
                    
                    if (texelFetch(pressTex, p, 0).g == 0) {
                        f_color = vec4(0.0, 0.0, 0.0, 1.0);
                        return;
                    }

                    vec2 v = texelFetch(velTex, p, 0).xy;

                    vec2 prevPos = vec2(p) - v * dt;
                    prevPos = clamp(prevPos, vec2(0.0), vec2(size - 1));

                    ivec2 i0 = ivec2(floor(prevPos));
                    ivec2 i1 = ivec2(min(i0.x + 1, size.x - 1), min(i0.y + 1, size.y - 1));

                    vec2 f = prevPos - vec2(i0);

                    vec3 s00 = texelFetch(smokeTex, i0, 0).rgb;
                    vec3 s10 = texelFetch(smokeTex, ivec2(i1.x, i0.y), 0).rgb;
                    vec3 s01 = texelFetch(smokeTex, ivec2(i0.x, i1.y), 0).rgb;
                    vec3 s11 = texelFetch(smokeTex, i1, 0).rgb;

                    vec3 smokeValue = mix(mix(s00, s10, f.x), mix(s01, s11, f.x), f.y);

                    if (p.x == 0)
                        smokeValue = hsl2rgb(vec3(uv.y, .5, .5));

                    f_color = vec4(smokeValue, 1.0);
                }
            """,
        )
        self.advectSmokeShader['dt'].value = self.dt # pyright: ignore[reportAttributeAccessIssue]

        self.renderSmokeShader = self.ctx.program(
            vertex_shader=vertexShader,
            fragment_shader="""
                #version 330
                in vec2 uv;
                out vec4 f_color;

                uniform sampler2D smokeTex;
                uniform sampler2D pressTex;

                void main() {
                    ivec2 p = ivec2(gl_FragCoord.xy);
                    
                    vec3 smoke = texelFetch(smokeTex, p, 0).rgb;
                    
                    vec3 finalColor = texelFetch(pressTex, p, 0).g == 0 ? vec3(0) : smoke + vec3(.1, .1, .1);
                    
                    f_color = vec4(finalColor, 1.0);
                }
            """,
        )

        vbo = self.ctx.buffer(np.array([-1.0, -1.0, 1.0, -1.0, -1.0, 1.0,
                                        -1.0, 1.0, 1.0, -1.0, 1.0, 1.0], dtype='f4').tobytes())
        
        self.vaoPressures   = self.ctx.simple_vertex_array(self.updatePressureShader,   vbo, 'in_vert')
        self.vaoDiv         = self.ctx.simple_vertex_array(self.divergenceShader,       vbo, 'in_vert')
        self.vaoVelocities  = self.ctx.simple_vertex_array(self.updateVelocitiesShader, vbo, 'in_vert')
        self.vaoAdvection   = self.ctx.simple_vertex_array(self.advectSpeedShader,      vbo, 'in_vert')
        self.vaoBlue        = self.ctx.simple_vertex_array(self.updateBlueShader,       vbo, 'in_vert')
        self.vaoAdvectSmoke = self.ctx.simple_vertex_array(self.advectSmokeShader,      vbo, 'in_vert')
        self.vaoRenderSmoke = self.ctx.simple_vertex_array(self.renderSmokeShader,      vbo, 'in_vert')

        self.base_image = Image.new('RGB', (w, h))
        upscaled_image = self.base_image.resize((w * cellSize, h * cellSize), Image.NEAREST) # pyright: ignore[reportAttributeAccessIssue]
        self.tk_image = ImageTk.PhotoImage(upscaled_image)
        self.canvas.create_image(0, 0, anchor="nw", image=self.tk_image)

    def createMouseHandler(self):
        return MouseHandler(self, self.canvas)

    def createArrows(self):
        """
        Cree les fleches de vitesse (horizontale et verticale).
        """
        self.arrows = []

        for x in range(self.w + 1):
            for y in range(self.h):
                xs = x * self.cellSize
                ys = y * self.cellSize + self.cellSize // 2
                line = self.canvas.create_line(
                    xs, ys, xs, ys,
                    arrow=tkinter.LAST,
                    fill="white",
                    width=2,
                    tags=("arrow", f"h_{x}_{y}")
                )
                self.arrows.append(("h", x, y, line))

        for x in range(self.w):
            for y in range(self.h + 1):
                xs = x * self.cellSize + self.cellSize // 2
                ys = y * self.cellSize
                line = self.canvas.create_line(
                    xs, ys, xs, ys,
                    arrow=tkinter.LAST,
                    fill="white",
                    width=2,
                    tags=("arrow", f"v_{x}_{y}")
                )
                self.arrows.append(("v", x, y, line))

    def createBlueArrows(self):
        """Create a grid of arrows offset with the white ones, showing the velocity of the flow at their position"""
        self.blue_arrows = []

        for bx in range(self.w  + 1):
            for by in range(self.h + 1):
                xs = bx * self.cellSize
                ys = by * self.cellSize

                line = self.canvas.create_line(
                    xs, ys, xs, ys,
                    arrow=tkinter.LAST,
                    fill="#00A0FF",
                    width=2,
                    tags=("blue_arrow", f"b_{bx}_{by}")
                )
                self.blue_arrows.append((bx, by, line))

    def renderArrows(self, realValues = True):
        """
        Permet de mettre a jour la taille des fleches en fonction de la vitesse.
        """
        velocitiesMatrix = self.ppVelocities.read_src()

        for typ, x, y, line in self.arrows:
            if typ == "h":
                xs = x * self.cellSize
                ys = y * self.cellSize + self.cellSize // 2
                dx = float(velocitiesMatrix[y, x, 0]) * self.speedScale if realValues else 0
                self.canvas.coords(line, xs, ys, xs + dx, ys)
            else:
                xs = x * self.cellSize + self.cellSize // 2
                ys = y * self.cellSize
                dy = float(velocitiesMatrix[y, x, 1]) * self.speedScale if realValues else 0
                self.canvas.coords(line, xs, ys, xs, ys + dy)

        self.canvas.tag_raise("arrow")

    def renderBlueArrows(self, realValues = True):
        """Read the fine GPU upsampled velocities and set blue arrows accordingly."""
        velocitiesMatrix = self.ppBlueSpeeds.read_src()

        for bx, by, line in self.blue_arrows:
            v = velocitiesMatrix[by, bx]

            xs = bx * self.cellSize
            ys = by * self.cellSize

            dx = float(v[0]) * self.speedScale * 0.6 if realValues else 0
            dy = float(v[1]) * self.speedScale * 0.6 if realValues else 0

            self.canvas.coords(line, xs, ys, xs + dx, ys + dy)

        self.canvas.tag_raise("blue_arrow")

    def renderTexture(self, pp: PingPong):
        arr = pp.read_src()
        arr = np.nan_to_num(arr, nan=0.0, posinf=1.0, neginf=-1.0)
        arr_u8 = np.clip(arr[..., :3] * 255, 0, 255).astype('u1')
        self.base_image.frombytes(arr_u8.tobytes())
        upscaled_image = self.base_image.resize((self.w * self.cellSize, self.h * self.cellSize), Image.NEAREST) # pyright: ignore[reportAttributeAccessIssue]
        self.tk_image.paste(upscaled_image)

    def renderPressures(self):
        self.renderTexture(self.ppPressures)

    def renderDivergence(self):
        """
        Permet de visualiser la divergence sur l'image
        """
        self.renderTexture(self.ppRendered)

    def renderSmoke(self):
        self.ppSmoke.src_tex().use(location=0)
        self.ppPressures.src_tex().use(location=1)
        self.ppRendered.dst_fbo().use()
        self.ctx.viewport = (0, 0, self.ppRendered.w, self.ppRendered.h)
        self.renderSmokeShader['smokeTex'].value = 0 # pyright: ignore[reportAttributeAccessIssue]
        self.renderSmokeShader['pressTex'].value = 1 # pyright: ignore[reportAttributeAccessIssue]
        self.vaoRenderSmoke.render()
        self.ppRendered.swap()

        self.renderTexture(self.ppRendered)

    def render(self):
        if (not self.bool_div) or self.bool_div.get():
            self.renderDivergence()

        elif self.bool_smoke and self.bool_smoke.get():
            self.renderSmoke()

        self.renderArrows(not self.bool_white_arrow or self.bool_white_arrow.get())
        self.renderBlueArrows(not self.bool_blue_arrow or self.bool_blue_arrow.get())

    def updateDivergence(self):
        self.ppPressures.src_tex().use(location=0)
        self.ppVelocities.src_tex().use(location=1)
        self.ppRendered.dst_fbo().use()
        self.ctx.viewport = (0, 0, self.ppRendered.w, self.ppRendered.h)
        self.divergenceShader['pressTex'].value = 0 # pyright: ignore[reportAttributeAccessIssue]
        self.divergenceShader['velTex'].value = 1 # pyright: ignore[reportAttributeAccessIssue]
        self.vaoDiv.render()
        self.ppRendered.swap()

    def updatePressures(self):
        self.ppPressures.src_tex().use(location=0)
        self.ppVelocities.src_tex().use(location=1)
        self.ppPressures.dst_fbo().use()
        self.ctx.viewport = (0, 0, self.ppPressures.w, self.ppPressures.h)
        self.updatePressureShader['pressTex'].value = 0 # pyright: ignore[reportAttributeAccessIssue]
        self.updatePressureShader['velTex'].value = 1 # pyright: ignore[reportAttributeAccessIssue]
        self.vaoPressures.render()
        self.ppPressures.swap()

    def updateSpeeds(self):
        self.ppVelocities.dst_fbo().use()
        self.ctx.viewport = (0, 0, self.ppVelocities.w, self.ppVelocities.h)
        self.ppPressures.src_tex().use(location=0)
        self.ppVelocities.src_tex().use(location=1)
        self.updateVelocitiesShader['pressTex'].value = 0 # pyright: ignore[reportAttributeAccessIssue]
        self.updateVelocitiesShader['velTex'].value = 1 # pyright: ignore[reportAttributeAccessIssue]
        self.updateVelocitiesShader['initialSpeed'].value = self.initialSpeed.get() if self.initialSpeed else 5 # pyright: ignore[reportAttributeAccessIssue]
        self.vaoVelocities.render()
        self.ppVelocities.swap()

    def advectSpeeds(self):
        self.ppVelocities.dst_fbo().use()
        self.ctx.viewport = (0, 0, self.ppVelocities.w, self.ppVelocities.h)
        self.ppVelocities.src_tex().use(location=0)
        self.advectSpeedShader['velTex'].value = 0 # pyright: ignore[reportAttributeAccessIssue]
        self.vaoAdvection.render()
        self.ppVelocities.swap()

    def updateBlue(self):
        self.ppVelocities.src_tex().use(location=0)
        self.ppBlueSpeeds.dst_fbo().use()
        self.ctx.viewport = (0, 0, self.ppBlueSpeeds.w, self.ppBlueSpeeds.h)
        self.updateBlueShader['velTex'].value = 0 # pyright: ignore[reportAttributeAccessIssue]
        self.vaoBlue.render()
        self.ppBlueSpeeds.swap()

    def advectSmoke(self):
        self.ppSmoke.src_tex().use(location=0)
        self.ppVelocities.src_tex().use(location=1)
        self.ppPressures.src_tex().use(location=2)
        self.ppSmoke.dst_fbo().use()
        self.ctx.viewport = (0, 0, self.ppSmoke.w, self.ppSmoke.h)
        self.advectSmokeShader['smokeTex'].value = 0 # pyright: ignore[reportAttributeAccessIssue]
        self.advectSmokeShader['velTex'].value = 1 # pyright: ignore[reportAttributeAccessIssue]
        self.advectSmokeShader['pressTex'].value = 2 # pyright: ignore[reportAttributeAccessIssue]
        self.vaoAdvectSmoke.render()
        self.ppSmoke.swap()

    def update(self):
        """
        Met a jour les grilles de vitesses et pression.
        """
        if self.bool_running and not self.bool_running.get():
            return

        for _ in range(16):
            for _ in range(16):
                self.updatePressures()
            
            self.advectSpeeds()
            self.updateSpeeds()

            if self.bool_smoke and self.bool_smoke.get():
                self.advectSmoke()

        self.updateBlue()
        self.updateDivergence()


def main():
    """
    Initialise et fait tourner la simulation.
    """
    speedFactor = 1/2
    cellSize = 80
    w, h = 16, 9
    fps = 30

    root = Tk()
    canvas = Canvas(root, width=w * cellSize, height=h * cellSize, bg="#000000")
    canvas.pack()

    wt = WindTunnel(canvas, w=w, h=h, cellSize=cellSize, speedScale=speedFactor * cellSize / 3)
    MouseHandler(wt, canvas)

    def loop():
        st = time()

        wt.update()
        wt.render()

        elapsed = time() - st
        print(f"Frame time: {elapsed:.4f}s")
        root.after(max(1, int(1000 / fps - elapsed * 1000)), loop)

    loop()
    root.mainloop()


if __name__ == "__main__":
    main()
