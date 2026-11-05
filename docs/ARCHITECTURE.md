# Comprendre l'application

## Le trajet d'une image

1. **Sélection** — `static/app.js` conserve le fichier choisi et crée une URL temporaire
   dans le navigateur pour l'aperçu. Cette étape ne réalise aucune prédiction.
2. **Envoi** — le clic sur « Lancer l'analyse » construit un `FormData` avec l'image et
   le seuil, puis utilise `fetch()` pour appeler `/api/inspect` sur le même serveur.
3. **Limite HTTP** — `UploadLimitMiddleware` refuse un corps excessif avant le parseur
   multipart. La limite inclut 64 Kio pour l'enveloppe autour du fichier.
4. **Validation** — l'endpoint lit au plus 12 Mio + 1 octet, ferme le fichier multipart
   puis appelle `decode_image()`. Pillow identifie le contenu réel et vérifie le décodage,
   les dimensions et l'absence d'animation.
5. **Préparation** — l'orientation EXIF est appliquée, la transparence est composée sur
   du blanc, l'image est convertie en RGB. OpenCV produit ensuite un tableau BGR.
6. **Inférence** — le modèle déjà chargé calcule les sorties sur CPU. Ultralytics gère
   la mise à l'échelle de l'entrée réseau. Les boîtes retournées se rapportent à l'image
   fournie, pas à un carré de 150 × 150 utilisé comme heuristique.
7. **Extraction** — `boxes.xyxy`, `boxes.conf` et `boxes.cls` sont lus. Les identifiants
   sont associés aux noms effectivement présents dans le modèle. Les valeurs non finies
   et les sorties incohérentes provoquent une erreur.
8. **Annotation et règles** — Pillow dessine un rectangle pour chaque détection réelle.
   Les numéros renvoient aux lignes de résultats. La règle éventuelle signale une classe
   ciblée ; elle ne certifie pas le produit.
9. **Réponse** — le contrat `InspectionResponse` organise le JSON, qui inclut une image
   annotée base64. Le navigateur met à jour la vue et les résultats.

## Pourquoi une API ?

Une API est un point d'entrée documenté pour échanger des données. L'interface demande
une analyse ; Python effectue le calcul et retourne des informations structurées. Cette
séparation permet de tester les images et erreurs sans cliquer dans un navigateur. Elle
permettrait aussi de remplacer l'interface plus tard tout en gardant le moteur.

## Démarrage et modèle

Le cycle de vie FastAPI appelle `ModelService.load()` une seule fois au démarrage. Les
poids sont locaux, choisis dans un ordre fixe. Le serveur reste disponible si aucun
poids ne peut être chargé. Remplacer un fichier `.pt` nécessite un redémarrage.

La tâche du modèle doit être `detect`. Les classes et le SHA-256 des octets sont lus
dans les fichiers réels. Le hash sert à identifier un modèle dans un export et à
empêcher une ancienne règle d'être appliquée à des poids différents ; il ne prouve pas
à lui seul que le fichier provient d'un auteur digne de confiance.

Les réglages Ultralytics désactivent l'installation automatique et les fonctions de
synchronisation pour le processus d'inférence. L'application utilise des chemins de
poids existants et ne fournit pas d'URL d'image à YOLO. Le seul script de téléchargement
de poids s'exécute explicitement en ligne de commande.

## Concurrence et erreurs

Le décodage et l'inférence synchrones sont déportés vers un thread pour ne pas bloquer
la boucle de service HTTP. Un verrou protège l'unique objet YOLO : une deuxième
inférence simultanée reçoit `429`. Le verrou est libéré même si l'inférence échoue.
La page de statut peut donc continuer à répondre pendant une analyse.

Une erreur n'est jamais transformée en résultat positif. La page efface les résultats
anciens avant une nouvelle analyse. En cas de déconnexion ou d'échec, elle affiche un
message explicite. Les valeurs d'un exemple de test ne sont accessibles que dans les
tests, via une injection de dépendance explicite ; aucun mode de démonstration simulée
n'existe dans le serveur lancé par Uvicorn.

## Limites de confiance

Les noms de fichiers restent du texte d'affichage et ne deviennent pas des chemins.
Les classes et noms de fichiers sont insérés dans la page avec `textContent`.
Les poids et règles sont fournis localement par le responsable du projet, jamais par
le formulaire d'image. L'écoute et les hôtes admis sont locaux. L'absence d'authentification
et de journalisation durable rend cette configuration inadaptée à une ouverture publique.

## Lire le code dans cet ordre

Commencer par les types dans `schemas.py`, suivre l'endpoint `inspect_image()` dans
`app.py`, puis `decode_image()` et `ModelService.inspect()`. Lire ensuite `analyze()`
et `renderResult()` dans le JavaScript. Terminer par `rules.py`, les tests et les CSS.
Chaque fichier traite une responsabilité distincte ; il n'est pas nécessaire de tout
mémoriser pour expliquer le projet au jury.
