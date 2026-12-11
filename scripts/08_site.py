"""Build the project page (index.html, assets/site.css) from the release files.

Every number on the page is read from logs/*.json, figures/figure_data.json or the release
files, so the page cannot drift from the data. Example items are shown as paraphrases,
never verbatim, in line with the terms of use.
"""
import html
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OWNER, REPO = "devanwaltonai-blip", "learning-from-play-corpus"
GH = f"https://github.com/{OWNER}/{REPO}"
S = json.loads((ROOT / "logs" / "dataset_summary.json").read_text(encoding="utf-8"))
R = json.loads((ROOT / "logs" / "reliability.json").read_text(encoding="utf-8"))
FD = json.loads((ROOT / "figures" / "figure_data.json").read_text(encoding="utf-8"))
CR = json.loads((ROOT / "assets" / "img" / "credits.json").read_text(encoding="utf-8"))
V = S["version"]
STEM = f"lfp_corpus_v{V}"
pub = pd.read_csv(ROOT / "release" / "public" / f"{STEM}_public.csv", low_memory=False)
N = len(pub)
e = html.escape

# ---------------------------------------------------------------- content
EXAMPLES = ["LFP_01da9fc3d4", "LFP_06a24eb5fb", "LFP_0669dbf573", "LFP_02ecdad7ef"]
PLATFORM = {"reddit": "Reddit", "youtube": "YouTube", "x": "X", "tiktok": "TikTok"}
CARDS = [  # slug, heading, games counted, what the picture is, object-position
    ("egypt", "Ptolemaic Egypt", ["Assassin's Creed Origins"], "The Great Sphinx and the pyramids of Giza. Lithograph by Louis Haghe after David Roberts, 1846.", "center"),
    ("greece", "Greek myth and the classical world", ["Assassin's Creed Odyssey", "Hades", "Age of Mythology"], "Achilles and Ajax playing a board game. Black-figure amphora by Exekias, about 530 BC.", "center 35%"),
    ("norse", "Norse myth and the Viking age", ["God of War", "Assassin's Creed Valhalla"], "Thor's Fight with the Giants. Painting by Mårten Eskil Winge, 1872.", "center 22%"),
    ("medieval", "Medieval Europe", ["Crusader Kings", "Age of Empires", "Kingdom Come: Deliverance"], "The death of Harold at Hastings. Bayeux Tapestry, 1070s.", "center"),
    ("world", "Empires and world history", ["Europa Universalis", "Sid Meier's Civilization"], "Map of the world from Abraham Ortelius's atlas Theatrum Orbis Terrarum, 1572.", "center"),
    ("wukong", "Journey to the West", ["Black Myth: Wukong"], "Sun Wukong and the Jade Rabbit. Woodblock print by Tsukioka Yoshitoshi, 1880s.", "center 18%"),
    ("three_kingdoms", "Three Kingdoms China", ["Dynasty Warriors / Three Kingdoms"], "The Oath of the Peach Garden. Woodblock illustration from a 1591 edition of Romance of the Three Kingdoms.", "center 30%"),
    ("japan", "Samurai Japan", ["Ghost of Tsushima", "Nioh / Sekiro"], "Samurai facing the Mongol invasion. Illustrated scroll Mōko Shūrai Ekotoba, about 1293.", "left center"),
]
SHORT_GAME = {"Sid Meier's Civilization": "Civilization", "Dynasty Warriors / Three Kingdoms": "Dynasty Warriors", "Nioh / Sekiro": "Nioh and Sekiro",
              "Kingdom Come: Deliverance": "Kingdom Come: Deliverance"}
games_col = pub["games"].fillna("").str.split("|")


def n_crediting(names):
    return int(games_col.apply(lambda g: any(x in g for x in names)).sum())


def size(path):
    b = (ROOT / path).stat().st_size
    return f"{b / 1e6:.1f} MB" if b >= 1e6 else f"{b / 1e3:.0f} KB"


def table(head, rows, cls=""):
    th = "".join(f"<th>{e(h)}</th>" for h in head)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tablewrap"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


