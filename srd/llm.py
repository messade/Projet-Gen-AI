"""Appel au LLM local (Qwen2.5-3B-Instruct via Ollama), commun à tous les niveaux.

Prérequis : installer Ollama (https://ollama.com), puis une fois :
    ollama pull qwen2.5:3b
Le serveur Ollama écoute sur http://localhost:11434 (lancé par l'application Ollama).

Le prompt système est le même à tous les niveaux (exigence du sujet) : seul ce qu'on
ajoute au message utilisateur change (rien au niveau 0, des passages au niveau 1, ...).
"""

import json
import time
import urllib.request

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen2.5:3b"
TEMPERATURE = 0.0  # réponses aussi reproductibles que possible
SEED = 42

SYSTEM_PROMPT = """You are a rules assistant for a tabletop role-playing game based on the \
System Reference Document 5.1 (SRD 5.1, the 2014 rules).
Answer the user's rules question precisely and briefly.
If numbered passages are provided, answer ONLY from those passages and cite the passages \
you used with their numbers in brackets, like [1] or [2][3].
If the answer is not in the passages, or you are not sure, answer exactly: "I don't know."
If the question is missing information needed to answer (for example the character's \
level or the spell slot used), ask one short clarifying question instead of answering."""


def chat(user_message: str, system: str = SYSTEM_PROMPT, model: str = MODEL) -> dict:
    """Envoie un message au LLM. Renvoie la réponse, les tokens et la latence (pour results.csv)."""
    payload = {
        "model": model,
        "messages": [{"role": "system", "content": system},
                     {"role": "user", "content": user_message}],
        "stream": False,
        "options": {"temperature": TEMPERATURE, "seed": SEED},
    }
    req = urllib.request.Request(OLLAMA_URL, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    debut = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=600) as resp:
            data = json.loads(resp.read())
    except OSError as e:
        raise RuntimeError(
            "Ollama ne répond pas sur localhost:11434. Lance l'application Ollama, "
            f"puis `ollama pull {model}`."
        ) from e
    return {
        "reponse": data["message"]["content"].strip(),
        "tokens_entree": data.get("prompt_eval_count"),
        "tokens_sortie": data.get("eval_count"),
        "latence_s": round(time.perf_counter() - debut, 2),
    }
