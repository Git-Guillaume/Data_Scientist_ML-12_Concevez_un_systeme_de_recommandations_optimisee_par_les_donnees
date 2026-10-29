# Résumé de l'étape 1 


## Les données

Deux jeux de données distincts :

- **Agriculture CropYield Dataset** (1M de lignes, 10 colonnes) : 
Données historiques de rendement selon les cultures et les régions. 
Une analyse en composantes principales (ACP) est demandée pour identifier les variables clés.

- **CropYield Prediction Dataset** : 
Données agronomiques et climatiques annuelles (pesticides, pluie, température, rendement.). 
Contient cinq fichiers dont un fichier qui semble être un agrégat des autres.

## Les choix de nettoyage

Chaque fichier a été analysé, nettoyé et au besoin, transformé.

Nettoyage appliqué :
- Suppression des espaces parasites
- Application d'un capitalize pour les en-têtes
- Arrondi des valeurs numériques à 4 chiffres après virgule
- Vérification présence doublon et traitement adéquat après analyse si trouvé
- Idem pour les valeurs manquantes
- Application du bon type de données (numériques, catégorielle...)
- Suppression des colonnes et informations non pertinentes

Point particulier:
- Suppression des 231 rendements négatifs du fichier `df_crop_yield` : Un rendement ne pouvant être négatif, on se sépare de ces lignes (les valeurs négatives se concentrent là où la pluie est faible, sans engrais ni irrigation : ce sont du bruit, pas des fautes de signe.)
- `df_temperature` : identification de valeurs négatives, mais après vérification, conservation de celle-ci (pays froids comme Canada, Russie...)
- Toujours dans `df_temperature` : application de la moyenne par pays pour obtenir une clef unique, car la table contenait plusieurs mesures par années.
- `df_rainfall` : fusion des valeurs par pays, car valeur constante sur la période.
- Conversion du rendement `df_yield` et `df_yield_df` en tonnes par hectare (t/ha).
- Code Area et code Item présent dans `df_yield` mis de côté dans un fichier à part afin de faciliter de futures fusions.


Après nettoyage et analyse, certaines étapes supplémentaires ont été effectuées pré-fusion :
- Uniformisation de la liste des pays pour qu'elle concorde entre nos différents dataframe
- Suppression de l'agrégat des pays **China** pour éviter le double comptage
- Suppression des 10 pays absents des trois sources de données
- Sélection d'une période commune (1990-2013) en définissant une période commune aux quatre fichiers (`df_pesticides` 1990 (début), `df_temperature` 2013 (fin)) afin de ne pas devoir imputer les valeurs et ainsi potentiellement biaiser les résultats.


## La stratégie de fusion

Construction d'un jeu de donnée fusionné avec les différents fichiers de CYP (pesticide, pluie, temperature, rendement) `df_cyp` basé sur les clefs `Area` & `Year`.
Comparaison de ce dernier avec le fichier pré-fusionné identifié lors de l'analyse. Celui-ci répétait les valeurs du rendement pour chaque température, gonflant ainsi ses lignes. 
Après agrégation, le fichier contient 13130 lignes, et notre fichier `df_cyp` contient 3362 observations supplémentaires non investiguées. Les variables rendement, pesticides et pluie sont identiques, la température est différente sur 1 085 lignes sur 13 130 (8 %).

La fusion avec les données issues d'ACY n'est pas possible, le fichier ne contenant pas de pays ni d'années. Ne possédant donc pas de clefs communes, nous utiliserons ce jeu pour identifier les variables clefs lors de l'ACP.


**Bilan de la fusion `df_cyp`** :

| Élément | Valeur |
|---|---|
| Lignes de rendement sur 1990-2013 (après retrait de la Chine agrégée et des 10 pays) | 25210 |
| Lignes conservées | 16492 (65%) |
| Pays / Culture| 119 / 10 |
| Perte propre à chaque variable | Température 26 %, Pesticides 15 %, Pluie 4,5 % |

## Les variables clefs

**ACY** : pluie > engrais > irrigation

**CYP** : température > pesticide > pluie (à nuancer car les corrélations faibles)

Les deux jeux ne concordent pas dans l'identification des variables clefs, CYP ne confirme pas l'analyse ACY.

Lors de l'Analyse en Composantes Principale (ACP) et lors de la comparaison, des indices nous font penser que le jeu ACY est simulé (variables uniformes et indépendantes, rendement identique pour toutes les cultures, sols et météo, valeurs négatives de type bruit) et ne peut donc pas servir de base d’entraînement.
L’ACP montre qu’aucune réduction de dimension n’est possible, les variables explicatives étant presque indépendantes.


On fait donc le choix de poursuivre la phase d'entraînement du ou des modèles avec le jeu de données fusionnées CYP car le jeu ACY ne possède pas de clefs de jointure et la culture n'a aucun effet ce qui rendrait la fonction demandée `/recommend` inutile.

CYP ne contient ni engrais ni irrigation. Nous retenons comme proxys les pesticides (intensification de l’agriculture) et la pluie (disponibilité en eau).


## Limites et conséquences pour la modélisation

**Limites** : 
Corrélation n'est pas causalité (la température peut représenter un type de pays), pluie et pesticides sont des valeurs par pays, et seuls les liens linéaires sont mesurés.

Les proxys sont imparfaits : les pesticides sont un total par pays, la pluie est constante par pays, et leur lien avec le rendement est faible.

Une partie des pays producteurs sont écartés faute de température ou de pesticides (35 % des lignes perdues), et la séparation train/test devra se faire par pays pour éviter la fuite de données.

**Conséquence pour l'étape 2** : la culture est une variable explicative essentielle, et les relations dépendent de la culture, ce qui oriente vers des modèles non linéaires.


## Livrables 

- 1_exploration_nettoyage.ipynb
- CYP_yield_merged.csv
- correspondance_codes.csv