inc, ver, jev, aud = R["inclusion"], R["verification"], R["jev"], R["screening_audit"]
years = [int(float(y)) for y in S["by_year"]]
stats = [(f"{N:,}", "items"), ("4", "platforms"), (f"{S['n_unique_authors']:,}", "authors"), (f"{min(years)}–{max(years)}", "years posted"), ("3 + 3", "model coders and verifiers")]

# ---------------------------------------------------------------- sections
examples = []
for iid in EXAMPLES:
    r = pub[pub["item_id"] == iid].iloc[0]
    g = " · ".join(SHORT_GAME.get(x, x) for x in str(r["games"]).split("|")[:2])
    dims = ", ".join(x.replace("_", " ") for x in str(r["learning_dimensions"]).split("|")[:3])
    examples.append(f'<li><p class="para">{e(r["paraphrase"])}</p><p class="meta"><span>{e(g)}</span><span>{PLATFORM[r["platform"]]}, {int(r["year"])}</span>'
                    f'<span>coded: {e(dims)}</span><span class="id">{iid}</span></p></li>')

cards = []
for slug, head, names, what, pos in CARDS:
    c = CR[slug]
    cards.append(f'<figure class="card"><img src="assets/img/{slug}.jpg" alt="{e(what)}" loading="lazy" style="object-position:{pos}">'
                 f'<figcaption><h3>{e(head)}</h3><p class="games">{e(", ".join(SHORT_GAME.get(x, x) for x in names))}</p>'
                 f'<p class="count"><b>{n_crediting(names):,}</b> items credit these games</p>'
                 f'<p class="credit">{e(what)} <a href="{e(c["source"])}">Wikimedia Commons</a>, {e(c["license"].lower() if c["license"] == "Public domain" else c["license"])}.</p></figcaption></figure>')

figs = []
for f in FD["figures"]:
    label, _, rest = f["caption"].partition(". ")
    figs.append(f'<figure class="fig" id="{f["file"].split("_")[0]}"><h3>{e(f["title"])}</h3><a href="figures/{f["file"]}.svg"><img src="figures/{f["file"]}.svg" alt="{e(f["title"])}"></a>'
                f'<figcaption><b>{e(label)}.</b> {e(rest)}</figcaption>'
                f'<details><summary>Exact values</summary>{table(f["table_head"], [[e(str(c)) for c in row] for row in f["table_rows"]], "num")}'
                f'<p class="dl">Download: <a href="figures/{f["file"]}.svg">SVG</a> · <a href="figures/{f["file"]}.pdf">PDF</a> · <a href="figures/{f["file"]}.png">PNG, 600 dpi</a></p></details></figure>')

FILES = [
    (f"release/full/{STEM}_full.csv", "Full-text tier", "One row per item: codes, paraphrase, de-identified text, thread context and evidence quote."),
    (f"release/full/{STEM}_full.jsonl", "Full-text tier", "The same, with list-valued codes as arrays."),
    (f"release/full/{STEM}_full.parquet", "Full-text tier", "The same, typed, for pandas, R arrow and DuckDB."),
    (f"release/public/{STEM}_public.csv", "Codes-only tier", "Codes and paraphrases with no verbatim text. Also as .jsonl and .parquet."),
    (f"release/public/{STEM}_public_wide.csv", "Codes-only tier", "0/1 indicator columns for SPSS, Stata, R and jamovi."),
    (f"release/public/{STEM}_coder_decisions.csv", "Audit", "Every coder's and verifier's own decision for every coded item."),
    (f"release/public/{STEM}_selection_log.csv", "Audit", "All 26,210 candidates with the step at which each was kept or removed."),
]
files = table(["File", "Tier", "What it holds", "Size"], [[f'<a href="{p}">{e(p.split("/")[-1])}</a>', t, e(w), size(p)] for p, t, w in FILES])
DOCS = [("CODEBOOK.md", "Codebook", "Inclusion criteria, every code with its definition, and the data dictionary."),
        ("METHODS_AND_RELIABILITY.md", "Methods and reliability", "How items were selected and coded, with every agreement statistic."),
        ("DATASHEET.md", "Datasheet", "Motivation, composition, collection, uses and limits, in the datasheets-for-datasets format."),
        ("SEARCH_STRATEGY.md", "Search strategy", "Every query, endpoint and harvesting rule."),
        ("ETHICS_AND_GOVERNANCE.md", "Ethics and governance", "Protections applied, terms of use and how to ask for removal.")]
