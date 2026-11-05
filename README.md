# PLASTIDAY SARLAU — Inspection visuelle assistée par IA

**Projet BTS — Développement de l'Intelligence Artificielle · Version 1.0**

Application locale en français : vous choisissez une image, Python exécute YOLO,
puis l'interface affiche les boîtes, les classes et les scores réellement retournés.
Le traitement utilise le processeur (CPU). Aucun abonnement, base de données ou service cloud n'est requis.

> **Important : aucun modèle industriel ni jeu de données n'a été fourni.** Le modèle
> général facultatif `yolov8n.pt` détecte des objets généraux. Il n'a pas été entraîné
> spécifiquement sur les défauts de PLASTIDAY. Cette version ne déclare jamais un produit OK.
> L'absence de détection ne démontre pas la conformité.

## 1. Ce qui a réellement été inspecté et construit

Le seul fichier fourni était `writing-block.md`, un cahier des charges. Aucun fichier
HTML d'origine, application Streamlit, poids `.pt`, photographie industrielle, annotation
ou document officiel d'entreprise n'était joint. Il s'agit donc d'une **nouvelle implémentation**
fondée sur ces exigences, et non d'une modification d'un code existant examiné.

Les résultats fixes, calculs de complexité des contours et délais simulant une IA décrits
dans le cahier des charges ne sont pas utilisés. Les valeurs de confiance affichées
proviennent uniquement des sorties du modèle.

Fonctions incluses :

- Import, glisser-déposer, aperçu, remplacement et suppression d'une image.
- Contrôle du contenu réel JPEG/PNG/WEBP, taille maximale de 12 Mio (12 582 912 octets),
  limite de 20 mégapixels et refus des images animées.
- Correction de l'orientation EXIF, conversion RGB puis BGR pour OpenCV/YOLO ;
  transparence composée sur fond blanc et métadonnées retirées de l'image de travail.
- YOLO local, seuil réglable de 0,05 à 0,95 (0,45 par défaut), CPU, entrée réseau 640 px.
- Boîtes en coordonnées de l'image corrigée, noms exacts des classes et scores du modèle.
- Image annotée et export JSON avec date UTC, identifiant d'analyse et empreinte des poids.
- API documentée, état du modèle, erreurs visibles et interface adaptative.
- Règles optionnelles de **signalement** de défaut, désactivées par défaut.
- Tests automatisés et guides pour installation, données, rapport et soutenance.

## 2. Architecture et choix

Le navigateur ouvre l'interface fournie par FastAPI. Le JavaScript envoie l'image à
`POST /api/inspect`. Python valide les octets, corrige l'image, appelle YOLO, dessine
les détections avec Pillow et retourne du JSON. Les images ne sont pas envoyées à un service tiers.

| Élément | Rôle |
|---|---|
| HTML, CSS et JavaScript | Interface française, aperçu, interaction et affichage des résultats |
| FastAPI + Uvicorn | Serveur local et endpoints HTTP documentés |
| Pillow | Décodage, orientation, validation et annotations sans téléchargement de police |
| OpenCV + NumPy | Conversion RGB/BGR et tableau de pixels d'entrée |
| Ultralytics + PyTorch | Chargement des poids et calcul des détections |

**Pourquoi cette architecture plutôt que Streamlit ?** Streamlit est plus court à coder
pour un premier prototype et regroupe interface et calculs dans Python. FastAPI sépare
les responsabilités, expose une API testable et permet le tableau de bord demandé en
HTML/CSS. Cela ajoute quelques fichiers et un peu de JavaScript. Une seule commande
démarre néanmoins toute l'application. Le code Streamlit n'étant pas fourni, ses
fonctionnalités n'ont pas pu être comparées ou migrées individuellement.

Les chemins suivants sont relatifs au dossier `PLASTIDAY_AI` :

| Fichier ou dossier | Contenu |
|---|---|
| `app.py` | Routes, gestion des erreurs, limite de requête et serveur de fichiers statiques |
| `image_io.py` | Validation et préparation des images |
| `model_service.py` | Priorité des poids, inférence CPU et annotations |
| `schemas.py` | Structure des réponses JSON et documentation API |
| `rules.py` | Règles de signalement sans verdict automatique de conformité |
| `config/inspection_rules.json` | Configuration locale des règles, initialement désactivée |
| `static/index.html`, `style.css`, `app.js`, `favicon.svg` | Interface complète, sans dépendance JavaScript externe |
| `models/` | Emplacement du futur modèle personnalisé `best.pt` |
| `scripts/` | Téléchargement volontaire du modèle général, lecture des classes, diagnostic |
| `tests/` | Tests logiciels et deux essais facultatifs avec de vrais poids |
| `docs/` | Méthode, tests, préparation des données, rapport et soutenance |

