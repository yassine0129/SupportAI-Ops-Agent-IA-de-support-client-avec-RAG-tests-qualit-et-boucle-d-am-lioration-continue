# Vue d’ensemble du projet

SupportAI Ops est un mini-projet qui reproduit une problématique réelle de support client : répondre vite aux questions simples, éviter les hallucinations et améliorer l’agent à partir des erreurs observées.

## Problème traité

Un support client reçoit beaucoup de questions répétitives : livraison, retour, paiement, compte client, commande, produit. Une IA peut aider, mais seulement si elle s’appuie sur une base de connaissance fiable et si sa qualité est mesurée.

## Solution proposée

Le projet met en place :

1. Une base de connaissance structurée.
2. Un agent RAG qui récupère les informations pertinentes.
3. Une réponse générée à partir du contexte.
4. Un affichage des sources utilisées.
5. Des tests de non-régression.
6. Une boucle de feedback pour améliorer la connaissance et les prompts.
