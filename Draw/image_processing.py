import numpy as np
import tkinter as tk
import cv2
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from Draw.trace_polyg import DrawingApp, Shape, Line


def contours_image(interface,chemin, drawing_app):
    drawing_app.precision=50
    H = interface.taille

    image = cv2.imread(chemin)
    image_grise = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) # pyright: ignore[reportCallIssue]
    image_floutée = cv2.GaussianBlur(image_grise, (5, 5), 0)

    contours = cv2.Canny(image_floutée, 0, 255)
    height, width = contours.shape


    liste_points_contour, _ = cv2.findContours(contours, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE) #liste de chaque point (représenté en tableau 3D) du contour

    for points3D in liste_points_contour:
        points = [coord for point in points3D for coord in point[0]]
        
        # ne traiter que si au moins 2 points
        if len(points) >= 4:
            last_point = (points[0]* (H / height),points[1]* (H / height))
            for i, val in enumerate(points):
                if i % 2 == 0:
                    if i != 0 :
                        drawing_app.shapes.append(Line([last_point[0],last_point[1],xscaled,yscaled],drawing_app))
                        last_point = (xscaled,yscaled)
                    xscaled = val * (H / height)
                else:           # y
                    yscaled = val * (H / height)
                    
            
            # interface.canvas.create_line(points_scaled, fill="black")
    drawing_app.show()
    drawing_app.precision=1000



if __name__=='__main__':
    from UI_doss.UI import UI

    interface = UI(root=tk.Tk(), taille=500)
    contours_image(interface, r"D:\Images\image.jfif")