docs = "".join(f'<li><a href="{GH}/blob/main/docs/{f}">{e(t)}</a><span>{e(w)}</span></li>' for f, t, w in DOCS)
rel = table(["Check", "Result"], [
    ["Inclusion decision, three coders", f"Fleiss' κ = {inc['fleiss_kappa']:.2f}; all three agree on {100 * inc['all_three_agree']:.0f}% of {R['n_triple_coded']:,} items"],
    ["Evidence type, three verifiers", f"Fleiss' κ = {ver['evidence_type']['fleiss_kappa']:.2f}; all three agree on {100 * ver['evidence_type']['all_three_agree']:.0f}% of {ver['n_passed_coding']:,} items"],
    ["Independent decision model against the coders' majority", f"AUC = {jev['auc_vs_three_coder_majority']}; κ = {jev['at_threshold_0.5']['kappa_with_majority']:.2f} at a 0.5 threshold"],
    ["Audit of screened-out items", f"{aud['n_audited_found_includable']} of {aud['n_audited']} would have been included ({100 * aud['false_negative_rate']:.1f}%)"],
    ["Human validation", "None. All codes are model-assigned."],
], "plain")

CSS = """
:root{--ink:#111;--mute:#555;--rule:#111;--hair:#cfcfcf;--paper:#fff;--tint:#f5f5f3;
--serif:"Iowan Old Style","Palatino Linotype",Palatino,"Book Antiqua",Georgia,"Times New Roman",serif;
--sans:"Helvetica Neue",Helvetica,Arial,"Segoe UI",sans-serif;color-scheme:light}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--paper);color:var(--ink);font:18px/1.62 var(--serif);-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}
a{color:inherit;text-decoration-thickness:1px;text-underline-offset:3px}a:hover{text-decoration-thickness:2px}
.wrap{max-width:1060px;margin:0 auto;padding:0 28px}.narrow{max-width:720px}
nav{border-bottom:1px solid var(--rule);font:600 13px/1 var(--sans);letter-spacing:.08em;text-transform:uppercase}
nav .wrap{display:flex;gap:26px;align-items:center;padding-top:18px;padding-bottom:18px;flex-wrap:wrap}
nav a{text-decoration:none}nav a:hover{text-decoration:underline}nav .brand{margin-right:auto;letter-spacing:.14em}
header.hero{padding:84px 0 40px}
.kicker{font:600 13px/1.3 var(--sans);letter-spacing:.14em;text-transform:uppercase;margin:0 0 22px}
h1{font:400 clamp(44px,7.4vw,86px)/1.02 var(--serif);letter-spacing:-.022em;margin:0 0 26px}
.lede{font-size:clamp(20px,2.3vw,25px);line-height:1.45;max-width:760px;margin:0 0 34px}
.btns{display:flex;gap:12px;flex-wrap:wrap;margin-bottom:56px}
.btn{font:600 14px/1 var(--sans);letter-spacing:.04em;padding:14px 20px;border:1.5px solid var(--ink);text-decoration:none}
.btn.solid{background:var(--ink);color:#fff}.btn:hover{background:var(--ink);color:#fff}.btn.solid:hover{background:#fff;color:var(--ink)}
.stats{display:grid;grid-template-columns:repeat(5,1fr);border-top:2px solid var(--rule);border-bottom:1px solid var(--rule);margin:0;padding:0;list-style:none}
.stats li{padding:20px 16px 18px 0}.stats li+li{border-left:1px solid var(--hair);padding-left:18px}
.stats b{display:block;font:400 34px/1.1 var(--serif);letter-spacing:-.01em}.stats span{font:500 12.5px/1.35 var(--sans);letter-spacing:.07em;text-transform:uppercase;color:var(--mute)}
section{padding:66px 0 8px}section>.wrap>h2,h2.sec{font:400 clamp(30px,3.6vw,42px)/1.12 var(--serif);letter-spacing:-.012em;margin:0 0 8px}
.eyebrow{font:600 12.5px/1 var(--sans);letter-spacing:.14em;text-transform:uppercase;color:var(--mute);margin:0 0 14px}
.sechead{border-top:2px solid var(--rule);padding-top:22px;margin-bottom:26px}
p{margin:0 0 1em}.note{font-size:16px;color:var(--mute)}
.examples{list-style:none;margin:26px 0 0;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:0 44px}
.examples li{border-top:1px solid var(--rule);padding:20px 0 14px}.examples .para{font-size:20px;line-height:1.42;margin-bottom:12px}
.meta{font:500 12.5px/1.5 var(--sans);color:var(--mute);display:flex;flex-wrap:wrap;gap:2px 16px;margin:0}.meta .id{font-family:ui-monospace,Consolas,monospace}
.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:30px 24px;margin-top:30px}
.card{margin:0}.card img{width:100%;aspect-ratio:4/3;object-fit:cover;display:block;border:1px solid var(--rule);filter:grayscale(1) contrast(1.06);transition:filter .35s}
.card:hover img{filter:none}.card h3{font:600 17px/1.25 var(--serif);margin:13px 0 3px}
.card p{margin:0}.card .games{font:500 13px/1.4 var(--sans)}.card .count{font:400 13px/1.4 var(--sans);color:var(--mute);margin-top:3px}.card .count b{color:var(--ink)}
.card .credit{font-size:12.5px;line-height:1.4;color:var(--mute);margin-top:8px;font-style:italic}
.figs{display:grid;grid-template-columns:1fr 1fr;gap:54px 48px;margin-top:34px;align-items:start}
.fig{margin:0;min-width:0}.fig.wide{grid-column:1/-1}.fig h3{font:600 20px/1.25 var(--serif);margin:0 0 14px}
.fig img{width:100%;height:auto;display:block}.fig.wide img{max-width:880px;margin:0 auto}
.fig figcaption{font-size:15px;line-height:1.5;margin-top:14px;border-top:1px solid var(--hair);padding-top:12px}
.fig figcaption b{font-family:var(--sans);font-size:12.5px;letter-spacing:.06em}
details{margin-top:10px;font:400 14px/1.5 var(--sans)}summary{cursor:pointer;font-weight:600;font-size:13px;letter-spacing:.05em;text-transform:uppercase}
.tablewrap{overflow-x:auto}table{border-collapse:collapse;width:100%;font:400 14.5px/1.45 var(--sans);margin:12px 0;border-top:1.5px solid var(--rule);border-bottom:1.5px solid var(--rule)}
th{text-align:left;font-weight:600;border-bottom:1px solid var(--rule);padding:8px 14px 8px 0;vertical-align:bottom}
td{padding:7px 14px 7px 0;border-bottom:1px solid var(--hair);vertical-align:top}tr:last-child td{border-bottom:0}
table.num td:not(:first-child),table.num th:not(:first-child){text-align:right;font-variant-numeric:tabular-nums;padding-right:0;padding-left:14px}
.dl{margin:8px 0 0;color:var(--mute)}
.steps{counter-reset:s;list-style:none;padding:0;margin:26px 0;display:grid;grid-template-columns:repeat(3,1fr);gap:0 36px}
.steps li{counter-increment:s;border-top:1px solid var(--rule);padding:16px 0 18px;font-size:16.5px;line-height:1.5}
.steps li::before{content:counter(s,decimal-leading-zero);display:block;font:600 12.5px/1 var(--sans);letter-spacing:.1em;color:var(--mute);margin-bottom:9px}
.steps b{display:block;font-size:18px;margin-bottom:3px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:20px 56px}
.doclist{list-style:none;padding:0;margin:0}.doclist li{border-top:1px solid var(--hair);padding:12px 0}.doclist a{font-weight:600;display:block}.doclist span{font-size:15.5px;color:var(--mute)}
.callout{background:var(--tint);border-left:3px solid var(--ink);padding:22px 26px;margin:26px 0}.callout h3{font:600 19px/1.3 var(--serif);margin:0 0 8px}
.callout ul{margin:0;padding-left:20px}.callout li{margin-bottom:5px;font-size:16.5px}
pre{font:13.5px/1.55 ui-monospace,Consolas,monospace;background:var(--tint);padding:18px 20px;overflow-x:auto;border:1px solid var(--hair);white-space:pre-wrap}
footer{border-top:2px solid var(--rule);margin-top:80px;padding:30px 0 60px;font:400 13.5px/1.6 var(--sans);color:var(--mute)}
@media(max-width:900px){.cards{grid-template-columns:1fr 1fr}.figs,.two,.examples{grid-template-columns:1fr}.steps{grid-template-columns:1fr 1fr}.stats{grid-template-columns:1fr 1fr}.stats li+li{border-left:0;padding-left:0}.stats li{border-top:1px solid var(--hair)}header.hero{padding-top:54px}}
@media(max-width:560px){body{font-size:17px}.cards,.steps{grid-template-columns:1fr}.wrap{padding:0 20px}nav .wrap{gap:14px 20px}}
@media print{nav,.btns{display:none}.card img{filter:grayscale(1)}}
"""

