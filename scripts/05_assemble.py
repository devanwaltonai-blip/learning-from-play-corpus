"""Stage 5 - reconcile coder decisions, compute reliability, de-identify, and
write the release tiers.

release/public/      codes + model-written paraphrases, no verbatim text, no platform ids
release/full/        adds de-identified verbatim text, context and evidence quotes
private/             linkage between corpus ids and platform ids (never share)
"""
from __future__ import annotations

import json
import re
from collections import Counter
from datetime import datetime, timezone

import pandas as pd
from sklearn.metrics import cohen_kappa_score, roc_auc_score

from common import INTERIM, LOGS, RELEASE, ROOT, read_jsonl
import codebook as CB
import config as C
from deid import item_pseudo_id, pseudonym, scrub
from lexicon import ALIAS_PATTERNS, games_mentioned
import importlib.util
import pathlib

_spec = importlib.util.spec_from_file_location("c4", pathlib.Path(__file__).with_name("04_code_llm.py"))
c4 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(c4)

VERSION = "1.0"
NAME = "lfp_corpus"
PUBLIC = RELEASE / "public"
RESTRICTED = RELEASE / "full"  # the full-text tier (called "restricted" before it was released openly)
PRIVATE = ROOT / "private"
for d in (PUBLIC, RESTRICTED, PRIVATE):
    d.mkdir(parents=True, exist_ok=True)

GAME_NAMES = {k: n for k, n, *_ in C.GAMES}
GAME_NAMES.update({"paradox": "Paradox grand strategy (unspecified)"})
GAME_CAT = {k: cat for k, n, a, cat, *_ in C.GAMES}
NAME2KEY = {v: k for k, v in GAME_NAMES.items()}

LLM = INTERIM / "llm"
cands = {it["uid"]: it for it in read_jsonl(INTERIM / "candidates.jsonl")}
screen = {u: r["d"] for u, r in c4.valid_rows(LLM / f"screen_{c4.SCREEN_MODEL[1]}.jsonl").items()}
A = {u: r["code"] for u, r in c4.valid_rows(LLM / f"code_A_{c4.CODER_A[1]}.jsonl").items()}
B = {u: r["code"] for u, r in c4.valid_rows(LLM / f"code_B_{c4.CODER_B[1]}.jsonl").items()}
Cc = {u: r["code"] for u, r in c4.valid_rows(LLM / f"code_C_{c4.CODER_C[1]}.jsonl").items()}
ADJ = {u: r["code"] for u, r in c4.valid_rows(LLM / f"code_ADJ_{c4.ADJUDICATOR[1]}.jsonl").items()}  # legacy fallback
V1 = {u: r["ev"] for u, r in c4.valid_rows(LLM / f"verify_V1_{c4.VERIFIERS[0][1][1]}.jsonl").items()}
V2 = {u: r["ev"] for u, r in c4.valid_rows(LLM / f"verify_V2_{c4.VERIFIERS[1][1][1]}.jsonl").items()}
V3 = {u: r["ev"] for u, r in c4.valid_rows(LLM / f"verify_V3_{c4.VERIFIER_3[1][1]}.jsonl").items()}
VSTAND = {u: r["ev"] for u, r in c4.valid_rows(LLM / f"verify_{c4.VERIFIER_STANDIN[0]}_{c4.VERIFIER_STANDIN[1][1]}.jsonl").items()}
EV_ORDER = list(CB.EVIDENCE)
DISSENT_P = 0.2  # decision-model inclusion probability below which the combined-dissent rule can apply
_jev = sorted(LLM.glob("jev_*.jsonl"))  # supplementary decision-model judgements (scripts/jev_judge.py)
JEV = c4.valid_rows(_jev[-1]) if _jev else {}
JEV_MODEL = _jev[-1].stem[4:] if _jev else None
audit_uids = set(json.loads((LLM / "audit_sample_uids.json").read_text(encoding="utf-8")))


def canon_games(raw_list, text):
    keys = []
    for g in raw_list:
        hit = games_mentioned(g)
        for k in hit:
            if k not in keys:
                keys.append(k)
    for k in games_mentioned(text):
        if k not in keys:
            keys.append(k)
    return keys


def majority(values, tiebreak):
    c = Counter(values)
    top = c.most_common()
    if len(top) == 1 or top[0][1] > top[1][1]:
        return top[0][0], len(top) == 1
    return tiebreak, False


