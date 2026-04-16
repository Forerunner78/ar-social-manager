"""Scoring d'un post Reddit via l'API Anthropic (Claude Sonnet)."""

import json
import os
import re

from anthropic import Anthropic

_client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

SYSTEM_PROMPT = """Tu es un assistant qui evalue si Alexandre Ribault, developpeur Full Stack avec 6 ans d'experience (Next.js, TypeScript, React Native, SFCC, Claude Code), peut apporter une reponse utile a un post Reddit.
Reponds UNIQUEMENT en JSON valide avec ce format exact :
{
  "score_utilite": <0-5>,
  "score_visibilite": <0-5>,
  "score_expertise": <0-5>,
  "total": <0-15>,
  "raison": "<une phrase>"
}
Criteres :
- score_utilite : peut-il apporter une reponse reellement utile ?
- score_visibilite : le post a-t-il un potentiel de visibilite (recent, engage, bon subreddit) ?
- score_expertise : le sujet est-il dans son domaine d'expertise ?"""


def _extract_json(text: str) -> dict:
    """Extrait le premier bloc JSON du texte (tolere les fences markdown)."""
    # Tente un parsing direct
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    # Sinon cherche le premier objet { ... }
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise ValueError("Aucun JSON detecte dans la reponse")
    return json.loads(match.group(0))


def score_post(post_title: str, post_body: str, subreddit_name: str) -> dict:
    """Retourne un dict de scoring ou {'total': 0, 'raison': 'Erreur parsing'} en cas d'echec."""
    user_message = (
        f"Subreddit: r/{subreddit_name}\n"
        f"Titre: {post_title}\n"
        f"Contenu: {(post_body or '')[:500]}"
    )

    try:
        response = _client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=300,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_message}],
        )
        text = response.content[0].text.strip()
        data = _extract_json(text)
        # Garantit les cles attendues
        data.setdefault("total", 0)
        data.setdefault("raison", "")
        return data
    except Exception as exc:
        print(f"[scorer] Erreur : {exc}")
        return {"total": 0, "raison": "Erreur parsing"}
