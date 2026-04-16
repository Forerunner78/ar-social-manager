# ar-social-manager

Outil d'automatisation Reddit pour construire du karma et de la visibilité.

Surveille des subreddits ciblés, score les posts via Claude, génère un commentaire pertinent et envoie une notification Telegram pour validation manuelle avant publication.

## Setup

### 1. Cloner le repo et configurer l'environnement

```bash
git clone https://github.com/Forerunner78/ar-social-manager
cd ar-social-manager
pip install -r requirements.txt
cp .env.example .env
# Remplir .env avec tes credentials
```

### 2. Créer une Reddit App

- Aller sur https://www.reddit.com/prefs/apps
- Créer une app de type "script"
- Copier `client_id` et `client_secret` dans `.env`

### 3. Créer le bot Telegram

- Ouvrir `@BotFather` sur Telegram
- `/newbot` → suivre les instructions
- Copier le token dans `.env`
- Récupérer ton `chat_id` : `https://api.telegram.org/bot[TOKEN]/getUpdates`

### 4. Configurer les secrets GitHub Actions

Dans **Settings → Secrets and variables → Actions**, ajouter toutes les variables présentes dans `.env.example` en tant que secrets.

### 5. Test local

```bash
python src/monitor.py
```

## Architecture

| Fichier | Rôle |
|---|---|
| `src/monitor.py` | Point d'entrée, orchestre le run |
| `src/scorer.py` | Évalue la pertinence d'un post via Claude |
| `src/commenter.py` | Génère un commentaire Reddit via Claude |
| `src/notifier.py` | Envoie la notification Telegram |
| `src/utils.py` | Persistance `seen_posts.json`, config, helpers |
| `config/subreddits.yml` | Liste des subreddits + filtres |
| `.github/workflows/monitor.yml` | Cron GitHub Actions (toutes les 2h) |

## Phase 2 (à venir)

Publication de posts promotionnels (Dog Days, Runova, Commis) et personal branding une fois le karma suffisant (objectif : 50+).

## Auteur

Alexandre Ribault — ARDigital
GitHub : [github.com/Forerunner78](https://github.com/Forerunner78)
