"""Envoi de notifications Telegram via l'API HTTP officielle (sans SDK lourd)."""

import os

import requests

from utils import format_age

TELEGRAM_API = "https://api.telegram.org/bot{token}/sendMessage"


def send_notification(post, score_data: dict, comment: str) -> None:
    """Envoie sur Telegram un message formate avec le post, son score et le commentaire suggere.

    post : objet PRAW Submission (attributs title, url, subreddit, created_utc).
    score_data : dict retourne par scorer.score_post.
    comment : texte du commentaire genere par commenter.generate_comment.
    """
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat_id = os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        print("[notifier] TELEGRAM_BOT_TOKEN ou TELEGRAM_CHAT_ID manquant, skip.")
        return

    age = format_age(post.created_utc)
    subreddit = str(post.subreddit)

    message = (
        "🎯 Nouveau post à commenter\n\n"
        f"📍 r/{subreddit}\n"
        f"📊 Score : {score_data.get('total', 0)}/15\n"
        f"   └ Utilité: {score_data.get('score_utilite', 0)}/5 | "
        f"Visibilité: {score_data.get('score_visibilite', 0)}/5 | "
        f"Expertise: {score_data.get('score_expertise', 0)}/5\n"
        f"💡 {score_data.get('raison', '')}\n\n"
        f"📝 {post.title}\n"
        f"🔗 {post.url}\n"
        f"⏱ Posté il y a {age}\n\n"
        "💬 Commentaire suggéré :\n"
        "─────────────────────\n"
        f"{comment}\n"
        "─────────────────────\n\n"
        "✅ Copie le commentaire, ouvre le lien, colle et poste."
    )

    # disable_web_page_preview evite une grosse preview qui masque le commentaire
    payload = {
        "chat_id": chat_id,
        "text": message,
        "disable_web_page_preview": True,
    }

    try:
        resp = requests.post(TELEGRAM_API.format(token=token), json=payload, timeout=15)
        if resp.status_code != 200:
            print(f"[notifier] Erreur Telegram {resp.status_code} : {resp.text}")
    except requests.RequestException as exc:
        print(f"[notifier] Exception reseau Telegram : {exc}")
