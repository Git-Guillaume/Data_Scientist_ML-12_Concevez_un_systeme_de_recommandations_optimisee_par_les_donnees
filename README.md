# Système de recommandations pour une agriculture optimisée par les données

[![CI](https://github.com/Git-Guillaume/Data_Scientist_ML-12_Concevez_un_systeme_de_recommandations_optimisee_par_les_donnees/actions/workflows/ci.yml/badge.svg)](https://github.com/Git-Guillaume/Data_Scientist_ML-12_Concevez_un_systeme_de_recommandations_optimisee_par_les_donnees/actions/workflows/ci.yml)
![Docker Build](https://img.shields.io/badge/Docker%20build-configur%C3%A9-blue?logo=docker)
![Python](https://img.shields.io/badge/Python-3.14-blue?logo=python)

Prototype réalisé pour **Agritech Answers** : une application web qui aide les agriculteurs à **estimer le rendement** d'une culture et à **comparer les cultures** possibles dans un pays donné.

- **Prédiction** : pays, culture et année (climat facultatif) → rendement attendu en t/ha.
- **Recommandation** : pays et année → cultures disposant d'un historique dans ce pays, classées par rendement prédit décroissant.

Le projet couvre l'ensemble de la chaîne : exploration et consolidation des données, entraînement et suivi avec MLflow, API FastAPI, interface Streamlit, tests automatisés, conteneurisation Docker et pipeline CI/CD avec GitHub Actions.

---

## Sommaire

- [Architecture](#architecture)
- [Données](#données)
- [Modèle et résultats](#modèle-et-résultats)
- [API](#api)
- [Interface Streamlit](#interface-streamlit)
- [Installation et utilisation](#installation-et-utilisation)
  - [Prérequis](#prérequis)
  - [Récupération du projet](#récupération-du-projet)
  - [Installation des dépendances](#installation-des-dépendances)
  - [Entraînement du modèle](#entraînement-du-modèle)
  - [Lancement en local sans Docker](#lancement-en-local-sans-docker)
  - [Lancement avec Docker Compose](#lancement-avec-docker-compose)
- [Tests](#tests)
- [Suivi des expériences avec MLflow](#suivi-des-expériences-avec-mlflow)
- [Pipeline CI/CD](#pipeline-cicd)
- [Limites connues](#limites-connues)
- [Structure du dépôt](#structure-du-dépôt)
- [Auteur](#auteur)

---

## Architecture

```mermaid
flowchart LR
    D["Jeu de données consolidé<br/>CSV"] --> T["Entraînement<br/>src/ml/train.py"]
    T --> M["Modèle entraîné<br/>models/rf.joblib"]
    M --> A["API FastAPI<br/>src/api"]
    D --> A
    A <--> S["Interface Streamlit<br/>src/streamlit"]
    G["GitHub Actions"] -->|Entraînement et tests| C["Construction des deux images Docker"]
    C --> H["Dépôt privé Docker Hub"]
```

- **Back-end** : l'API FastAPI charge le modèle entraîné et expose les routes de prédiction et de recommandation.
- **Front-end** : l'interface Streamlit ne contient pas de logique de machine learning ; elle interroge l'API et présente les résultats.
- **Pipeline CI/CD** : GitHub Actions réentraîne le modèle à partir du jeu de données consolidé, exécute les tests, construit et vérifie les deux images Docker, puis les publie sur Docker Hub lors d'un `push` sur `main`.

---

## Données

Deux jeux de données ont été analysés. Les détails de l'exploration et du nettoyage sont disponibles dans le notebook `notebooks/1_exploration_nettoyage.ipynb`.

| Jeu de données | Contenu | Utilisation |
|---|---|---|
| **Agriculture CropYield Dataset (ACY)** | Environ 1 million de lignes : culture, région, sol, météo, engrais, irrigation et rendement. Ne contient ni pays ni année. | Analyse exploratoire et analyse en composantes principales (ACP) pour étudier les variables liées au rendement. |
| **CropYield Prediction Dataset (CYP)** | Rendement, pesticides, pluie et température par pays, culture et année. | Construction du jeu d'entraînement. |

### Choix de fusion

Le jeu ACY ne contient aucune clé de jointure avec CYP (pas de pays ni d'année). De plus, la culture n'y présente pas d'effet visible sur le rendement : un modèle entraîné sur ACY classerait les cultures à égalité.

Le modèle est donc entraîné sur le jeu **CYP consolidé**. Le jeu ACY est utilisé pour l'analyse exploratoire et l'ACP.

L'ACP montre que les variables explicatives d'ACY sont presque indépendantes entre elles, sans réduction de dimension évidente. La pluie, l'engrais et l'irrigation sont les variables les plus liées au rendement. Plusieurs caractéristiques (variables uniformes ou indépendantes, rendement identique pour toutes les cultures et valeurs négatives pouvant relever du bruit) suggèrent qu'ACY est probablement un jeu simulé.

### Jeu de données consolidé

Fichier de référence : `data/02_traitee/CYP_yield_merged.csv`.

- Période couverte : 1990–2013 (période déterminée par la disponibilité des données sur les pesticides et la température).
- **16 492 lignes**, **119 pays** et **10 cultures**.
- Environ 65 % des lignes de rendement de la période ont été conservées.
- Variables : `Area`, `Item`, `Year`, `Pesticide(t)`, `Avg_temp(c)`, `Avg_rainfall(mm/Y)`, `Yield(t/ha)`.

Principales opérations de préparation :

- Pluie rattachée au pays (valeur constante par pays).
- Température moyennée par pays et année.
- Agrégat « China » retiré pour éviter le double comptage.
- Pays absents des sources climatiques écartés.
- Rendement converti en tonnes par hectare (t/ha).

Les codes FAO des pays et des cultures sont conservés séparément dans le fichier de correspondance : `[À COMPLÉTER : chemin de correspondance_codes.csv]`.

---

## Modèle et résultats

### Protocole expérimental

Le jeu de données est divisé en un ensemble d'entraînement (80 %) et un ensemble de test (20 %), avec stratification sur la culture et une graine aléatoire fixée à 42.

Une validation croisée à 5 plis sur l'ensemble d'entraînement permet de comparer les modèles et de régler les hyperparamètres. L'évaluation finale est réalisée une seule fois sur le jeu de test.

Le prétraitement (encodage One-Hot des variables catégorielles et mise à l'échelle Min-Max des variables numériques) est intégré au pipeline scikit-learn. Il est donc ajusté uniquement sur les données d'entraînement.

### Variables utilisées

Le modèle utilise les variables suivantes :

- Pays.
- Culture.
- Année.
- Quantité de pesticides.
- Température.
- Précipitations.

### Comparaison des modèles

Résultats de la validation croisée sur l'ensemble d'entraînement :

| Modèle | RMSE (t/ha) | MAE (t/ha) | R² |
|---|---:|---:|---:|
| Dummy (moyenne globale) | 7,675 | 5,578 | 0,000 |
| Régression linéaire | 4,035 | 2,787 | 0,723 |
| Gradient boosting | 2,277 | 1,452 | 0,912 |
| **Forêt aléatoire** | **1,378** | **0,703** | **0,968** |

### Réglage des hyperparamètres

La recherche par `GridSearchCV`, avec une validation croisée à 5 plis, retient les paramètres suivants :

- 200 arbres.
- Au moins une observation par feuille.
- 70 % des variables considérées à chaque séparation.

Le RMSE de validation croisée obtenu est de 1,358 t/ha. La forêt aléatoire est peu sensible aux réglages testés : l'écart entre les meilleures combinaisons est inférieur à 1 %.

### Évaluation finale

Sur le jeu de test, le modèle obtient les résultats suivants :

- **RMSE : 1,374 t/ha**
- **MAE : 0,664 t/ha**
- **R² : 0,969**

Ces résultats sont très proches de ceux de la validation croisée ; aucun surapprentissage marqué n'est observé selon ces indicateurs.

### Interprétabilité

L'importance par permutation (calculée sur le jeu de test) et les explications locales SHAP indiquent que :

- Le type de culture est le facteur le plus déterminant.
- Le pays, les pesticides, la température et les précipitations ajustent ensuite la prédiction.
- L'année a une influence plus limitée.

Les contributions décrivent le comportement du modèle et les régularités présentes dans les données ; elles ne démontrent pas de relations causales.

Les détails sont disponibles dans `notebooks/2_construction_optimisation_moteur_prediction.ipynb`.

### Reproductibilité

La reproductibilité repose sur une graine aléatoire fixée, les versions de bibliothèques verrouillées dans `uv.lock` et le script `src/ml/train.py`, qui permet de reproduire l'entraînement et l'évaluation.

---

## API

L'API FastAPI se trouve dans `src/api`. Sa documentation interactive Swagger est disponible sur `/docs`.

### Routes disponibles

| Route | Méthode | Rôle |
|---|---|---|
| `/health` | GET | Vérifie que l'API fonctionne et que le modèle est chargé. |
| `/predict` | POST | Prédit le rendement d'une culture dans un contexte donné. |
| `/recommend` | POST | Classe les cultures par rendement prédit décroissant. |
| `/options` | GET | Retourne les pays, les cultures disponibles par pays et la période des données. |
| `/climat` | GET | Retourne les valeurs climatiques par défaut pour un pays et une année. |

### Prédiction – `POST /predict`

Champs obligatoires :

- `Area` : pays (nom anglais utilisé dans le jeu de données).
- `Item` : culture.
- `Year` : année.

Champs facultatifs :

- `Pesticide` : quantité de pesticides, en tonnes.
- `Temperature` : température, en °C.
- `Precipitation` : précipitations, en mm.

Exemple de requête :

```bash
curl -s -X POST http://127.0.0.1:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"Area": "France", "Item": "Maize", "Year": 2010}'
```

Exemple de réponse :

```json
{
  "Yield": 8.977,
  "source_climat": "donnees_pays_annee",
  "climat_utilise": {
    "Pesticide(t)": 61903.0,
    "Avg_temp(c)": 10.41,
    "Avg_rainfall(mm/Y)": 867.0
  },
  "avertissements": []
}
```

### Recommandation – `POST /recommend`

Champs obligatoires :

- `Area` : pays.
- `Year` : année.

Les champs climatiques sont facultatifs, comme pour la route `/predict`. Seules les cultures disposant d'un historique dans le pays sont classées.

Exemple de requête :

```bash
curl -s -X POST http://127.0.0.1:8000/recommend \
  -H "Content-Type: application/json" \
  -d '{"Area": "France", "Year": 2010}'
```

La réponse contient :

- `classement` : liste des cultures et de leurs rendements prédits, triée par rendement décroissant.
- `source_climat` : origine des données climatiques utilisées.
- `climat_utilise` : valeurs climatiques retenues.
- `avertissements` : éventuels messages de vigilance.

### Comportement et validation

- **Climat manquant** : l'API complète les valeurs à partir du jeu de données. Elle utilise les valeurs du pays pour l'année demandée lorsqu'elles existent, sinon la moyenne du pays.
- **Origine du climat** : `source_climat` indique si les valeurs ont été `fournies`, sont `partielles`, proviennent des `donnees_pays_annee` ou de la `moyenne_pays`.
- **Noms de pays et de cultures** : la recherche est insensible à la casse. En cas d'erreur de saisie, l'API renvoie une erreur `422` avec une suggestion éventuelle.
- **Validation des entrées** : les types et les plages de valeurs sont contrôlés (par exemple, température comprise entre -60 et 60 °C). Une valeur invalide entraîne une réponse `422`.
- **Avertissements** : l'API signale notamment une année hors de la période des données ou une combinaison pays-culture sans historique.
- **Journalisation** : chaque prédiction est enregistrée dans `logs/predictions.jsonl`.

---

## Interface Streamlit

L'interface utilisateur se trouve dans `src/streamlit/streamlit_app.py` et propose deux modes.

- **Prédiction** : sélection du pays, de l'année et de la culture (limitée aux cultures disponibles pour le pays). Le climat peut être renseigné ; les champs sont préremplis avec les valeurs du jeu de données. Le rendement prédit, le climat utilisé et les éventuels avertissements sont ensuite affichés.
- **Recommandation** : sélection du pays et de l'année, puis affichage d'un graphique en barres et d'un tableau des cultures classées par rendement prédit.

L'adresse de l'API est configurable avec la variable d'environnement `API_URL`. En local, sa valeur par défaut est `http://127.0.0.1:8000`. Avec Docker Compose, elle est définie sur `http://api:8000` pour permettre la communication entre les deux services sur le réseau Docker.

Le thème de l'interface est défini dans `.streamlit/config.toml`.

`[À COMPLÉTER : ajouter des captures d'écran des modes Prédiction et Recommandation]`

---

## Installation et utilisation

### Prérequis

- Python 3.14.
- [uv](https://docs.astral.sh/uv/).
- Docker Desktop ou Docker Engine avec Docker Compose v2 pour le lancement conteneurisé.

### Récupération du projet

```bash
git clone <URL_DU_DEPOT>
cd <NOM_DU_PROJET>
```

### Installation des dépendances

À la racine du projet, installer les dépendances définies dans `pyproject.toml` et verrouillées dans `uv.lock` :

```bash
uv sync
```

### Entraînement du modèle

Lancer le script d'entraînement :

```bash
uv run python -m src.ml.train
```

Le script lit `data/02_traitee/CYP_yield_merged.csv`, entraîne la forêt aléatoire, évalue ses performances sur le jeu de test, écrit les métriques dans `models/metrics.json` et enregistre le modèle dans `models/rf.joblib`.

L'enregistrement du modèle est conditionné au respect des seuils de qualité suivants :

- R² supérieur ou égal à 0,95.
- RMSE inférieur ou égal à 1,6.

Ces seuils peuvent être modifiés avec les variables d'environnement `R2_MIN` et `RMSE_MAX`. Si les seuils ne sont pas atteints, le script s'arrête avec un code de sortie 1.

### Lancement en local sans Docker

Dans deux terminaux distincts, depuis la racine du projet :

**Terminal 1 – API FastAPI**

```bash
uv run uvicorn src.api.main:app --reload
```

L'API est accessible sur `http://127.0.0.1:8000` et sa documentation sur `http://127.0.0.1:8000/docs`.

**Terminal 2 – Interface Streamlit**

```bash
uv run streamlit run src/streamlit/streamlit_app.py
```

L'interface est accessible sur `http://localhost:8501`.

Si l'API n'est pas accessible à l'adresse par défaut, définir la variable d'environnement `API_URL` avant de lancer Streamlit.

### Lancement avec Docker Compose

Docker Compose permet de construire et de démarrer les deux services ensemble, tout en assurant leur communication sur un réseau Docker commun.

#### Prérequis

- Docker Desktop ou Docker Engine.
- Docker Compose v2.
- Le fichier du modèle `models/rf.joblib` et le jeu de données `data/02_traitee/CYP_yield_merged.csv` doivent être présents à la racine du projet avant la construction de l'image API.

#### Construction et démarrage

Depuis la racine du projet, exécuter :

```bash
docker compose up --build
```

Cette commande construit les images de l'API et de Streamlit, puis démarre les deux containers. Le service Streamlit attend que le healthcheck de l'API soit validé avant de démarrer.

#### Accès aux services

| Service | URL |
|---|---|
| Interface Streamlit | http://localhost:8501 |
| API FastAPI | http://localhost:8000 |
| Documentation Swagger | http://localhost:8000/docs |
| Santé de l'API | http://localhost:8000/health |

#### Communication entre les services

La variable d'environnement `API_URL`, définie dans le fichier `docker-compose.yml`, permet à Streamlit d'appeler l'API :

```yaml
environment:
  API_URL: http://api:8000
```

Dans cette configuration, `api` correspond au nom du service Docker Compose. Les containers communiquent via le réseau interne Docker ; `localhost` ne doit donc pas être utilisé par Streamlit pour joindre l'API.

#### Commandes utiles

Consulter l'état des containers :

```bash
docker compose ps
```

Consulter les logs des deux services :

```bash
docker compose logs -f
```

Consulter les logs d'un service en particulier :

```bash
docker compose logs -f api
docker compose logs -f app
```

Arrêter et supprimer les containers et le réseau créé par Compose :

```bash
docker compose down
```

Reconstruire les images et redémarrer les services :

```bash
docker compose up --build
```

#### Architecture locale avec Docker Compose

```text
              Utilisateur
                   |
                   v
          Interface Streamlit
              Port 8501
                   |
                   | API_URL=http://api:8000
                   v
             API FastAPI
              Port 8000
                   |
                   v
          Modèle de recommandation
```

Les deux services sont isolés dans leurs propres containers, mais communiquent via le réseau interne créé automatiquement par Docker Compose.

---

## Tests

Lancer l'ensemble des tests depuis la racine du projet :

```bash
uv run pytest -v
```

Les principaux fichiers de tests sont :

- `tests/test_service.py` : fonctions de préparation des entrées (recherche tolérante des noms, complétion du climat) sur une mini-table de référence.
- `tests/test_api.py` : routes de l'API (requêtes valides, types incorrects, valeurs extrêmes, pays inconnu, année hors période et classement trié).
- `tests/test_model.py` : chargement du modèle et de la table de référence, puis vérification d'une prédiction positive.

Les tests d'intégration chargent le vrai modèle et le vrai CSV. Ils s'exécutent après l'entraînement, en local comme dans le pipeline CI/CD.

---

## Suivi des expériences avec MLflow

Les expériences (références, comparaison des modèles, réglage des hyperparamètres et modèle final) sont enregistrées dans l'expérience **« Projet 12 - modélisation »**.

Les informations suivies comprennent notamment les paramètres, les métriques (RMSE, MAE, R²), l'étiquette de phase et une description de l'expérience.

Pour lancer l'interface MLflow avec la base locale SQLite :

```bash
uv run mlflow ui --backend-store-uri sqlite:///mlflow.db --port 5001
```

Ouvrir ensuite `http://localhost:5001`.

La base `mlflow.db` n'est pas versionnée.

![](/Users/guillaume/PyCharmMiscProject/Data_Scientist_ML-12_Concevez_un_systeme_de_recommandations_optimisee_par_les_donnees/rapport/MLFlow_experimentation_capture.png)

---

## Pipeline CI/CD

Le workflow GitHub Actions est défini dans `.github/workflows/ci.yml`.

Il est déclenché automatiquement :

- À chaque `push` sur la branche `main`.
- À chaque Pull Request.

Le pipeline comporte trois jobs successifs.

### Entraînement et tests – `entrainement-et-tests`

Ce job :

- Récupère le code source du dépôt.
- Installe les dépendances avec `uv sync --frozen`.
- Entraîne et évalue le modèle avec `uv run python -m src.ml.train`.
- Ajoute les métriques d'évaluation au résumé de l'exécution GitHub Actions.
- Exécute les tests automatisés avec `pytest`.
- Sauvegarde `models/rf.joblib` comme artefact GitHub Actions pour le job suivant.

Le script d'entraînement fait échouer le pipeline si les seuils de qualité définis ne sont pas atteints.

### Construction et vérification des images – `build-docker`

Ce job dépend de la réussite du job d'entraînement et de tests.

Il :

- Récupère le modèle entraîné sous forme d'artefact.
- Construit l'image Docker de l'API (`agri-api:ci`).
- Construit l'image Docker de Streamlit (`agri-app:ci`).
- Démarre chaque container et vérifie la disponibilité de son endpoint de santé (`/health` pour l'API et `/_stcore/health` pour Streamlit).
- Regroupe les deux images dans une archive `images-docker.tar`.
- Transfère cette archive au job de publication sous forme d'artefact GitHub Actions (conservation d'un jour).

### Publication sur Docker Hub – `Deploiement`

Ce job s'exécute uniquement après un `push` réussi sur la branche `main`. Il ne publie pas les images lors d'une Pull Request.

Il :

- Télécharge l'archive contenant les deux images Docker.
- Recharge les images avec `docker load`.
- Se connecte à Docker Hub à l'aide des secrets GitHub.
- Publie les deux images dans le même dépôt Docker Hub privé, avec des tags distincts.

Les tags publiés sont les suivants :

| Composant | Tag latest | Tag associé au commit |
|---|---|---|
| API FastAPI | `api-latest` | `api-<SHA>` |
| Interface Streamlit | `streamlit-latest` | `streamlit-<SHA>` |

`<SHA>` correspond aux sept premiers caractères de l'identifiant du commit Git. Les tags versionnés permettent de retrouver une version précise de chaque image ; les tags `latest` désignent la dernière version publiée du composant correspondant.

### Secrets GitHub requis

Deux secrets doivent être configurés dans le dépôt GitHub pour autoriser la publication sur Docker Hub :

| Secret | Description |
|---|---|
| `DOCKERHUB_USERNAME` | Identifiant du compte Docker Hub. |
| `DOCKERHUB_TOKEN` | Jeton d'accès Docker Hub disposant des droits nécessaires à la publication. |

Ils sont à renseigner dans **Settings → Secrets and variables → Actions**.

Les identifiants ne sont jamais stockés directement dans le code source.

### Principes du pipeline

- **Validation avant publication** : les tests et les vérifications de démarrage doivent réussir avant la publication des images.
- **Images séparées** : l'API et l'interface Streamlit sont construites et publiées indépendamment.
- **Traçabilité** : chaque publication possède un tag `latest` et un tag associé au commit Git.
- **Sécurité** : les identifiants Docker Hub sont stockés dans les secrets GitHub.

`[À COMPLÉTER : ajouter une capture d'écran d'une exécution complète dans l'onglet Actions]`

---

## Limites connues

- **Périmètre temporel et géographique** : le modèle couvre les 119 pays et les années 1990 à 2013 du jeu de données. Pour une année postérieure, il prédit à partir des relations apprises sur les années disponibles ; il ne prolonge pas une tendance temporelle. Pour un pays absent du jeu, aucune prédiction n'est disponible.
- **Découpage aléatoire** : le jeu de test est tiré parmi les mêmes pays et les mêmes années que l'ensemble d'entraînement. Les scores mesurent donc la qualité des prédictions sur des cas proches de ceux observés, ce qui est plus indulgent qu'une véritable prévision sur des années futures.
- **Variables de contexte** : les pesticides représentent un total par pays et non une dose par hectare ; la pluie est constante par pays. Ces variables décrivent un contexte national plutôt qu'une parcelle et peuvent notamment aider le modèle à reconnaître le pays. Elles ne doivent pas être interprétées comme des leviers agronomiques.
- **Climat par défaut** : lorsqu'il n'est pas renseigné, le climat est repris des données du pays (valeurs de l'année demandée lorsqu'elles existent, sinon moyenne du pays). Cela reste une approximation.
- **Rendement et rentabilité** : le classement de `/recommend` est fondé sur le rendement en t/ha. Les cultures produisant beaucoup de tonnes par hectare (par exemple la pomme de terre ou le manioc) peuvent arriver en tête sans être plus rentables. Le modèle ne prend en compte ni les prix ni les coûts.
- **Précision relative** : une erreur d'environ 1 t/ha peut être négligeable pour une culture à fort rendement et importante pour une culture à faible rendement.
- **Corrélation et causalité** : les explications du modèle décrivent des régularités dans les données ; elles ne démontrent pas de causalité.
- **Jeu ACY** : ce jeu semble probablement simulé au regard de ses caractéristiques statistiques. Les conclusions tirées de son analyse doivent être interprétées avec prudence.
- **Jeu de test** : il a été consulté une première fois avec une configuration de réglages qui ne provenait pas de la recherche d'hyperparamètres, avant d'être remplacée par la configuration retenue. Aucun choix final n'a été effectué à partir des résultats du jeu de test.

---

## Structure du dépôt

```text
.
├── .github/
│   └── workflows/
│       └── ci.yml                 # pipeline CI/CD
├── .streamlit/
│   └── config.toml                # thème de l'interface
├── data/
│   ├── 01_brute/                  # jeux de données d'origine (non versionnés)
│   └── 02_traitee/
│       └── CYP_yield_merged.csv   # jeu consolidé
├── models/                        # rf.joblib et metrics.json (générés)
├── notebooks/
│   ├── 1_exploration_nettoyage.ipynb
│   └── 2_construction_optimisation_moteur_prediction.ipynb
├── src/
│   ├── api/                       # API FastAPI
│   ├── streamlit/                 # interface Streamlit
│   └── ml/
│       └── train.py               # pipeline d'entraînement
├── tests/                         # tests pytest
├── docker-compose.yml             # orchestration locale des services
├── pyproject.toml
└── uv.lock
```

---
## Synthèse

Un rapport est disponible à la lecture depuis ```rapport / Synthese.pdf```

---

## Auteur

**Guillaume RACKOW** — projet réalisé dans le cadre de la formation OpenClassrooms, parcours Data Scientist / Machine Learning (projet 12).
