"""Codebook: single source of truth for coder prompts, JSON schemas and docs."""
from __future__ import annotations

CODEBOOK_VERSION = "1.1"

EXCL = {
    "none": "Item is included.",
    "no_first_hand_experience": "General opinion, argument or claim about games and learning with no account of the author's own (or a directly observed person's) experience.",
    "not_game_attributed": "Learning or interest is described but is not attributed to playing a video game.",
    "fiction_lore_only": "Talks only about in-game lore, plot or gameplay; no link to real-world history, mythology or culture.",
    "question_or_request": "Asks for recommendations or poses a question without giving an own experience.",
    "promotional_or_creator_content": "Advertising, channel promotion, or a creator's scripted caption with no personal learning account.",
    "off_topic": "Not about video games and history / mythology / culture.",
    "too_vague": "Too short or ambiguous to tell what, if anything, was learned or sparked.",
    "non_english": "Not written in English.",
}

ROLE = {
    "player": "Author describes their own experience as a player.",
    "observer_parent_or_peer": "Author describes a specific person they observed (child, sibling, friend, partner).",
    "educator": "Author is a teacher, professor, tutor or museum educator describing students or their own teaching use.",
    "other": "Any other first-hand vantage point.",
}

DIMS = {
    "knowledge_acquisition": "Reports learning specific content (facts, names, events, stories, places, concepts) from the game itself.",
    "interest_curiosity": "Game sparked, started or deepened interest or curiosity in a historical period, mythology or culture.",
    "information_seeking": "Went beyond the game to find out more (searched online, read, watched, visited, asked).",
    "formal_education_link": "Connects the game to school / university: class performance, coursework, exams, course or degree choice, or classroom use.",
    "preparation_for_future_learning": "Game-derived knowledge or interest made LATER learning easier, faster or more meaningful (already knew it when it came up in class, recognised names in a museum, had a scaffold for a book).",
    "critical_reflection_on_accuracy": "Evaluates, questions or compares the game's historical / mythological accuracy or cultural authenticity.",
    "misconception": "Reports a false belief picked up from a game, or one later corrected.",
    "emotional_connection": "Emotional attachment, empathy or humanisation of historical / mythological figures or peoples.",
    "perspective_appreciation_shift": "Changed view of, respect for, or appreciation of a culture, people or period.",
    "identity_life_trajectory": "Lasting effect on identity or life path: hobby, major, career, travel, 'history buff', lifelong interest.",
    "skepticism_or_no_learning": "First-hand report that a game taught little / nothing, or that the learning was shallow or wrong.",
}

DOMAIN = {
    "history_events_periods": "Historical events, eras, wars, chronology.",
    "historical_figures": "Real historical persons.",
    "mythology_religion": "Myths, gods, pantheons, religious belief and ritual.",
    "literature_folklore": "Epics, classical texts, folk tales (Iliad, Edda, Journey to the West, Romance of the Three Kingdoms...).",
    "geography": "Places, maps, countries, cities, borders.",
    "language": "Words, names, etymology, language learning.",
    "art_architecture": "Art, monuments, buildings, visual culture.",
    "daily_life_material_culture": "Everyday life, customs, clothing, food, social structure.",
    "military_technology": "Weapons, tactics, vehicles, technology.",
    "politics_economics": "Political systems, diplomacy, trade, economics.",
    "other": "Any other real-world content domain.",
}

CULTURES = [
    "norse", "greek", "roman", "egyptian", "chinese", "japanese", "celtic", "indian_hindu", "near_east_mesopotamian",
    "mesoamerican_south_american", "indigenous", "slavic", "medieval_europe", "renaissance_early_modern_europe",
    "islamic_world", "african", "american_us", "modern_19th_century", "world_war_1", "world_war_2",
    "cold_war_contemporary", "other", "unspecified",
]

