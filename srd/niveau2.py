"""Agent SRD à outils. La confirmation d'une fiche relève de l'appelant."""
import ast
import json
import math
import operator
import random
import re

from .llm import SEED, chat
from .niveau1 import citations, construire_message
from .search import rechercher


def _des(nombre, faces):
    if type(nombre) is not int or type(faces) is not int or not (1 <= nombre <= 100 and 2 <= faces <= 1000):
        raise ValueError("Expected 1–100 dice of 2–1000 sides.")
    return nombre, faces


def calculer(expression, generateur=None):
    """Arithmétique bornée. NdS donne une moyenne, ou un jet si un générateur est fourni."""
    if not isinstance(expression, str) or len(expression) > 160:
        raise ValueError("Expected a short arithmetic expression.")

    def remplacer(match):
        n, s = _des(int(match[1] or 1), int(match[2]))
        valeur = n * (s + 1) / 2 if generateur is None else sum(generateur.randint(1, s) for _ in range(n))
        return str(valeur)

    formule = re.sub(r"\b(\d*)[dD](\d+)\b", remplacer, expression.strip())
    ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
           ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv}

    def lire(noeud):
        if isinstance(noeud, ast.Constant) and type(noeud.value) in (int, float):
            valeur = noeud.value
        elif isinstance(noeud, ast.UnaryOp) and isinstance(noeud.op, (ast.USub, ast.UAdd)):
            valeur = lire(noeud.operand) * (-1 if isinstance(noeud.op, ast.USub) else 1)
        elif isinstance(noeud, ast.BinOp) and type(noeud.op) in ops:
            valeur = ops[type(noeud.op)](lire(noeud.left), lire(noeud.right))
        elif isinstance(noeud, ast.Call) and isinstance(noeud.func, ast.Name) and not noeud.keywords:
            fonctions = {"floor": (math.floor, 1), "mod": (lambda x: (x - 10) // 2, 1),
                         "min": (min, 2), "max": (max, 2)}
            fonction, arite = fonctions.get(noeud.func.id, (None, 0))
            if fonction is None or len(noeud.args) != arite:
                raise ValueError("Unknown function or wrong number of arguments.")
            valeur = fonction(*(lire(arg) for arg in noeud.args))
        else:
            raise ValueError("Unsupported expression.")
        if not -10**9 <= valeur <= 10**9:
            raise ValueError("Value out of bounds.")
        return valeur

    return lire(ast.parse(formule, mode="eval").body)


def _champ(champ, valeur):
    if not isinstance(champ, str) or not champ.strip() or len(champ) > 80 or type(valeur) is not int:
        raise ValueError("Expected a field name and an integer value.")
    return champ.strip()


def confirmer_fiche(fiche, proposition, *, confirme):
    """Applique une proposition seulement après une confirmation explicite hors agent."""
    if confirme is True:
        champ = _champ(proposition["champ"], proposition["valeur"])
        fiche[champ] = proposition["valeur"]
    return fiche


def _action(texte):
    try:
        action = json.loads(texte.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip())
    except ValueError:
        return {}
    return action if isinstance(action, dict) else {}


FORMULE_SEULE = re.compile(r"^\s*(roll|calculate|compute|what is)?\s*[\d\sdD+\-*/().]+\??\s*$", re.I)


def agent(question, *, recherche=None, verifier_precision=None):
    bilan = dict(tokens_entree=0, tokens_sortie=0, latence_s=0.0)
    passages = []
    trace = []

    def appeler(message):
        r = chat(message)
        for cle in bilan:
            bilan[cle] += r[cle] or 0
        return r["reponse"]

    def terminer(texte, **extra):
        return dict(**bilan, reponse=texte, passages=passages, citations=citations(texte, passages),
                    abstention="i don't know" in texte.lower(), outils=trace, **extra)

    # Une action mécanique directe ne doit pas remplacer la lecture d'une règle.
    contexte = ("Route this request to one tool. Output JSON only. Default to "
                '{"tool":"search"} for all game rules, including calculations based on a '
                "spell, class, saving throw, character level or other rule. "
                'Only for explicit standalone arithmetic use {"tool":"calc","expr":"..."}; '
                'for an explicit dice roll use {"tool":"roll","expr":"..."}; '
                'to set a sheet field use {"tool":"sheet","field":"...","value":12} '
                "with the requested field and integer. Do not assume missing inputs.\n"
                "Request: " + question)
    action = _action(appeler(contexte))
    outil = action.get("tool")
    # Calcul direct seulement pour une formule seule, sinon la règle doit être lue
    if outil in ("calc", "roll") and not FORMULE_SEULE.match(question):
        outil = "search"
    observations = []
    rng = random.Random(SEED)
    if outil not in ("calc", "roll", "sheet"):
        trace.append("search")
        if recherche:
            passages, fiable = recherche(question, appeler)
            if not fiable:
                return terminer("I don't know")
        else:
            passages = rechercher(question, k=5)
        contexte = construire_message(question, passages)
        if verifier_precision:
            precision = verifier_precision(contexte, appeler)
            if precision:
                return terminer(precision)
        action = {}

    for _ in range(3):
        if not action:
            action = _action(appeler(contexte + "\n" + "\n".join(observations) +
                '\nChoose the next tool as JSON. For any numerical calculation '
                'that is still needed, translate the rule and inputs into {"tool":"calc","expr":"..."}. NdS means average, mod(score) '
                'is an ability modifier. Use + - * / // floor(x) min(a,b) max(a,b). '
                'Use {"tool":"roll","expr":"..."} only for a requested random roll. '
                'For an explicitly requested sheet change use {"tool":"sheet","field":"hp","value":12} '
                'with the actual field and new value. Otherwise use {"tool":"answer"}.'))
        outil = action.get("tool")
        try:
            if outil == "sheet":
                valeur = action.get("value")
                champ = _champ(action.get("field"), valeur)
                trace.append("sheet")
                return terminer(f"Set {champ} to {valeur}? Please confirm.",
                                proposition_fiche=dict(champ=champ, valeur=valeur))
            if outil not in ("calc", "roll"):
                break
            expr = action.get("expr")
            valeur = calculer(expr, rng if outil == "roll" else None)
            trace.append(outil)
            nombre = format(valeur, ".12g")
            observation = f"{outil}: {expr} = {nombre}"
            if not passages:
                return terminer(observation)
            observations.append(observation)
            break
        except (ValueError, SyntaxError, ArithmeticError) as erreur:
            observations.append(f"Invalid tool input: {erreur}")
            action = {}

    if not passages:
        return terminer("I don't know")
    texte = appeler(contexte + "\n" + "\n".join(observations) +
                    "\nAnswer the original question. Use the tool result and cite the rule.")
    return terminer(texte)


def repondre(question):
    return agent(question)
