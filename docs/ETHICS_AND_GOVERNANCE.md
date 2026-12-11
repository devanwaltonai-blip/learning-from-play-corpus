# Ethics and governance - Learning from Play (LfP) Corpus v1.0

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
- **No verbatim text in the codes-only tier.** Verbatim posts can be found with a search engine, which can re-identify authors. The codes-only tier (`release/public/`) is there for uses that do not need the text. It carries codes and a model-written paraphrase; paraphrases that reused 8 or more consecutive words of the original were withheld (90 items).
- **Possible minors removed.** Items in which the author indicated being under 18 were removed from every tier (144 items). Age cannot be verified, so some minors may remain; this is one reason the terms of use ask re-users not to quote verbatim.
- **PII flag.** 40 released items are flagged `pii_flag` because a coder judged the text could identify a private person (for example a family name, a birth date or an employer). Their `text`, `context_excerpt` and `evidence_quote` are withheld from the full-text tier (`text_withheld`); codes and paraphrases remain.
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