# ------------------------------------------------------------ reconcile codes
def evidence_decision(vs):
    """Evidence type from the verifiers who judged the item. Returns (label, basis)."""
    if len(vs) < 2:
        return None, "not_verified"
    label, n = Counter(vs).most_common(1)[0]
    if n == 3:
        return label, "three_verifiers_agree"
    if n == 2:
        return label, ("two_of_three_verifiers" if len(vs) == 3 else "two_verifiers_agree_third_missing")
    # no two verifiers agree: keep the item (no majority for not_supported) with the most cautious supported label
    supported = [v for v in vs if v != "not_supported"]
    return max(supported, key=EV_ORDER.index), "verifiers_differ_most_cautious_label"


rows, coder_long, selection = [], [], []
for uid, it in cands.items():
    sd = screen.get(uid)
    a, b, c, adj = A.get(uid), B.get(uid), Cc.get(uid), ADJ.get(uid)
    stage, final_inc, basis = "screened_out", False, None
    if sd is None:
        stage = "not_screened"
    elif a is None or b is None:
        stage = "screened_out" if (sd == "N" and uid not in audit_uids) else "coding_incomplete"
    else:
        final_inc, basis = c4.final_inclusion(a, b, c, adj)
        stage = "included" if final_inc else "excluded_at_coding"
    # verification: type of evidence, judged independently by three verifiers
    ev = ev_basis = None
    v1, v2, v3 = V1.get(uid), V2.get(uid), V3.get(uid)
    standin = False
    if final_inc and v2 is None and uid in VSTAND:  # verifier 2 could not judge the item: the stand-in verifier's label is used
        v2, standin = VSTAND[uid], True
    if final_inc:
        ev, ev_basis = evidence_decision([v for v in (v1, v2, v3) if v is not None])
        if ev == "not_supported":
            final_inc, stage = False, "excluded_at_verification"
    voters = (a, b, c) if c is not None else (a, b, adj)  # the legacy adjudicator counts only where coder C is missing
    # combined dissent: a contested item is removed when a coder, a verifier and the decision model (on both of its
    # questions) all judged against it. See METHODS_AND_RELIABILITY.md for why the rule is this narrow.
    jv_ = JEV.get(uid)
    if (final_inc and jv_ and sum(x["include"] for x in voters if x is not None) == 2 and "not_supported" in (v1, v2, v3)
            and jv_["p_include"] < DISSENT_P and jv_["ev"] == "not_supported"):
        final_inc, stage = False, "excluded_combined_dissent"
    for tag, cd in (("A", a), ("B", b), ("C", c), ("legacy_adjudicator", adj)):
        if cd is not None:
            coder_long.append({"uid": uid, "coder": tag, **{k: ("|".join(v) if isinstance(v, list) else v) for k, v in cd.items() if k not in ("quote", "paraphrase")}})
    excl = {"excluded_at_verification": "not_supported_at_verification", "excluded_combined_dissent": "combined_dissent"}.get(stage)
    if stage == "excluded_at_coding":
        no = [x for x in voters if x is not None and not x["include"]]
        excl = majority([x["excl"] for x in no], no[-1 if c in no else 0]["excl"])[0]
    selection.append({"uid": uid, "platform": it["platform"], "item_type": it["item_type"], "prescreen_basis": it["prescreen_basis"],
                      "screen_decision": sd, "in_audit_sample": uid in audit_uids, "coder_A_include": a and a["include"],
                      "coder_B_include": b and b["include"], "coder_C_include": c and c["include"],
                      "legacy_adjudicator_include": adj and adj["include"],
                      "verifier_1": v1 if (a and b) else None, "verifier_2": v2 if (a and b) else None, "verifier_3": v3 if (a and b) else None, "verifier_2_is_standin": standin,
                      "stage_reached": stage,
                      "inclusion_basis": basis, "exclusion_reason": excl,
                      "jev_p_include": JEV.get(uid, {}).get("p_include"), "jev_evidence_type": JEV.get(uid, {}).get("ev"),
                      "jev_evidence_confidence": JEV.get(uid, {}).get("ev_conf")})
    if not final_inc:
        continue
    inc = [x for x in voters if x is not None and x["include"]]
    lead = c if (c and c["include"]) else inc[0]  # tie-break for single-choice codes
    rec = {"uid": uid, "inclusion_basis": basis, "n_including_coders": len(inc), "evidence_type": ev, "evidence_type_basis": ev_basis}
    for f, labels in CB.MULTI_FIELDS.items():
        cnt = Counter(l for x in inc for l in set(x.get(f) or []))
        need = 2
        placeholder = {"followup": "none_reported", "transfer": "none_reported", "features": "unspecified", "cultures": "unspecified"}.get(f)
        cons = [l for l in labels if cnt.get(l, 0) >= need and l != placeholder]
        anyl = [l for l in labels if cnt.get(l, 0) >= 1 and l != placeholder]
        rec[f] = cons
        rec[f + "_any"] = anyl
    for f in CB.SINGLE_FIELDS:
        v, agree = majority([x[f] for x in inc], lead[f])
        rec[f], rec[f + "_coders_agree"] = v, agree
    rec["ironic"] = sum(bool(x.get("ironic")) for x in inc) >= 2
    for f in ("pii", "minor"):  # protective flags: any including coder is enough
        rec[f] = any(x.get(f) for x in inc)
    rec["confidence"] = min((x["conf"] for x in inc), key=lambda v: CB.CONF[::-1].index(v))
    full = (it["title"] + "\n" if it.get("title") else "") + it["text"]
    raw_games = [g for x in inc for g in (x.get("games") or [])]
    keys = canon_games(raw_games, full + " " + (it.get("context_title") or ""))
    rec["games_raw"] = sorted({g.strip() for g in raw_games if g.strip()}, key=lambda g: (g.lower(), g))
    rec["games"] = [GAME_NAMES.get(k, k) for k in keys]
    rec["game_keys"] = keys
    rec["quote"] = (a or {}).get("quote") or ""
    rec["paraphrase"] = (a or {}).get("paraphrase") or ""
    rows.append(rec)

