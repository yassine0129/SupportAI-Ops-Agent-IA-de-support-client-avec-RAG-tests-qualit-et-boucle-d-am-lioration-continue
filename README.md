# SupportAI Ops — version gratuite avec Ollama

Agent IA de support client avec RAG, base de connaissance, tests qualité et feedback loop.

Cette version fonctionne avec **Ollama en local**, donc elle ne nécessite pas de clé API OpenAI ni de crédits payants.

## Objectif du projet

Ce projet simule un assistant IA pour le support client d’un e-commerce.
L’agent répond aux questions clients à partir d’une base de connaissance structurée, affiche les sources utilisées, permet de tester la qualité des réponses et enregistre les feedbacks pour améliorer la base dans le temps.

## Fonctionnalités

- Base de connaissance e-commerce au format CSV
- Recherche sémantique avec ChromaDB
- Embeddings locaux avec Ollama + `nomic-embed-text`
- Réponses générées en local avec Ollama + `llama3.2:3b`
- Interface Streamlit
- Affichage des sources utilisées
- Score de confiance
- Tests de non-régression
- Diagnostic simple des erreurs
- Feedback loop pour améliorer la base de connaissance

## Étape 1 — Installer Ollama

Installe Ollama sur ton ordinateur depuis le site officiel.

Ensuite, ouvre un terminal et installe les deux modèles :

```bash
ollama pull llama3.2:3b
ollama pull nomic-embed-text
```

Tu peux vérifier que le modèle de chat fonctionne avec :

```bash
ollama run llama3.2:3b
```

Écris une phrase de test, puis quitte avec :

```bash
/bye
```

## Étape 2 — Créer l’environnement Python

Dans le dossier du projet :

```bash
python -m venv .venv
```

Sur Windows PowerShell :

```bash
.venv\Scripts\Activate.ps1
```

Sur macOS / Linux :

```bash
source .venv/bin/activate
```

## Étape 3 — Installer les dépendances

```bash
pip install -r requirements.txt
```

## Étape 4 — Configurer le fichier `.env`

Copie `.env.example` en `.env`.

Sur Windows PowerShell :

```bash
Copy-Item .env.example .env
```

Sur macOS / Linux :

```bash
cp .env.example .env
```

Contenu attendu :

```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_CHAT_MODEL=llama3.2:3b
OLLAMA_EMBEDDING_MODEL=nomic-embed-text
```

## Étape 5 — Lancer l’application

```bash
streamlit run app.py
```

## Première utilisation

1. Vérifie qu’Ollama est lancé.
2. Ouvre l’application Streamlit.
3. Clique sur `Reconstruire l’index` dans la barre latérale.
4. Va dans l’onglet `Assistant IA`.
5. Pose une question comme :

```text
Je veux retourner un article, comment faire ?
```

## Démo recommandée pour Qwokka

### Scénario 1 : réponse correcte

Question :

```text
Je veux retourner un article, comment faire ?
```

Tu montres :

- la réponse IA ;
- les sources utilisées ;
- le score de confiance.

### Scénario 2 : erreur ou information manquante

Question :

```text
Puis-je retourner un produit personnalisé ?
```

Si la KB ne contient pas la règle, l’agent doit éviter d’inventer et proposer une escalade humaine.

### Scénario 3 : amélioration continue

1. Tu ajoutes une nouvelle entrée dans la KB sur les produits personnalisés.
2. Tu reconstruis l’index.
3. Tu relances la question.
4. Tu montres que la réponse s’améliore.

## À dire en entretien

> J’ai développé un agent IA de support client basé sur une architecture RAG. L’objectif n’était pas seulement de faire un chatbot, mais de construire un système testable et améliorable. J’ai donc ajouté une base de connaissance structurée, des sources affichées, un score de confiance, des tests de non-régression et une boucle de feedback pour diagnostiquer les erreurs et améliorer progressivement les réponses.

## Problèmes fréquents

### Erreur : Impossible de contacter Ollama

Vérifie que l’application Ollama est ouverte, puis teste :

```bash
ollama list
```

### Erreur : modèle introuvable

Relance :

```bash
ollama pull llama3.2:3b
ollama pull nomic-embed-text
```

### L’indexation est lente

C’est normal au premier lancement : ton ordinateur calcule les embeddings localement.
