# Codebook - Learning from Play (LfP) Corpus v1.0

Codebook version 1.1. This file is generated from `scripts/codebook.py`, the same source the coders' instructions are built from.

## 1. Unit of analysis

One **item** = one public post, comment, video caption or tweet. Thread and video titles are stored as context and were shown to coders as context only.

## 2. Inclusion criterion

An item is included when it contains a **first-hand account** (the author's own experience, or a specific person they directly observed, such as their child or students) that links **playing a video game** to real-world history, mythology, religion, folklore or culture through learning, interest, follow-up exploration, formal education, later learning, a changed perspective, a grounded judgement about accuracy, a misconception, or an explicit report of *not* learning. Humorous or hyperbolic self-reports are included and flagged `ironic_tone`.

### Exclusion reasons (`exclusion_reason` in the selection log)

| code | definition |
|---|---|
| no_first_hand_experience | General opinion, argument or claim about games and learning with no account of the author's own (or a directly observed person's) experience. |
| not_game_attributed | Learning or interest is described but is not attributed to playing a video game. |
| fiction_lore_only | Talks only about in-game lore, plot or gameplay; no link to real-world history, mythology or culture. |
| question_or_request | Asks for recommendations or poses a question without giving an own experience. |
| promotional_or_creator_content | Advertising, channel promotion, or a creator's scripted caption with no personal learning account. |
| off_topic | Not about video games and history / mythology / culture. |
| too_vague | Too short or ambiguous to tell what, if anything, was learned or sparked. |
| non_english | Not written in English. |
| not_supported_at_verification | Accepted by the coders but judged `not_supported` at the verification step (see `evidence_type`). |
| combined_dissent | Passed coding and verification, but only two of three coders included it, at least one verifier judged it `not_supported`, and the independent decision model both scored inclusion below 0.2 and labelled it `not_supported`. |

### `evidence_type` - what kind of first-hand link the item contains (single)

Assigned in a separate verification step to every item the coders included, by three independent verifiers. Items that at least two verifiers judged `not_supported` were removed. **For analyses that need the strictest definition of "learning from a game", keep `explicit_game_effect` (and, if thread context is acceptable, `context_dependent_effect`).** `accuracy_evaluation` and `prior_interest_or_knowledge` items are first-hand accounts that relate games to history or mythology without claiming the game changed what the author knows or cares about.

| value | definition |
|---|---|
| explicit_game_effect | The item's own words say that playing a game led the author (or a specific person they observed) to learn about, become interested in, look up, study or better understand real-world history, mythology, religion, folklore or culture; or that it helped, hindered or shaped their schooling, later learning, career or travel; or that it misled them; or that they explicitly learned nothing from it. |
| context_dependent_effect | Such an effect is being reported, but only becomes clear when the item is read together with the thread or video title (for example a short answer to "What did this game teach you about history?"). |
| accuracy_evaluation | The author judges how accurate or authentic a game's treatment of real history, mythology or culture is, from their own play or knowledge, without reporting any effect on their own learning or interest. |
| prior_interest_or_knowledge | The author's existing interest in or knowledge of history, mythology or culture led them to the game or shaped how they enjoyed it; nothing says the game taught or changed anything. |
| not_supported | None of the above: gameplay knowledge only, fictional lore only, a general opinion or recommendation with no own experience, a claim about other people in general, a book or video recommendation with no link to a game, or off-topic text. |

## 3. Variables

Multi-label variables are stored as lists (JSONL / Parquet) or pipe-separated strings (CSV). For every multi-label variable there are two versions: the plain name holds labels assigned by **at least two** including coders (consensus, higher precision); the `_any` suffix holds labels assigned by **any** including coder (union, higher recall).

### `speaker_role` - Speaker role (single)

| value | definition |
|---|---|
| player | Author describes their own experience as a player. |
| observer_parent_or_peer | Author describes a specific person they observed (child, sibling, friend, partner). |
| educator | Author is a teacher, professor, tutor or museum educator describing students or their own teaching use. |
| other | Any other first-hand vantage point. |

### `learning_dimensions` - Learning dimensions (multi)

| value | definition |
|---|---|
| knowledge_acquisition | Reports learning specific content (facts, names, events, stories, places, concepts) from the game itself. |
| interest_curiosity | Game sparked, started or deepened interest or curiosity in a historical period, mythology or culture. |
| information_seeking | Went beyond the game to find out more (searched online, read, watched, visited, asked). |
| formal_education_link | Connects the game to school / university: class performance, coursework, exams, course or degree choice, or classroom use. |
| preparation_for_future_learning | Game-derived knowledge or interest made LATER learning easier, faster or more meaningful (already knew it when it came up in class, recognised names in a museum, had a scaffold for a book). |
| critical_reflection_on_accuracy | Evaluates, questions or compares the game's historical / mythological accuracy or cultural authenticity. |
| misconception | Reports a false belief picked up from a game, or one later corrected. |
| emotional_connection | Emotional attachment, empathy or humanisation of historical / mythological figures or peoples. |
| perspective_appreciation_shift | Changed view of, respect for, or appreciation of a culture, people or period. |
| identity_life_trajectory | Lasting effect on identity or life path: hobby, major, career, travel, 'history buff', lifelong interest. |
| skepticism_or_no_learning | First-hand report that a game taught little / nothing, or that the learning was shallow or wrong. |

