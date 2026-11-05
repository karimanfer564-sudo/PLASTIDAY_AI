# Ajouter un modèle

Aucun poids industriel n'a été fourni ni inventé. Ce dossier est volontairement sans fichier `best.pt`.

Placez ici votre modèle YOLO de **détection** provenant d'une source de confiance, sous le nom `best.pt`.
Redémarrez le serveur, puis exécutez `python scripts/inspect_model.py` depuis la racine du projet.
Vérifiez les classes réellement affichées et la compatibilité de la version d'Ultralytics.

Sans poids personnalisé compatible, un fichier général `yolov8n.pt` placé à la racine est utilisé s'il existe.
Pour le télécharger volontairement : `python scripts/download_demo_model.py`.

Un fichier `.pt` est un artefact logiciel à charger uniquement depuis une source de confiance.
Il ne se téléverse jamais via le formulaire d'image. Les poids sont exclus de l'archive de livraison.
