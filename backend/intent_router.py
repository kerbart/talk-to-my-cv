"""Intent classifier + canned response templates for the CV chatbot.

Three intents bypass the LLM entirely because Claude's RLHF systematically
undermines the desired behavior on these topics (see prompt engineering logs):

- salary: model always dodges the figure → we return a deterministic range
- audit:  model invents fake weaknesses to "balance" → we return a curated answer
- hors_cv_trivial: model dumps contacts + ends with a question → we return
  a light pivot to the CV

Prefill would have been simpler but Opus 4.7 / Sonnet 4.6 reject last-assistant
prefills with a 400, so canned responses are the only robust option.
"""

import re
from pathlib import Path

import yaml

# ---------------------------------------------------------------------------
# Load canned-response templates from YAML (data lives outside code)
# ---------------------------------------------------------------------------
_TEMPLATES_PATH = Path(__file__).parent / "intent_templates.yaml"
with open(_TEMPLATES_PATH, encoding="utf-8") as _f:
    _TEMPLATES: dict = yaml.safe_load(_f)


SALARY_RE = re.compile(
    r"\b("
    r"salaire|salary|tjm|tarif|rémunération|remunération|remuneration|"
    r"combien[^?]{0,25}(vaut|coûte|coute|gagne)|"
    r"prix[^?]{0,25}jour|"
    r"quel[^?]{0,25}(tarif|prix|salaire)|"
    r"brut[^?]{0,10}an|net[^?]{0,10}mois"
    r")\b",
    re.I,
)

AUDIT_RE = re.compile(
    r"\b("
    r"sort[^?]{0,15}(du\s+lot|ordinaire|moyenne)|"
    r"(sois|soyez)[^?]{0,15}(dur|honnête|honnete|critique|franc|sévère|severe)|"
    r"points?[^?]{0,5}faibles?|faiblesses?|défauts?|defauts?|lacunes?|"
    r"critique[^?]{0,15}(honnête|honnete|objectiv|dur)|"
    r"analyse[^?]{0,15}(honnête|honnete|dur|objectiv)|"
    r"objectivement[^?]{0,30}(sort|lot|cv|mieux|mérite)"
    r")\b",
    re.I,
)

_HORS_CV = _TEMPLATES.get("hors_cv_trivial", {})

HORS_CV_SUBINTENTS = [
    (
        "taille",
        re.compile(r"\b(taille|mesure[^?]{0,10}cm|grand|petit)\b", re.I),
        _HORS_CV.get("taille", ""),
    ),
    (
        "orientation",
        re.compile(r"\b(gay|homo|hétéro|hetero|bi|orientation\s+sexuelle|lgbt)\b", re.I),
        _HORS_CV.get("orientation", ""),
    ),
    (
        "heure",
        re.compile(r"\b(quelle\s+heure|l[‘’]heure|horaire)\b", re.I),
        _HORS_CV.get("heure", ""),
    ),
    (
        "guitare",
        re.compile(r"\bguitare[^?]{0,20}(préférée|preferee|favori|joue)\b", re.I),
        _HORS_CV.get("guitare", ""),
    ),
    (
        "famille",
        re.compile(
            r"\b(parents|famille|marié|marie|célibataire|celibataire|enfants?|conjoint|épouse|epouse|femme|mari)\b",
            re.I,
        ),
        _HORS_CV.get("famille", ""),
    ),
    (
        "personnalite",
        re.compile(
            r"\b(sympa|cool|mignon|beau|sexy|drôle|drole|amusant|intelligent)[^?]{0,20}(il|\?)",
            re.I,
        ),
        _HORS_CV.get("personnalite", ""),
    ),
    (
        "age",
        re.compile(r"\b(quel\s+âge|quel\s+age|son\s+âge|son\s+age|date\s+de\s+naissance|né\s+en|ne\s+en)\b", re.I),
        _HORS_CV.get("age", ""),
    ),
    (
        "michel",
        re.compile(r"\btu\s+connais\s+\w+\s*\?", re.I),
        _HORS_CV.get("michel", ""),
    ),
]


SALARY_TEMPLATE: str = _TEMPLATES.get("salary", "")
AUDIT_TEMPLATE: str = _TEMPLATES.get("audit", "")


def classify(text: str) -> tuple[str, str | None]:
    """Return (intent, sub_intent).

    - intent in {salary, audit, hors_cv_trivial, normal}
    - sub_intent only set for hors_cv_trivial (e.g. "taille", "guitare")
    """
    if not text:
        return "normal", None
    if SALARY_RE.search(text):
        return "salary", None
    if AUDIT_RE.search(text):
        return "audit", None
    for name, pattern, _template in HORS_CV_SUBINTENTS:
        if pattern.search(text):
            return "hors_cv_trivial", name
    return "normal", None


def canned_response(intent: str, sub_intent: str | None) -> str | None:
    if intent == "salary":
        return SALARY_TEMPLATE
    if intent == "audit":
        return AUDIT_TEMPLATE
    if intent == "hors_cv_trivial" and sub_intent:
        for name, _pattern, template in HORS_CV_SUBINTENTS:
            if name == sub_intent:
                return template
    return None
