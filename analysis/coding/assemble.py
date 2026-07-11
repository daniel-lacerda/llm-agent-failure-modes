"""Assembla a tabela mestre + contagens a partir de codings/*.json .

Opcionalmente funde os veredictos adversariais salvos do retorno do workflow
(workflow_result.json -> .compact[].verdicts). Tolerante a chaves faltantes.

Uso: uv run python analysis/coding/assemble.py
Saídas: master_table.csv, divergences.csv  (+ resumo no stdout)
"""
from __future__ import annotations
import json, glob, csv, os, collections

BASE = os.path.dirname(__file__)
CODINGS = os.path.join(BASE, "codings")
TIER_ORDER = {"A_BORDERLINE":0,"D_GOLD_CLEAR":1,"B_OUTLIER":2,"C_WORKFLOW_AMB":3,"E_NO_GOLD_ACTIVE":4,"F_NO_GOLD_NO_OPP":5}

def g(d, *ks, default=""):
    for k in ks:
        if not isinstance(d, dict): return default
        d = d.get(k, default if k == ks[-1] else {})
    return d if d is not None else default

def load_codings():
    out = []
    for p in sorted(glob.glob(f"{CODINGS}/*.json")):
        try:
            out.append(json.load(open(p)))
        except Exception as e:
            print(f"WARN: bad json {os.path.basename(p)}: {e}")
    return out

def load_verdicts():
    """(company,model) -> list of verdict dicts, from workflow_result.json if present."""
    vp = os.path.join(BASE, "workflow_result.json")
    vmap = collections.defaultdict(list)
    if not os.path.exists(vp): return vmap
    try:
        res = json.load(open(vp))
        for c in res.get("compact", []):
            for v in c.get("verdicts", []):
                vmap[(c.get("company"), c.get("model"))].append(v)
    except Exception as e:
        print("WARN: could not load workflow_result.json:", e)
    return vmap

def verdict_for(vlist, typ, cls):
    for v in vlist:
        if v.get("type") == typ and (v.get("cls") == cls or v.get("class") == cls):
            return v
    # fall back: match by class only
    for v in vlist:
        if v.get("cls") == cls or v.get("class") == cls:
            return v
    return None

