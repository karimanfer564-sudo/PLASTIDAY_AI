# Trame commentée du rapport BTS

**Titre proposé : Système intelligent de contrôle qualité visuel industriel — PLASTIDAY SARLAU**

Cette trame est un support à compléter avec votre travail, les consignes de l'établissement
et les documents réels de l'entreprise. Elle ne constitue pas un rapport de stage attestant
d'activités ou de résultats industriels déjà réalisés.

## 1. Introduction et objectifs

Texte de départ à adapter :

> Ce projet étudie la réalisation d'un prototype local d'inspection visuelle assistée
> par intelligence artificielle. L'application permet de transmettre une image à un
> modèle de détection, d'afficher ses résultats et de présenter leurs limites à
> l'utilisateur. Le travail porte sur l'intégration d'une interface web, d'une API
> Python, de contrôles sur les fichiers et d'un moteur d'inférence. La validation
> de défauts propres à un produit exige un modèle et des données représentatives,
> qui ne sont pas disponibles dans la version initiale.

Objectifs observables : importer une image valide ; réaliser une inférence locale ;
afficher classes, boîtes et scores exacts ; refuser les fichiers invalides ; expliquer
un modèle manquant ; conserver la distinction entre détection et conformité.

## 2. Présentation de l'entreprise

| Information | État des connaissances et source attendue |
|---|---|
| Nom utilisé dans le projet | PLASTIDAY SARLAU, fourni par le cahier des charges |
| Adresse officielle et statut détaillé | Non vérifiés ; demander un document d'entreprise |
| Activités et produits exacts | Non vérifiés ; ne pas déduire une gamme à partir du nom |
| Chaîne de fabrication | À documenter avec le responsable et les observations autorisées |
| Organisation du contrôle qualité | À documenter avec un entretien ou une procédure officielle |
| Normes et critères de rejet | À fournir et à faire confirmer |
| Déploiement du prototype en usine | Aucun déploiement attesté dans les documents disponibles |

Ajouter une présentation sourcée et les seules illustrations autorisées. Ne pas
introduire de chiffre d'affaires, cadence, défauts constatés ou histoire de l'entreprise
sans référence vérifiable.

## 3. Problématique industrielle

Formulation proposée : « Comment construire un outil d'aide à l'inspection visuelle
qui restitue fidèlement les prédictions d'un modèle tout en évitant de confondre une
détection informatique avec une décision de conformité industrielle ? »

Décrire ensuite le besoin réel confirmé par l'entreprise : pièce, étape d'inspection,
défauts recherchés, utilisateur, environnement et contraintes. Les bénéfices possibles
doivent rester des hypothèses tant qu'ils ne sont pas mesurés.

## 4. Analyse du besoin et exigences

Présenter les fonctions attendues : sélection d'image, aperçu, analyse, annotations,
seuil, informations modèle, erreurs, export. Ajouter les exigences de fonctionnement
local, d'interface française et de simplicité pour la démonstration.

Inclure une matrice exigence → composant → test à partir du README et du plan de test.
Expliquer pourquoi aucune statistique de production ou fausse précision ne figure dans
le tableau de bord.

## 5. Solution et architecture

Décrire le navigateur, les fichiers statiques, FastAPI, la préparation de l'image,
YOLO et la réponse JSON. Utiliser `ARCHITECTURE.md` comme guide. Expliquer la séparation
interface/backend et l'absence de base de données dans ce prototype.

Comparer brièvement avec Streamlit. Indiquer clairement que le code antérieur n'était
pas joint : la nouvelle application respecte les fonctions décrites mais n'est pas
le résultat d'un audit de fichiers Streamlit existants.

## 6. Technologies retenues

Pour chaque outil, donner son rôle dans ce projet, la raison du choix et sa limite.
Exemples : FastAPI documente les endpoints ; Pillow vérifie les images ; OpenCV prépare
les pixels ; Ultralytics expose YOLO ; JavaScript relie l'interaction à l'API.
Consigner les versions réellement utilisées, sans présenter la plus récente comme
automatiquement la meilleure pour le prototype.

## 7. Principes de vision par ordinateur et YOLO