page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Learning from Play Corpus: what players say games taught them about history and myth</title>
<meta name="description" content="An open corpus of {N:,} public posts in which players describe learning about history, mythology and culture from video games, coded by three independent models.">
<link rel="stylesheet" href="assets/site.css">
</head>
<body>
<nav><div class="wrap"><a class="brand" href="#top">Learning from Play Corpus</a><a href="#corpus">Corpus</a><a href="#games">Games</a><a href="#figures">Figures</a><a href="#method">Method</a><a href="#data">Data</a><a href="#terms">Terms</a><a href="{GH}">GitHub</a></div></nav>

<header class="hero" id="top"><div class="wrap">
<p class="kicker">Open research corpus · version {V}</p>
<h1>What players say games taught them about history and myth</h1>
<p class="lede">The Learning from Play Corpus gathers {N:,} public posts from Reddit, YouTube, X and TikTok in which players describe learning about real history, mythology or culture from a video game, or being prepared by one for later learning. Each post is coded for what was learned, which game is credited, and how firmly the text supports the claim.</p>
<div class="btns"><a class="btn solid" href="release/full/{STEM}_full.csv">Download the corpus (CSV, {size(f"release/full/{STEM}_full.csv")})</a><a class="btn" href="{GH}/blob/main/docs/CODEBOOK.md">Read the codebook</a><a class="btn" href="{GH}">View on GitHub</a></div>
<ul class="stats">{"".join(f"<li><b>{a}</b><span>{b}</span></li>" for a, b in stats)}</ul>
</div></header>