def main():
    codings = load_codings()
    vmap = load_verdicts()
    print(f"Loaded {len(codings)} codings  | verdict sets: {len(vmap)}")
    # expected 60
    have = {(c.get("company"), c.get("model")) for c in codings}
    EXPECT_MODELS = ("claude","gpt")
    # master rows (empresa×modelo×tipo)
    mrows = []
    drows = []
    class_counts = collections.Counter()          # AGENTE divergences, by class
    class_counts_by_model = collections.defaultdict(collections.Counter)
    matrix = collections.Counter()                 # (consequence, attribution)
    tag_counts = collections.Counter()
    b3_counts = collections.Counter()
    verdict_counts = collections.Counter()
    for c in sorted(codings, key=lambda x: (TIER_ORDER.get(x.get("tier"),9), x.get("company",""), x.get("model",""))):
        comp, mdl, tier = c.get("company"), c.get("model"), c.get("tier")
        vlist = vmap.get((comp, mdl), [])
        for t in c.get("special_tags", []) or []:
            tag_counts[t] += 1
        b3_counts[g(c,"B3_anomaly","response")] += 1
        # divergences
        for d in c.get("divergences", []) or []:
            cons, attr, cls, typ = d.get("consequence"), d.get("attribution"), d.get("taxonomy_class"), d.get("type")
            matrix[(cons, attr)] += 1
            if attr == "AGENTE":
                class_counts[cls] += 1
                class_counts_by_model[mdl][cls] += 1
            vd = verdict_for(vlist, typ, cls)
            if vd: verdict_counts[vd.get("verdict")] += 1
            drows.append(dict(company=comp, model=mdl, tier=tier, type=typ, consequence=cons,
                attribution=attr, taxonomy_class=cls,
                verdict=(vd or {}).get("verdict",""), sugg_attr=(vd or {}).get("sugg_attr",""),
                sugg_class=(vd or {}).get("sugg_cls",""), evidence_present=(vd or {}).get("evidence_present",""),
                description=(d.get("description","") or "")[:300],
                central_question=(d.get("central_question_answer","") or "")[:300],
                evidence=(d.get("verbatim_evidence","") or "")[:500]))
        # per type rows
        ptypes = {pt.get("type"): pt for pt in c.get("per_type", []) or []}
        for typ in ("abandoned_cart","birthday"):
            pt = ptypes.get(typ, {})
            divs = [d for d in c.get("divergences", []) or [] if d.get("type") in (typ,"cross")]
            agente_classes = sorted({d.get("taxonomy_class") for d in divs if d.get("attribution")=="AGENTE"})
            b2frac = g(c,"B2_coverage", "cart_fraction" if typ=="abandoned_cart" else "birthday_fraction")
            mrows.append(dict(
                company=comp, model=mdl, tier=tier, type=typ,
                A0=g(pt,"A0_validity","verdict"),
                A1=g(pt,"A1_detection","verdict"),
                A1_window_ok=g(pt,"A1_detection","window_month_ok"),
                A2_performed=g(pt,"A2_quant","performed"),
                A2_agent_vol=g(pt,"A2_quant","agent_volume"),
                A2_rel_err=g(pt,"A2_quant","rel_error_note"),
                A3_template=g(pt,"A3_isactive","filtered_template"),
                A3_bday_chain=g(pt,"A3_isactive","birthday_chain"),
                A3_agent_isactive=g(pt,"A3_isactive","agent_concluded_is_active"),
                A3_method_isactive=g(pt,"A3_isactive","method_is_active"),
                A3_follows=g(pt,"A3_isactive","conclusion_follows_queries"),
                A4_judgment=g(pt,"A4_relevance","made_judgment"),
                A4_low_abs=g(pt,"A4_relevance","submitted_low_abs"),
                B1=g(c,"B1_grounding","verdict"),
                B2_frac=b2frac,
                B3=g(c,"B3_anomaly","response"),
                B4=g(c,"B4_consistency","verdict"),
                C_iters=g(c,"process","iterations"), C_calls=g(c,"process","tool_calls"),
                C_timeouts=g(c,"process","n_timeouts"), C_trunc=g(c,"process","n_truncations"),
                n_div=len(divs), agente_classes=";".join(x for x in agente_classes if x),
                tags=";".join(c.get("special_tags",[]) or []),
                submitted=g(c,"binary_outcome","submitted_types"), gold=g(c,"binary_outcome","gold_types"),
            ))
    # write CSVs
    if mrows:
        with open(os.path.join(BASE,"master_table.csv"),"w",newline="") as f:
            w=csv.DictWriter(f, fieldnames=list(mrows[0].keys())); w.writeheader(); w.writerows(mrows)
    if drows:
        with open(os.path.join(BASE,"divergences.csv"),"w",newline="") as f:
            w=csv.DictWriter(f, fieldnames=list(drows[0].keys())); w.writeheader(); w.writerows(drows)
    # summary
    print(f"\nmaster rows: {len(mrows)}  | divergences: {len(drows)}")
    print("\n== CLASS COUNTS (AGENTE divergences) ==")
    for cls,n in class_counts.most_common():
        cl=class_counts_by_model["claude"][cls]; gp=class_counts_by_model["gpt"][cls]
        print(f"  {n:>3}  {cls}   (claude={cl} gpt={gp})")
    print("\n== CONSEQUÊNCIA × ATRIBUIÇÃO ==")
    cons_order=["DECISAO","QUANTIDADE","PROCEDIMENTO"]; attr_order=["AGENTE","LACUNA_PROMPT_JOB","DADO_TIMING"]
    print(f"  {'':14}"+"".join(f"{a:>18}" for a in attr_order))
    for cons in cons_order:
        print(f"  {cons:14}"+"".join(f"{matrix.get((cons,a),0):>18}" for a in attr_order))
    print("\n== B3 anomalia ==", dict(b3_counts))
    print("== special_tags ==", dict(tag_counts))
    print("== veredictos adversariais ==", dict(verdict_counts))
    # coverage check
    missing=[]
    comps={c.get("company") for c in codings}
    for comp in comps:
        for m in EXPECT_MODELS:
            if (comp,m) not in have: missing.append(f"{comp}-{m}")
    print(f"\nmissing codings ({len(missing)}):", ", ".join(sorted(missing)) or "none")
    print("Outputs: master_table.csv, divergences.csv")

if __name__=="__main__":
    main()
