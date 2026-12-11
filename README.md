# Learning from Play (LfP) Corpus

**Player self-reports of learning about history, mythology and culture from video games.** Version 1.0. 6,638 coded items from Reddit, YouTube, TikTok and X.

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25077401.svg)](https://doi.org/10.5281/zenodo.25077401)

> Project page with figures and downloads: https://devanwaltonai-blip.github.io/learning-from-play-corpus/
>
> Status: version 1.0, openly released. Codes are model-assigned (three independent coders, majority rule) and have not been validated by human coders. Read the terms of use and the removal procedure in `docs/ETHICS_AND_GOVERNANCE.md` before using the full-text tier.

## What is in the corpus

| platform | n | % of items |
|---|---|---|
| reddit | 4376 | 65.9% |
| youtube | 1125 | 16.9% |
| tiktok | 128 | 1.9% |
| x | 1009 | 15.2% |

**Type of evidence** (one per item; `explicit_game_effect` is the strictest subset)

| evidence type | n | % of items |
|---|---|---|
| explicit_game_effect | 4799 | 72.3% |
| accuracy_evaluation | 758 | 11.4% |
| prior_interest_or_knowledge | 590 | 8.9% |
| context_dependent_effect | 491 | 7.4% |

**Learning dimensions** (consensus codes; an item can have several)

| learning dimension | n | % of items |
|---|---|---|
| knowledge_acquisition | 3896 | 58.7% |
| interest_curiosity | 2914 | 43.9% |
| information_seeking | 1329 | 20.0% |
| critical_reflection_on_accuracy | 1326 | 20.0% |
| formal_education_link | 987 | 14.9% |
| identity_life_trajectory | 786 | 11.8% |
| preparation_for_future_learning | 594 | 8.9% |
| perspective_appreciation_shift | 424 | 6.4% |
| emotional_connection | 196 | 3.0% |
| misconception | 107 | 1.6% |
| skepticism_or_no_learning | 99 | 1.5% |

**Most-credited games** (tracked games and series)

| game / series | n | % of items |
|---|---|---|
| Assassin's Creed (series) | 1436 | 21.6% |
| Europa Universalis | 783 | 11.8% |
| Age of Empires | 551 | 8.3% |
| Crusader Kings | 538 | 8.1% |
| Sid Meier's Civilization | 462 | 7.0% |
| Total War (series) | 421 | 6.3% |
| God of War | 323 | 4.9% |
| Assassin's Creed Odyssey | 315 | 4.7% |
| Paradox grand strategy (unspecified) | 311 | 4.7% |
| Hearts of Iron | 297 | 4.5% |
| Assassin's Creed Origins | 250 | 3.8% |
| Dynasty Warriors / Three Kingdoms | 197 | 3.0% |
| Fate/Grand Order | 190 | 2.9% |
| Age of Mythology | 181 | 2.7% |
| Kingdom Come: Deliverance | 169 | 2.5% |
| Assassin's Creed III / Unity | 157 | 2.4% |
| Black Myth: Wukong | 148 | 2.2% |
| Red Dead Redemption | 140 | 2.1% |
| Valiant Hearts / Battlefield 1 | 139 | 2.1% |
| Assassin's Creed Valhalla | 139 | 2.1% |

**Cultures and periods**

| culture / period | n | % of items |
|---|---|---|
| medieval_europe | 1277 | 19.2% |
| greek | 754 | 11.4% |
| renaissance_early_modern_europe | 576 | 8.7% |
| chinese | 494 | 7.4% |
| japanese | 431 | 6.5% |
| american_us | 417 | 6.3% |
| norse | 385 | 5.8% |
| roman | 374 | 5.6% |
| world_war_2 | 358 | 5.4% |
| other | 355 | 5.3% |
| egyptian | 352 | 5.3% |
| islamic_world | 219 | 3.3% |
| world_war_1 | 146 | 2.2% |
| modern_19th_century | 128 | 1.9% |
| indian_hindu | 120 | 1.8% |

**Follow-up actions beyond the game**

| action | n | % of items |
|---|---|---|
| online_search_wiki | 797 | 12.0% |
| books_primary_sources | 633 | 9.5% |
| videos_documentaries_podcasts | 315 | 4.7% |
| discussion_with_others | 142 | 2.1% |
| travel_museum_heritage | 132 | 2.0% |
| formal_course_or_degree | 123 | 1.9% |
| other_games_media | 116 | 1.7% |
| creative_or_hobby | 81 | 1.2% |

**Where game-derived knowledge or interest later mattered**

| setting | n | % of items |
|---|---|---|
| school_class | 677 | 10.2% |
| higher_education | 256 | 3.9% |
| exam_or_quiz | 192 | 2.9% |
| reading_or_media | 153 | 2.3% |
| conversation_social | 147 | 2.2% |
| travel_or_museum | 144 | 2.2% |
| work_career | 62 | 0.9% |

**Themes of the companion study's framework**

| theme | n | % of items |
|---|---|---|
| T3_exploration_beyond_game | 1662 | 25.0% |
| T5_entertainment_vs_authenticity | 1141 | 17.2% |
| T1_narrative_immersion | 529 | 8.0% |
| T4_cognitive_shift_cultural_reflection | 324 | 4.9% |
| T2_emotional_attachment_humanization | 152 | 2.3% |

Percentages describe this purposive corpus only. They are not estimates for players in general.

## Files

| path | what it is |
|---|---|
| `release/public/lfp_corpus_v1.0_public.csv` / `.jsonl` / `.parquet` | Public tier: codes, paraphrases, pseudonymous ids. No verbatim text. |
| `release/public/lfp_corpus_v1.0_public_wide.csv` | Same items with 0/1 indicator columns for statistics software. |
| `release/public/lfp_corpus_v1.0_coder_decisions.csv` | Every coder's raw decisions, for re-computing agreement. |
| `release/public/lfp_corpus_v1.0_selection_log.csv` | Every candidate with its screening and coding outcome. |
| `release/full/lfp_corpus_v1.0_full.*` | Full-text tier: adds de-identified verbatim text, context and quotes. See the terms of use in `docs/ETHICS_AND_GOVERNANCE.md`. |
| `figures/` | Figures (SVG, PDF, PNG) and the numbers behind them. |
| `index.html`, `assets/` | The project page. |
| `docs/DATASHEET.md` | Datasheet for the dataset. |
| `docs/CODEBOOK.md` | Inclusion criteria, code definitions, data dictionary. |
| `docs/SEARCH_STRATEGY.md` | Every query, endpoint and harvesting rule. |
| `docs/METHODS_AND_RELIABILITY.md` | Selection flow, coding procedure, agreement statistics, limitations. |
| `docs/ETHICS_AND_GOVERNANCE.md` | Protections applied and decisions needed before release. |
| `scripts/` | The full pipeline (01 search, 02 harvest, 03 normalise, 04 screen / code / verify with coders A and B, `claude_coder.py` for coder C, `jev_judge.py` for the supplementary decision model, 05 assemble, 06 document). |
| `data/`, `logs/` | Cached raw responses, intermediate files, manifests. Private. |

## Reliability at a glance

- Inclusion decision, three independent coders from three model families: Fleiss' kappa 0.634; all three agreed on 73.1% of 13,196 items. Released items need at least two votes; 5,464 of the 6,638 have all three.
- Verification of included items by three verifiers: 695 of 7,520 removed as not supported; evidence-type Fleiss' kappa 0.516.
- Screening audit: 16 of 300 randomly sampled screened-out items were includable (5.3%).
- Independent decision model (jev-1.14.0): AUC 0.945 against the three-coder majority; 5,878 released items have `jev_p_include` of at least 0.5. 43 contested items that a coder, a verifier and this model all judged against were removed.
- Code-level agreement varies by variable; see `docs/METHODS_AND_RELIABILITY.md`.
- No human coder has validated the codes.

## Reproducing or extending

```
python -m venv .venv
.venv/Scripts/python -m pip install requests pandas pyarrow openai google-genai anthropic scikit-learn
# .env needs MONID_API_KEY, TWITTERAPI_IO_KEY, OPENAI_API_KEY, GEMINI_API_KEY, ANTHROPIC_API_KEY, TYPESAFE_API_KEY
.venv/Scripts/python scripts/01_collect_search.py
.venv/Scripts/python scripts/02_harvest_comments.py
.venv/Scripts/python scripts/02b_fetch_post_bodies.py
.venv/Scripts/python scripts/03_normalize.py
.venv/Scripts/python scripts/04_code_llm.py screen
.venv/Scripts/python scripts/04_code_llm.py code
.venv/Scripts/python scripts/claude_coder.py code
.venv/Scripts/python scripts/04_code_llm.py verify
.venv/Scripts/python scripts/claude_coder.py verify
.venv/Scripts/python scripts/jev_judge.py
.venv/Scripts/python scripts/05_assemble.py
.venv/Scripts/python scripts/06_document.py
.venv/Scripts/python scripts/07_figures.py
.venv/Scripts/python scripts/08_site.py
```

Every stage is cached and resumable. Search results change over time, so a fresh run will not return an identical set; the cached raw responses are the record of this version.

## Citation

Walton, D. (2026). *Learning from Play (LfP) Corpus: Player self-reports of learning about history, mythology and culture from video games* (Version 1.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25077402

That DOI is for version 1.0. The DOI https://doi.org/10.5281/zenodo.25077401 always resolves to the latest version. Author ORCID: https://orcid.org/0009-0009-4905-7976. Machine-readable citation: `CITATION.cff`.