### `content_domains` - Content domains (multi)

| value | definition |
|---|---|
| history_events_periods | Historical events, eras, wars, chronology. |
| historical_figures | Real historical persons. |
| mythology_religion | Myths, gods, pantheons, religious belief and ritual. |
| literature_folklore | Epics, classical texts, folk tales (Iliad, Edda, Journey to the West, Romance of the Three Kingdoms...). |
| geography | Places, maps, countries, cities, borders. |
| language | Words, names, etymology, language learning. |
| art_architecture | Art, monuments, buildings, visual culture. |
| daily_life_material_culture | Everyday life, customs, clothing, food, social structure. |
| military_technology | Weapons, tactics, vehicles, technology. |
| politics_economics | Political systems, diplomacy, trade, economics. |
| other | Any other real-world content domain. |

### `game_features_credited` - Game features credited (multi)

| value | definition |
|---|---|
| narrative_story | Plot, quests, storytelling. |
| characters | Specific characters or their portrayal. |
| world_exploration | Exploring the game world, environments, locations, architecture. |
| codex_encyclopedia | In-game encyclopedia / database / tooltips / Discovery Tour / Civilopedia / loading-screen text. |
| gameplay_systems | Mechanics, strategy, simulation, tech trees, map play. |
| audiovisual_art_music | Visual art style, music, voice, language audio. |
| paratexts_community | Wikis, forums, YouTube lore / historian videos, mods, developer commentary. |
| unspecified | No game feature is credited. |

### `followup_actions` - Follow-up actions beyond the game (multi)

| value | definition |
|---|---|
| online_search_wiki | Googled, Wikipedia, wikis, forums. |
| books_primary_sources | Read books, translations, primary texts, academic articles. |
| videos_documentaries_podcasts | Watched or listened to non-game media. |
| formal_course_or_degree | Took a class, chose a major / minor / degree. |
| travel_museum_heritage | Visited museums, heritage sites or countries. |
| discussion_with_others | Talked with family, friends, teachers or online communities. |
| other_games_media | Sought other games, films, series on the topic. |
| creative_or_hobby | Creative work, re-enactment, language study, collecting. |
| none_reported | No follow-up action is reported. |

### `transfer_settings` - Later settings where game-derived knowledge or interest mattered (multi)

| value | definition |
|---|---|
| school_class | Primary / secondary school lesson. |
| higher_education | College or university course. |
| exam_or_quiz | Exam, test, quiz, trivia. |
| reading_or_media | Later reading, film, TV or other media made more sense. |
| travel_or_museum | Recognition or richer experience when travelling or at a museum. |
| conversation_social | Conversation, social situations. |
| work_career | Work or career. |
| none_reported | No later setting is reported. |

### `accuracy_stance` - Stance on the game's accuracy (single)

| value | definition |
|---|---|
| not_addressed | Accuracy is not discussed. |
| accepts_as_accurate | Treats the game as an accurate source. |
| aware_of_inaccuracy_still_values | Knows the game takes liberties but still credits it with learning / interest. |
| critical_misleading | Regards the game as misleading or harmful to understanding. |
| fact_checked_independently | Describes checking the game's content against outside sources. |

### `framework_themes` - Themes from the companion study's framework (multi)

| value | definition |
|---|---|
| T1_narrative_immersion | Narrative engagement / immersion in the story world is the context for learning. |
| T2_emotional_attachment_humanization | Emotional attachment to, or humanisation of, mythological / historical figures. |
| T3_exploration_beyond_game | Active cultural exploration beyond the virtual world. |
| T4_cognitive_shift_cultural_reflection | Cognitive shift or reflection on cultural values. |
| T5_entertainment_vs_authenticity | Tension between entertainment and cultural / historical authenticity. |

### `cultures` - Cultures, traditions or periods referred to (multi)

`norse`, `greek`, `roman`, `egyptian`, `chinese`, `japanese`, `celtic`, `indian_hindu`, `near_east_mesopotamian`, `mesoamerican_south_american`, `indigenous`, `slavic`, `medieval_europe`, `renaissance_early_modern_europe`, `islamic_world`, `african`, `american_us`, `modern_19th_century`, `world_war_1`, `world_war_2`, `cold_war_contemporary`, `other`, `unspecified`

### `formal_education_outcome` (single)

`none`, `helped_in_class_or_exam`, `chose_course_or_major`, `career`, `teacher_used_game`, `other`

