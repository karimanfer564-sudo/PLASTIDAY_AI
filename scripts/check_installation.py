"""Diagnostic de l'environnement, sans téléchargement et sans charger de poids."""
import importlib
import importlib.metadata
import platform
import sys

PACKAGES = [("fastapi", "fastapi"), ("uvicorn", "uvicorn"), ("python_multipart", "python-multipart"),
            ("PIL", "Pillow"), ("numpy", "numpy"), ("cv2", "opencv-python"),
            ("torch", "torch"), ("torchvision", "torchvision"), ("ultralytics", "ultralytics")]


if __name__ == "__main__":
    print("Python :", sys.version.split()[0])
    print("Interpréteur :", sys.executable)
    print("Système :", platform.system(), platform.machine())
    failed = False
    for module, package in PACKAGES:
        try:
            importlib.import_module(module)
            print(f"OK  {package} {importlib.metadata.version(package)}")
        except Exception as exc:
            failed = True
            print(f"ERREUR {package} : {type(exc).__name__}: {exc}")
    print("Ce diagnostic teste les imports ; il ne mesure pas les performances du modèle.")
    raise SystemExit(1 if failed else 0)