# paraphrases for included items the lead text coder had excluded
missing = [r for r in rows if not r["paraphrase"]]
if missing:
    schema = {"type": "object", "properties": {"items": {"type": "array", "items": {"type": "object", "properties": {
        "i": {"type": "integer"}, "quote": {"type": "string"}, "paraphrase": {"type": "string"}}, "required": ["i", "quote", "paraphrase"], "additionalProperties": False}}},
        "required": ["items"], "additionalProperties": False}
    sysmsg = ("For each item, return quote: the single most informative VERBATIM span (max 25 words) about what the author learned or became "
              "interested in through a video game; and paraphrase: one neutral sentence (max 30 words) restating the experience in your own words, "
              "with no names of private persons, usernames or places of residence. Return JSON only.")
    cache_f = LLM / "paraphrase_fill.jsonl"
    cache = {r["uid"]: r for r in read_jsonl(cache_f)}
    todo = [r for r in missing if r["uid"] not in cache]
    from common import append_jsonl
    for i in range(0, len(todo), 8):
        batch = todo[i:i + 8]
        data = c4.call(c4.CODER_A, sysmsg, "\n\n".join(c4.render(cands[r["uid"]], j + 1, 3000) for j, r in enumerate(batch)), schema, "paraphrase_fill")
        for x in (data or {}).get("items", []):
            if 1 <= x["i"] <= len(batch):
                row = {"uid": batch[x["i"] - 1]["uid"], "quote": x["quote"], "paraphrase": x["paraphrase"]}
                cache[row["uid"]] = row
                append_jsonl(cache_f, [row])
    for r in missing:
        if r["uid"] in cache:
            r["quote"], r["paraphrase"] = cache[r["uid"]]["quote"], cache[r["uid"]]["paraphrase"]
    print("paraphrase fill:", len(missing), "missing ->", sum(1 for r in missing if r["paraphrase"]), "filled")


# -------------------------------------------------------------- reliability
def kappa(x, y):
    if len(set(x) | set(y)) < 2:
        return None
    return round(float(cohen_kappa_score(x, y)), 3)


def fleiss(cols):
    """Fleiss' kappa for a fixed number of raters (one list of ratings per rater)."""
    n, N = len(cols), len(cols[0]) if cols else 0
    cats = sorted({v for col in cols for v in col}, key=str)
    if N == 0 or len(cats) < 2:
        return None
    idx = {v: i for i, v in enumerate(cats)}
    tot, P = [0] * len(cats), 0.0
    for j in range(N):
        cnt = [0] * len(cats)
        for col in cols:
            cnt[idx[col[j]]] += 1
        for k, v in enumerate(cnt):
            tot[k] += v
        P += (sum(v * v for v in cnt) - n) / (n * (n - 1))
    pe = sum((t / (N * n)) ** 2 for t in tot)
    return round((P / N - pe) / (1 - pe), 3) if pe < 1 else None


def agree(x, y):
    return round(sum(p == q for p, q in zip(x, y)) / max(len(x), 1), 3)


