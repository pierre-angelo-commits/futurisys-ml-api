# Base de données

PostgreSQL 17, créée par [`scripts/create_db.py`](../scripts/create_db.py). Les tables sont définies avec SQLAlchemy dans [`tables.py`](../src/futurisys_api/tables.py).

## Schéma

```mermaid
erDiagram
    employees ||--o{ model_inputs : "peut faire l'objet de"
    model_inputs ||--o| model_outputs : "reçoit"

    employees {
        integer id_employee PK
        mixed variables "25 variables du modèle"
        varchar a_quitte_l_entreprise "Oui ou Non : réalité observée"
    }
    model_inputs {
        uuid id PK
        integer id_employee FK "vide si saisie libre"
        mixed variables "25 variables du modèle"
        timestamptz cree_le
    }
    model_outputs {
        uuid input_id PK, FK
        varchar version_modele
        double seuil
        double probabilite_depart
        boolean risque_depart
        timestamptz cree_le
    }
```

Les 25 variables sont de vraies colonnes typées, identiques dans `employees` et `model_inputs`. La liste complète figure dans [`features.py`](../src/futurisys_api/features.py).

## Parcours d'une prédiction

1. L'API valide les données reçues.
2. Elle les enregistre dans `model_inputs` et valide la transaction.
3. Elle relit la ligne en base et l'envoie au modèle.
4. Elle enregistre la réponse dans `model_outputs`, puis la renvoie.

Le modèle ne reçoit donc que des données présentes en base. Si le calcul échoue, la demande reste visible, sans sortie associée :

```sql
SELECT i.id, i.cree_le
FROM model_inputs i
LEFT JOIN model_outputs o ON o.input_id = i.id
WHERE o.input_id IS NULL;
```

## Droits d'accès

| Compte | Usage | Droits |
|---|---|---|
| `postgres` | `create_db.py` et tests uniquement | Administration |
| `futurisys_api` | API | Lecture des 3 tables, ajout dans `model_inputs` et `model_outputs` |

L'API ne peut ni modifier ni supprimer l'historique. Les tests le vérifient.

## Choix techniques

- **Entrées et sorties séparées** : une demande existe avant sa réponse, ce qui rend les échecs visibles.
- **Colonnes plutôt que JSON** : types et valeurs autorisées sont contrôlés par PostgreSQL.
- **Seuil et version enregistrés** avec chaque sortie : une prédiction reste explicable après un changement de modèle.
- **Index** sur `cree_le` (historique) et `id_employee` (suivi d'un employé).

## Interroger la base

```bash
python scripts/query_db.py resume
python scripts/query_db.py predire 1 2 4
python scripts/query_db.py exporter data/exemples/echanges_modele.csv
```

Un export réel de 10 échanges est fourni dans [`data/exemples/echanges_modele.csv`](../data/exemples/echanges_modele.csv).
