"""Stage 6 - generate the documentation from the code, logs and data, so the
numbers in the docs cannot drift from the dataset.

Writes: README.md, docs/DATASHEET.md, docs/CODEBOOK.md, docs/SEARCH_STRATEGY.md,
docs/METHODS_AND_RELIABILITY.md, docs/ETHICS_AND_GOVERNANCE.md, release/README.md
"""
from __future__ import annotations

import glob
import json
from collections import Counter, defaultdict

from common import LOGS, RAW, RELEASE, ROOT, read_jsonl
import codebook as CB
import config as C
import importlib.util
import pathlib

_spec = importlib.util.spec_from_file_location("c4", pathlib.Path(__file__).with_name("04_code_llm.py"))
c4 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(c4)
_spec1 = importlib.util.spec_from_file_location("c1", pathlib.Path(__file__).with_name("01_collect_search.py"))
c1 = importlib.util.module_from_spec(_spec1)
_spec1.loader.exec_module(c1)

DOCS = ROOT / "docs"
DOCS.mkdir(exist_ok=True)
S = json.loads((LOGS / "dataset_summary.json").read_text(encoding="utf-8"))
R = json.loads((LOGS / "reliability.json").read_text(encoding="utf-8"))
F = json.loads((LOGS / "flow_counts.json").read_text(encoding="utf-8"))
V = S["version"]
STEM = f"lfp_corpus_v{V}"
TITLE = "Learning from Play (LfP) Corpus"
SUB = "Player self-reports of learning about history, mythology and culture from video games"
N = S["n_released_items"]


def table(rows, header):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join(["---"] * len(header)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(x) for x in r) + " |")
    return "\n".join(out)


def pct(n, d=None):
    d = N if d is None else d
    return f"{100 * n / d:.1f}%" if d else "n/a"


def count_table(d, label, top=None, denom=None):
    items = list(d.items())[:top] if top else list(d.items())
    return table([(k, v, pct(v, denom)) for k, v in items], [label, "n", "% of items"])


# ------------------------------------------------------- raw collection stats
def raw_stats():
    st = {}
    for src in ("reddit_posts", "reddit_comment_search", "youtube_search", "tiktok_search", "x_search"):
        fs = glob.glob(str(RAW / "search" / src / "*.json"))
        n_res, prov, dates = 0, Counter(), []
        for f in fs:
            d = json.loads(open(f, encoding="utf-8").read())
            o = d.get("output") or {}
            n_res += len(o.get("rows") or o.get("comments") or o.get("videos") or o.get("video_results") or o.get("tweets") or (o.get("data") or {}).get("videos") or [])
            prov[f"{d.get('provider')}{d.get('endpoint')}"] += 1
            dates.append((d.get("retrieved_at") or "")[:10])
        st[src] = {"queries": len(fs), "results": n_res, "endpoints": dict(prov), "dates": sorted(set(dates))}
    for src in ("reddit", "youtube", "tiktok"):
        fs = glob.glob(str(RAW / "threads" / src / "*.json"))
        n = 0
        for f in fs:
            n += len(json.loads(open(f, encoding="utf-8").read()).get("comments") or [])
        st["threads_" + src] = {"threads": len(fs), "comments": n}
    return st


RS = raw_stats()
usage = defaultdict(lambda: {"calls": 0, "in": 0, "cached_in": 0, "out": 0})
for u in read_jsonl(LOGS / "llm_usage.jsonl", skip_bad=True):
    if u["stage"].startswith("pilot"):
        continue
    stage_name = u["stage"]
    if u["model"] == c4.ADJUDICATOR[1]:
        stage_name = {"code_C": "legacy_adjudicator_coding", "verify_V3": "legacy_adjudicator_verification", "verify_VADJ": "standin_for_verifier_2"}.get(stage_name, stage_name)
    k = (stage_name, u["model"])
    usage[k]["calls"] += 1
    for f in ("in", "cached_in", "out"):
        usage[k][f] += u.get(f) or 0

flow = F["flow"]
sc = S["stage_counts"]
inc_rel = R["inclusion"]
leg = R["legacy_adjudicator"]
jev = R.get("jev")
SJ = S.get("jev") or {}
MODELS = {"A": c4.CODER_A[1], "B": c4.CODER_B[1], "C": c4.CODER_C[1]}


def fk(v):
    return "n/a" if v is None else v


def pair_table(tw):
    return table([(pr.replace("_", " and "), d["percent_agreement"], fk(d["kappa"])) for pr, d in tw["pairwise"].items()], ["pair", "percent agreement", "Cohen's kappa"])

aud = R["screening_audit"]
ver = R["verification"]

# ================================================================== CODEBOOK
cb = [f"# Codebook - {TITLE} v{V}", "",
      f"Codebook version {CB.CODEBOOK_VERSION}. This file is generated from `scripts/codebook.py`, the same source the coders' instructions are built from.", "",
      "## 1. Unit of analysis", "",
      "One **item** = one public post, comment, video caption or tweet. Thread and video titles are stored as context and were shown to coders as context only.", "",
      "## 2. Inclusion criterion", "",
      "An item is included when it contains a **first-hand account** (the author's own experience, or a specific person they directly observed, such as their child or students) that links **playing a video game** to real-world history, mythology, religion, folklore or culture through learning, interest, follow-up exploration, formal education, later learning, a changed perspective, a grounded judgement about accuracy, a misconception, or an explicit report of *not* learning. Humorous or hyperbolic self-reports are included and flagged `ironic_tone`.", "",
      "### Exclusion reasons (`exclusion_reason` in the selection log)", "",
      table([(k, v) for k, v in CB.EXCL.items() if k != "none"] + [("not_supported_at_verification", "Accepted by the coders but judged `not_supported` at the verification step (see `evidence_type`)."),
                                                                   ("combined_dissent", "Passed coding and verification, but only two of three coders included it, at least one verifier judged it `not_supported`, and the independent decision model both scored inclusion below 0.2 and labelled it `not_supported`.")], ["code", "definition"]), "",
      "### `evidence_type` - what kind of first-hand link the item contains (single)", "",
      "Assigned in a separate verification step to every item the coders included, by three independent verifiers. Items that at least two verifiers judged `not_supported` were removed. **For analyses that need the strictest definition of \"learning from a game\", keep `explicit_game_effect` (and, if thread context is acceptable, `context_dependent_effect`).** `accuracy_evaluation` and `prior_interest_or_knowledge` items are first-hand accounts that relate games to history or mythology without claiming the game changed what the author knows or cares about.", "",
      table(list(CB.EVIDENCE.items()), ["value", "definition"]), "",
      "## 3. Variables", "",
      "Multi-label variables are stored as lists (JSONL / Parquet) or pipe-separated strings (CSV). For every multi-label variable there are two versions: the plain name holds labels assigned by **at least two** including coders (consensus, higher precision); the `_any` suffix holds labels assigned by **any** including coder (union, higher recall).", ""]
