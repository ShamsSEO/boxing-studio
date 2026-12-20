#!/usr/bin/env python3
"""
persons.py — chehre dhoondna / face-aware crop helper (render.py + thumbnail.py use karte hain).
opencv ho to Haar cascade; na ho to center fallback. Isliye tool kabhi crash nahi karta.
"""
import os

try:
    import cv2
    HAVE_CV = hasattr(cv2, "CascadeClassifier") and hasattr(cv2, "data")
except Exception:
    HAVE_CV = False


def _cascade():
    if not HAVE_CV:
        return None
    try:
        return cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    except Exception:
        return None


def faces_at(video, t):
    """List of (x,y,w,h) faces in the frame at time t (seconds). [] if none/unavailable."""
    c = _cascade()
    if c is None:
        return []
    cap = cv2.VideoCapture(video)
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
    ok, frame = cap.read()
    cap.release()
    if not ok:
        return []
    g = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    return list(c.detectMultiScale(g, 1.2, 4, minSize=(40, 40)))


def center_x(video, t):
    """Normalized x (0..1) to center a crop on faces; 0.5 if none."""
    c = _cascade()
    if c is None:
        return 0.5
    cap = cv2.VideoCapture(video)
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
    ok, frame = cap.read()
    cap.release()
    if not ok:
        return 0.5
    g = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = c.detectMultiScale(g, 1.2, 4, minSize=(40, 40))
    if len(faces) == 0:
        return 0.5
    cx = sum((x + w / 2) for (x, y, w, h) in faces) / len(faces)
    return min(1.0, max(0.0, cx / frame.shape[1]))


def crop_box_for_face(img_w, img_h, ow, oh, cx):
    """Return (sw,sh,crop_x,crop_y) to scale-cover then crop centered on cx."""
    scale = max(ow / img_w, oh / img_h)
    sw, sh = round(img_w * scale), round(img_h * scale)
    crop_x = int(min(sw - ow, max(0, cx * sw - ow / 2)))
    crop_y = int(max(0, (sh - oh) / 2))
    return sw, sh, crop_x, crop_y
