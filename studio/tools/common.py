#!/usr/bin/env python3
"""common.py — shared helpers for all tools."""
import os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
DATA = os.path.join(ROOT, "studio", "data")
PROJECTS = os.path.join(ROOT, "studio", "projects")

FORMATS = {"16:9": (1280, 720), "9:16": (720, 1280), "4:3": (960, 720),
           "1:1": (720, 720), "4:5": (720, 900)}
FMT_SUFFIX = {"16:9": "", "9:16": "_9x16", "4:3": "_4x3", "1:1": "_1x1", "4:5": "_4x5"}


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def pdir(project):
    d = os.path.join(PROJECTS, project)
    os.makedirs(d, exist_ok=True)
    return d


def dur(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", path])
    try:
        return float(r.stdout.strip())
    except (ValueError, AttributeError):
        return 0.0


def wh(path):
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=width,height", "-of", "csv=p=0:s=x", path])
    try:
        w, h = r.stdout.strip().split("x")
        return int(w), int(h)
    except ValueError:
        return 1920, 1080


def suffix(fmt):
    return FMT_SUFFIX.get(fmt, "_" + fmt.replace(":", "x"))