for name, title, d in (("speaker_role", "Speaker role (single)", CB.ROLE), ("learning_dimensions", "Learning dimensions (multi)", CB.DIMS),
                       ("content_domains", "Content domains (multi)", CB.DOMAIN), ("game_features_credited", "Game features credited (multi)", CB.FEATURES),
                       ("followup_actions", "Follow-up actions beyond the game (multi)", CB.FOLLOWUP),
                       ("transfer_settings", "Later settings where game-derived knowledge or interest mattered (multi)", CB.TRANSFER),
                       ("accuracy_stance", "Stance on the game's accuracy (single)", CB.ACCURACY),
                       ("framework_themes", "Themes from the companion study's framework (multi)", CB.THEMES)):
    cb += [f"### `{name}` - {title}", "", table(list(d.items()), ["value", "definition"]), ""]
cb += ["### `cultures` - Cultures, traditions or periods referred to (multi)", "", ", ".join(f"`{c}`" for c in CB.CULTURES), "",
       "### `formal_education_outcome` (single)", "", ", ".join(f"`{c}`" for c in CB.EDU), "",
       "### `life_stage_at_play` (single)", "", ", ".join(f"`{c}`" for c in CB.STAGE), "",
       "### `valence` (single)", "", ", ".join(f"`{c}`" for c in CB.VALENCE), "",
       "### Decision rules given to coders", "",
       "- `information_seeking` needs an action; wanting to know more is `interest_curiosity`.",
       "- `preparation_for_future_learning` needs a later learning situation that went better because of the game; the setting is coded in `transfer_settings`.",
       "- `formal_education_link` covers any connection to formal schooling; the specific outcome is coded in `formal_education_outcome`.",
       "- A recommendation without an own experience is excluded (`no_first_hand_experience`).",
       "- Lore discussion with no real-world referent is excluded (`fiction_lore_only`).", "",
       "## 4. Data dictionary", "",
       f"### `{STEM}_public` (.csv / .jsonl / .parquet) and `{STEM}_full`", "",
       table([
           ("item_id", "both", "Corpus identifier (keyed hash; not derivable from the platform id)."),
           ("platform", "both", "reddit, youtube, tiktok, x."),
           ("item_type", "both", "post, comment, video_caption, tweet."),
           ("year", "both", "Year the item was posted. See `date_precision`."),
           ("date_precision", "both", "second, day, approx_month, approx_year (YouTube exposes only relative dates)."),
           ("year_month", "full", "YYYY-MM of posting."),
           ("community", "both*", "Subreddit (public tier: Reddit only). Full-text tier also holds YouTube channel names."),
           ("author_id", "both", "Pseudonymous author id (keyed hash). Same author = same id within a platform."),
           ("thread_id", "both", "Pseudonymous id of the thread / video the item belongs to."),
           ("is_reply", "both", "True when the item replies to another comment rather than to the thread / video."),
           ("thread_is_learning_prompt", "both", "True when the thread or video title itself asks about learning from games."),
           ("n_words", "both", "Word count of the item text."),
           ("engagement_band", "public", "Platform score at retrieval (Reddit score; likes elsewhere), banded: 0, 1-9, 10-99, 100-999, 1000+."),
           ("engagement", "full", "Exact platform score at retrieval."),
           ("retrieval_sources", "both", "Which collection route(s) retrieved the item."),
           ("inclusion_basis", "both", "three_coders_agree or two_of_three_coders. (two_coders_agree_third_missing / legacy_adjudicator_third_missing apply only where coder C returned no decision.)"),
           ("n_including_coders", "both", "How many coders voted to include the item (2 or 3)."),
           ("evidence_type", "both", "Verified type of evidence; see section 2."),
           ("evidence_type_basis", "both", "three_verifiers_agree, two_of_three_verifiers, or verifiers_differ_most_cautious_label (no two agreed; the supported label listed last in section 2 was kept)."),
           ("jev_p_include", "both", "Supplementary: probability (0 to 1) that the item meets the inclusion criterion, from an independent decision model. Use it to rank or threshold items. Its only role in selection is the narrow combined-dissent rule (section 2)."),
           ("jev_evidence_type, jev_evidence_confidence", "both", "Supplementary: the same decision model's evidence type for the item and its probability for that choice. Not used for `evidence_type`."),
           ("coder_confidence", "both", "Lowest confidence any including coder gave the inclusion decision."),
           ("speaker_role ... framework_themes", "both", "Codes defined in section 3."),
           ("games", "both", "Canonical names of tracked games / series credited by the author."),
           ("games_as_written", "both", "Game names as extracted by the coders (free text)."),
           ("ironic_tone", "both", "At least two including coders judged the claim mainly joking or hyperbolic."),
           ("pii_flag", "both", "Any including coder judged that the text could identify a private person."),
           ("paraphrase", "both", "One-sentence model-written paraphrase. Blank in the public tier when it overlapped the original wording (8+ consecutive words)."),
           ("paraphrase_overlap_flag", "public", "True when the paraphrase was withheld for that reason."),
           ("text", "full", "De-identified verbatim text (URLs, handles, e-mail addresses and phone numbers replaced by tokens)."),
           ("context_title, context_excerpt", "full", "Title and opening of the thread / video the item belongs to."),
           ("evidence_quote", "full", "Verbatim span the first coder judged most informative."),
           ("text_withheld", "full", "True where `text`, `context_excerpt` and `evidence_quote` are withheld because a coder flagged self-identifying details (`pii_flag`). Codes and paraphrase remain."),
           ("*_coders_agree", "full", "Whether including coders agreed on each single-choice code."),
       ], ["variable", "tier", "description"]), "",
       f"### `{STEM}_public_wide.csv`", "", "One row per item with 0/1 indicator columns for every consensus label (`dim_*`, `dom_*`, `cul_*`, `feat_*`, `act_*`, `trf_*`, `theme_*`), for direct use in statistical software.", "",
       f"### `{STEM}_coder_decisions.csv`", "", "One row per item per coder (A, B, C; plus `legacy_adjudicator` for the items it coded under the earlier two-coder design) with that coder's raw codes, for anyone who wants to recompute agreement or apply a different consensus rule.", "",
       f"### `{STEM}_selection_log.csv`", "", "One row per candidate item with the screening decision, each coder's inclusion decision, each verifier's evidence type, the stage reached and the exclusion reason. This file reproduces the selection flow.", ""]
(DOCS / "CODEBOOK.md").write_text("\n".join(cb), encoding="utf-8")

