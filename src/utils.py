"""Fonctions utilitaires : persistance des posts vus, chargement de config, formatage d'age."""

import json
import os
import time
from pathlib import Path

import yaml

# Repere la racine du projet (parent du dossier src/)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
SEEN_POSTS_PATH = PROJECT_ROOT / "data" / "seen_posts.json"
CONFIG_PATH = PROJECT_ROOT / "config" / "subreddits.yml"


def load_seen_posts() -> set:
    """Charge data/seen_posts.json et retourne un set d'IDs de posts deja traites."""
    if not SEEN_POSTS_PATH.exists():
        return set()
    try:
        with open(SEEN_POSTS_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
            return set(data.get("seen", []))
    except (json.JSONDecodeError, OSError):
        # Fichier corrompu ou illisible : on repart a zero
        return set()


def save_seen_post(post_id: str) -> None:
    """Ajoute un ID au fichier seen_posts.json (creation si besoin)."""
    SEEN_POSTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    seen = load_seen_posts()
    seen.add(post_id)
    with open(SEEN_POSTS_PATH, "w", encoding="utf-8") as f:
        json.dump({"seen": sorted(seen)}, f, indent=2)


def load_config() -> dict:
    """Charge config/subreddits.yml et retourne le dict parse."""
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def format_age(created_utc: float) -> str:
    """Formate un timestamp Unix en age relatif lisible (ex: '2h ago', '45min ago')."""
    delta_seconds = int(time.time() - created_utc)
    if delta_seconds < 60:
        return f"{delta_seconds}s ago"
    if delta_seconds < 3600:
        return f"{delta_seconds // 60}min ago"
    if delta_seconds < 86400:
        return f"{delta_seconds // 3600}h ago"
    return f"{delta_seconds // 86400}d ago"
