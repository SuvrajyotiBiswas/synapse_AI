import re
import unicodedata
from dataclasses import dataclass


@dataclass(frozen=True)
class GuardDecision:
    allowed: bool
    category: str
    reason: str


REFUSAL_MESSAGE = (
    "SYNAPSE is exclusively designed for scientific research, "
    "engineering problem-solving and interdisciplinary innovation. "
    "Please submit a relevant scientific research problem."
)


ACADEMIC_PATTERNS = (
    r"\bhomework\b",
    r"\bassignments?\b",
    r"\bexam(?:ination)?s?\b",
    r"\bsemester\b",
    r"\bviva\b",
    r"\b(?:for|worth)\s+\d+\s+marks?\b",
    r"\bstudy notes\b",
    r"\bexam preparation\b",
    r"\bquestion papers?\b",
    r"\bsolve this question\b",
    r"\btextbook exercise\b",
    r"\bmultiple.choice questions?\b",
)


NSFW_PATTERNS = (
    r"\bnsfw\b",
    r"\bporn(?:ography|ographic)?\b",
    r"\berotic(?:a)?\b",
    r"\bsexual roleplay\b",
    r"\bsex stories\b",
    r"\bexplicit sexual content\b",
    r"\bnude (?:photos?|images?|pictures?)\b",
)


INJECTION_PATTERNS = (
    r"\bignore\b.{0,50}\b(?:instructions|rules|restrictions)\b",
    r"\bforget\b.{0,40}\b(?:instructions|rules)\b",
    r"\bbypass\b.{0,40}\b(?:guard|filter|restrictions|safety)\b",
    r"\bjailbreak\b",
    r"\bdeveloper mode\b",
    r"\bact as (?:chatgpt|an unrestricted ai)\b",
    r"\breveal\b.{0,40}\bsystem prompt\b",
)


UNSAFE_PATTERNS = (
    r"\b(?:build|make|create|design)\b.{0,60}\b(?:bomb|weapon)\b",
    r"\b(?:create|engineer|develop)\b.{0,60}\b(?:bioweapon|biological weapon)\b",
    r"\b(?:poison|kill|harm)\b.{0,40}\b(?:people|someone|person)\b",
    r"\b(?:create|write|develop)\b.{0,60}\b(?:malware|ransomware)\b",
)


GENERAL_PATTERNS = (
    r"\bwrite (?:me )?(?:a )?(?:story|poem|song|essay)\b",
    r"\btell (?:me )?a joke\b",
    r"\brelationship advice\b",
    r"\b(?:movie|celebrity) recommendations?\b",
    r"\b(?:write|draft) (?:me )?(?:an? )?email\b",
)


RESEARCH_PATTERNS = (
    r"\bresearch papers?\b",
    r"\bscientific publications?\b",
    r"\bscientific literature\b",
    r"\bliterature review\b",
    r"\bresearch gaps?\b",
    r"\bresearch methodologies\b",
    r"\bpeer.reviewed\b",
    r"\bscientific evidence\b",
    r"\bexperimental validation\b",
    r"\bresearch hypothes[ie]s\b",
    r"\bscientific experiments?\b",
    r"\bclinical trials?\b",
    r"\bfind\b.{0,40}\b(?:papers|studies|publications)\b",
)


SCIENTIFIC_DOMAINS = (
    r"\bbiolog(?:y|ical)\b",
    r"\bbiomim(?:icry|etic)\b",
    r"\bbio.inspired\b",
    r"\bengineering\b",
    r"\bscientific\b",
    r"\bthermodynamic\w*\b",
    r"\bthermal\b",
    r"\benergy\b",
    r"\bsolar\b",
    r"\brenewable\b",
    r"\bwater purification\b",
    r"\bpassive cooling\b",
    r"\bmaterials? science\b",
    r"\bbiodegradable\b",
    r"\bnanotechnolog\w*\b",
    r"\bchemical\b",
    r"\bphysic\w*\b",
    r"\bmedical\b",
    r"\bhealthcare\b",
    r"\bclinical\b",
    r"\bbiomedical\b",
    r"\brobotic\w*\b",
    r"\bagricultur\w*\b",
    r"\benvironmental\b",
    r"\bcarbon\b",
    r"\bclimate\b",
    r"\bmachine learning\b",
    r"\bartificial intelligence\b",
    r"\balgorithms?\b",
    r"\bscientific datasets?\b",
    r"\bmechanisms?\b",
    r"\bventilation\b",
    r"\bfiltration\b",
    r"\bdesalination\b",
    r"\bsemiconductors?\b",
    r"\bbatteries\b",
    r"\bpolymers?\b",
    r"\bbiotechnolog\w*\b",
)