# =========================================================== SEARCH STRATEGY
ss = [f"# Search strategy - {TITLE} v{V}", "",
      f"All searches were run on {', '.join(sorted({d for v in RS.values() for d in v.get('dates', [])}))} (UTC). This file is generated from `scripts/config.py` and the cached raw responses.", "",
      "## Collection routes", "",
      table([
          ("Reddit posts", "Monid: crawl4ai `/reddit/search` (limit 100, all time)", RS["reddit_posts"]["queries"], RS["reddit_posts"]["results"]),
          ("Reddit comments (search)", "Monid: scrapecreators `/reddit/search` filter=comments", RS["reddit_comment_search"]["queries"], RS["reddit_comment_search"]["results"]),
          ("Reddit comment threads", "Monid: crawl4ai `/reddit/post-comments` (top, up to 500 per page)", RS["threads_reddit"]["threads"], RS["threads_reddit"]["comments"]),
          ("YouTube videos", "Monid: " + ", ".join(RS["youtube_search"]["endpoints"]), RS["youtube_search"]["queries"], RS["youtube_search"]["results"]),
          ("YouTube comments", "Monid: crawl4ai `/youtube/comments` (top comments; up to 100 per video, up to 300 for learning-prompt videos)", RS["threads_youtube"]["threads"], RS["threads_youtube"]["comments"]),
          ("TikTok videos", "Monid: " + ", ".join(RS["tiktok_search"]["endpoints"]), RS["tiktok_search"]["queries"], RS["tiktok_search"]["results"]),
          ("TikTok comments", "Monid: scrapecreators `/tiktok/video-comments` (first page)", RS["threads_tiktok"]["threads"], RS["threads_tiktok"]["comments"]),
          ("X posts", "TwitterAPI.io `/twitter/tweet/advanced_search` (Top and Latest)", RS["x_search"]["queries"], RS["x_search"]["results"]),
      ], ["route", "tool / endpoint", "queries or threads", "raw results (before de-duplication)"]), "",
      "## Games and series used as search anchors", "",
      table([(n, cat, ", ".join(cul), "; ".join(a[:2]), "; ".join(t[:2])) for k, n, a, cat, cul, t in C.GAMES],
            ["game / series", "category", "cultures", "search aliases", "topic terms"]), "",
      "The list anchors the *search*; it does not limit the corpus. Any game an author credits is recorded in `games_as_written`.", "",
      "## Query templates", "",
      "`{g}` = game alias, `{t}` = topic term.", "",
      "**Reddit posts** (each template x up to 2 aliases x up to 2 topic terms):", "", *[f"- `{t}`" for t in C.REDDIT_POST_TEMPLATES], "",
      "**Reddit posts, generic** (each run with sort = relevance, top, comments):", "", *[f"- `{q}`" for q in C.GENERIC_REDDIT_POST_QUERIES], "",
      "**Reddit posts, subreddit-scoped** (query @ subreddit; sort = relevance, top):", "", ", ".join(f"`{q}` @ r/{s}" for q, s in C.SUBREDDIT_QUERIES), "",
      "**Reddit comment search:**", "", *[f"- `{t}`" for t in C.REDDIT_COMMENT_TEMPLATES], *[f"- `{q}`" for q in C.GENERIC_REDDIT_COMMENT_QUERIES], "",
      "**YouTube:**", "", *[f"- `{t}`" for t in C.YOUTUBE_TEMPLATES], *[f"- `{q}`" for q in C.GENERIC_YOUTUBE_QUERIES], "",
      "**TikTok:**", "", *[f"- `{t}`" for t in C.TIKTOK_TEMPLATES], *[f"- `{q}`" for q in C.GENERIC_TIKTOK_QUERIES], "",
      "**X** (one boolean query per alias, Top and Latest; queries that filled their page limit were re-run to greater depth):", "", f"- `{C.X_TEMPLATE}`",
      *[f"- `{q}`" for q in C.GENERIC_X_QUERIES], *[f"- `{q}`" for q in C.GENERIC_X_QUERIES_2], "",
      "## Thread harvesting rules", "",
      "- **Reddit post bodies:** the post search returns body text only for the top results of each query. For posts returned without a body whose title referred to games and to learning, the body was fetched separately (Monid: anyapi `/reddit.post`), capped at 1,000 posts; see `logs/post_body_selection.json`.",
      "- **Reddit threads:** threads were ranked in three tiers and capped at 1,300: (1) the title is itself a history / mythology learning prompt; (2) the title or opening of the body passes the lexical screen and refers to games; (3) generic \"what did a game teach you\" prompts with at least 150 comments (at most 60 threads). Within tiers, by title match and comment count. Up to 500 top comments per thread, and up to 1,500 for the largest tier-1 threads. See `logs/harvest_selection_reddit.json`.",
      "- **YouTube:** videos whose title or description mention history or mythology vocabulary together with games were selected (capped at 1,100) and their top comments fetched. See `logs/harvest_selection_youtube.json`.",
      "- **TikTok:** up to 300 videos with comments whose caption passed the same test; first page of comments. See `logs/harvest_selection_tiktok.json`.", "",
      "Every executed query with its parameters, endpoint, timestamp and result is cached under `data/raw/` and listed in `logs/query_manifest.jsonl` and `logs/harvest_manifest.jsonl`.", ""]
(DOCS / "SEARCH_STRATEGY.md").write_text("\n".join(ss), encoding="utf-8")

# =================================================== METHODS AND RELIABILITY
n_cand = S["n_candidates"]
screen_counts = Counter(r["d"] for r in c4.valid_rows(ROOT / "data" / "interim" / "llm" / f"screen_{c4.SCREEN_MODEL[1]}.jsonl").values())
n_in = screen_counts.get("Y", 0) + screen_counts.get("U", 0)
ml_rows = []
for f, d in R["multi_label"].items():
    for l, v in d["labels"].items():
        ml_rows.append((f, l, v["prevalence_A"], v["prevalence_B"], v["prevalence_C"], fk(v["kappa_A_B"]), fk(v["kappa_A_C"]), fk(v["kappa_B_C"]), fk(v["fleiss_kappa"])))
