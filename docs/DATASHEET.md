# Datasheet - Learning from Play (LfP) Corpus v1.0

*Player self-reports of learning about history, mythology and culture from video games.* Structure follows Gebru et al. (2021), "Datasheets for Datasets".

## Motivation

**Purpose.** To support education research on informal learning from commercial video games: what players say they learned about real history, mythology and culture; whether games sparked curiosity and further exploration; and whether game-derived knowledge or interest prepared them for later learning in school, university, museums, reading or travel. The coding scheme extends the five themes of a companion mixed-methods pilot on narrative engagement and cultural curiosity in myth-based games (narrative immersion; emotional attachment and humanisation; active exploration beyond the game; cognitive shift and cultural reflection; entertainment versus authenticity).

**Gap addressed.** Survey and interview studies in this area use small samples and researcher-prompted recall. This corpus offers unprompted, naturally occurring accounts at larger scale, across many games and four platforms.

**Creators and funding.** Created and maintained by Devan Walton (ORCID https://orcid.org/0009-0009-4905-7976), working with an AI coding assistant. No external funding is recorded.

## Composition

**Instances.** 6,638 public social-media items (posts, comments, video captions, tweets) in English, each containing a first-hand account that links playing a video game to learning about, or interest in, real-world history, mythology or culture.

| platform : item type | n | % |
|---|---|---|
| reddit:comment | 3941 | 59.4% |
| youtube:comment | 1125 | 16.9% |
| x:tweet | 1009 | 15.2% |
| reddit:post | 435 | 6.6% |
| tiktok:comment | 108 | 1.6% |
| tiktok:video_caption | 20 | 0.3% |

- Unique pseudonymous authors (public tier ids): 5,793; unique threads / videos: 2,549.
- Posting years: 2009 to 2026. Median length: 47 words.
- Inclusion basis: {'three_coders_agree': 5464, 'two_of_three_coders': 1174}.
- Evidence type: {'explicit_game_effect': 4799, 'accuracy_evaluation': 758, 'prior_interest_or_knowledge': 590, 'context_dependent_effect': 491}.

**Is it a sample?** Yes: a purposive, keyword-retrieved sample of a much larger and unknowable population of posts. It is not random and not representative of players or of any platform. See limitations.

**What each instance contains.** Codes for evidence type, speaker role, learning dimensions, content domains, cultures, games credited, game features credited, follow-up actions, transfer settings, formal-education outcome, life stage at play, accuracy stance, valence and framework themes; a one-sentence paraphrase; platform, year, pseudonymous author and thread ids, banded engagement, length. The full-text tier adds de-identified verbatim text and context. Full variable list: `CODEBOOK.md`.

**Labels.** All codes are model-assigned: three independent coders from three model families (inclusion and labels by agreement of at least two), followed by a separate three-verifier check of every included item. A fourth, independent decision model supplies a graded inclusion probability for every item as a supplementary column, and contributes to the removal of a small number of contested items (the combined-dissent rule). Agreement statistics are in `METHODS_AND_RELIABILITY.md`. The codes have not been validated by human coders.

**Missing information.** Demographics are absent. Exact dates are unavailable for YouTube comments. `community` is given for Reddit only in the public tier.

**Relationships between instances.** `author_id` and `thread_id` link items by the same author (within a platform) or in the same thread / under the same video.

**Recommended splits.** None; this is a descriptive research corpus.

**Errors, noise, redundancy.** Exact-duplicate texts within a platform were removed. Coding error exists; see reliability. Irony and exaggeration are common and flagged where detected (264 items).

**Self-contained?** Both tiers are self-contained. Nothing depends on external resources remaining available.

**Confidential or sensitive content.** Items were public when collected. They may include personal anecdotes about schooling, family and upbringing. 40 items carry `pii_flag`. Offensive language may appear in verbatim text.

**Individuals identifiable?** Not from the codes-only tier by design. Verbatim text in the full-text tier can be traced to an account by searching for it. Handles, links, e-mail addresses and phone numbers are removed, and items flagged for self-identifying details have their text withheld, but the wording itself remains searchable; hence the terms of use.

## Collection process

**How.** Keyword search on each platform through third-party data services (Monid, which brokers scraping providers; TwitterAPI.io for X), followed by harvesting of comment threads under relevant Reddit posts, YouTube videos and TikTok videos. Full queries and endpoints: `SEARCH_STRATEGY.md`.

**When.** Retrieved 2026-12-10 (UTC). Items were posted between 2009 and 2026.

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