def three_way(cols):
    """Agreement summary for three raters' ratings of the same items (cols: {'A': [...], 'B': [...], 'C': [...]})."""
    pairs = {f"{p}_{q}": {"percent_agreement": agree(cols[p], cols[q]), "kappa": kappa(cols[p], cols[q])} for p, q in (("A", "B"), ("A", "C"), ("B", "C"))}
    ks = [v["kappa"] for v in pairs.values() if v["kappa"] is not None]
    return {"fleiss_kappa": fleiss(list(cols.values())), "mean_pairwise_kappa": round(sum(ks) / len(ks), 3) if ks else None, "pairwise": pairs,
            "all_three_agree": round(sum(len({cols["A"][j], cols["B"][j], cols["C"][j]}) == 1 for j in range(len(cols["A"]))) / max(len(cols["A"]), 1), 3)}


CODERS = {"A": A, "B": B, "C": Cc}
tri = [u for u in A if u in B and u in Cc]
inc_cols = {t: [d[u]["include"] for u in tri] for t, d in CODERS.items()}
votes = Counter(sum(inc_cols[t][j] for t in CODERS) for j in range(len(tri)))
maj = [sum(inc_cols[t][j] for t in CODERS) >= 2 for j in range(len(tri))]
rel = {"n_coded_by_A_and_B": sum(u in B for u in A), "n_triple_coded": len(tri), "inclusion": {
    **three_way(inc_cols),
    "include_rate": {t: round(sum(inc_cols[t]) / max(len(tri), 1), 3) for t in CODERS},
    "votes_to_include": {str(k): votes.get(k, 0) for k in (3, 2, 1, 0)},
    "agreement_with_majority": {t: agree(inc_cols[t], maj) for t in CODERS},
    "third_coder_missing": sum(1 for u in A if u in B and u not in Cc)}}
tri_inc = [u for u in tri if A[u]["include"] and B[u]["include"] and Cc[u]["include"]]
rel["n_all_three_included"] = len(tri_inc)
rel["multi_label"] = {}
for f, labels in CB.MULTI_FIELDS.items():
    per, jac = {}, []
    for l in labels:
        cols = {t: [l in (d[u].get(f) or []) for u in tri_inc] for t, d in CODERS.items()}
        tw = three_way(cols)
        per[l] = {"fleiss_kappa": tw["fleiss_kappa"], "mean_pairwise_kappa": tw["mean_pairwise_kappa"],
                  **{"kappa_" + k: v["kappa"] for k, v in tw["pairwise"].items()},
                  **{"prevalence_" + t: round(sum(cols[t]) / max(len(tri_inc), 1), 3) for t in CODERS}, "all_three_agree": tw["all_three_agree"]}
    for u in tri_inc:
        sets = [set(d[u].get(f) or []) for d in CODERS.values()]
        js = [1.0 if not (p | q) else len(p & q) / len(p | q) for p, q in ((sets[0], sets[1]), (sets[0], sets[2]), (sets[1], sets[2]))]
        jac.append(sum(js) / 3)
    rel["multi_label"][f] = {"mean_pairwise_jaccard": round(sum(jac) / max(len(jac), 1), 3), "labels": per}
rel["single_label"] = {}
for f in list(CB.SINGLE_FIELDS) + CB.BOOL_FIELDS:
    cast = bool if f in CB.BOOL_FIELDS else (lambda v: v)
    tw = three_way({t: [cast(d[u][f]) for u in tri_inc] for t, d in CODERS.items()})
    rel["single_label"][f] = {"fleiss_kappa": tw["fleiss_kappa"], "mean_pairwise_kappa": tw["mean_pairwise_kappa"],
                              **{"kappa_" + k: v["kappa"] for k, v in tw["pairwise"].items()}, "all_three_agree": tw["all_three_agree"]}
# verification (computed on every item that passed coding and that all three verifiers judged)
VERS = {"A": V1, "B": V2, "C": V3}  # same model families as coders A, B, C
passed = [s_["uid"] for s_ in selection if s_["stage_reached"] in ("included", "excluded_at_verification", "excluded_combined_dissent")]
ver = [u for u in passed if u in V1 and u in V2 and u in V3]
ev_cols = {t: [d[u] for u in ver] for t, d in VERS.items()}
ns_cols = {t: [v == "not_supported" for v in col] for t, col in ev_cols.items()}
ver_excl = sum(1 for s_ in selection if s_["stage_reached"] == "excluded_at_verification")
rel["verification"] = {
    "n_passed_coding": len(passed), "n_judged_by_all_three": len(ver),
    "evidence_type": three_way(ev_cols), "supported_vs_not": three_way(ns_cols),
    "not_supported_by_verifier": {f"V{i + 1}": sum(ns_cols[t]) for i, t in enumerate(VERS)},
    "n_verifier_2_standin": sum(1 for s_ in selection if s_["verifier_2_is_standin"]),
    "n_removed_not_supported": ver_excl, "removed_share": round(ver_excl / max(len(passed), 1), 3)}