FEATURES = {
    "narrative_story": "Plot, quests, storytelling.",
    "characters": "Specific characters or their portrayal.",
    "world_exploration": "Exploring the game world, environments, locations, architecture.",
    "codex_encyclopedia": "In-game encyclopedia / database / tooltips / Discovery Tour / Civilopedia / loading-screen text.",
    "gameplay_systems": "Mechanics, strategy, simulation, tech trees, map play.",
    "audiovisual_art_music": "Visual art style, music, voice, language audio.",
    "paratexts_community": "Wikis, forums, YouTube lore / historian videos, mods, developer commentary.",
    "unspecified": "No game feature is credited.",
}

FOLLOWUP = {
    "online_search_wiki": "Googled, Wikipedia, wikis, forums.",
    "books_primary_sources": "Read books, translations, primary texts, academic articles.",
    "videos_documentaries_podcasts": "Watched or listened to non-game media.",
    "formal_course_or_degree": "Took a class, chose a major / minor / degree.",
    "travel_museum_heritage": "Visited museums, heritage sites or countries.",
    "discussion_with_others": "Talked with family, friends, teachers or online communities.",
    "other_games_media": "Sought other games, films, series on the topic.",
    "creative_or_hobby": "Creative work, re-enactment, language study, collecting.",
    "none_reported": "No follow-up action is reported.",
}

TRANSFER = {
    "school_class": "Primary / secondary school lesson.",
    "higher_education": "College or university course.",
    "exam_or_quiz": "Exam, test, quiz, trivia.",
    "reading_or_media": "Later reading, film, TV or other media made more sense.",
    "travel_or_museum": "Recognition or richer experience when travelling or at a museum.",
    "conversation_social": "Conversation, social situations.",
    "work_career": "Work or career.",
    "none_reported": "No later setting is reported.",
}

EDU = ["none", "helped_in_class_or_exam", "chose_course_or_major", "career", "teacher_used_game", "other"]
STAGE = ["childhood", "adolescence", "adulthood", "unspecified"]
ACCURACY = {
    "not_addressed": "Accuracy is not discussed.",
    "accepts_as_accurate": "Treats the game as an accurate source.",
    "aware_of_inaccuracy_still_values": "Knows the game takes liberties but still credits it with learning / interest.",
    "critical_misleading": "Regards the game as misleading or harmful to understanding.",
    "fact_checked_independently": "Describes checking the game's content against outside sources.",
}
VALENCE = ["positive", "mixed", "negative", "neutral"]
THEMES = {
    "T1_narrative_immersion": "Narrative engagement / immersion in the story world is the context for learning.",
    "T2_emotional_attachment_humanization": "Emotional attachment to, or humanisation of, mythological / historical figures.",
    "T3_exploration_beyond_game": "Active cultural exploration beyond the virtual world.",
    "T4_cognitive_shift_cultural_reflection": "Cognitive shift or reflection on cultural values.",
    "T5_entertainment_vs_authenticity": "Tension between entertainment and cultural / historical authenticity.",
}
CONF = ["high", "medium", "low"]


def _defs(d):
    return "\n".join(f"  - {k}: {v}" for k, v in d.items())


SCREEN_PROMPT = """You are screening public social-media posts for an education research corpus about informal learning from video games.

KEEP (answer "Y") an item if it contains, or plausibly contains, a FIRST-HAND account (the author's own experience, or a specific person they directly observed such as their child or students) in which playing a video game is linked to real-world history, mythology or culture in at least one of these ways: learned something; became interested or curious; looked things up, read, watched or visited afterwards; it helped in (or shaped) school / university / career; it prepared them for later learning; it changed how they see a culture or period; they evaluated the game's accuracy from their own experience; or they report that a game misled them or taught them nothing.

REJECT (answer "N") items that are clearly none of the above: pure game lore / plot / gameplay talk, general opinions with no personal account, questions or recommendation requests, advertising or creator captions, jokes with no claim, off-topic text, non-English text.

Answer "U" when you cannot tell. When in doubt between Y and N, prefer "U". The thread or video title is context: a short reply to "Which game taught you the most history?" that names a game and what it taught is a "Y".

Return JSON only: {"r": [{"i": <item number>, "d": "Y" | "N" | "U"}, ...]} with one entry per item."""


