# Préparer la soutenance BTS

Support : plan de présentation, scénario de démonstration et entraînement oral.
Ce document est une trame, pas un fichier PowerPoint déjà mis en page.

## Proposition de 12 diapositives

| Diapositive | Message central | Contenu ou visuel recommandé |
|---|---|---|
| 1. Titre | Inspection visuelle assistée par IA | PLASTIDAY SARLAU, BTS DIA, votre nom et dates vérifiés |
| 2. Contexte | Un besoin métier à documenter | Faits confirmés de l'entreprise ; distinguer les informations encore à obtenir |
| 3. Problème | Détecter n'est pas certifier | Limites d'une simple heuristique de contours et d'un résultat chiffré fixe |
| 4. Objectifs | Une chaîne complète et explicable | Importer, calculer, restituer, signaler les erreurs, documenter les limites |
| 5. Architecture | Le navigateur dialogue avec Python | Interface, API, validation, modèle local, JSON ; schéma simple réalisé dans PowerPoint |
| 6. Modèle et données | La capacité dépend de l'entraînement | Poids réellement utilisés, classes, absence de dataset industriel dans cette version |
| 7. Interface | L'opérateur voit le modèle et ses limites | Capture `captures/interface-desktop.png`, si présente |
| 8. Démonstration | Une image produit de vraies sorties | Capture `captures/interface-resultat.png`, poids et seuil visibles ; exemple général annoncé |
| 9. Tests | Fonctionnement logiciel ≠ performance industrielle | Résultats exécutés dans `RESULTATS_TESTS.md` et périmètre exact |
| 10. Limites | Aucun verdict OK automatique | Absence de produit, défaut non appris, mauvaise visibilité, scores non calibrés |
| 11. Prochaines étapes | Construire les preuves manquantes | Définir défauts, annoter, séparer les lots, entraîner, tester, revoir les erreurs |
| 12. Conclusion | Un prototype prêt à être étudié et amélioré | Ce qui fonctionne et ce qui reste à valider ; questions |

Conseils de mise en page : fond blanc, titres bleu marine, un accent bleu, 3 à 5 idées
maximum par page. Une capture lisible vaut mieux qu'une capture complète trop petite.
Ne pas ajouter un graphique de précision ou un taux de rejet sans résultats réels.

## Démonstration en 4 minutes

Préparer à l'avance l'environnement, les poids et une image de démonstration autorisée.
Lancer le serveur sans `--reload`. Éviter d'installer les dépendances devant le jury.

1. **30 secondes :** montrer le statut et le nom des poids. Dire explicitement si le
   modèle est général ou industriel, et ce qui a été validé.
2. **45 secondes :** choisir une image, expliquer le seuil et lancer l'analyse.
3. **60 secondes :** comparer originale et détections ; relier un repère à sa classe,
   son score et sa boîte. Expliquer que le score n'est pas la probabilité de conformité.
4. **45 secondes :** exporter le JSON et montrer modèle, seuil, date et empreinte.
5. **60 secondes :** montrer une image sans détection et la mention de conformité
   indisponible, puis résumer les tests et données encore nécessaires.

Plan de secours : captures et résultats déjà exportés. Les annoncer comme un essai
enregistré, pas comme une inférence en direct. Si le calcul échoue, montrer le message
et expliquer la cause avec le terminal ; ne jamais remplacer l'échec par un faux succès.

## Texte oral court en français — environ 2 minutes

« Bonjour. Mon projet porte sur un système d'inspection visuelle assistée par
intelligence artificielle pour un cas d'usage présenté sous le nom de PLASTIDAY SARLAU.
L'objectif est de permettre à un opérateur de choisir une image, de l'analyser et
d'examiner les détections produites par un modèle.

J'ai organisé la solution en deux parties. L'interface est réalisée en HTML, CSS et
JavaScript. Elle communique avec un serveur Python utilisant FastAPI. Le serveur
vérifie d'abord le fichier : son contenu, son format, ses dimensions et sa taille.
Il prépare ensuite les pixels avant de lancer YOLO localement.