# robustness: the earlier single adjudicator (now a fallback only) against coder C on the items A and B disputed
dis = [u for u in tri if A[u]["include"] != B[u]["include"] and u in ADJ]
x, y = [Cc[u]["include"] for u in dis], [ADJ[u]["include"] for u in dis]
old_rule = {u for u in A if u in B and c4.final_inclusion(A[u], B[u], None, ADJ.get(u))[0]}
new_rule = {u for u in A if u in B and c4.final_inclusion(A[u], B[u], Cc.get(u), ADJ.get(u))[0]}
rel["legacy_adjudicator"] = {"n_disputed_by_A_and_B": sum(1 for u in tri if A[u]["include"] != B[u]["include"]), "n_compared": len(dis),
                             "coder_C_included": sum(x), "adjudicator_included": sum(y), "percent_agreement": agree(x, y), "kappa": kappa(x, y),
                             "passed_coding_two_coder_rule": len(old_rule), "passed_coding_three_coder_rule": len(new_rule),
                             "passed_under_both_rules": len(old_rule & new_rule)}
# supplementary decision model: an independent, graded judgement of the same items (does not affect any decision)
jv = [u for u in tri if u in JEV]
if jv:
    pj = [JEV[u]["p_include"] for u in jv]
    nv = [A[u]["include"] + B[u]["include"] + Cc[u]["include"] for u in jv]
    mj = [v >= 2 for v in nv]
    pred = [x >= 0.5 for x in pj]
    fin = {s_["uid"]: s_ for s_ in selection}
    acc = [u for u in jv if fin[u]["stage_reached"] in ("included", "excluded_at_verification", "excluded_combined_dissent")]
    rel_ids = {r["uid"]: r["evidence_type"] for r in rows}
    evu = [u for u in jv if u in rel_ids]
    ns_final = [fin[u]["stage_reached"] == "excluded_at_verification" for u in acc]
    ns_jev = [JEV[u]["ev"] == "not_supported" for u in acc]
    rel["jev"] = {
        "model": JEV_MODEL, "n_items": len(jv), "auc_vs_three_coder_majority": round(float(roc_auc_score(mj, pj)), 3),
        "at_threshold_0.5": {"percent_agreement_with_majority": agree(pred, mj), "kappa_with_majority": kappa(pred, mj),
                             **{"kappa_with_coder_" + t: kappa(pred, [d[u]["include"] for u in jv]) for t, d in CODERS.items()},
                             "jev_include_rate": round(sum(pred) / len(jv), 3)},
        "mean_p_include_by_votes": {str(k_): round(sum(x for x, y in zip(pj, nv) if y == k_) / max(sum(y == k_ for y in nv), 1), 3) for k_ in (3, 2, 1, 0)},
        "evidence_type_vs_final_label": {"n": len(evu), "percent_agreement": agree([JEV[u]["ev"] for u in evu], [rel_ids[u] for u in evu]),
                                         "kappa": kappa([JEV[u]["ev"] for u in evu], [rel_ids[u] for u in evu]),
                                         "jev_says_not_supported": sum(JEV[u]["ev"] == "not_supported" for u in evu)},
        "combined_dissent_rule": {"p_include_below": DISSENT_P, "n_removed": sum(1 for s_ in selection if s_["stage_reached"] == "excluded_combined_dissent")},
        "not_supported_vs_verifier_majority": {"n": len(acc), "percent_agreement": agree(ns_jev, ns_final), "kappa": kappa(ns_jev, ns_final)}}
sel_by_uid = {s["uid"]: s for s in selection}
aud = [u for u in audit_uids if u in A and u in B]
aud_inc = sum(sel_by_uid[u]["stage_reached"] == "included" for u in aud)
n_rej = sum(1 for d in screen.values() if d == "N")
p = aud_inc / max(len(aud), 1)
se = (p * (1 - p) / max(len(aud), 1)) ** 0.5
rel["screening_audit"] = {"n_screened_out": n_rej, "n_audited": len(aud), "n_audited_found_includable": aud_inc,
                          "false_negative_rate": round(p, 4), "ci95": [round(max(0, p - 1.96 * se), 4), round(p + 1.96 * se, 4)],
                          "estimated_missed_items": round(p * n_rej)}