def coding_prompt(with_text_fields: bool) -> str:
    tail = (
        '- quote: the single most informative VERBATIM span from the item (max 25 words), copied exactly.\n'
        '- paraphrase: one neutral sentence (max 30 words) restating the experience in your own words, with no names of private persons, usernames or places of residence.\n'
        '  When include = false, set quote and paraphrase to "".\n'
        if with_text_fields else ""
    )
    return f"""You are a trained qualitative coder for an education research project on informal learning about history, mythology and culture from video games. Code each item independently, using only what the item says (the thread / video title is context, not content to code).

STEP 1 - INCLUSION. include = true only if the item contains a FIRST-HAND account (the author's own experience, or a specific person they directly observed: their child, sibling, friend, students) that links PLAYING A VIDEO GAME to real-world history, mythology, religion, folklore or culture through learning, interest, follow-up exploration, formal education, later learning, a changed perspective, a grounded judgement about accuracy, a misconception, or an explicit report of NOT learning. Humorous or exaggerated self-reports ("everything I know about Greek myth comes from God of War") count and are flagged ironic. If include = false, give the single best exclusion reason and leave every list empty and every other field at its neutral value (role "other", edu "none", stage "unspecified", accuracy "not_addressed", valence "neutral", conf as appropriate).
Exclusion reasons:
{_defs({k: v for k, v in EXCL.items() if k != "none"})}

STEP 2 - CODES (only when include = true; apply every code that is clearly supported, do not infer beyond the text).
role (one):
{_defs(ROLE)}
dims - learning dimensions (one or more):
{_defs(DIMS)}
domain - real-world content domains (zero or more):
{_defs(DOMAIN)}
cultures (zero or more of): {", ".join(CULTURES)}
games: every video game or series the author credits, as written (list of strings; [] if none is named).
features - game features the author credits (one or more):
{_defs(FEATURES)}
followup - actions taken beyond the game (one or more):
{_defs(FOLLOWUP)}
transfer - later settings where the game-derived knowledge or interest mattered (one or more):
{_defs(TRANSFER)}
edu - formal education outcome (one of): {", ".join(EDU)}
stage - author's life stage when playing (one of): {", ".join(STAGE)}
accuracy - stance on the game's accuracy (one):
{_defs(ACCURACY)}
valence - overall evaluation of the game's effect on their learning (one of): {", ".join(VALENCE)}
themes - themes from the study framework (zero or more):
{_defs(THEMES)}
ironic: true if the claim is mainly joking / hyperbolic.
pii: true if the text names a private individual, gives contact details, a precise home location, a school name together with an age, or other details that could identify the author.
minor: true only if the author states or clearly implies they are CURRENTLY under 18.
conf: your confidence in the inclusion decision (high, medium, low).
{tail}
Decision rules:
- "information_seeking" needs an action; wanting to know more is "interest_curiosity".
- "preparation_for_future_learning" needs a later learning situation that went better because of the game; code the setting in transfer.
- "formal_education_link" covers any connection to formal schooling; add the specific outcome in edu.
- A recommendation ("you should play X to learn history") without an own experience is excluded as no_first_hand_experience.
- Lore discussion with no real-world referent is excluded as fiction_lore_only.

Return JSON only, with one object per item in the same order, using the item numbers given."""