use_rows = [(st, mdl, u["calls"], f"{u['in']:,}", f"{u['cached_in']:,}", f"{u['out']:,}") for (st, mdl), u in sorted(usage.items())]
mr = [f"# Methods and reliability - {TITLE} v{V}", "",
      "## 1. Selection flow", "",
      "```mermaid", "flowchart TD",
      f'  A["Items retrieved, unique<br/>n = {flow.get("retrieved_unique_items", 0):,}"] --> B["Lexical pre-screen"]',
      f'  B -->|"deleted / too short / duplicate / bot / language tag: {sum(v for k, v in flow.items() if k.startswith("excluded_") and k not in ("excluded_no_lexical_signal", "excluded_no_game_reference")):,}"| X1["Removed"]',
      f'  B -->|"no learning + domain vocabulary: {flow.get("excluded_no_lexical_signal", 0):,}"| X1',
      f'  B -->|"no reference to games: {flow.get("excluded_no_game_reference", 0):,}"| X1',
      f'  B --> C["Candidates<br/>n = {n_cand:,}"]',
      f'  C --> D["Model screening (high recall)"]',
      f'  D -->|"screened out: {screen_counts.get("N", 0):,}"| X2["Not coded<br/>(random audit of {aud["n_audited"]})"]',
      f'  D --> E["Coded by three independent coders<br/>n = {R["n_triple_coded"]:,}"]',
      f'  E -->|"excluded at coding: {sc.get("excluded_at_coding", 0):,}"| X3["Excluded"]',
      f'  E --> V["Accepted by at least two coders<br/>n = {ver["n_passed_coding"]:,}"]',
      f'  V -->|"not supported (at least two of three verifiers): {sc.get("excluded_at_verification", 0):,}"| X3',
      f'  V -->|"combined dissent of coder, verifier and decision model: {sc.get("excluded_combined_dissent", 0):,}"| X3',
      f'  V --> G["Included<br/>n = {sc.get("included", 0) + sc.get("removed_possible_minor", 0):,}"]',
      f'  G -->|"possible minor: {sc.get("removed_possible_minor", 0)}"| X4["Removed before release"]',
      f'  G --> H["Released corpus<br/>n = {N:,}"]', "```", "",
      "## 2. Lexical pre-screen", "",
      "An item became a candidate when (a) its text contained both learning vocabulary and history / mythology / culture vocabulary, **or** it was a direct reply in a thread whose title is itself a learning prompt (for example a one-line answer to \"Which game taught you the most history?\"); and (b) the item or its thread / video title referred to games. The regular expressions are in `scripts/lexicon.py`. "
      f"Candidates by basis: {F.get('candidates_by_basis')}.", "",
      "## 3. Model-assisted screening and coding", "",
      table([
          ("Screening", c4.SCREEN_MODEL[1], "10 items per call; instructed to keep anything plausibly relevant (Y), reject only clear non-matches (N), and mark doubt (U). Y and U went to coding."),
          ("Coder A", c4.CODER_A[1], "Full codebook, 5 items per call; also wrote the evidence quote and paraphrase."),
          ("Coder B", c4.CODER_B[1], "Same codebook and items, independent of coder A, different model family."),
          ("Coder C", c4.CODER_C[1], "Same codebook prompt and items, independent of A and B, third model family (reasoning effort low; structured JSON output; run through the provider's batch interface)."),
          ("Verifiers 1, 2 and 3", ", ".join(MODELS.values()), "Separate, stricter task on every item accepted by the coders, 8 items per call, each verifier independent of the others: classify the type of evidence in the item's own words, or mark it `not_supported`."),
          *([("Decision model (supplementary)", jev["model"], "One request per item with two questions answered independently: a yes/no probability that the item meets the inclusion criterion, and a choice among the five evidence types with a probability for each. Sees the same de-identified text and context; sees no other decision. Does not affect codes; affects selection only through the combined-dissent rule below.")] if jev else []),
      ], ["role", "model", "procedure"]), "",
      "Coders saw de-identified text (URLs, handles, e-mail addresses replaced by tokens), the platform, the community, and the thread or video title as context. Prompts are generated by `scripts/codebook.py`; decoding used structured JSON output with enumerated values.", "",
      "**Final codes.** Inclusion: at least two of the three coders; then not removed at verification. Multi-label codes: labels assigned by at least two including coders (`_any` columns hold the union). Single-choice codes: majority of including coders, ties resolved in favour of coder C (coder A when C excluded the item); the full-text tier records whether coders agreed. `ironic_tone`: at least two including coders. `pii_flag` and the possible-minor flag: any including coder.", "",
      "**Verification.** The coding task asks for many judgements at once and, in a read of a random sample of 60 accepted items during development, let through some items whose own text did not support a learning claim (for example gameplay tips, or replies that only made sense as agreement with a thread title). A second, single-purpose pass therefore classifies the type of evidence in each accepted item. Final `evidence_type`: the label at least two of the three verifiers gave. Items that at least two verifiers judged `not_supported` were removed. Where no two verifiers agreed, the item was kept with the most cautious of the supported labels given. "
      + ("" if not ver['n_verifier_2_standin'] else f"For {ver['n_verifier_2_standin']} items that entered the corpus only under the three-coder rule, verifier 2 ({c4.CODER_B[1]}) could not be run (the provider account had no remaining credit); {c4.VERIFIER_STANDIN[1][1]} judged those items in its place (`verifier_2_is_standin` in the selection log)."), "",
      f"**Design history.** The corpus was first assembled with two coders (A, B) and a single adjudicator ({c4.ADJUDICATOR[1]}) who coded only the items A and B disputed. Before release the adjudicator was replaced by coder C, who codes every item, so that each decision rests on three independent judgements from three model families and three-way agreement can be reported. The adjudicator's decisions remain in `{STEM}_coder_decisions.csv` and are used only for items coder C returned no decision on ({inc_rel['third_coder_missing']} items). "
      f"On the {leg['n_compared']:,} items A and B disputed, coder C and the earlier adjudicator, neither of whom saw any other decision, agreed on {leg['percent_agreement']:.1%} (kappa {fk(leg['kappa'])}); {leg['passed_under_both_rules']:,} of the {leg['passed_coding_three_coder_rule']:,} items accepted under the three-coder rule were also accepted under the earlier rule.", "",
      "## 4. Agreement among the three independent coders", "",
      f"- Items coded by all three coders: **{R['n_triple_coded']:,}**",
      f"- Inclusion decision: Fleiss' kappa **{fk(inc_rel['fleiss_kappa'])}**; mean pairwise Cohen's kappa **{fk(inc_rel['mean_pairwise_kappa'])}**; all three agreed on {inc_rel['all_three_agree']:.1%} of items.",
      f"- Share of items each coder included: {', '.join(f'{t} {v}' for t, v in inc_rel['include_rate'].items())}. Agreement of each coder with the majority decision: {', '.join(f'{t} {v}' for t, v in inc_rel['agreement_with_majority'].items())}.",
      f"- Votes to include: three coders {inc_rel['votes_to_include']['3']:,}; two {inc_rel['votes_to_include']['2']:,}; one {inc_rel['votes_to_include']['1']:,}; none {inc_rel['votes_to_include']['0']:,}.", "",
      pair_table(inc_rel), "",
      f"Code-level agreement below is computed on the **{R['n_all_three_included']:,}** items all three coders included.", "",
      "### Single-choice codes and flags", "",
      table([(f, v["all_three_agree"], fk(v["kappa_A_B"]), fk(v["kappa_A_C"]), fk(v["kappa_B_C"]), fk(v["fleiss_kappa"])) for f, v in R["single_label"].items()],
            ["variable", "all three agree", "kappa A-B", "kappa A-C", "kappa B-C", "Fleiss' kappa"]), "",
      "### Multi-label codes", "",
      table([(f, d["mean_pairwise_jaccard"]) for f, d in R["multi_label"].items()], ["variable", "mean pairwise Jaccard similarity of the coders' label sets"]), "",
      table(ml_rows, ["variable", "label", "prevalence A", "prevalence B", "prevalence C", "kappa A-B", "kappa A-C", "kappa B-C", "Fleiss' kappa"]), "",
      "Kappa is unstable for rare labels; read it together with prevalence. Labels with low kappa should be treated as exploratory.", "",
      "### Verification step", "",
      f"- Items accepted by the coders: **{ver['n_passed_coding']:,}** ({ver['n_judged_by_all_three']:,} judged by all three verifiers).",
      f"- Evidence type (five categories): Fleiss' kappa **{fk(ver['evidence_type']['fleiss_kappa'])}**; all three verifiers agreed on {ver['evidence_type']['all_three_agree']:.1%} of items.", "",
      pair_table(ver["evidence_type"]), "",
      f"- Supported vs `not_supported`: Fleiss' kappa **{fk(ver['supported_vs_not']['fleiss_kappa'])}**; all three agreed on {ver['supported_vs_not']['all_three_agree']:.1%}. Items marked not supported by each verifier: {', '.join(f'{t} {v:,}' for t, v in ver['not_supported_by_verifier'].items())}.",
      f"- **{ver['n_removed_not_supported']:,}** items ({ver['removed_share']:.1%} of those accepted by the coders) were removed because at least two verifiers judged them not supported.",
      f"- Evidence type in the released corpus: {S['evidence_type']}; basis: {S['evidence_type_basis']}.",
      "- Agreement on this step is moderate. The boundary between an explicit effect and an accuracy judgement, and between a weak account and none, is the least reliable part of the scheme; use `evidence_type_basis` to restrict to items on which the verifiers agreed.", "",
      *(["### Independent decision-model check", "",
         f"A decision model ({jev['model']}, TypeSafe) judged the same {jev['n_items']:,} items without seeing any coder's decision. It returns probabilities, not text, so it gives a graded second opinion on the three-coder result.", "",
         f"- Inclusion: the model's probability separates majority-included from majority-excluded items with an area under the ROC curve of **{jev['auc_vs_three_coder_majority']}**. Thresholded at 0.5 it agrees with the three-coder majority on {jev['at_threshold_0.5']['percent_agreement_with_majority']:.1%} of items (kappa **{fk(jev['at_threshold_0.5']['kappa_with_majority'])}**); kappa with coder A {fk(jev['at_threshold_0.5']['kappa_with_coder_A'])}, B {fk(jev['at_threshold_0.5']['kappa_with_coder_B'])}, C {fk(jev['at_threshold_0.5']['kappa_with_coder_C'])}.",
         f"- Mean probability by number of coders voting to include: three {jev['mean_p_include_by_votes']['3']}, two {jev['mean_p_include_by_votes']['2']}, one {jev['mean_p_include_by_votes']['1']}, none {jev['mean_p_include_by_votes']['0']}.",
         f"- Evidence type on released items: same label as the verifiers' final label for {jev['evidence_type_vs_final_label']['percent_agreement']:.1%} (kappa {fk(jev['evidence_type_vs_final_label']['kappa'])}); the model would have marked {jev['evidence_type_vs_final_label']['jev_says_not_supported']:,} released items not supported. On items accepted by the coders, supported vs not supported against the verifiers' majority: {jev['not_supported_vs_verifier_majority']['percent_agreement']:.1%} agreement, kappa {fk(jev['not_supported_vs_verifier_majority']['kappa'])}.",
         f"- In the released corpus, {SJ.get('p_include_ge_0.5', 0):,} of {N:,} items have `jev_p_include` of at least 0.5 and {SJ.get('p_include_ge_0.8', 0):,} at least 0.8; {SJ.get('p_include_lt_0.2', 0):,} are below 0.2. {SJ.get('all_three_coders_and_p_ge_0.5', 0):,} items have all three coders and the decision model in favour: the highest-confidence subset.",
         "- These judgements are released as `jev_p_include`, `jev_evidence_type` and `jev_evidence_confidence`. They were not used to code items.", "",
         f"**Combined-dissent rule.** {jev['combined_dissent_rule']['n_removed']} items were removed after verification because every kind of judge had registered a doubt: only two of the three coders included the item, at least one verifier judged it not supported, and the decision model both scored inclusion below {jev['combined_dissent_rule']['p_include_below']} and labelled it not supported. "
         "The rule is deliberately narrow. A low decision-model score alone is not grounds for removal: in a read of a random 36 of the released items scoring below 0.2 (by the AI assistant that built the pipeline, not a human coder), most were valid under the codebook, chiefly accuracy judgements and short replies in learning-prompt threads, which the decision model reads more narrowly than the codebook does; removing all of them would have under-represented `accuracy_evaluation` and `context_dependent_effect` items. "
         "Among the items the full rule removes, the same read judged about 70% to be clear false positives (text with no game, or no real-world history, or no own experience) and most of the rest marginal. Removed items are in the selection log with `exclusion_reason` = combined_dissent.", ""] if jev else []),
      "## 5. Screening audit (recall check)", "",
      f"A random sample of **{aud['n_audited']}** screened-out items was coded by all three coders like the screened-in items. **{aud['n_audited_found_includable']}** were judged includable "
      f"(false-negative rate {aud['false_negative_rate']:.1%}, 95% CI {aud['ci95'][0]:.1%} to {aud['ci95'][1]:.1%}), which implies roughly {aud['estimated_missed_items']:,} includable items among the {aud['n_screened_out']:,} screened out. \"Includable\" here means accepted by at least two coders and not removed at verification. Audited items found includable were added to the corpus. The misses were concentrated in Reddit comments; the corpus is therefore a sample of relevant items, not a census of what the searches retrieved.", "",
      "## 6. Validation status", "",
      "**No human coder has validated these codes.** Every inclusion decision and every code was assigned by language models. The safeguards are (a) three independent coders from three model families, with a decision or label kept only when at least two agree; (b) a separate three-verifier check of every accepted item; (c) an independent decision model's graded judgement of every coded item, released alongside the codes; (d) a random audit of screened-out items; and (e) release of every coder's raw decisions so that others can apply a different rule or validate a sample themselves. Agreement between models shows that the codes are reproducible across models, not that they are correct: models can share blind spots that a human reader would not. Describe the codes as *model-assigned* in any publication, and prefer the higher-agreement variables and the items on which all three coders agreed (`n_including_coders` = 3, `evidence_type_basis` = three_verifiers_agree, high `jev_p_include`) for confirmatory claims.", "",
      "## 7. Model usage", "",
      table(use_rows, ["stage", "model", "calls", "input tokens", "of which cached", "output tokens"]), "",
      "Model outputs are not fully deterministic; the cached decisions in `data/interim/llm/` are the record of what was assigned.", "",
      "## 8. Known limitations", "",
      "- **Not a probability sample.** Items were found by keyword search and platform ranking. Frequencies describe this corpus, not players in general. Do not report percentages as population estimates.",
      "- **Self-selection and positivity.** People who post about learning from a game are those for whom it happened; search phrases such as \"taught me\" favour positive accounts. Negative and sceptical accounts are present but under-sampled.",
      "- **Self-report.** Items are claims about learning, not measures of it. They say nothing verifiable about knowledge gained.",
      "- **English only**, which under-represents audiences of games such as Black Myth: Wukong, Genshin Impact and Dynasty Warriors.",
      "- **Platform coverage is uneven.** Reddit threads were harvested most deeply; YouTube and TikTok contribute top-ranked comments only; X results depend on its search ranking. Platform differences are confounded with collection depth.",
      "- **Search anchors shape content.** Games on the anchor list are over-represented relative to games that were not searched for.",
      "- **Dates.** YouTube dates are approximate (relative dates converted to a year).",
      "- **Demographics are unknown.** Age, gender, country and education are not available and were not inferred.",
      "- **Model-assigned codes, not validated by human coders.** See section 6 and the agreement tables; treat low-agreement variables as exploratory.",
      "- **Non-independence.** Some authors and threads contribute several items; use `author_id` and `thread_id` for clustering.",
      "- **Thread context.** Short replies in learning-prompt threads rely on the thread title for meaning.", ""]
