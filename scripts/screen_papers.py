import json
import pathlib
import re
from collections import Counter

BASE = pathlib.Path(__file__).resolve().parent.parent
DATA = BASE / "data"

TOP_JOURNALS = {
    "international journal of production economics": 10,
    "international journal of production research": 10,
    "transportation research part e logistics and transportation review": 10,
    "european journal of operational research": 10,
    "journal of operations management": 10,
    "journal of business research": 9,
    "decision support systems": 9,
    "expert systems with applications": 9,
    "computers & industrial engineering": 8,
    "annals of operations research": 9,
    "omega": 9,
    "iise transactions": 9,
    "ieee transactions on engineering management": 8,
    "technological forecasting and social change": 8,
    "journal of cleaner production": 8,
    "the international journal of logistics management": 8,
    "international journal of physical distribution & logistics management": 8,
    "international journal of operations & production management": 9,
    "production planning & control": 8,
    "decision sciences": 9,
    "supply chain management an international journal": 8,
    "engineering applications of artificial intelligence": 8,
    "future generation computer systems": 7,
    "international journal of disaster risk reduction": 7,
    "finance research letters": 7,
    "pacific-basin finance journal": 7,
    "operational research": 7,
    "supply chain analytics": 6,
    "logistics": 5,
    "ieee access": 5,
    "ieee robotics and automation letters": 8,
    "global journal of flexible systems management": 6,
    "benchmarking an international journal": 6,
    "information technology and people": 7,
    "operations management research": 7,
    "journal of enterprise information management": 6,
    "international journal of fuzzy systems": 6,
    "service oriented computing and applications": 6,
    "the review of socionetwork strategies": 5,
}

# Exclude clearly off-topic / non-SCM-resilience domains or low-rigor mega-predatory titles
EXCLUDE_TITLE_SUBSTRINGS = [
    "large language model supply chain",  # LLM software supply chain, not physical/business SCM
    "software supply chain",
    "open-source software",
    "cyber-physical",  # keep only if clearly supply chain; check carefully later
    "potato supply chain",
    "erratum",
    "corrigendum",
    "editorial",
    "retracted",
    "book review",
    "commentary",
]

EXCLUDE_JOURNAL_SUBSTRINGS = [
    "journal of science and technology research archive",
    "international journal of management & entrepreneurship research",
    "the american journal of engineering and technology",
    "world journal of advanced research",
    "open access research journal",
    "international journal of scientific",
    "journal of computing innovations",
    "journal of computer science and electrical engineering",
    "business & social sciences",
    "ifac-papersonline",  # conference proceedings series
    "procedia",
]


def reconstruct_abstract(inv_idx: dict | None) -> str:
    if not inv_idx or not isinstance(inv_idx, dict):
        return ""
    pos_words = []
    for word, positions in inv_idx.items():
        for p in positions:
            pos_words.append((p, word))
    if not pos_words:
        return ""
    pos_words.sort(key=lambda x: x[0])
    return " ".join(w for _, w in pos_words)


def norm_title(t: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (t or "").lower()).strip()


def norm_doi(d: str | None) -> str:
    if not d:
        return ""
    return d.lower().replace("https://doi.org/", "").replace("http://doi.org/", "").strip()


def classify_theme(title: str, abstract: str, keywords_str: str) -> str:
    text = f"{title} {keywords_str} {abstract}".lower()
    t_lower = title.lower()

    # T6: Generative AI, LLM, Multi-Agent LLM
    if any(k in t_lower for k in ["large language model", "generative ai", "chatgpt", "llm", "generative large language"]):
        return "T6"
    if any(k in text for k in ["large language model", "generative ai", "generative artificial intelligence", "chatgpt"]) and (
        "supply chain" in text
    ):
        return "T6"

    # T3: Graph Neural Networks & Ripple / Cascading Network Risk
    if any(k in t_lower for k in ["graph neural", "graph convolutional", "gnn", "knowledge graph", "ripple effect"]):
        return "T3"
    if any(k in text for k in ["graph neural network", "graph attention", "graph convolutional", "cascading failure", "ripple effect"]) and any(
        k in text for k in ["neural", "machine learning", "network", "bayesian", "agent-based", "digital", "graph"]
    ):
        return "T3"

    # T4: Digital Twin & Simulation-Optimization
    if "digital twin" in t_lower or "digital supply chain twin" in t_lower:
        return "T4"
    if "digital twin" in text and any(k in text for k in ["resilience", "disruption", "recovery", "viability"]):
        return "T4"

    # T5: Reinforcement Learning, Multi-Agent RL & Intelligent Dynamic Optimization
    if any(k in t_lower for k in ["reinforcement learning", "multi-agent", "routing", "transshipment", "inventory optimization", "rolling horizon", "order allocation", "robust optimization"]):
        return "T5"
    if any(k in text for k in ["reinforcement learning", "q-learning", "multi-agent reinforcement", "deep reinforcement"]):
        return "T5"

    # T2: Machine Learning / Deep Learning / XAI Prediction & Risk Assessment
    if any(k in t_lower for k in ["machine learning", "deep learning", "predictive analytics", "explainable artificial intelligence", "neural network", "bayesian network", "predict", "prediction", "disruption detection"]):
        if "big data" not in t_lower or "predictive" in t_lower or "machine learning" in t_lower:
            return "T2"
    if any(k in text for k in ["random forest", "xgboost", "support vector", "lstm", "neural network", "shap", "explainable ai", "gradient boosting", "machine learning"]) and not any(
        k in text for k in ["structural equation", "pls-sem", "survey of"]
    ):
        return "T2"

    # T1: Big Data Analytics / AI Capability & Empirical Resilience Mechanisms
    return "T1"