(LOGS / "reliability.json").write_text(json.dumps(rel, indent=2), encoding="utf-8")

# ------------------------------------------------------------ build releases
def words(t):
    return len(re.findall(r"\w+", t or ""))


def _norm(t):
    return re.sub(r"\W+", " ", (t or "").lower()).strip()


def band(v):
    """Coarse engagement band for the public tier (exact scores can help locate a post)."""
    if v is None:
        return None
    for hi, lab in ((0, "0"), (9, "1-9"), (99, "10-99"), (999, "100-999")):
        if v <= hi:
            return lab
    return "1000+"


def overlap_flag(text, para, n=8):
    tw = re.findall(r"\w+", (text or "").lower())
    pw = re.findall(r"\w+", (para or "").lower())
    grams = {" ".join(tw[i:i + n]) for i in range(len(tw) - n + 1)}
    return any(" ".join(pw[i:i + n]) in grams for i in range(len(pw) - n + 1))


public, restricted, linkage, dropped = [], [], [], Counter()
for r in rows:
    it = cands[r["uid"]]
    if r["uid"] in audit_uids and screen.get(r["uid"]) == "N":
        r["retrieval_note"] = "recovered_from_screening_audit"
    if r["minor"]:
        dropped["possible_minor_removed"] += 1
        sel_by_uid[r["uid"]]["stage_reached"] = "removed_possible_minor"
        continue
    item_id = item_pseudo_id(r["uid"])
    year = (it.get("created_at") or "")[:4] or None
    text = scrub((it["title"] + "\n\n" if it.get("title") else "") + it["text"])
    common_fields = {
        "item_id": item_id,
        "platform": it["platform"],
        "item_type": it["item_type"],
        "year": int(year) if year else None,
        "date_precision": it.get("created_precision"),
        "community": it.get("community") if it["platform"] == "reddit" else None,
        "author_id": pseudonym(it["platform"], it.get("author_native")),
        "thread_id": pseudonym(it["platform"], it.get("thread_native_id"), "T"),
        "is_reply": bool(it.get("depth")) if it.get("depth") is not None else None,
        "thread_is_learning_prompt": it.get("thread_is_learning_prompt"),
        "n_words": words(it["text"]) + words(it.get("title")),
        "engagement": it.get("score"),
        "retrieval_sources": it.get("sources"),
        "inclusion_basis": r["inclusion_basis"],
        "n_including_coders": r["n_including_coders"],
        "evidence_type": r["evidence_type"],
        "evidence_type_basis": r["evidence_type_basis"],
        "jev_p_include": JEV.get(r["uid"], {}).get("p_include"),
        "jev_evidence_type": JEV.get(r["uid"], {}).get("ev"),
        "jev_evidence_confidence": JEV.get(r["uid"], {}).get("ev_conf"),
        "coder_confidence": r["confidence"],
        "speaker_role": r["role"],
        "learning_dimensions": r["dims"],
        "learning_dimensions_any": r["dims_any"],
        "content_domains": r["domain"],
        "content_domains_any": r["domain_any"],
        "cultures": r["cultures"],
        "cultures_any": r["cultures_any"],
        "games": r["games"],
        "games_as_written": r["games_raw"],
        "game_features_credited": r["features"],
        "game_features_credited_any": r["features_any"],
        "followup_actions": r["followup"],
        "followup_actions_any": r["followup_any"],
        "transfer_settings": r["transfer"],
        "transfer_settings_any": r["transfer_any"],
        "formal_education_outcome": r["edu"],
        "life_stage_at_play": r["stage"],
        "accuracy_stance": r["accuracy"],
        "valence": r["valence"],
        "framework_themes": r["themes"],
        "framework_themes_any": r["themes_any"],
        "ironic_tone": r["ironic"],
        "pii_flag": r["pii"],
        "paraphrase": r["paraphrase"],
    }
    pub = dict(common_fields)
    pub["engagement_band"] = band(pub.pop("engagement"))
    pub["paraphrase_overlap_flag"] = overlap_flag(text, r["paraphrase"])
    if pub["paraphrase_overlap_flag"]:
        pub["paraphrase"] = None  # too close to the original wording to publish
        dropped["paraphrase_withheld_overlap"] += 1
    public.append(pub)
    res = dict(common_fields)
    res.update({"year_month": (it.get("created_at") or "")[:7] or None, "community": it.get("community"),
                "context_title": scrub(it.get("context_title")) or None, "context_excerpt": scrub(it.get("context_excerpt")) or None,
                "text": text, "evidence_quote": (scrub(r["quote"]) or None) if _norm(scrub(r["quote"])) in _norm(text) else None,
                **{f + "_coders_agree": r[f + "_coders_agree"] for f in CB.SINGLE_FIELDS}})
    res["text_withheld"] = bool(r["pii"])
    if res["text_withheld"]:  # self-identifying details in the text: codes and paraphrase stay, verbatim fields do not
        res["text"] = res["context_excerpt"] = res["evidence_quote"] = None
        dropped["full_text_withheld_pii"] += 1
    restricted.append(res)
    linkage.append({"item_id": item_id, "uid": r["uid"], "platform": it["platform"], "native_id": it["native_id"], "url": it.get("url"),
                    "thread_native_id": it.get("thread_native_id"), "author_native": it.get("author_native"), "created_at": it.get("created_at"),
                    "retrieved_at": it.get("retrieved_at")})

