import tkinter as tk
from tkinter import ttk
#from UI.UI import UI
import numpy as np
from Draw.trace_polyg import DrawingApp, Shape, Polygon, Line




def naca4(canvas, code, n_points, drawing_app):
    canvas.update_idletasks()
    h = canvas.winfo_height()
    
    """Retourne les points extrados + intrados d'un profil NACA 4 chiffres."""
    m = int(code[0]) / 100       # cambrure max
    p = int(code[1]) / 10 / 10   # position cambrure
    t = int(code[2:]) / 100      # epaisseur relative

    x = [i/(n_points-1) for i in range(n_points)]

    yt = [5*t*(
        0.2969*np.sqrt(xi) - 0.1260*xi - 0.3516*xi**2 + 0.2843*xi**3 - 0.1015*xi**4
    ) for xi in x]

    yc = []                     # Points de la cambrure
    dyc_dx = []                 # Derivee de la ligne de cambrure par rapport a x

    for xi in x:
        if xi < p:
            yc.append(m/p**2 * (2*p*xi - xi**2))
            dyc_dx.append(2*m/p**2 * (p - xi))
        else:
            yc.append(m/(1-p)**2 * ((1-2*p) + 2*p*xi - xi**2))
            dyc_dx.append(2*m/(1-p)**2 * (p - xi))


    theta = [np.atan(d) for d in dyc_dx]    #angle local entre la cambrure et l'abscisse 


    # Points extrados
    xu = [x[i] - yt[i]*np.sin(theta[i]) for i in range(n_points)]
    yu = [yc[i] + yt[i]*np.cos(theta[i]) for i in range(n_points)]

    # Points intrados
    xl = [x[i] + yt[i]*np.sin(theta[i]) for i in range(n_points)]
    yl = [yc[i] - yt[i]*np.cos(theta[i]) for i in range(n_points)]

    xu[0], yu[0] = 0.0, 0.0
    xl[0], yl[0] = 0.0, 0.0

    # ordre : extrados -> intrados inverse
    X = xu + xl[::-1][1:]
    Y = yu + yl[::-1][1:]

    points = list(zip(X, Y))


    points_ajustes = []
    for px, py in points[:int(len(points)*(98/100))]:
        X = (0.3 + px) * h
        Y = (0.5 - py) * h
        points_ajustes.append((X, Y))

    points_lisses = [c for p in points_ajustes for c in p]
    points_fus = [(points_lisses[i], points_lisses[i+1]) for i in range(0, len(points_lisses), 2)]
    canvas.create_polygon(points_lisses, fill="#e0e0e0", outline="#111", width=2)
    drawing_app.precision=10
    drawing_app.shapes.append(Polygon(points_fus, drawing_app))
    drawing_app.precision=1000





def water_drop(canvas, resserrement_pointe=0.5, largeur_goutte=0.25, arrondi_bas=1.75, N=1000, drawing_app=None):
    canvas.update_idletasks()
    H = canvas.winfo_height()
    # Liste de points pour une goutte d'eau 2D
    points = []

    # Génération du côté droit (t = 0 → 1)
    for i in range(N):
        t = i / (N - 1)

        x = (0.5 + largeur_goutte * np.sin(np.pi * t) * (1 - t)**resserrement_pointe)*H*(2/3)
        y = (0.5+t**arrondi_bas)*H*(2/3)

        points.append(y)
        points.append(x)

    # Génération du côté gauche (t = 1 → 0)
    for i in range(N):
        t = i / (N - 1)

        x = (0.5 - largeur_goutte * np.sin(np.pi * t) * (1 - t)**resserrement_pointe)*H*(2/3)
        y = (0.5+t**arrondi_bas)*H*(2/3)

        points.append(y)
        points.append(x)

    canvas.create_polygon(points, fill="#e0e0e0", outline="#111", width=2)
    points_fus = [(points[i], points[i+1]) for i in range(0, len(points), 2)]
    drawing_app.precision=10
    drawing_app.shapes.append(Polygon(points_fus, drawing_app))
    drawing_app.precision=1000
    













#   Main

if __name__ == '__main__':
    
    root = interface.root
    root.title("Profil NACA exact - Tkinter")

    canvas = tk.Canvas(root, width=W, height=H, bg='white')
    canvas.pack(fill='both', expand=True)

    # naca4(canvas, code="2412", n_points = 100)
    water_drop(canvas)

    root.mainloop()