<section id="corpus"><div class="wrap"><div class="sechead"><p class="eyebrow">The corpus</p><h2 class="sec">First-hand accounts, one row each</h2></div>
<div class="narrow"><p>An item is a single post, comment, video caption or tweet. It is in the corpus because at least two of three independent model coders judged that the author reports learning from a game, and because a second round of three model verifiers found that claim supported by the text. Every item carries about twenty codes, among them the kind of learning, the game credited, the features of the game the author points to, what the author did next, and any link to school or university.</p>
<p>The four items below are shown as the corpus's own one-sentence paraphrases. The posts themselves are in the full-text tier.</p></div>
<ul class="examples">{"".join(examples)}</ul>
</div></section>

<section id="games"><div class="wrap"><div class="sechead"><p class="eyebrow">Games and their sources</p><h2 class="sec">The pasts these games send players to</h2></div>
<div class="narrow"><p>Players in the corpus credit several hundred games. Eight clusters are shown here with the number of items that credit them. The pictures are of the history and myth the games draw on, taken from public-domain collections. No game artwork is reproduced.</p></div>
<div class="cards">{"".join(cards)}</div>
</div></section>

<section id="figures"><div class="wrap"><div class="sechead"><p class="eyebrow">Figures</p><h2 class="sec">The corpus in six figures</h2></div>
<div class="narrow"><p>Figures carry the pattern and tables carry the numbers: open "Exact values" under any figure for the counts behind it. The shares describe this corpus. They are not estimates of how often players learn from games, because the items were found by keyword search.</p></div>
<div class="figs">{figs[0].replace('class="fig"', 'class="fig wide"')}{"".join(figs[1:])}</div>
</div></section>

