import cv2, numpy as np
def load(p):
    v=cv2.VideoCapture(p); f=[]
    while True:
        ok,x=v.read()
        if not ok: return f
        f.append(x)