def coding_schema(with_text_fields: bool) -> dict:
    def arr(enum):
        return {"type": "array", "items": {"type": "string", "enum": list(enum)}}

    props = {
        "i": {"type": "integer"},
        "include": {"type": "boolean"},
        "excl": {"type": "string", "enum": list(EXCL)},
        "role": {"type": "string", "enum": list(ROLE)},
        "dims": arr(DIMS),
        "domain": arr(DOMAIN),
        "cultures": arr(CULTURES),
        "games": {"type": "array", "items": {"type": "string"}},
        "features": arr(FEATURES),
        "followup": arr(FOLLOWUP),
        "transfer": arr(TRANSFER),
        "edu": {"type": "string", "enum": EDU},
        "stage": {"type": "string", "enum": STAGE},
        "accuracy": {"type": "string", "enum": list(ACCURACY)},
        "valence": {"type": "string", "enum": VALENCE},
        "themes": arr(THEMES),
        "ironic": {"type": "boolean"},
        "pii": {"type": "boolean"},
        "minor": {"type": "boolean"},
        "conf": {"type": "string", "enum": CONF},
    }
    if with_text_fields:
        props["quote"] = {"type": "string"}
        props["paraphrase"] = {"type": "string"}
    item = {"type": "object", "properties": props, "required": list(props), "additionalProperties": False}
    return {"type": "object", "properties": {"items": {"type": "array", "items": item}}, "required": ["items"], "additionalProperties": False}


SCREEN_SCHEMA = {
    "type": "object",
    "properties": {"r": {"type": "array", "items": {"type": "object", "properties": {"i": {"type": "integer"}, "d": {"type": "string", "enum": ["Y", "N", "U"]}},
                                                     "required": ["i", "d"], "additionalProperties": False}}},
    "required": ["r"], "additionalProperties": False,
}

MULTI_FIELDS = {"dims": list(DIMS), "domain": list(DOMAIN), "cultures": CULTURES, "features": list(FEATURES),
                "followup": list(FOLLOWUP), "transfer": list(TRANSFER), "themes": list(THEMES)}
SINGLE_FIELDS = {"role": list(ROLE), "edu": EDU, "stage": STAGE, "accuracy": list(ACCURACY), "valence": VALENCE}
BOOL_FIELDS = ["ironic", "pii", "minor"]

# ------------------------------------------------------------- verification
EVIDENCE = {
    "explicit_game_effect": "The item's own words say that playing a game led the author (or a specific person they observed) to learn about, become interested in, look up, study or better understand real-world history, mythology, religion, folklore or culture; or that it helped, hindered or shaped their schooling, later learning, career or travel; or that it misled them; or that they explicitly learned nothing from it.",
    "context_dependent_effect": "Such an effect is being reported, but only becomes clear when the item is read together with the thread or video title (for example a short answer to \"What did this game teach you about history?\").",
    "accuracy_evaluation": "The author judges how accurate or authentic a game's treatment of real history, mythology or culture is, from their own play or knowledge, without reporting any effect on their own learning or interest.",
    "prior_interest_or_knowledge": "The author's existing interest in or knowledge of history, mythology or culture led them to the game or shaped how they enjoyed it; nothing says the game taught or changed anything.",
    "not_supported": "None of the above: gameplay knowledge only, fictional lore only, a general opinion or recommendation with no own experience, a claim about other people in general, a book or video recommendation with no link to a game, or off-topic text.",
}

VERIFY_PROMPT = f"""You are checking items for an education research corpus about learning from video games. Each item was provisionally accepted as a first-hand account linking PLAYING A VIDEO GAME to real-world history, mythology, religion, folklore or culture. Be strict: decide what the ITEM TEXT ITSELF supports. The thread or video title is context only and never counts as the author's own statement.

Choose exactly one evidence type per item:
{_defs(EVIDENCE)}

Rules:
- Real-world referent required: Star Wars, Warhammer, Tolkien or a game's invented lore is not history, mythology or culture.
- Knowing how to play (tactics, units, builds, mechanics) is not learning about history.
- If two types apply, choose the one listed first.
- Jokes and hyperbole that still make a personal claim ("everything I know about Norse myth is from God of War") are explicit_game_effect.

Return JSON only: {{"r": [{{"i": <item number>, "ev": "<evidence type>"}}, ...]}} with one entry per item."""

VERIFY_SCHEMA = {"type": "object", "properties": {"r": {"type": "array", "items": {"type": "object", "properties": {
    "i": {"type": "integer"}, "ev": {"type": "string", "enum": list(EVIDENCE)}}, "required": ["i", "ev"], "additionalProperties": False}}},
    "required": ["r"], "additionalProperties": False}