(DOCS / "METHODS_AND_RELIABILITY.md").write_text("\n".join(mr), encoding="utf-8")

# ====================================================== ETHICS AND GOVERNANCE
eg = f"""# Ethics and governance - {TITLE} v{V}

This document describes how the corpus was built with respect to the people whose posts it contains, the terms on which it is released, and how to ask for an item to be removed. It is not legal advice and does not replace review by your institution.

## Release status

Both the codes-only tier and the full-text tier are published openly in this repository, by decision of the maintainer. The linkage file and the raw platform responses are not published. Anyone re-using the corpus should know the following.

1. **Ethics review.** This repository does not record an ethics-board determination. Research on public posts is often judged exempt or not human-subjects research, but that judgement belongs to a board, and journals increasingly ask for it. If you use the corpus in research, ask your own IRB / ethics board, and give them this document and the datasheet.
2. **Platform terms.** The posts were public and were retrieved through third-party data services (Monid and its upstream providers; TwitterAPI.io). Platform terms commonly restrict redistribution of content; X's developer terms in particular have historically limited sharing to post ids. The codes-only tier contains no platform content. Re-users of the full-text tier are responsible for checking the terms that apply to their own use, and items are removed on request from a platform or an author (see Removal requests).
3. **Describe the coding accurately.** All codes are model-assigned and have not been validated by human coders (`METHODS_AND_RELIABILITY.md`, section 6). Say so wherever the corpus is described.

## Terms of use for the full-text tier

- Use the verbatim text for research and teaching only.
- Do not try to identify, profile or contact the authors, and do not link items back to accounts.
- Do not quote items verbatim in publications or talks: a verbatim quote can be found with a search engine. Paraphrase, or use the `paraphrase` column.
- Do not use the text to train or evaluate systems that generate impersonations of individuals.
- Check for a newer version before publishing, and drop any item that has since been removed.

The text of each post remains the work of its author. The codes, paraphrases and documentation are released under CC BY 4.0, and the scripts under the MIT licence (see `LICENSE` and `LICENSE-DATA.md`).

## Removal requests

If you wrote a post in this corpus, or represent a platform, and want an item removed: open an issue in the repository that hosts this corpus, giving the `item_id` or enough of the text to find the item. You do not need to give a reason. The item is removed from every tier in the next release, and its row in the selection log is marked as removed on request. Each release is also archived at Zenodo (version 1.0: https://doi.org/10.5281/zenodo.25077402). An archived version cannot be edited, so a removed item leaves the repository and every later version at once, and its removal from an archived copy is requested from Zenodo by the maintainer.

## What was collected

Only posts that were publicly visible without logging in, retrieved through third-party data services. No private messages, private groups or login-gated content. No profile data was collected beyond the account handle or id attached to each post, which is used only to create a pseudonymous author id.

## Protections applied

- **Pseudonymous ids.** Author, thread and item ids are keyed hashes (HMAC-SHA256). The key is in `.secrets/` and is not part of any release; without it ids cannot be re-derived from public handles.
- **Text scrubbing.** URLs, @handles, u/ mentions, e-mail addresses and phone numbers are replaced with tokens in every released text field, and before text was sent to any model. The scrubbed text of candidate items was processed through the APIs of OpenAI, Google (Gemini), Anthropic and TypeSafe AI for screening and coding; check each provider's data-retention terms against your institution's requirements.
- **No verbatim text in the codes-only tier.** Verbatim posts can be found with a search engine, which can re-identify authors. The codes-only tier (`release/public/`) is there for uses that do not need the text. It carries codes and a model-written paraphrase; paraphrases that reused 8 or more consecutive words of the original were withheld ({S['release_drops'].get('paraphrase_withheld_overlap', 0)} items).
- **Possible minors removed.** Items in which the author indicated being under 18 were removed from every tier ({S['release_drops'].get('possible_minor_removed', 0)} items). Age cannot be verified, so some minors may remain; this is one reason the terms of use ask re-users not to quote verbatim.
- **PII flag.** {S['pii_flagged']} released items are flagged `pii_flag` because a coder judged the text could identify a private person (for example a family name, a birth date or an employer). Their `text`, `context_excerpt` and `evidence_quote` are withheld from the full-text tier (`text_withheld`); codes and paraphrases remain.
- **No inference of sensitive attributes.** Gender, ethnicity, nationality, health and similar attributes were not inferred or coded.

## Release tiers

| tier | location | contents | access |
|---|---|---|---|
| Codes only | `release/public/` | codes, paraphrases, pseudonymous ids, year, platform, subreddit; coder-level decisions; selection log | open; CC BY 4.0 |
| Full text | `release/full/` | the post as written (`text`, the fifth column, with links, handles and e-mail addresses replaced by tokens), context titles, evidence quotes and month, followed by everything in the codes-only tier | open, under the terms of use above: research and teaching, no re-identification, no verbatim quotation |
| Private | `private/` | linkage of corpus ids to platform ids, URLs and handles | not published; needed to honour removal requests and to audit |

The raw responses in `data/raw/` contain handles and full text and belong with the private tier and are not published.

## Quoting in publications

Prefer the paraphrases. If a verbatim quote is essential, alter it enough that a web search does not find the source (the "heavy disguise" approach of Bruckman, 2002, and the AoIR Internet Research Ethics 3.0 guidelines), or obtain the author's permission. Do not cite usernames.

## Removal requests and deletions

People can delete their posts at any time. To honour a removal request or check deletions, use the private linkage file to find the item, remove it from all tiers, and issue a new version. Record the change in a changelog. Consider re-checking a sample of items for deletion before each major release.

## Storage

Keep `.env`, `.secrets/`, `private/` and `data/` out of any public repository and off shared drives that are not access-controlled. This project folder is inside OneDrive; confirm that is an approved location for research data at your institution, or move the private material.

## References

- franzke, a. s., Bechmann, A., Zimmer, M., Ess, C., & the Association of Internet Researchers (2020). *Internet Research: Ethical Guidelines 3.0.*
- Bruckman, A. (2002). Studying the amateur artist: A perspective on disguising data collected in human subjects research on the Internet. *Ethics and Information Technology, 4*(3), 217-231.
- Proferes, N., Jones, N., Gilbert, S., Fiesler, C., & Zimmer, M. (2021). Studying Reddit: A systematic overview of disciplines, approaches, methods, and ethics. *Social Media + Society, 7*(2).
- Gebru, T., et al. (2021). Datasheets for datasets. *Communications of the ACM, 64*(12), 86-92.
"""
(DOCS / "ETHICS_AND_GOVERNANCE.md").write_text(eg, encoding="utf-8")

