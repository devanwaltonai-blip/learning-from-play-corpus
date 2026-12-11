"""Lexical screens used before any model sees the data.

These are deliberately high-recall. They are reported in the codebook as the
"lexical pre-screen" step of the selection flow.
"""
from __future__ import annotations

import re

import config as C

LEARN_RE = re.compile(
    r"\b(learn(ed|t|ing|s)?|taught|teach(es|ing)?|got me (in)?to|get(s|ting)? me (in)?to|got into|"
    r"interest(ed|ing)? in|interest in|spark(ed|s)?|curio(us|sity)|fascinat\w+|obsess\w+|rabbit ?hole|"
    r"look(ed|ing)? (it |them |that |this |things |stuff )?up|googl\w+|wiki(pedia)?|research(ed|ing)?|"
    r"read(ing)? (up |more )?(about|on|the)|stud(y|ied|ying)|"
    r"history (class|teacher|exam|test|major|degree|lesson|professor|buff|nerd|minor|course)|"
    r"(in|at) (school|class|college|university|uni)|degree|major(ed|ing)?|professor|teacher|educat\w+|"
    r"knowledge|knew|inspir\w+|because of (this|that|the|these|those|a|video)? ?games?|thanks to|"
    r"introduc\w+ (me|to)|my introduction|first exposure|exposed me|appreciat\w+|(in)?accura\w+|"
    r"misconception\w*|reali[sz]ed?|didn'?t know|never knew|had no idea|found out|turns out|"
    r"everything i know|all i know|what i know|passed|exam|quiz|trivia|documentar\w+|museum\w*|podcast\w*)\b",
    re.I,
)

DOMAIN_RE = re.compile(
    r"\b(histor\w+|myth\w*|legend\w*|folklore|folk ?tale\w*|cultur\w+|norse|viking\w*|greek|greece|roman|rome|"
    r"egypt\w*|japan\w*|china|chinese|ancient|medieval|middle ages|renaissance|revolution\w*|ww[12i]+|"
    r"world war|civil war|empire\w*|dynasty|samurai|shinto|buddh\w+|hindu\w*|celtic|aztec\w*|maya\w*|"
    r"mesopotam\w+|gods?|goddess\w*|deit\w+|pantheon|odin|thor|loki|zeus|ragnar[oö]k|edda|iliad|odyssey|"
    r"journey to the west|wukong|monkey king|amaterasu|pharaoh\w*|crusade\w*|geograph\w+|civili[sz]\w+|"
    r"archaeolog\w+|heritage|religio\w+|byzanti\w+|ottoman\w*|mongol\w*|persia\w*|sparta\w*|athens|"
    r"three kingdoms|templar\w*|feudal|bohemia\w*|peloponnes\w+|classics|classical|epic poem|saga\w*)\b",
    re.I,
)

GAME_WORD_RE = re.compile(r"\b(games?|gaming|video ?games?|gamers?|played|playing|playthrough)\b", re.I)
QUESTION_PROMPT_RE = re.compile(r"\b(what|which|anything|something|how)\b.{0,90}\b(learn\w*|taught|teach\w*)\b", re.I)

# Thread/video titles that themselves ask about learning from games; replies in
# these threads inherit their meaning from the title ("Age of Empires 2." is an
# answer to "Which game taught you the most history?").
PROMPT_RE = re.compile(
    r"(taught|teach|learn|educat|got (you|me|u) into|get (you|me) into|spark|interest in|knowledge|"
    r"know about|because of a (video )?game|history (class|major|degree|buff)|mytholog\w+ (nerd|buff|fan))",
    re.I,
)


def _alias_patterns():
    pats = []
    for key, name, aliases, cat, cultures, topics in C.GAMES:
        words = set(a.lower() for a in aliases)
        words.add(name.lower())
        for w in words:
            w = re.sub(r"\s+(game|supergiant)$", "", w)
            if len(w) < 4 and w not in ("fgo", "eu4"):
                continue
            pats.append((key, re.compile(r"(?<![a-z0-9])" + re.escape(w).replace("\\'", "['’]?").replace("'", "['’]?") + r"(?![a-z0-9])", re.I)))
    extra = {
        "assassins_creed": r"\bAC ?(1|2|3|4|II|III|IV|odyssey|origins|valhalla|unity|mirage|shadows|brotherhood|revelations|syndicate)\b|assassin'?s creed",
        "civilization": r"\bciv(ilization)? ?(1|2|3|4|5|6|7|i{1,3}|iv|v|vi|vii)\b|sid meier",
        "age_of_empires": r"\baoe ?[1234]?\b",
        "crusader_kings": r"\bck[23]\b",
        "hearts_of_iron": r"\bhoi ?[234]\b",
        "total_war": r"\b(rome|medieval|shogun|empire|napoleon|attila) ?(2|ii)? total war\b|\brtw\b",
        "kingdom_come": r"\bkcd ?2?\b",
        "god_of_war": r"\bgow\b|kratos",
        "red_dead": r"\brdr ?2?\b",
        "paradox": r"\bparadox (games?|interactive|titles?)\b|\bgrand strategy\b",
        "hades": r"\bhades( 2| ii)?\b",
        "black_myth_wukong": r"black myth",
        "persona_smt": r"\bsmt\b|megami tensei|\bpersona ?[345]?\b",
    }
    for k, p in extra.items():
        pats.append((k, re.compile(p, re.I)))
    return pats


ALIAS_PATTERNS = _alias_patterns()


def games_mentioned(text: str) -> list[str]:
    out = []
    for key, pat in ALIAS_PATTERNS:
        if key not in out and pat.search(text or ""):
            out.append(key)
    return out


def lexical_hit(text: str) -> bool:
    t = text or ""
    return bool(LEARN_RE.search(t) and DOMAIN_RE.search(t))


# Stricter domain vocabulary for titles: leaves out words that are mostly game titles (god, legend, odyssey, empire, saga).
STRICT_DOMAIN_RE = re.compile(
    r"\b(histor\w+|myth\w*|folklore|cultur\w+|ancient|medieval|middle ages|norse|greek|greece|roman|egypt\w*|viking\w*|"
    r"samurai|geograph\w+|religio\w+|archaeolog\w+|classics|world war|ww[12]|renaissance|three kingdoms|journey to the west)\b",
    re.I,
)


def is_generic_learning_prompt(title: str) -> bool:
    """Title asks what games taught people, without naming history / mythology."""
    t = title or ""
    return bool(PROMPT_RE.search(t) and (GAME_WORD_RE.search(t) or games_mentioned(t)))


def is_learning_prompt(title: str) -> bool:
    """Title asks about, or announces, learning history / mythology / culture from games."""
    t = title or ""
    return bool(is_generic_learning_prompt(t) and STRICT_DOMAIN_RE.search(t))
