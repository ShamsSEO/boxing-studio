#!/usr/bin/env python3
"""
CHECK-MY-PC.py — kya is PC par sab tools hain?
  python3 CHECK-MY-PC.py          # sirf check
  python3 CHECK-MY-PC.py --fix    # jo missing hai lagao
"""
import shutil, subprocess, sys, importlib

PY = [("numpy", "numpy"), ("openpyxl", "openpyxl"), ("PIL", "pillow"),
      ("cv2", "opencv-python-headless")]
BIN = ["ffmpeg", "yt-dlp"]
fix = "--fix" in sys.argv


def ok(x): print(f"  \033[92m✅ {x}\033[0m")
def bad(x): print(f"  \033[91m❌ {x}\033[0m")


def pip_install(pkg):
    subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", pkg])


def main():
    allgood = True
    print("Binaries:")
    for b in BIN:
        if shutil.which(b):
            ok(b)
        else:
            bad(f"{b} missing")
            allgood = False
            if fix:
                print(f"     -> brew install {b}  (Windows: winget / pip install {b})")
                if b == "yt-dlp":
                    pip_install("yt-dlp")

    print("Python libraries:")
    for mod, pkg in PY:
        try:
            importlib.import_module(mod)
            ok(pkg)
        except ImportError:
            bad(f"{pkg} missing")
            allgood = False
            if fix:
                pip_install(pkg)
                try:
                    importlib.import_module(mod)
                    ok(f"{pkg} installed")
                except ImportError:
                    bad(f"{pkg} install failed")

    print()
    if allgood:
        print("\033[92m✓ Sab tayar — studio chala sakte ho.\033[0m")
    else:
        print("Kuch missing tha. '--fix' se dubara chalao, ya upar ke commands khud chalao.")


if __name__ == "__main__":
    main()