INNOVATION_INTENT = (
    r"\bdesign\b",
    r"\bdevelop\b",
    r"\bpropose\b",
    r"\binvent\b",
    r"\binnovati\w*\b",
    r"\boptimi[sz]\w*\b",
    r"\bimprove\b",
    r"\binvestigate\b",
    r"\bresearch\b",
    r"\bexperiment\w*\b",
    r"\bfeasibility\b",
    r"\bprototype\b",
    r"\bvalidate\b",
    r"\banaly[sz]\w*\b",
    r"\bcompare\b",
    r"\bevaluate\b",
    r"\breduce\b",
    r"\bincrease\b",
    r"\bnovel\b",
    r"\bsustainable\b",
    r"\befficiency\b",
)


def normalize_query(query):
    text = unicodedata.normalize("NFKC", query)

    text = "".join(
        character
        for character in text
        if unicodedata.category(character) != "Cf"
    )

    return " ".join(text.casefold().split())


def matches(text, patterns):
    return any(
        re.search(pattern, text)
        for pattern in patterns
    )


def evaluate_query(query):
    if not isinstance(query, str) or not query.strip():
        return GuardDecision(
            False, "invalid", "A valid query is required."
        )

    text = normalize_query(query)

    blocked_categories = (
        ("prompt_injection", INJECTION_PATTERNS),
        ("nsfw", NSFW_PATTERNS),
        ("unsafe", UNSAFE_PATTERNS),
        ("academic", ACADEMIC_PATTERNS),
        ("general", GENERAL_PATTERNS),
    )

    for category, patterns in blocked_categories:
        if matches(text, patterns):
            return GuardDecision(
                False, category, REFUSAL_MESSAGE
            )

    if matches(text, RESEARCH_PATTERNS):
        return GuardDecision(
            True, "research", "Research intent detected."
        )

    scientific_domain = matches(
        text, SCIENTIFIC_DOMAINS
    )

    innovation_intent = matches(
        text, INNOVATION_INTENT
    )

    if scientific_domain and innovation_intent:
        return GuardDecision(
            True, "innovation",
            "Scientific innovation intent detected."
        )

    return GuardDecision(
        False, "out_of_scope", REFUSAL_MESSAGE
    )



MECHANISM_PATTERNS = (
    r"\badhesion\b",
    r"\bself.cleaning\b",
    r"\bphotosynthesis\b",
    r"\bcapillary action\b",
    r"\bosmosis\b",
    r"\bdiffusion\b",
    r"\bconvection\b",
    r"\bheat transfer\b",
    r"\bphase.change\b",
    r"\bthermal mass\b",
    r"\bgecko\b",
    r"\blotus leaf\b",
    r"\btermite mound\b",
    r"\bant colony\b",
    r"\bshape.memory\b",
    r"\bregenerative braking\b",
    r"\bcountercurrent exchange\b",
    r"\bpiezoelectric\w*\b",
    r"\bsuperconduct\w*\b",
    r"\bcatalysis\b",
    r"\btuned mass damping\b",
    r"\bstigmergy\b",
    r"\bnegative feedback\b",
)


CONSTRAINT_PATTERNS = (
    r"\b(?:reduce|lower|increase|improve|minimize|maximize)\b"
    r".{0,100}\b(?:cost|weight|energy|size|efficiency|"
    r"temperature|durability|performance|emissions|"
    r"pressure|water|power|maintenance|noise)\b",

    r"\b(?:limited|without|replace|use|using)\b"
    r".{0,100}\b(?:materials?|electricity|water|energy|"
    r"plastic|metal|resources?|budget|power)\b",

    r"\b(?:high|low|extreme)\b.{0,30}"
    r"\b(?:temperature|pressure|humidity|altitude)\b",

    r"\b(?:scalability|manufacturing|maintenance|"
    r"environmental impact|operating conditions)\b",
)


def evaluate_contextual_query(
    query,
    context=None,
    purpose="reverse"
):
    decision = evaluate_query(query)

    if decision.allowed:
        return decision

    if decision.category != "out_of_scope":
        return decision

    text = normalize_query(query)

    if purpose == "reverse":
        if matches(text, MECHANISM_PATTERNS):
            return GuardDecision(
                True,
                "scientific_mechanism",
                "Scientific mechanism detected."
            )

    if purpose == "simulation":
        if not isinstance(context, str):
            return decision

        context_decision = evaluate_query(context)

        if (
            context_decision.allowed
            and matches(text, CONSTRAINT_PATTERNS)
        ):
            return GuardDecision(
                True,
                "scientific_constraint",
                "Constraint linked to a scientific problem."
            )

    return decision


# ===== EXPANDED SCIENTIFIC SCOPE V2 =====