# ================================================================= DATASHEET
by_type = S["by_item_type"]
ds = f"""# Datasheet - {TITLE} v{V}

*{SUB}.* Structure follows Gebru et al. (2021), "Datasheets for Datasets".

## Motivation

**Purpose.** To support education research on informal learning from commercial video games: what players say they learned about real history, mythology and culture; whether games sparked curiosity and further exploration; and whether game-derived knowledge or interest prepared them for later learning in school, university, museums, reading or travel. The coding scheme extends the five themes of a companion mixed-methods pilot on narrative engagement and cultural curiosity in myth-based games (narrative immersion; emotional attachment and humanisation; active exploration beyond the game; cognitive shift and cultural reflection; entertainment versus authenticity).

**Gap addressed.** Survey and interview studies in this area use small samples and researcher-prompted recall. This corpus offers unprompted, naturally occurring accounts at larger scale, across many games and four platforms.

**Creators and funding.** Created and maintained by Devan Walton (ORCID https://orcid.org/0009-0009-4905-7976), working with an AI coding assistant. No external funding is recorded.

## Composition

**Instances.** {N:,} public social-media items (posts, comments, video captions, tweets) in English, each containing a first-hand account that links playing a video game to learning about, or interest in, real-world history, mythology or culture.

{table([(k, v, pct(v)) for k, v in sorted(by_type.items(), key=lambda x: -x[1])], ["platform : item type", "n", "%"])}

- Unique pseudonymous authors (public tier ids): {S['n_unique_authors']:,}; unique threads / videos: {S['n_unique_threads']:,}.
- Posting years: {min(S['by_year'], default='?')} to {max(S['by_year'], default='?')}. Median length: {S['median_words']} words.
- Inclusion basis: {S['by_inclusion_basis']}.
- Evidence type: {S['evidence_type']}.

**Is it a sample?** Yes: a purposive, keyword-retrieved sample of a much larger and unknowable population of posts. It is not random and not representative of players or of any platform. See limitations.

**What each instance contains.** Codes for evidence type, speaker role, learning dimensions, content domains, cultures, games credited, game features credited, follow-up actions, transfer settings, formal-education outcome, life stage at play, accuracy stance, valence and framework themes; a one-sentence paraphrase; platform, year, pseudonymous author and thread ids, banded engagement, length. The full-text tier adds de-identified verbatim text and context. Full variable list: `CODEBOOK.md`.

**Labels.** All codes are model-assigned: three independent coders from three model families (inclusion and labels by agreement of at least two), followed by a separate three-verifier check of every included item. A fourth, independent decision model supplies a graded inclusion probability for every item as a supplementary column, and contributes to the removal of a small number of contested items (the combined-dissent rule). Agreement statistics are in `METHODS_AND_RELIABILITY.md`. The codes have not been validated by human coders.

**Missing information.** Demographics are absent. Exact dates are unavailable for YouTube comments. `community` is given for Reddit only in the public tier.

**Relationships between instances.** `author_id` and `thread_id` link items by the same author (within a platform) or in the same thread / under the same video.

**Recommended splits.** None; this is a descriptive research corpus.

**Errors, noise, redundancy.** Exact-duplicate texts within a platform were removed. Coding error exists; see reliability. Irony and exaggeration are common and flagged where detected ({S['ironic']:,} items).

**Self-contained?** Both tiers are self-contained. Nothing depends on external resources remaining available.

**Confidential or sensitive content.** Items were public when collected. They may include personal anecdotes about schooling, family and upbringing. {S['pii_flagged']} items carry `pii_flag`. Offensive language may appear in verbatim text.

**Individuals identifiable?** Not from the codes-only tier by design. Verbatim text in the full-text tier can be traced to an account by searching for it. Handles, links, e-mail addresses and phone numbers are removed, and items flagged for self-identifying details have their text withheld, but the wording itself remains searchable; hence the terms of use.

## Collection process

**How.** Keyword search on each platform through third-party data services (Monid, which brokers scraping providers; TwitterAPI.io for X), followed by harvesting of comment threads under relevant Reddit posts, YouTube videos and TikTok videos. Full queries and endpoints: `SEARCH_STRATEGY.md`.

**When.** Retrieved {', '.join(sorted({d for v in RS.values() for d in v.get('dates', [])}))} (UTC). Items were posted between {min(S['by_year'], default='?')} and {max(S['by_year'], default='?')}.

**Sampling strategy.** Game-anchored and generic learning-phrase queries; ranking by platform relevance and popularity; caps on threads per platform. See `SEARCH_STRATEGY.md`.

**Who collected it.** Scripts in `scripts/`, run by the maintainer with an AI coding assistant.

**Ethical review.** Not yet obtained; see `ETHICS_AND_GOVERNANCE.md`.

**Consent and notification.** Authors were not contacted and did not consent to inclusion in a research corpus. Mitigations: pseudonymisation, no verbatim text in the public tier, removal of possible minors, and a removal procedure.

## Preprocessing, cleaning, labelling

Unicode normalisation; removal of deleted, empty, very short (< 25 characters), bot and exact-duplicate items; lexical pre-screen; model screening; independent coding by three models; verification by three models; removal of contested items by combined dissent; de-identification. Counts at each step and the selection flow are in `METHODS_AND_RELIABILITY.md`. Raw responses are retained in `data/raw/` (private). All software is in `scripts/`.

## Uses

**Intended.** Qualitative and mixed-methods research on informal and interest-driven learning, game-based learning, public history, reception of mythology, and preparation for future learning; generating hypotheses and survey items; selecting cases for close reading; teaching research methods.

**Not suitable for.** Estimating how common learning from games is; comparing platforms or games as if samples were equivalent; assessing actual knowledge; profiling or contacting individual authors; training or evaluating systems that identify people.

**Cautions.** Report frequencies as properties of the corpus. Cluster by author and thread. Treat low-agreement codes as exploratory. The codes are model-assigned and not human-validated; say so when reporting results.

## Distribution

Both tiers are distributed openly through the hosting repository; tiers, terms of use and the removal procedure are described in `ETHICS_AND_GOVERNANCE.md`. Copyright in the original posts remains with their authors. The annotations, paraphrases and documentation are licensed CC BY 4.0 and the scripts MIT.

## Maintenance

**Maintainer and contact.** [To be completed.]
**Versioning.** Semantic version in file names; record changes, including removals, in a changelog.
**Updates.** The pipeline is resumable and cached; re-running `scripts/` with new queries extends the corpus. Honour removal requests as described in the ethics document.
"""
(DOCS / "DATASHEET.md").write_text(ds, encoding="utf-8")