def main():
    raw_records = []
    per_query = {}
    for q in sorted(DATA.glob("raw_q*.json")):
        d = json.load(open(q, encoding="utf-8-sig"))
        res = d.get("results", [])
        per_query[q.name] = len(res)
        for r in res:
            r["_source_query"] = q.name
            raw_records.append(r)

    raw_total = len(raw_records)

    # Deduplicate by DOI and normalized title
    seen_dois = set()
    seen_titles = set()
    dedup = []
    dups_removed = 0
    for r in raw_records:
        doi = norm_doi(r.get("doi"))
        nt = norm_title(r.get("display_name"))
        if (doi and doi in seen_dois) or (nt and nt in seen_titles):
            dups_removed += 1
            continue
        if doi:
            seen_dois.add(doi)
        if nt:
            seen_titles.add(nt)
        dedup.append(r)

    records_screened = len(dedup)
    excl_missing = 0
    excl_venue_quality = 0
    excl_off_topic = 0
    eligible = []

    for r in dedup:
        title = r.get("display_name") or ""
        year = r.get("publication_year") or 0
        doi = norm_doi(r.get("doi"))
        loc = r.get("primary_location") or {}
        src = (loc.get("source") or {}).get("display_name") or ""
        ab = reconstruct_abstract(r.get("abstract_inverted_index"))
        kws = [k.get("display_name", "") for k in (r.get("keywords") or []) if k.get("display_name")]
        kw_str = "; ".join(kws)

        if not doi or not src or len(ab.split()) < 45 or year < 2016 or year > 2026:
            excl_missing += 1
            continue

        src_l = src.lower().strip()
        title_l = title.lower()
        ab_l = ab.lower()

        if any(bad in src_l for bad in EXCLUDE_JOURNAL_SUBSTRINGS) or any(bad in title_l for bad in ["erratum", "corrigendum", "editorial", "retracted"]):
            excl_venue_quality += 1
            continue

        # Relevance check: must clearly relate to supply chain AND (resilience/disruption/risk/viability) AND (AI/ML/BD/DT/GNN/RL/LLM/analytics)
        has_sc = ("supply chain" in title_l or "supply chain" in ab_l or "supply network" in title_l or "logistics" in title_l)
        has_res = any(w in (title_l + " " + ab_l) for w in ["resilien", "disrupt", "ripple effect", "risk", "viabilit", "recover", "robust"])
        bad_title = any(b in title_l for b in [
            "large language model supply chain",
            "software supply chain",
            "potato supply chain",
            "human rights",
            "bullwhip effect",
        ])
        has_ai = any(w in (title_l + " " + ab_l + " " + kw_str.lower()) for w in [
            "big data", "analytics", "artificial intelligence", "machine learning", "deep learning",
            "neural network", "graph neural", "graph convolution", "digital twin", "reinforcement learning",
            "large language model", "generative ai", "llm", "multi-agent", "bayesian network",
            "knowledge graph", "data-driven", "predictive model"
        ])

        if not (has_sc and has_res and has_ai) or bad_title:
            excl_off_topic += 1
            continue

        j_score = 0
        for j_name, sc in TOP_JOURNALS.items():
            if j_name == src_l or j_name in src_l:
                j_score = max(j_score, sc)
        if j_score == 0:
            j_score = 4  # peer-reviewed other journal

        cites = r.get("cited_by_count") or 0
        age = max(1, 2026 - year + 1)
        cpy = cites / age

        theme_id = classify_theme(title, ab, kw_str)
        # Boost slightly for T3/T5/T6 so frontier technical tracks are well represented alongside T1/T2/T4
        theme_bonus = {"T1": 0, "T2": 2, "T3": 5, "T4": 3, "T5": 5, "T6": 7}[theme_id]
        # Give balanced weight to foundational classics (2016-2020) and recent frontier (2024-2026)
        if year <= 2020:
            era_bonus = 6 if cites >= 90 else 2
        elif year >= 2024:
            era_bonus = 6 if j_score >= 7 else 2
        else:
            era_bonus = 3
        composite = j_score * 3.0 + min(cpy, 120) * 0.22 + min(cites, 1500) * 0.015 + theme_bonus + era_bonus

        authors_list = []
        for a in (r.get("authorships") or []):
            au = (a.get("author") or {}).get("display_name")
            if au:
                authors_list.append(au)

        eligible.append({
            "openalex_id": r.get("id"),
            "doi": f"https://doi.org/{doi}",
            "doi_raw": doi,
            "title": title,
            "year": year,
            "cited_by_count": cites,
            "journal": src,
            "journal_tier_score": j_score,
            "authors": authors_list,
            "abstract": ab,
            "keywords": kws,
            "topics": [t.get("display_name") for t in (r.get("topics") or [])[:5] if t.get("display_name")],
            "referenced_works": r.get("referenced_works") or [],
            "biblio": r.get("biblio") or {},
            "theme_auto": theme_id,
            "score": round(composite, 2),
            "source_query": r.get("_source_query"),
        })

    # Stratified selection across T1-T6 and 3 time eras (2016-2020, 2021-2023, 2024-2026) summing to 50
    quotas = {"T1": 10, "T2": 10, "T3": 8, "T4": 8, "T5": 7, "T6": 7}
    era_mins = {
        "T1": {"early": 3, "mid": 4, "recent": 3},
        "T2": {"early": 1, "mid": 4, "recent": 5},
        "T3": {"early": 2, "mid": 3, "recent": 3},
        "T4": {"early": 1, "mid": 3, "recent": 4},
        "T5": {"early": 1, "mid": 2, "recent": 4},
        "T6": {"early": 0, "mid": 0, "recent": 7},
    }
    by_theme = {k: [] for k in quotas}
    for e in sorted(eligible, key=lambda x: x["score"], reverse=True):
        by_theme[e["theme_auto"]].append(e)

    def era_of(y: int) -> str:
        if y <= 2020:
            return "early"
        elif y <= 2023:
            return "mid"
        return "recent"

    selected = []
    selected_ids = set()
    for t, q in quotas.items():
        theme_chosen = []
        for era_key in ["early", "mid", "recent"]:
            need = era_mins[t][era_key]
            for item in by_theme[t]:
                if len([x for x in theme_chosen if era_of(x["year"]) == era_key]) >= need:
                    break
                if era_of(item["year"]) == era_key and item["doi_raw"] not in selected_ids:
                    theme_chosen.append(item)
                    selected_ids.add(item["doi_raw"])
        for item in by_theme[t]:
            if len(theme_chosen) >= q:
                break
            if item["doi_raw"] not in selected_ids:
                theme_chosen.append(item)
                selected_ids.add(item["doi_raw"])
        selected.extend(theme_chosen)

    # Top up if any theme had fewer than quota
    if len(selected) < 50:
        for item in sorted(eligible, key=lambda x: x["score"], reverse=True):
            if item["doi_raw"] not in selected_ids:
                selected.append(item)
                selected_ids.add(item["doi_raw"])
            if len(selected) == 50:
                break

    # Sort chronologically ascending, then citations descending
    selected.sort(key=lambda x: (x["year"], -x["cited_by_count"]))
    for idx, item in enumerate(selected, 1):
        item["id"] = f"S{idx:02d}"

    prisma = {
        "per_query_counts": per_query,
        "raw_total": raw_total,
        "duplicates_removed": dups_removed,
        "records_screened": records_screened,
        "excluded_missing_metadata_or_abstract": excl_missing,
        "excluded_non_target_venue_or_type": excl_venue_quality,
        "excluded_off_topic": excl_off_topic,
        "eligible_pool": len(eligible),
        "eligible_by_theme": {k: len(v) for k, v in by_theme.items()},
        "final_included": len(selected),
        "selected_by_theme": dict(Counter(x["theme_auto"] for x in selected)),
        "selected_by_year": dict(sorted(Counter(x["year"] for x in selected).items())),
    }

    (DATA / "prisma_stats.json").write_text(json.dumps(prisma, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "papers_50_raw.json").write_text(json.dumps(selected, ensure_ascii=False, indent=2), encoding="utf-8")

    # Save readable text file of all 50 papers + abstracts for verification & coding
    lines = []
    for p in selected:
        first_au = p["authors"][0] if p["authors"] else "Unknown"
        lines.append(
            f"[{p['id']}] ({p['year']}, cites={p['cited_by_count']}, {p['theme_auto']}) {first_au} | {p['journal']}\n"
            f"Title: {p['title']}\n"
            f"DOI: {p['doi']}\n"
            f"Keywords: {', '.join(p['keywords'])}\n"
            f"Abstract: {p['abstract']}\n"
            + "-" * 80
        )
    (DATA / "papers_50_abstracts.txt").write_text("\n".join(lines), encoding="utf-8")

    print(json.dumps(prisma, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
