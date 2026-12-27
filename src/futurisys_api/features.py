"""Variables attendues par le modèle d'attrition (issues du projet TechNova)."""

TARGET = "a_quitte_l_entreprise"

# Variables sans ordre naturel : une colonne 0/1 par catégorie.
ONE_HOT = {
    "statut_marital": ["Célibataire", "Divorcé(e)", "Marié(e)"],
    "poste": [
        "Assistant de Direction",
        "Cadre Commercial",
        "Consultant",
        "Directeur Technique",
        "Manager",
        "Représentant Commercial",
        "Ressources Humaines",
        "Senior Manager",
        "Tech Lead",
    ],
    "domaine_etude": [
        "Autre",
        "Entrepreunariat",
        "Infra & Cloud",
        "Marketing",
        "Ressources Humaines",
        "Transformation Digitale",
    ],
}

# Variables binaires ou ordonnées : 0, 1, 2 selon la position dans la liste.
ORDINAL = {
    "genre": ["F", "M"],
    "heure_supplementaires": ["Non", "Oui"],
    "frequence_deplacement": ["Aucun", "Occasionnel", "Frequent"],
}

NUMERIC = [
    "age",
    "revenu_mensuel",
    "nombre_experiences_precedentes",
    "annee_experience_totale",
    "annees_dans_l_entreprise",
    "annees_dans_le_poste_actuel",
    "satisfaction_employee_environnement",
    "note_evaluation_precedente",
    "satisfaction_employee_nature_travail",
    "satisfaction_employee_equipe",
    "satisfaction_employee_equilibre_pro_perso",
    "note_evaluation_actuelle",
    "augementation_salaire_precedente",
    "nombre_participation_pee",
    "nb_formations_suivies",
    "distance_domicile_travail",
    "niveau_education",
    "annees_depuis_la_derniere_promotion",
    "annes_sous_responsable_actuel",
]

FEATURES = [*NUMERIC, *ORDINAL, *ONE_HOT]
