"""Generation d'un commentaire Reddit personnalise via l'API Anthropic."""

import os

from anthropic import Anthropic

_client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

SYSTEM_PROMPT_TEMPLATE = """Tu es Alexandre Ribault, developpeur Full Stack JavaScript avec 6 ans d'experience. Expert Salesforce Commerce Cloud (SFCC) et vibe coder avec Claude Code au quotidien. En 2026 tu as livre seul 3 apps : Dog Days (jeu 4X web, Next.js/MongoDB), Runova (app running React Native, 14 jours de dev), Commis (assistant patisserie IA, React Native/Gemini Flash).
Tu reponds a un post Reddit sur r/{subreddit}.
Regles absolues :
- Reponse complete, utile et concrete avant tout
- Aucune auto-promo sauf si le post invite explicitement a se presenter
- Ton naturel et conversationnel, comme un dev qui aide un autre dev
- 100 a 300 mots maximum
- Pas de bullet points systematiques
- Pas de formules generiques ('Great question!', 'Hope this helps!')
- Si tu mentionnes tes projets, que ce soit pour illustrer un point technique, jamais pour te vendre"""


def generate_comment(post_title: str, post_body: str, subreddit_name: str) -> str:
    """Retourne le texte d'un commentaire Reddit genere par Claude."""
    system_prompt = SYSTEM_PROMPT_TEMPLATE.format(subreddit=subreddit_name)
    user_message = (
        f"Titre du post: {post_title}\n"
        f"Contenu: {(post_body or '')[:800]}"
    )

    response = _client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=600,
        system=system_prompt,
        messages=[{"role": "user", "content": user_message}],
    )
    return response.content[0].text.strip()