# ==================================================================== README
readme = f"""# {TITLE}

**{SUB}.** Version {V}. {N:,} coded items from Reddit, YouTube, TikTok and X.

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25077401.svg)](https://doi.org/10.5281/zenodo.25077401)

> Project page with figures and downloads: https://devanwaltonai-blip.github.io/learning-from-play-corpus/
>
> Status: version {V}, openly released. Codes are model-assigned (three independent coders, majority rule) and have not been validated by human coders. Read the terms of use and the removal procedure in `docs/ETHICS_AND_GOVERNANCE.md` before using the full-text tier.

## What is in the corpus

{count_table(S['by_platform'], 'platform')}

**Type of evidence** (one per item; `explicit_game_effect` is the strictest subset)

{count_table(S['evidence_type'], 'evidence type')}

**Learning dimensions** (consensus codes; an item can have several)

{count_table(S['learning_dimensions'], 'learning dimension')}

**Most-credited games** (tracked games and series)

{count_table(S['games_top40'], 'game / series', top=20)}

**Cultures and periods**

{count_table(S['cultures'], 'culture / period', top=15)}

**Follow-up actions beyond the game**

{count_table(S['followup_actions'], 'action')}

**Where game-derived knowledge or interest later mattered**

{count_table(S['transfer_settings'], 'setting')}

**Themes of the companion study's framework**

{count_table(S['framework_themes'], 'theme')}

Percentages describe this purposive corpus only. They are not estimates for players in general.

## Files

| path | what it is |
|---|---|
| `release/public/{STEM}_public.csv` / `.jsonl` / `.parquet` | Public tier: codes, paraphrases, pseudonymous ids. No verbatim text. |
| `release/public/{STEM}_public_wide.csv` | Same items with 0/1 indicator columns for statistics software. |
| `release/public/{STEM}_coder_decisions.csv` | Every coder's raw decisions, for re-computing agreement. |
| `release/public/{STEM}_selection_log.csv` | Every candidate with its screening and coding outcome. |
| `release/full/{STEM}_full.*` | Full-text tier: adds de-identified verbatim text, context and quotes. See the terms of use in `docs/ETHICS_AND_GOVERNANCE.md`. |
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

- Inclusion decision, three independent coders from three model families: Fleiss' kappa {fk(inc_rel['fleiss_kappa'])}; all three agreed on {inc_rel['all_three_agree']:.1%} of {R['n_triple_coded']:,} items. Released items need at least two votes; {S['by_n_including_coders'].get('3', 0):,} of the {N:,} have all three.
- Verification of included items by three verifiers: {ver['n_removed_not_supported']:,} of {ver['n_passed_coding']:,} removed as not supported; evidence-type Fleiss' kappa {fk(ver['evidence_type']['fleiss_kappa'])}.
- Screening audit: {aud['n_audited_found_includable']} of {aud['n_audited']} randomly sampled screened-out items were includable ({aud['false_negative_rate']:.1%}).
{"- Independent decision model (" + jev["model"] + "): AUC " + str(jev["auc_vs_three_coder_majority"]) + " against the three-coder majority; " + format(SJ.get("p_include_ge_0.5", 0), ",") + " released items have `jev_p_include` of at least 0.5. " + str(jev["combined_dissent_rule"]["n_removed"]) + " contested items that a coder, a verifier and this model all judged against were removed." if jev else ""}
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

Walton, D. ({S['generated_at'][:4]}). *{TITLE}: {SUB}* (Version {V}) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25077402

That DOI is for version {V}. The DOI https://doi.org/10.5281/zenodo.25077401 always resolves to the latest version. Author ORCID: https://orcid.org/0009-0009-4905-7976. Machine-readable citation: `CITATION.cff`.
"""
(ROOT / "README.md").write_text(readme, encoding="utf-8")
(RELEASE / "README.md").write_text(
    f"# {TITLE} v{V} - release folder\n\n- `public/` is the codes-only tier: codes, paraphrases and pseudonymous ids, with no verbatim text.\n"
    "- `full/` is the full-text tier: it adds de-identified verbatim text. Read the terms of use in `docs/ETHICS_AND_GOVERNANCE.md` first.\n"
    "\nSee `docs/` for the datasheet, codebook, search strategy, methods and ethics documents.\n", encoding="utf-8")
(ROOT / ".gitignore").write_text(".env\n.env.*\n.secrets/\n.venv/\nprivate/\ndata/\nlogs/*\n!logs/reliability.json\n!logs/dataset_summary.json\n!logs/flow_counts.json\n__pycache__/\n.claude/\n", encoding="utf-8")
print("docs written:", [p.name for p in DOCS.glob("*.md")])
