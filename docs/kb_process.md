# Process de maintenance de la base de connaissance

## Règles de qualité

Chaque entrée de la base doit contenir :

- une catégorie claire ;
- une question type ;
- une réponse officielle courte ;
- des mots-clés ;
- une date de mise à jour.

## Quand ajouter une entrée ?

On ajoute une entrée quand :

- l’agent ne trouve pas l’information ;
- une réponse est trop vague ;
- une question revient souvent ;
- une règle métier change ;
- une contradiction est détectée.

## Process d’amélioration

1. Identifier une mauvaise réponse.
2. Classer l’erreur : KB manquante, mauvaise récupération, prompt insuffisant, ambiguïté.
3. Corriger la KB ou le prompt.
4. Reconstruire l’index.
5. Relancer les tests.
6. Comparer le score avant/après.