LIST_COLS = [k for k, v in (public[0].items() if public else []) if isinstance(v, list)] + ["retrieval_sources"]


def to_csv(recs, path):
    df = pd.DataFrame(recs)
    for c in df.columns:
        if df[c].map(lambda v: isinstance(v, list)).any():
            df[c] = df[c].map(lambda v: "|".join(v) if isinstance(v, list) else v)
    df.to_csv(path, index=False, encoding="utf-8-sig")
    return df


def write_tier(recs, d, stem):
    with open(d / f"{stem}.jsonl", "w", encoding="utf-8") as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    to_csv(recs, d / f"{stem}.csv")
    pd.DataFrame(recs).to_parquet(d / f"{stem}.parquet", index=False)


stem = f"{NAME}_v{VERSION}"
write_tier(public, PUBLIC, f"{stem}_public")
# full-text tier: the post text and its context come first, so the file opens on what was said
LEAD = ["item_id", "platform", "item_type", "year", "text", "text_withheld", "context_title", "context_excerpt", "evidence_quote", "paraphrase"]
restricted = [{**{k: r[k] for k in LEAD}, **{k: v for k, v in r.items() if k not in LEAD}} for r in restricted]
write_tier(restricted, RESTRICTED, f"{stem}_full")
pd.DataFrame(linkage).to_csv(PRIVATE / f"{stem}_linkage_DO_NOT_SHARE.csv", index=False, encoding="utf-8-sig")

# wide (one-hot) analysis file
wide = []
for r in public:
    w = {k: r[k] for k in ("item_id", "platform", "item_type", "year", "author_id", "thread_id", "is_reply", "thread_is_learning_prompt", "n_words",
                           "engagement_band", "inclusion_basis", "n_including_coders", "evidence_type", "evidence_type_basis", "coder_confidence", "speaker_role", "formal_education_outcome", "life_stage_at_play",
                           "accuracy_stance", "valence", "ironic_tone")}
    for col, f in (("learning_dimensions", "dim"), ("content_domains", "dom"), ("cultures", "cul"), ("game_features_credited", "feat"),
                   ("followup_actions", "act"), ("transfer_settings", "trf"), ("framework_themes", "theme")):
        labels = {"learning_dimensions": CB.DIMS, "content_domains": CB.DOMAIN, "cultures": CB.CULTURES, "game_features_credited": CB.FEATURES,
                  "followup_actions": CB.FOLLOWUP, "transfer_settings": CB.TRANSFER, "framework_themes": CB.THEMES}[col]
        for l in labels:
            if l in ("none_reported", "unspecified"):
                continue
            w[f"{f}_{l}"] = int(l in r[col])
    w["jev_p_include"] = r["jev_p_include"]
    w["n_games"] = len(r["games"])
    w["game_category"] = "|".join(sorted({GAME_CAT.get(NAME2KEY.get(g), "other") for g in r["games"]})) or None
    wide.append(w)
pd.DataFrame(wide).to_csv(PUBLIC / f"{stem}_public_wide.csv", index=False, encoding="utf-8-sig")

# coder-level decisions and selection log (ids pseudonymised)
inc_ids = {r["uid"] for r in rows}
cl = pd.DataFrame(coder_long)
if len(cl):
    cl.insert(0, "item_id", cl["uid"].map(item_pseudo_id))
    cl = cl.drop(columns=["uid"])
    cl.to_csv(PUBLIC / f"{stem}_coder_decisions.csv", index=False, encoding="utf-8-sig")
