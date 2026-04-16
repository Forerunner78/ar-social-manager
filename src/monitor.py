"""Point d'entree : surveille les subreddits, score les posts, notifie Telegram."""

import os
import sys
import time
from pathlib import Path

import praw
from dotenv import load_dotenv

# Assure que le dossier src/ est dans sys.path pour les imports relatifs simples
sys.path.insert(0, str(Path(__file__).resolve().parent))

from commenter import generate_comment
from notifier import send_notification
from scorer import score_post
from utils import load_config, load_seen_posts, save_seen_post

# Seuil de score total minimum pour declencher la generation + notification
SCORE_THRESHOLD = 10
# Nombre de posts recents inspectes par subreddit
POSTS_PER_SUBREDDIT = 25


def _build_reddit_client() -> praw.Reddit:
    """Construit le client PRAW authentifie via variables d'environnement."""
    return praw.Reddit(
        client_id=os.environ["REDDIT_CLIENT_ID"],
        client_secret=os.environ["REDDIT_CLIENT_SECRET"],
        username=os.environ["REDDIT_USERNAME"],
        password=os.environ["REDDIT_PASSWORD"],
        user_agent=os.environ["REDDIT_USER_AGENT"],
    )


def _matches_keywords(text: str, keywords: list) -> bool:
    """Vrai si au moins un keyword (case-insensitive) apparait dans text."""
    if not text:
        return False
    lower = text.lower()
    return any(kw.lower() in lower for kw in keywords)


def _is_recent(created_utc: float, max_age_hours: int) -> bool:
    """Vrai si le post a moins de max_age_hours."""
    return (time.time() - created_utc) <= max_age_hours * 3600


def process_subreddit(reddit: praw.Reddit, sub_config: dict, seen: set) -> None:
    """Traite un subreddit : filtre, score, notifie."""
    name = sub_config["name"]
    keywords = sub_config.get("keywords", [])
    min_score = sub_config.get("min_score", 0)
    max_age_hours = sub_config.get("max_age_hours", 6)

    print(f"\n=== r/{name} ===")
    subreddit = reddit.subreddit(name)

    for post in subreddit.new(limit=POSTS_PER_SUBREDDIT):
        # Filtrage : deja vu, age, karma, keywords
        if post.id in seen:
            continue
        if not _is_recent(post.created_utc, max_age_hours):
            continue
        if post.score < min_score:
            # On marque quand meme pour eviter de re-evaluer constamment
            save_seen_post(post.id)
            seen.add(post.id)
            continue

        title = post.title or ""
        body = getattr(post, "selftext", "") or ""
        if not _matches_keywords(title + " " + body, keywords):
            save_seen_post(post.id)
            seen.add(post.id)
            continue

        print(f"  -> Candidat : {title[:80]}")

        # Scoring via Claude
        score_data = score_post(title, body, name)
        total = score_data.get("total", 0)
        print(f"     Score total : {total}/15 ({score_data.get('raison', '')})")

        if total >= SCORE_THRESHOLD:
            try:
                comment = generate_comment(title, body, name)
                send_notification(post, score_data, comment)
                print("     ✓ Notification envoyee")
            except Exception as exc:
                print(f"     [!] Erreur generation/notification : {exc}")

        # Toujours marquer vu pour ne pas reevaluer en boucle
        save_seen_post(post.id)
        seen.add(post.id)


def main() -> None:
    # Charge .env en local (en CI, les secrets sont deja dans l'env)
    load_dotenv()

    config = load_config()
    seen = load_seen_posts()
    print(f"[monitor] {len(seen)} posts deja traites en memoire.")

    reddit = _build_reddit_client()

    for sub_config in config.get("subreddits", []):
        try:
            process_subreddit(reddit, sub_config, seen)
        except Exception as exc:
            # On n'interrompt pas le run entier si un subreddit echoue
            print(f"[monitor] Erreur sur r/{sub_config.get('name')} : {exc}")

    print("\n[monitor] Termine.")


if __name__ == "__main__":
    main()
