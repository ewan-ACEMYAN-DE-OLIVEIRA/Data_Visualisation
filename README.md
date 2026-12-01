# Data_Visualisation

# Script Python (Poc)
Afin d'avoir un jeu de données de tests, **avec des données aléatoires**, veuillez executer le fichier `gen_date.py`
```bash
python gen_data.py
```

## format des données attendues 

```mermaid
classDiagram
    class Data{ 
        Lien
        Date
        Lieu_geographique
        Type [video surveillance, réseau social, encyclopédie, archive, etc]
        Source 
        License
        Auteur
    }
```
<u>Le type</u> peut être parmi ces types et d'autres si vous le jugez pertinent : vidéo surveillance, image web, archive, etc".
<u>La source</u> nous donnerais le site/plateforme de l'image, par exemple Instagram, YouTube, Arte, etc.
<u>Auteur</u>, une personne, par exemple un article de *Le monde* a pour source *Le monde* et comme Auteur le nom de la personne ayant écrit l'article.

Toutes ces données seront attendues en fichier format `.csv`. 