sl = pd.DataFrame(selection)
sl.insert(0, "item_id", sl["uid"].map(item_pseudo_id))
sl.drop(columns=["uid"]).to_csv(PUBLIC / f"{stem}_selection_log.csv", index=False, encoding="utf-8-sig")

# ------------------------------------------------------------------ summary
stage_counts = Counter(s["stage_reached"] for s in sel_by_uid.values())
summ = {
    "version": VERSION, "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "n_candidates": len(cands), "stage_counts": dict(stage_counts), "n_released_items": len(public), "release_drops": dict(dropped),
    "n_unique_authors": len({r["author_id"] for r in public if r["author_id"]}),
    "n_unique_threads": len({r["thread_id"] for r in public if r["thread_id"]}),
    "by_platform": dict(Counter(r["platform"] for r in public)),
    "by_item_type": dict(Counter(r["platform"] + ":" + r["item_type"] for r in public)),
    "by_year": dict(sorted(Counter(r["year"] for r in public if r["year"]).items())),
    "by_inclusion_basis": dict(Counter(r["inclusion_basis"] for r in public)),
    "jev": ({"n_with_judgement": sum(r["jev_p_include"] is not None for r in public),
             "p_include_ge_0.5": sum((r["jev_p_include"] or 0) >= 0.5 for r in public),
             "p_include_ge_0.8": sum((r["jev_p_include"] or 0) >= 0.8 for r in public),
             "p_include_lt_0.2": sum(r["jev_p_include"] is not None and r["jev_p_include"] < 0.2 for r in public),
             "all_three_coders_and_p_ge_0.5": sum(r["n_including_coders"] == 3 and (r["jev_p_include"] or 0) >= 0.5 for r in public)} if JEV else None),
    "by_n_including_coders": dict(Counter(str(r["n_including_coders"]) for r in public)),
    "evidence_type": dict(Counter(r["evidence_type"] for r in public).most_common()),
    "evidence_type_basis": dict(Counter(r["evidence_type_basis"] for r in public).most_common()),
    "learning_dimensions": dict(Counter(l for r in public for l in r["learning_dimensions"]).most_common()),
    "learning_dimensions_any": dict(Counter(l for r in public for l in r["learning_dimensions_any"]).most_common()),
    "content_domains": dict(Counter(l for r in public for l in r["content_domains"]).most_common()),
    "cultures": dict(Counter(l for r in public for l in r["cultures"]).most_common()),
    "games_top40": dict(Counter(l for r in public for l in r["games"]).most_common(40)),
    "game_features_credited": dict(Counter(l for r in public for l in r["game_features_credited"]).most_common()),
    "followup_actions": dict(Counter(l for r in public for l in r["followup_actions"]).most_common()),
    "transfer_settings": dict(Counter(l for r in public for l in r["transfer_settings"]).most_common()),
    "formal_education_outcome": dict(Counter(r["formal_education_outcome"] for r in public).most_common()),
    "life_stage_at_play": dict(Counter(r["life_stage_at_play"] for r in public).most_common()),
    "accuracy_stance": dict(Counter(r["accuracy_stance"] for r in public).most_common()),
    "valence": dict(Counter(r["valence"] for r in public).most_common()),
    "speaker_role": dict(Counter(r["speaker_role"] for r in public).most_common()),
    "framework_themes": dict(Counter(l for r in public for l in r["framework_themes"]).most_common()),
    "median_words": int(pd.Series([r["n_words"] for r in public]).median()) if public else 0,
    "pii_flagged": sum(r["pii_flag"] for r in public), "ironic": sum(r["ironic_tone"] for r in public),
}
(LOGS / "dataset_summary.json").write_text(json.dumps(summ, indent=2), encoding="utf-8")
print(json.dumps({k: summ[k] for k in ("n_candidates", "stage_counts", "n_released_items", "release_drops", "by_platform", "by_inclusion_basis", "evidence_type", "evidence_type_basis", "learning_dimensions")}, indent=1))
print("inclusion:", json.dumps(rel["inclusion"]))
print("verification:", json.dumps(rel["verification"]))
print("jev:", json.dumps(rel.get("jev")), "|", summ["jev"])
print("legacy adjudicator vs coder C:", rel["legacy_adjudicator"], "| audit:", rel["screening_audit"])
