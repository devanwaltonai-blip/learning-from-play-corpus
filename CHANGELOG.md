# Changelog - Learning from Play (LfP) Corpus

## v1.0 - 2026-12-10 (first open release)

- 6,638 items from Reddit, YouTube, TikTok and X, retrieved 2026-12-10.
- Codebook 1.1: inclusion, learning dimensions, domains, cultures, games, features, follow-up,
  transfer, education outcome, life stage, accuracy stance, valence, framework themes, and the
  `evidence_type` verification step.
- Codes are model-assigned by three independent coders from three model families
  (gpt-5.4-mini, gemini-3.5-flash-lite, claude-opus-5-5); inclusion and labels need at least two
  of the three. Every included item was then checked by three verifiers from the same families.
- Supplementary columns from an independent decision model (TypeSafe jev-1.14.0): `jev_p_include`,
  `jev_evidence_type`, `jev_evidence_confidence`. Not used for coding.
- Combined-dissent rule: 43 contested items removed after verification (two of three coders, at
  least one verifier saying not supported, decision model below 0.2 and saying not supported).
  A blanket removal of the 248 items the decision model scored below 0.2 was considered and
  rejected, because most of them are valid under the codebook.
- No human validation: the research team decided not to hand-code a sample. The codes are
  described as model-assigned throughout the documentation.
- No removal requests received.
- Released openly on GitHub in two tiers. The former "restricted" tier is now the full-text tier
  (`release/full/`, files `*_full.*`), published under terms of use (research and teaching, no
  re-identification, no verbatim quotation) with a removal procedure. `release/public/` is the
  codes-only tier.
- The verbatim fields of 40 items flagged `pii_flag` (self-identifying details such as a family
  name, birth date or employer) are withheld from the full-text tier; see `text_withheld`.
- Added six monochrome figures (`figures/`, `scripts/07_figures.py`) and a project page
  (`index.html`, `scripts/08_site.py`). Page imagery is public-domain artwork from Wikimedia
  Commons; no game artwork is reproduced.
- Author named: Devan Walton, ORCID 0009-0009-4905-7976 (citation, `CITATION.cff`, datasheet, page).
- Six more figures on what the accounts show (curiosity and follow-up, what players did next,
  where learning was used later, life stage at play, features credited by type of game, stance
  on accuracy); figures renumbered 1 to 12. Page redesigned.
- Archived at Zenodo from the v1.0 GitHub release: https://doi.org/10.5281/zenodo.25077402
  (all versions: https://doi.org/10.5281/zenodo.25077401).
- After the release (2026-12-10, no change of version): in the full-text files the columns
  `text`, `text_withheld`, `context_title`, `context_excerpt`, `evidence_quote` and `paraphrase`
  now come straight after `item_id`, `platform`, `item_type` and `year`, so the file opens on the
  post text. No value changed except the order of names inside `games_as_written` for 260 items,
  which is now stable across rebuilds. The copy archived at Zenodo has the earlier column order.
- Licences: CC BY 4.0 for codes, paraphrases and documentation; MIT for scripts. The text of each
  post remains its author's.

### Pre-release revisions (same day, before any distribution)

- First build (6,698 items) used two coders plus a single adjudicator (gpt-5.5) for the items
  they disputed, and two verifiers plus a third for the items they disputed.
- Replaced the adjudicator with coder C (claude-opus-5-5), who codes every item, and made
  verifier 3 independent in the same way. 7,375 of the 7,520 items accepted under the
  three-coder rule had also been accepted under the earlier rule. The adjudicator's decisions
  remain in the coder-decisions file.
- `ironic_tone` now needs two coders; `pii_flag` and the possible-minor flag still need one.
  With a third coder flagging, possible-minor removals rose from 103 to 144.
- Verifier 2 (gemini-3.5-flash-lite) initially could not judge 145 items (provider account out of
  credit) and gpt-5.5 stood in; after a top-up those items were judged by verifier 2 and the
  stand-in is no longer used (`verifier_2_is_standin` is false for every item).
- Removed the human validation sheet and its key.

Record every later change here, including items removed on request and any re-coding.