YOLO retourne des boîtes, des classes et des scores de confiance. L'application
restitue ces informations dans une image annotée et une liste. Elle permet aussi
d'exporter le résultat avec l'identifiant du modèle et le seuil utilisé.

La distinction la plus importante concerne les limites du modèle. Dans la version
initiale, le modèle général détecte des catégories d'objets. Il n'a pas été entraîné
sur les défauts propres à nos produits. Détecter une bouteille ne signifie donc pas
qu'elle est conforme. De même, aucune détection ne signifie pas automatiquement
qu'il n'existe aucun défaut.

Les tests vérifient le fonctionnement de l'application, les erreurs et de vraies
inférences générales. Ils ne remplacent pas une validation industrielle. La suite
du travail consiste à définir les défauts avec l'entreprise, recueillir et annoter
des images représentatives, puis évaluer un modèle adapté sur des données indépendantes.
Le prototype constitue ainsi une base explicable pour poursuivre ce projet. »

Adapter les pronoms et les contributions à votre travail réel. N'affirmez pas avoir
collecté des images, réalisé un stage précis ou entraîné un modèle si cela n'a pas eu lieu.

## Questions probables du jury

| Question | Réponse à comprendre, pas à réciter mécaniquement |
|---|---|
| Où est l'intelligence artificielle ? | Dans le réseau YOLO exécuté par PyTorch ; l'interface n'invente pas de décision |
| Qu'est-ce que l'inférence ? | Utiliser des poids appris pour calculer une prédiction sur une nouvelle image |
| Avez-vous entraîné ce modèle ? | Le modèle général a été préentraîné ; aucun entraînement industriel n'a été réalisé dans cette livraison |
| Pourquoi un score élevé ne garantit-il pas la conformité ? | Il concerne une détection selon le modèle, pas tous les contrôles nécessaires sur le produit |
| Que signifie zéro détection ? | Rien n'a dépassé le seuil parmi les classes connues ; le produit peut être absent, mal visible ou porter un défaut inconnu |
| Pourquoi YOLOv8n ? | Un détecteur général compact choisi pour une démonstration locale ; son adéquation à des défauts spécifiques reste à évaluer |
| Pourquoi FastAPI ? | Une API claire entre interface et calcul, une documentation interactive et des tests sans navigateur |
| Pourquoi OpenCV et Pillow ? | Pillow décode et prépare l'image ; OpenCV convertit RGB en BGR pour le tableau d'entrée |
| Que devient l'image ? | Elle est traitée localement ; l'application ne la sauvegarde pas volontairement, sauf export demandé par l'utilisateur |
| Comment mesurer la qualité ? | Avec des annotations vérifiées, un test indépendant et l'analyse des faux positifs/faux négatifs par classe |
| Que change le seuil ? | Un seuil plus élevé retient moins de détections et peut aussi masquer des défauts ; le choisir sur validation |
| Quand pourrait-on afficher OK/NOK ? | Après validation du modèle et des règles métier, en vérifiant aussi présence, visibilité et couverture des contrôles |
| Comment remplacer le modèle ? | Poids de confiance dans `models/best.pt`, redémarrage, lecture des classes et nouveaux tests |
| Est-ce prêt pour une usine ? | C'est un prototype local ; l'intégration, la validation et les procédures d'exploitation restent à construire |

## Glossaire rapide

- **Backend :** partie serveur qui réalise le traitement et répond aux requêtes.
- **Frontend :** interface visible et interactive dans le navigateur.
- **Endpoint :** adresse d'une fonction de l'API, comme `/api/inspect`.
- **JSON :** format texte structuré transportant les résultats.
- **Poids :** paramètres appris du réseau, stockés ici dans un fichier `.pt`.
- **Classe :** catégorie que le modèle a appris à reconnaître.
- **Boîte englobante :** rectangle localisant une détection.
- **SHA-256 :** empreinte du fichier permettant d'identifier les poids utilisés.
- **Faux négatif :** défaut réel non signalé ; **faux positif :** alerte sans défaut correspondant.