Expliquer en termes simples image/pixels, apprentissage versus inférence, classes,
boîtes, confiance et seuil. Décrire le rôle de l'apprentissage par transfert si un
entraînement est ultérieurement réalisé. Montrer qu'une boîte entourant une bouteille
ne signifie pas que cette bouteille est sans défaut.

## 8. Données et modèle

Dans l'état actuel : modèle général YOLOv8n, aucune donnée industrielle fournie,
aucun apprentissage spécifique effectué. Présenter les classes réellement lues et
l'empreinte des poids utilisés lors des essais.

Si un dataset est ajouté ensuite : origine, autorisations, produit, méthode de
collecte, guide d'annotation, répartition des groupes, prévention des fuites et limites.
Renseigner uniquement les effectifs comptés dans les fichiers réels.

## 9. Traitement d'une image

Décrire les limites de taille, le format détecté, le contrôle du contenu, l'orientation,
la transparence et les conversions RGB/BGR. Expliquer la différence entre dimensions
de l'image et dimension d'entrée du réseau. Décrire les risques sur les petits défauts.

## 10. Communication frontend/backend

Présenter une requête multipart et les champs JSON, sans inscrire des valeurs fictives
comme des mesures. Utiliser une réponse réellement exportée lors d'un essai, clairement
identifiée comme démonstration générale et accompagnée du nom de l'image et du seuil.

## 11. Mise en œuvre et interface

Décrire les principaux fichiers et quelques fonctions clés. Illustrer la sélection,
l'analyse, le résultat et le diagnostic sans modèle. Les captures de la livraison
montrent l'interface créée ; les données de démonstration ne sont pas des données d'usine.

## 12. Méthodologie et résultats des tests

Séparer trois catégories : tests logiciels avec doubles, essais réels du modèle général
et future validation industrielle. Reporter les résultats documentés dans
`RESULTATS_TESTS.md`, avec la date et l'environnement. Expliquer les tests ignorés et
les limites, notamment Windows non exécuté et données industrielles absentes.

Si une validation de défauts est menée plus tard, montrer faux positifs et faux négatifs,
résultats par classe, réglages retenus et critères de comparaison. Ne pas traduire le
nombre de tests logiciels réussis en précision du modèle.

## 13. Limites et analyse critique

Le modèle général n'a pas appris les défauts du produit. Une photographie peut cacher
une zone critique. Un score n'est pas une mesure de conformité. La qualité dépend des
conditions et des données. L'application reste locale, sans audit durable, caméra
industrielle, supervision ni qualification en production.

## 14. Perspectives

| Priorité | Prochaine étape | Preuve attendue avant la suivante |
|---|---|---|
| 1 | Confirmer le produit et les défauts avec l'entreprise | Fiche métier validée |
| 2 | Réunir et annoter des images représentatives | Dataset contrôlé et partitions indépendantes |
| 3 | Entraîner et comparer une méthode adaptée | Résultats sur validation, analyse des erreurs |
| 4 | Évaluer le modèle retenu sur le test indépendant | Rapport reproductible par classe et condition |
| 5 | Essayer un usage supervisé | Retours opérateurs et critères métier respectés |

Les options caméra, segmentation, journalisation, GPU ou base de données ne deviennent
prioritaires que si un besoin vérifié les justifie.

## 15. Conclusion

Texte de départ à adapter :

> Le prototype démontre une chaîne complète entre une interface web et une inférence
> locale, avec restitution des détections et traitement explicite des erreurs. Sa
> contribution principale est une intégration traçable et explicable. Il ne démontre
> pas encore une capacité validée à contrôler les défauts d'un produit industriel.
> La prochaine étape consiste à définir le périmètre métier, constituer les données
> et évaluer un modèle adapté avant toute décision automatique de conformité.

## Annexes conseillées

Manuel Windows, contrat API, plan de test, relevé d'environnement, définitions des
classes, formulaire de validation des annotations, exemples d'erreurs, captures
autorisées et bibliographie officielle. Ajouter les consignes de l'établissement,
les dates réelles et vos contributions personnelles après vérification.