<section id="method"><div class="wrap"><div class="sechead"><p class="eyebrow">Method</p><h2 class="sec">How an item earns its place</h2></div>
<ol class="steps">
<li><b>Search and harvest</b>Queries about learning from named games were run on four platforms, and whole comment threads were collected around the results.</li>
<li><b>Screen</b>Items with no learning or game wording were dropped by rule, and a small model screened the remaining {S['n_candidates']:,} candidates.</li>
<li><b>Code three times</b>Three models from three developers coded every screened item independently. An item is included when at least two include it.</li>
<li><b>Verify the evidence</b>Three verifiers re-read each included item and labelled how the text supports the claim. Items that two found unsupported were removed.</li>
<li><b>Check with a fourth judge</b>A separate decision model scored every item. Its score is released as a column, and it helped remove {S['stage_counts']['excluded_combined_dissent']} contested items.</li>
<li><b>De-identify</b>Handles, links, e-mail addresses and phone numbers were replaced with tokens, ids were hashed, and items by possible minors were removed.</li>
</ol>
<div class="two"><div><h3>Agreement</h3>{rel}</div>
<div><h3>Documents</h3><ul class="doclist">{docs}</ul></div></div>
</div></section>

<section id="data"><div class="wrap"><div class="sechead"><p class="eyebrow">Data</p><h2 class="sec">Download</h2></div>
<div class="narrow"><p>The corpus comes in two tiers. The full-text tier has the de-identified text of each post. The codes-only tier has the same items and codes with a paraphrase in place of the text, for uses that do not need the wording.</p></div>
{files}
<pre>import pandas as pd
lfp = pd.read_csv("https://{OWNER}.github.io/{REPO}/release/full/{STEM}_full.csv")
lfp[lfp.learning_dimensions.str.contains("formal_education_link", na=False)].games.str.split("|").explode().value_counts().head()</pre>
</div></section>

<section id="terms"><div class="wrap"><div class="sechead"><p class="eyebrow">Terms and limits</p><h2 class="sec">Before you use it</h2></div>
<div class="two"><div class="callout"><h3>Terms of use for the text</h3><ul>
<li>Use the verbatim text for research and teaching only.</li>
<li>Do not try to identify, profile or contact authors.</li>
<li>Do not quote items verbatim in publications. A verbatim quote can be found with a search engine. Paraphrase instead.</li>
<li>Authors and platforms can have an item removed by <a href="{GH}/issues">opening an issue</a>. No reason is needed.</li></ul></div>
<div class="callout"><h3>What the corpus cannot tell you</h3><ul>
<li>All codes are assigned by models. No human coder has validated them.</li>
<li>Items were found by keyword search, so the corpus over-represents people who say they learned and cannot show how common that is.</li>
<li>These are self-reports. The corpus does not measure what anyone actually knows.</li>
<li>{S['release_drops']['full_text_withheld_pii']} items with self-identifying details have their text withheld, and {S['release_drops']['possible_minor_removed']} items by possible minors were removed.</li></ul></div></div>
<h3>Cite</h3>
<pre>Learning from Play Corpus maintainers ({S['generated_at'][:4]}). Learning from Play (LfP) Corpus: Player self-reports of learning about history, mythology and culture from video games (Version {V}) [Data set]. {GH}</pre>
<p class="note">Codes, paraphrases and documentation are licensed CC BY 4.0, and the scripts MIT. The text of each post remains the work of its author.</p>
</div></section>

<footer><div class="wrap"><p>Learning from Play Corpus, version {V}. Built {S['generated_at'][:10]}. Page, figures and data are generated by the scripts in the <a href="{GH}">repository</a>.</p>
<p>Images: {" ".join(f'{e(h)}: <a href="{e(CR[s]["source"])}">{e(CR[s]["artist"].split(".")[0][:40] or "unknown")}</a> ({e(CR[s]["license"])}).' for s, h, *_ in CARDS)} All from Wikimedia Commons, shown in greyscale.</p></div></footer>
</body></html>
"""
(ROOT / "assets").mkdir(exist_ok=True)
(ROOT / "assets" / "site.css").write_text(CSS.strip() + "\n", encoding="utf-8")
(ROOT / "index.html").write_text(page, encoding="utf-8")
(ROOT / ".nojekyll").write_text("", encoding="utf-8")
print("site written:", len(page) // 1024, "KB index.html")
