"""Niveau 2 avec vérification des informations requises par la règle retrouvée."""
from .niveau2 import agent


def _precision(contexte, appeler):
    decision = appeler(contexte + "\nInspect the question and the applicable rule. If an input "
        "is required to give a unique answer, ask ONE short question naming that input. "
        "Check character level, spell slot level, and saving throw outcome when relevant. "
        "Do not ask for information already given, implied by the rule, or irrelevant "
        "to what was asked. If no clarification is needed, reply exactly READY.")
    return decision.strip() if decision.strip().endswith("?") else None


def repondre(question):
    return agent(question, verifier_precision=_precision)