Les modules supplémentaires isolent des responsabilités courtes et testables. Aucun
conteneur, framework frontend, système de connexion ou base de données n'a été ajouté.

## 3. Installation Windows — pas à pas

### Étape A — extraire le projet

Décompressez entièrement `PLASTIDAY_AI.zip`, par exemple dans
`C:\Users\VotreNom\Documents\PLASTIDAY_AI`. N'exécutez pas le code depuis l'archive ZIP.
Dans l'Explorateur, ouvrez ce dossier, cliquez dans la barre d'adresse, tapez `powershell`,
puis appuyez sur Entrée. Vérifiez que le fichier `app.py` se trouve dans le dossier courant :

```powershell
Get-Location
Get-ChildItem
```

Vous pouvez aussi vous y rendre avec `Set-Location "C:\Users\VotreNom\Documents\PLASTIDAY_AI"`,
en remplaçant **VotreNom** et le chemin par ceux de votre ordinateur.

### Étape B — vérifier Python

Installez **Python 3.12, 64 bits**, ou Python 3.11, 64 bits, depuis
[python.org](https://www.python.org/downloads/windows/). Vérifiez les versions disponibles :

```powershell
py --list
py -3.12 --version
```

Si seul Python 3.11 est installé, remplacez `-3.12` par `-3.11` ci-dessous. Si le lanceur
`py` est absent mais que `python --version` affiche bien 3.11 ou 3.12, utilisez
`python -m venv .venv`. Un terminal déjà ouvert avant l'installation peut devoir être rouvert.

Python 3.12 a été utilisé pour les tests Linux de cette livraison. Les métadonnées des
versions retenues et les roues Windows ont été vérifiées ; **l'installation Windows
n'a pas été exécutée ici**. Les deux versions Python visées sont prises en charge par
la combinaison PyTorch 2.7.1 / Torchvision 0.22.1.

### Étape C — créer et activer un environnement isolé

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

Si PowerShell refuse l'activation, il n'est pas nécessaire de changer la politique de
sécurité. Utilisez directement `.\.venv\Scripts\python.exe` à la place de `python`
dans toutes les commandes suivantes. Exemple :

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
```

### Étape D — installer les dépendances

Dans l'environnement activé, installez d'abord PyTorch CPU, puis le projet :

```powershell
python -m pip install torch==2.7.1 torchvision==0.22.1 --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements.txt
python -m pip check
python scripts/check_installation.py
```

Une connexion Internet est nécessaire à cette étape et les bibliothèques occupent un
espace disque significatif. Aucune image du projet n'est envoyée lors de l'installation.
Les versions directes sont figées dans `requirements.txt`. Les dépendances transitives
sont résolues par pip ; l'environnement Linux effectivement testé est consigné dans
`docs/ENVIRONNEMENT_TESTE.txt`. Ne réutilisez pas aveuglément ce relevé comme fichier
d'installation Windows : il contient des détails propres à Linux.

### Étape E — choisir les poids

**Si vous avez un modèle industriel de confiance :** copiez-le dans
`PLASTIDAY_AI\models\best.pt`. Il doit s'agir d'un modèle YOLO de détection compatible.
Ne renommez pas un modèle de classification ou de segmentation pour le faire passer
pour un détecteur : le serveur vérifie sa tâche.

**Si vous n'avez pas ce modèle :** téléchargez volontairement le modèle général officiel :

```powershell
python scripts/download_demo_model.py
python scripts/inspect_model.py
```

Le script télécharge `yolov8n.pt` depuis le dépôt officiel Ultralytics et le place à la
racine du projet. Il ne transmet aucune image et ne remplace pas un fichier existant.
L'application ne télécharge jamais de poids automatiquement pendant une inspection.
L'archive de livraison ne contient aucun poids.

Sans poids, le serveur et l'interface démarrent quand même. L'analyse reste désactivée
et `/api/inspect` répond `503` pour une image valide.

### Étape F — démarrer et ouvrir l'application

```powershell
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Gardez ce terminal ouvert. Dans un second terminal PowerShell, ou en saisissant
l'adresse dans le navigateur :

```powershell
Start-Process "http://127.0.0.1:8000"
```

| Adresse locale | Usage |
|---|---|
| `http://127.0.0.1:8000` | Interface opérateur |
| `http://127.0.0.1:8000/docs` | Documentation interactive FastAPI |
| `http://127.0.0.1:8000/api/health` | État du modèle, classes, empreinte et avertissements |

N'ouvrez pas `static/index.html` par un double-clic : l'interface a besoin du serveur.
L'interface et l'analyse fonctionnent localement après installation. La page `/docs`
standard de FastAPI utilise des ressources Swagger hébergées sur un CDN ; son affichage
interactif peut donc nécessiter Internet. Le schéma `/openapi.json` reste local.

Pour développer avec rechargement après modification du code :

```powershell
python -m uvicorn app:app --reload --host 127.0.0.1 --port 8000
```

Pour une démonstration, préférez la commande sans `--reload`. N'ajoutez pas plusieurs
workers : chaque worker chargerait son propre modèle et sa propre limite de concurrence.

### Étape G — arrêter et relancer

Dans le terminal du serveur, faites **Ctrl+C**. `deactivate` permet ensuite de quitter
l'environnement virtuel. Pour relancer un autre jour :

```powershell
Set-Location "C:\Users\VotreNom\Documents\PLASTIDAY_AI"
.\.venv\Scripts\Activate.ps1
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

## 4. Utilisation

1. Vérifiez le statut du serveur et le nom du modèle chargé.
2. Sélectionnez une image nette et fixe. Le seuil initial est de 45 %.
3. Cliquez sur **Lancer l'analyse**. Aucun résultat n'est inventé pendant l'attente.
4. Comparez les vues **Originale** et **Détections**. Le repère `#1` sur l'image correspond
   à la première ligne de la liste. Les noms des classes restent ceux du modèle, même
   s'ils sont en anglais.
5. Consultez les scores, les boîtes et les limites. Un score de 0,87 peut être affiché
   comme 87 % de confiance du modèle ; ce n'est pas la probabilité de conformité.
6. Exportez le JSON et/ou l'image annotée si vous souhaitez garder une trace. Le JSON
   exporté omet l'image en base64 pour rester lisible.

Changer le seuil efface le résultat affiché et demande une nouvelle analyse. Cela évite
d'attribuer un ancien résultat à un nouveau réglage. Remplacer ou retirer l'image efface
aussi les résultats associés. Il n'y a pas d'historique permanent : un rafraîchissement
de page perd la sélection. L'export est volontaire.

## 5. Gestion et remplacement du modèle

Ordre de recherche :

1. `models/best.pt`, s'il existe et est compatible avec la tâche `detect`.
2. `yolov8n.pt`, à la racine, si le précédent est absent ou échoue.
3. Aucun modèle : interface disponible, diagnostic et inférence refusée.

Un échec du modèle personnalisé reste visible dans les avertissements même si le
modèle général de repli fonctionne. Les chemins sont fixés par l'application ; aucun
poids ou chemin de modèle n'est accepté via l'API. Ne chargez que des `.pt` de confiance.

Après remplacement des poids, arrêtez et redémarrez le serveur, puis vérifiez les classes :

```powershell
python scripts/inspect_model.py
```

La présence de classes nommées comme des défauts ne prouve pas la qualité du modèle.
Conservez la provenance, la version d'Ultralytics utilisée pour entraîner, le jeu de
test, les résultats et les conditions de prise de vue. Si les poids exigent une autre
version, créez un environnement distinct compatible et relancez les tests ; n'effectuez
pas une mise à jour générale au hasard.

## 6. Règles et conformité

`config/inspection_rules.json` contient une règle désactivée, sans classe inventée.
L'activation exige : un modèle personnalisé, son empreinte SHA-256 exacte, des noms de
classes présents dans ce modèle, un seuil, une version de règle et une référence de validation.

Le logiciel vérifie ces correspondances. Il **ne vérifie pas la validité scientifique
du document référencé** : cette revue reste humaine. Pour configurer les champs, voir
`docs/MODELE_ET_DONNEES.md`.

Même avec une règle active, cette version affiche uniquement un **signal potentiel
de défaut**, accompagné d'une demande d'examen humain. Elle ne propose aucun `OK`
automatique ni certification `NOK`. Le champ `decision.verdict` reste `unavailable`.
Un verdict industriel exigerait aussi des contrôles de présence, de cadrage, de visibilité,
du type de produit et de couverture des défauts, ainsi qu'une validation métier indépendante.

## 7. API

### GET `/api/health`

`200` signifie que le serveur répond. Consultez `model_loaded` pour savoir si l'IA est
disponible. La réponse inclut `model`, `model_kind`, `classes`, `model_sha256`,
`warnings`, `diagnostic`, `rule_active` et les limites d'image. Pas de mise en cache.

### POST `/api/inspect`

Corps `multipart/form-data` : champ obligatoire `file` ; champ numérique `confidence`
facultatif, défaut `0.45`. L'extension et le MIME sont indicatifs : le serveur décode
et valide les octets. Un GIF renommé `.jpg` est refusé.

Exemple PowerShell, après avoir remplacé le chemin de la photographie :

```powershell
curl.exe -X POST "http://127.0.0.1:8000/api/inspect" -F "file=@C:\Images\produit.jpg" -F "confidence=0.45"
```

La réponse réussie contient `inspection_id`, `created_at`, `filename`, `image_width`,
`image_height`, `model`, `model_kind`, `model_sha256`, `confidence_threshold`,
`detection_count`, `detections`, `annotated_image`, `processing_ms`, `decision`, `warnings`.
Chaque détection contient `class_id`, `class_name`, `confidence`, `box_xyxy`.
Les coordonnées `(x1, y1, x2, y2)` sont exprimées en pixels à partir du coin supérieur
gauche, dans l'image après correction EXIF. `annotated_image` est une URL JPEG base64.
`processing_ms` mesure prédiction + extraction + annotation, hors transfert et décodage.
Il n'est pas présenté comme une cadence industrielle.

| Code HTTP | Signification |
|---|---|
| 400 | Fichier vide, contenu illisible/corrompu ou requête invalide |
| 413 | Fichier > 12 Mio, image > 20 MP ou enveloppe HTTP trop grande |
| 415 | Format réel non pris en charge ou image animée |
| 422 | Fichier absent ou seuil invalide, y compris NaN et infini |
| 429 | Une autre analyse utilise déjà le modèle ; réessayer après la fin |
| 500 | L'inférence a réellement échoué ; aucun résultat de substitution |
| 503 | Aucun modèle utilisable |

Les erreurs comportent un champ lisible `detail` et, pour certaines validations, un
`code` technique. Le détail des exceptions d'inférence/chargement reste dans le terminal.

## 8. Tests

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Les tests logiciels injectent explicitement des doubles pour exercer erreurs, formats,
priorité des poids et absence de conformité automatique. **Ils ne prouvent pas que
YOLO reconnaît les défauts.** Les doubles n'existent que dans `tests/`.

Pour les deux essais avec de vrais poids généraux locaux :

```powershell
$env:PLASTIDAY_REAL_TESTS = "1"
python -m pytest -q -m integration
Remove-Item Env:PLASTIDAY_REAL_TESTS
```

Ces essais utilisent le modèle général, la photo d'exemple `bus.jpg` livrée avec
Ultralytics et une image blanche. Ils ne téléchargent rien. Ils sont ignorés si les
conditions documentées ne sont pas remplies, notamment si un modèle personnalisé est présent.
Les résultats réellement exécutés sont dans `docs/RESULTATS_TESTS.md`. Le plan manuel
et les cas industriels restant à réaliser figurent dans `docs/PLAN_DE_TEST.md`.

## 9. Dépannage

| Symptôme | Action |
|---|---|
| `py` non reconnu | Vérifier `python --version`, installer le lanceur Python ou rouvrir PowerShell |
| `Activate.ps1` bloqué | Utiliser directement `.\.venv\Scripts\python.exe` ; pas besoin de droits administrateur |
| `ModuleNotFoundError` | Vérifier `python -m pip --version`, puis réinstaller avec le Python du même `.venv` |
| `Could not import module app` | Revenir dans le dossier contenant `app.py` ; ne pas lancer depuis `static/` |
| Erreur DLL lors de l'import de Torch/OpenCV | Vérifier Python 64 bits et la compatibilité Windows ; suivre le diagnostic PyTorch officiel et les redistribuables Microsoft requis |
| Téléchargement des poids impossible | Vérifier Internet/proxy ; utiliser le lien officiel dans le script et placer le fichier à la racine |
| `best.pt` ne se charge pas | Lire le terminal ; vérifier l'intégrité, la tâche `detect` et la version d'entraînement |
| Modèle présent mais statut ancien | Arrêter puis redémarrer le serveur ; « Actualiser » ne recharge pas les poids |
| Port 8000 occupé | Lancer avec `--port 8001`, puis ouvrir `http://127.0.0.1:8001` |
| Page sans API | Ouvrir l'URL du serveur, pas un fichier HTML local |
| Aucun objet détecté | Examiner lumière/cadrage/classes/seuil ; ne pas conclure que le produit est conforme |
| Image de téléphone refusée | Exporter HEIC en JPG, ou réduire les dimensions sous 20 MP et la taille sous 12 Mio |
| Délai de 3 minutes dépassé | Le navigateur arrête l'attente ; le calcul peut continuer côté serveur. Attendre sa fin avant de relancer |
| `429` | Une analyse est encore active ; attendre puis réessayer |

Si vous demandez de l'aide, copiez la commande exacte, la version Python, la sortie de
`python scripts/check_installation.py` et le message complet du terminal. Retirez les
informations personnelles présentes dans les chemins si nécessaire.

## 10. Limites de la livraison

- Prototype local, sans qualification pour une chaîne de production.
- Aucune validation sur des produits PLASTIDAY et aucune métrique industrielle inventée.
- Images fixes seulement ; pas de caméra, vidéo, détection de présence produit ou contrôle dimensionnel calibré.
- Une inférence à la fois ; image préparée pour YOLO à 640 px, ce qui peut masquer de très petits défauts.
- Détection uniquement ; segmentation, classification et détection d'anomalies nécessiteraient une adaptation.
- Pas d'authentification, de journal d'audit durable ni de politique multiutilisateur : conserver l'écoute locale.
- Le serveur ne conserve pas volontairement les images. Le parseur multipart peut utiliser un tampon
  temporaire du système, fermé après lecture ; la réponse et l'aperçu restent dans la mémoire du navigateur.
- Ni téléchargement des poids, ni pip, ni documentation `/docs` ne doivent être confondus avec une étape d'inférence cloud.

## 11. Suite du projet BTS

- `docs/MODELE_ET_DONNEES.md` : inventaire des données à fournir, annotation, entraînement et validation.
- `docs/ARCHITECTURE.md` : explication du code et du parcours d'une image.
- `docs/RAPPORT_BTS.md` : plan commenté du rapport et faits à compléter.
- `docs/SOUTENANCE.md` : plan de 12 diapositives, démonstration, texte oral et questions du jury.

## 12. Références officielles consultées

Références vérifiées le 12 octobre 2026. Les pages évoluent ; les versions de cette livraison
sont celles des fichiers de dépendances et du relevé d'environnement.

- [Ultralytics — YOLOv8](https://docs.ultralytics.com/models/yolov8/)
- [Ultralytics — prédiction et sorties de boîtes](https://docs.ultralytics.com/modes/predict/)
- [Ultralytics — jeu de données de détection](https://docs.ultralytics.com/datasets/detect/)
- [Ultralytics — configuration](https://docs.ultralytics.com/usage/cfg/)
- [FastAPI — fichiers téléversés](https://fastapi.tiangolo.com/tutorial/request-files/)
- [PyTorch — installation locale](https://pytorch.org/get-started/locally/)
- [PyTorch — versions précédentes](https://pytorch.org/get-started/previous-versions/)
- [Python — environnements virtuels](https://docs.python.org/3.12/library/venv.html)
- [OpenCV — conversions de couleurs](https://docs.opencv.org/4.x/d8/d01/group__imgproc__color__conversions.html)
- [Pillow — ouverture et vérification d'images](https://pillow.readthedocs.io/en/stable/reference/Image.html)

Les bibliothèques et poids conservent leurs licences respectives. Pour une distribution
commerciale ou industrielle, examiner notamment la licence Ultralytics et les droits des données utilisées.
