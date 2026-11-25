[![CI](https://github.com/Git-Guillaume/Data_Scientist_ML-12_Concevez_un_systeme_de_recommandations_optimisee_par_les_donnees/actions/workflows/ci.yml/badge.svg)](https://github.com/Git-Guillaume/Data_Scientist_ML-12_Concevez_un_systeme_de_recommandations_optimisee_par_les_donnees/actions/workflows/ci.yml)
![Docker Build](https://img.shields.io/badge/Docker%20build-configur%C3%A9-blue?logo=docker)
![Python](https://img.shields.io/badge/Python-3.14-blue?logo=python)

# README 




## CI/CD - Intégration continue

Le projet utilise GitHub Actions pour automatiser
l'entraînement du modèle, les tests et la construction
de l'image Docker de l'API.

### Pipeline automatisé

À chaque Push sur `main` ou Pull Request :

1. Récupération du code source.
2. Installation des dépendances avec uv.
3. Entraînement et évaluation du modèle.
4. Exécution des tests unitaires avec pytest.
5. Sauvegarde du modèle entraîné.
6. Construction de l'image Docker de l'API.
7. Vérification du démarrage de l'API via son endpoint `/health`.

Après validation, lors d'un Push sur `main` :

8. Publication de l'image Docker sur Docker Hub.
9. Attribution de deux tags :
   - `latest` : dernière version disponible.
   - `SHA` : identifiant du commit Git associé.

### Technologies utilisées

- GitHub Actions : orchestration du pipeline.
- uv : gestion des dépendances Python.
- pytest : tests unitaires.
- Docker : conteneurisation de l'API.
- Docker Hub : stockage des images Docker.

### Sécurité

Les identifiants Docker Hub sont stockés dans les
GitHub Actions Secrets.

L'image Docker est publiée dans un dépôt privé.
Aucun identifiant sensible n'est présent dans le code source.
