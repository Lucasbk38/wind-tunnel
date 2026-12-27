# Wind tunnel

A wind tunnel on the screen: draw a shape, and watch the air flow round it. Built by a team of six during the Coding Weeks at CentraleSupélec, November 2025.

![Smoke flowing round a disc, on a grid of 128 by 72 cells](docs/tunnel.webp)

## How it works

The air is cut into cells, with a speed on each side of a cell and a pressure in its middle. Each image repeats, 16 times:

1. **Correct** (16 passes): where more air enters a cell than leaves it, the pressure rises and pushes the excess to the neighbours. Walls let nothing through.
2. **Carry**: each speed takes the value found where that air was one step earlier.
3. **Move the smoke** the same way. It has no effect on the air; its colour tells at which height it came in.

Everything runs in fragment shaders. Speeds and pressures are stored in textures, in pairs: one is read while the other is written, then they swap (`PingPong.py`).

You can show the smoke, the speeds as arrows, or the divergence, which shows where the correction isn't finished.

## Run it

Python 3.13 and a graphics card with OpenGL 3.3.

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python .                          # from the root of the repository
```

## Who did what

A team of six. I (Lucas Bello-Kern) wrote the simulation: the first version on the processor, the solver, then its move to the graphics card, the solid cells, the interpolated arrows and the smoke. The interface, the drawing tools, the ready-made shapes and the tests are mainly the work of my teammates.
