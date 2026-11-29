import re
import unicodedata


RESEARCH_PATTERNS = (
    r"\bresearch papers?\b",
    r"\bscientific papers?\b",
    r"\bacademic papers?\b",
    r"\bliterature review\b",
    r"\bresearch gaps?\b",
    r"\bscientific publications?\b",
    r"\bpeer.reviewed\b",
    r"\bfind (?:relevant )?(?:papers|studies|publications)\b",
    r"\b(?:find|generate|format|provide) citations?\b",
    r"\b(?:formulate|generate|propose) (?:a )?(?:research )?hypothes[ie]s\b",
    r"\b(?:design|plan|propose) (?:an? )?(?:scientific )?experiment\b",
    r"\bcompare (?:research|studies|papers|methodologies)\b",
    r"\b(?:summarize|analyse|analyze) (?:a |this )?(?:research )?paper\b",
    r"\bstate of the art\b",
)


INNOVATION_PATTERNS = (
    r"\bbio.inspired\b",
    r"\bbiomimicry\b",
    r"\bbiomimetic\b",
    r"\bscientific mechanisms?\b",
    r"\bbiological mechanisms?\b",
    r"\binterdisciplinary innovation\b",
    r"\b(?:generate|propose|develop) (?:an? )?innovat",
    r"\bnovel (?:solution|technology|mechanism|design)\b",
    r"\b(?:design|develop|create|invent|build)\b.{0,100}"
    r"\b(?:low.cost|energy.efficient|sustainable|passive cooling|"
    r"water purification|renewable energy|biological)\b",
)


GENERAL_PATTERNS = (
    r"^(?:please )?(?:explain|define|describe|teach)\b",
    r"^(?:please )?(?:what is|what are|why is|why are)\b",
    r"\b(?:write|debug|fix|implement)\b.{0,60}"
    r"\b(?:code|program|python|java|javascript|function)\b",
    r"\bcollege backlogs?\b",
    r"\bsemester exams?\b",
    r"\b(?:solve|calculate|simplify) (?:this |the )?"
    r"(?:equation|expression|math|problem)\b",
)


def normalize_query(query):
    query = unicodedata.normalize("NFKC", query)
    return " ".join(query.lower().strip().split())


def find_matches(text, patterns):
    return [
        pattern
        for pattern in patterns
        if re.search(pattern, text)
    ]


def classify_intent(query, mode="smart"):
    from api.scientific_guard import evaluate_query

    if not isinstance(query, str) or not query.strip():
        raise ValueError("A non-empty query is required.")

    allowed_modes = {
        "smart",
        "research",
        "innovation",
        "offline",
    }

    if mode not in allowed_modes:
        raise ValueError("Unsupported operating mode.")

    decision = evaluate_query(query)

    if not decision.allowed:
        return {
            "requested_mode": mode,
            "route": "blocked",
            "reason": decision.reason,
            "category": decision.category,
            "classification_method": "scientific_guard",
        }

    route = (
        decision.category
        if mode == "smart"
        else mode
    )

    return {
        "requested_mode": mode,
        "route": route,
        "reason": decision.reason,
        "category": decision.category,
        "classification_method": "scientific_guard",
    }