### `life_stage_at_play` (single)

`childhood`, `adolescence`, `adulthood`, `unspecified`

### `valence` (single)

`positive`, `mixed`, `negative`, `neutral`

### Decision rules given to coders

- `information_seeking` needs an action; wanting to know more is `interest_curiosity`.
- `preparation_for_future_learning` needs a later learning situation that went better because of the game; the setting is coded in `transfer_settings`.
- `formal_education_link` covers any connection to formal schooling; the specific outcome is coded in `formal_education_outcome`.
- A recommendation without an own experience is excluded (`no_first_hand_experience`).
- Lore discussion with no real-world referent is excluded (`fiction_lore_only`).

## 4. Data dictionary

### `lfp_corpus_v1.0_public` (.csv / .jsonl / .parquet) and `lfp_corpus_v1.0_full`

| variable | tier | description |
|---|---|---|
| item_id | both | Corpus identifier (keyed hash; not derivable from the platform id). |
| platform | both | reddit, youtube, tiktok, x. |
| item_type | both | post, comment, video_caption, tweet. |
| year | both | Year the item was posted. See `date_precision`. |
| date_precision | both | second, day, approx_month, approx_year (YouTube exposes only relative dates). |
| year_month | full | YYYY-MM of posting. |
| community | both* | Subreddit (public tier: Reddit only). Full-text tier also holds YouTube channel names. |
| author_id | both | Pseudonymous author id (keyed hash). Same author = same id within a platform. |
| thread_id | both | Pseudonymous id of the thread / video the item belongs to. |
| is_reply | both | True when the item replies to another comment rather than to the thread / video. |
| thread_is_learning_prompt | both | True when the thread or video title itself asks about learning from games. |
| n_words | both | Word count of the item text. |
| engagement_band | public | Platform score at retrieval (Reddit score; likes elsewhere), banded: 0, 1-9, 10-99, 100-999, 1000+. |
| engagement | full | Exact platform score at retrieval. |
| retrieval_sources | both | Which collection route(s) retrieved the item. |
| inclusion_basis | both | three_coders_agree or two_of_three_coders. (two_coders_agree_third_missing / legacy_adjudicator_third_missing apply only where coder C returned no decision.) |
| n_including_coders | both | How many coders voted to include the item (2 or 3). |
| evidence_type | both | Verified type of evidence; see section 2. |
| evidence_type_basis | both | three_verifiers_agree, two_of_three_verifiers, or verifiers_differ_most_cautious_label (no two agreed; the supported label listed last in section 2 was kept). |
| jev_p_include | both | Supplementary: probability (0 to 1) that the item meets the inclusion criterion, from an independent decision model. Use it to rank or threshold items. Its only role in selection is the narrow combined-dissent rule (section 2). |
| jev_evidence_type, jev_evidence_confidence | both | Supplementary: the same decision model's evidence type for the item and its probability for that choice. Not used for `evidence_type`. |
| coder_confidence | both | Lowest confidence any including coder gave the inclusion decision. |
| speaker_role ... framework_themes | both | Codes defined in section 3. |
| games | both | Canonical names of tracked games / series credited by the author. |
| games_as_written | both | Game names as extracted by the coders (free text). |
| ironic_tone | both | At least two including coders judged the claim mainly joking or hyperbolic. |
| pii_flag | both | Any including coder judged that the text could identify a private person. |
| paraphrase | both | One-sentence model-written paraphrase. Blank in the public tier when it overlapped the original wording (8+ consecutive words). |
| paraphrase_overlap_flag | public | True when the paraphrase was withheld for that reason. |
| text | full | De-identified verbatim text (URLs, handles, e-mail addresses and phone numbers replaced by tokens). |
| context_title, context_excerpt | full | Title and opening of the thread / video the item belongs to. |
| evidence_quote | full | Verbatim span the first coder judged most informative. |
| text_withheld | full | True where `text`, `context_excerpt` and `evidence_quote` are withheld because a coder flagged self-identifying details (`pii_flag`). Codes and paraphrase remain. |
| *_coders_agree | full | Whether including coders agreed on each single-choice code. |

### `lfp_corpus_v1.0_public_wide.csv`

One row per item with 0/1 indicator columns for every consensus label (`dim_*`, `dom_*`, `cul_*`, `feat_*`, `act_*`, `trf_*`, `theme_*`), for direct use in statistical software.

### `lfp_corpus_v1.0_coder_decisions.csv`

One row per item per coder (A, B, C; plus `legacy_adjudicator` for the items it coded under the earlier two-coder design) with that coder's raw codes, for anyone who wants to recompute agreement or apply a different consensus rule.

### `lfp_corpus_v1.0_selection_log.csv`

One row per candidate item with the screening decision, each coder's inclusion decision, each verifier's evidence type, the stage reached and the exclusion reason. This file reproduces the selection flow.
