# Démarrer sur Windows

1. Décompressez le ZIP. Ouvrez PowerShell **dans le dossier contenant `app.py`**.
2. Vérifiez que Python 3.12, 64 bits, est installé. Si vous utilisez 3.11, remplacez
   `-3.12` par `-3.11` dans les deux premières commandes.
3. Exécutez les commandes suivantes une par une :

```powershell
py -3.12 --version
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install torch==2.7.1 torchvision==0.22.1 --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts/download_demo_model.py
.\.venv\Scripts\python.exe scripts/inspect_model.py
.\.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8000
```

La commande `download_demo_model.py` télécharge volontairement le modèle général
officiel. Si vous avez votre propre modèle de détection de confiance, placez-le dans
`models/best.pt` et omettez cette commande. Aucun poids n'est inclus dans le ZIP.

4. Ouvrez **http://127.0.0.1:8000** dans votre navigateur. Gardez PowerShell ouvert.
5. Choisissez une image, lancez l'analyse et examinez les détections. Pour arrêter :
   **Ctrl+C** dans PowerShell.

Ces commandes utilisent directement Python dans `.venv` : aucune activation PowerShell
n'est nécessaire. Le guide complet, les variantes et le dépannage sont dans `README.md`.

**Ce qui est prêt :** application locale, API, interface française, inférence et exports.
**Ce qui reste à fournir :** vos données et poids industriels, ainsi que les critères
qualité réels. Le modèle général ne valide pas la conformité de vos produits.