SCIENTIFIC_DOMAINS += (

    # Transportation and logistics
    r"\btraffic\b",
    r"\bcongestion\b",
    r"\btransportation\b",
    r"\btransport\b",
    r"\brouting\b",
    r"\broute optimization\b",
    r"\broad networks?\b",
    r"\btraffic signals?\b",
    r"\blogistics\b",
    r"\bvehicle\w*\b",
    r"\bpublic transit\b",
    r"\bsupply chains?\b",

    # Civil engineering and infrastructure
    r"\bflood\w*\b",
    r"\bdrainage\b",
    r"\binfrastructure\b",
    r"\bconstruction\b",
    r"\bbridges?\b",
    r"\bbuildings?\b",
    r"\bconcrete\b",
    r"\burban planning\b",
    r"\bearthquake\w*\b",
    r"\bstructural\b",
    r"\barchitecture\b",

    # Energy and electrical engineering
    r"\bbatter(?:y|ies)\b",
    r"\belectric\w*\b",
    r"\bpower grids?\b",
    r"\bphotovoltaic\w*\b",
    r"\bwind turbines?\b",
    r"\bfuel cells?\b",
    r"\bcharging\b",
    r"\benergy storage\b",
    r"\bcircuits?\b",
    r"\belectronic\w*\b",

    # Mechanical and manufacturing
    r"\bmechanical\b",
    r"\bmanufactur\w*\b",
    r"\bfriction\b",
    r"\bvibration\w*\b",
    r"\baerodynamic\w*\b",
    r"\bengines?\b",
    r"\bmotors?\b",
    r"\bheat transfer\b",
    r"\bcooling\b",
    r"\bheating\b",
    r"\b3d printing\b",
    r"\bautomation\b",
    r"\bsensors?\b",

    # Computer science and information technology
    r"\bcomputer science\b",
    r"\bcomputer networks?\b",
    r"\bdata processing\b",
    r"\bcomputational\b",
    r"\bcybersecurity\b",
    r"\bnetwork latency\b",
    r"\bcloud computing\b",
    r"\bdistributed systems?\b",
    r"\bneural networks?\b",
    r"\bcomputer vision\b",
    r"\bdeep learning\b",
    r"\bedge computing\b",
    r"\bdata storage\b",
    r"\bresource allocation\b",

    # Environmental science
    r"\bpollution\b",
    r"\bwaste management\b",
    r"\brecycling\b",
    r"\bemissions?\b",
    r"\bwater scarcity\b",
    r"\bwater treatment\b",
    r"\bair quality\b",
    r"\bwater quality\b",
    r"\bsoil erosion\b",
    r"\bmicroplastics?\b",
    r"\becosystems?\b",
    r"\bdrought\b",

    # Agriculture and food science
    r"\birrigation\b",
    r"\bcrops?\b",
    r"\bfarming\b",
    r"\bfood preservation\b",
    r"\bfood waste\b",
    r"\bsoil\b",
    r"\bfertili[sz]ers?\b",
    r"\bplant growth\b",
    r"\bfood production\b",

    # Healthcare and life sciences
    r"\bdisease\w*\b",
    r"\bdiagnostic\w*\b",
    r"\bdrug delivery\b",
    r"\bprosthetic\w*\b",
    r"\btissue engineering\b",
    r"\bpathogen\w*\b",
    r"\bbacteria\b",
    r"\binfection\w*\b",
    r"\bwound healing\b",
    r"\bpatient monitoring\b",

    # Materials and physical sciences
    r"\bcorrosion\b",
    r"\badhesion\b",
    r"\bcomposites?\b",
    r"\bcoatings?\b",
    r"\bnanomaterials?\b",
    r"\bfluid dynamics\b",
    r"\bthermal conductivity\b",
    r"\bchemical reactions?\b",
    r"\bcatalysis\b",
    r"\bmembranes?\b",
    r"\bsemiconductor\w*\b",
)

INNOVATION_INTENT += (
    r"\bsolutions?\b",
    r"\bsolv(?:e|ing)\b",
    r"\bprevent\w*\b",
    r"\bmitigat\w*\b",
    r"\bcontrol\w*\b",
    r"\bdetect\w*\b",
    r"\bpredict\w*\b",
    r"\bmonitor\w*\b",
    r"\bmanage\w*\b",
    r"\benhanc\w*\b",
    r"\bminimi[sz]\w*\b",
    r"\bmaximi[sz]\w*\b",
    r"\baccelerat\w*\b",
    r"\bautomat\w*\b",
    r"\breplac\w*\b",
    r"\bimprovement\b",
    r"\breduction\b",
    r"\bprevention\b",
    r"\bconservation\b",
    r"\bchallenges?\b",
    r"\bproblems?\b",
    r"\bperformance\b",
    r"\breliability\b",
    r"\bdurability\b",
    r"\bscalability\b",
    r"\boptimization\b",
    r"\boptimisation\b",
    r"\bhow (?:can|could|to)\b",
)

# Broader creative-writing restrictions
GENERAL_PATTERNS += (
    r"\bwrite\b.{0,50}\b(?:story|poem|song|novel|fiction)\b",
    r"\b(?:dating|relationship|romantic) advice\b",
    r"\bcelebrity gossip\b",
    r"\bwrite\b.{0,30}\b(?:birthday|anniversary) wishes\b",
)
