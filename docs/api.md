# API

Documentation interactive : `/docs` (Swagger). Schéma : `/openapi.json`.

| Méthode | Route | Rôle | Clé |
|---|---|---|---|
| GET | `/health` | État de l'API et de la base | Non |
| GET | `/model` | Version et performances du modèle | Oui |
| POST | `/predictions` | Prédire à partir de données saisies | Oui |
| POST | `/employees/{id_employee}/predictions` | Prédire pour un employé du dataset | Oui |
| GET | `/predictions?limit=20` | Dernières prédictions (100 au maximum) | Oui |
| GET | `/predictions/{id}` | Une prédiction et ses données d'entrée | Oui |

## Exemple

```bash
curl -X POST http://127.0.0.1:8000/employees/1/predictions -H "X-API-Key: VOTRE_CLE"
```

```json
{
  "id": "ed5b452e-c40f-48ba-bcd0-11882efeecb6",
  "id_employee": 1,
  "cree_le": "2026-12-27T09:34:17.517409Z",
  "probabilite_depart": 0.8020271758237905,
  "risque_depart": true,
  "seuil": 0.5,
  "version_modele": "1.0.0"
}
```

Dans Swagger, cliquer sur **Authorize**, saisir la clé, puis essayer `POST /predictions` : un exemple complet est prérempli.

## Validation

- Les 25 champs sont obligatoires et aucun champ inconnu n'est accepté.
- Les types sont stricts : `"41"` est refusé pour un âge.
- Les valeurs sont bornées et les catégories limitées à celles connues du modèle.
- Les anciennetés doivent être cohérentes : pas plus d'années dans l'entreprise que d'expérience totale, par exemple.

## Erreurs

| Code | Cause |
|---|---|
| 401 | Clé absente ou invalide |
| 404 | Employé ou prédiction inconnus |
| 422 | Données invalides ; la réponse indique le champ concerné |
| 500 | Échec du modèle ; la demande reste enregistrée |
| 503 | Base indisponible ; aucune prédiction n'est faite sans trace |
