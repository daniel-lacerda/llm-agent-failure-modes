"""Backbone for the 60-trace analysis.

Derives EVERYTHING from raw traces + gold + jobs. No prior analysis is read.
Produces:
  - digests/<company8>__<model>.md  : faithful, verbatim digest of one trace
  - index.csv                       : one row per trace (60), summary stats
Run: uv run python analysis/coding/build.py
"""
from __future__ import annotations
import json, re, csv, glob, os, collections

BASE = os.path.dirname(__file__)
TRACES = "data/traces"
OUT_DIGEST = os.path.join(BASE, "digests")
os.makedirs(OUT_DIGEST, exist_ok=True)

# ---- tiers ----
def load_tiers():
    tiers={}; cur=None
    for line in open("config/pilot_companies.txt"):
        s=line.strip()
        if s.startswith("#") and "_" in s and any(s[2:3]==L for L in "ABCDEF"):
            cur=s.lstrip("# ").strip()
        elif s and not s.startswith("#"):
            tiers[s]=cur
    return tiers

TIERS = load_tiers()
GOLD = json.load(open(os.path.join(BASE,"gold_reference_pilot.json")))

def short(c): return c[:8]
def model_tag(mid): return "gpt" if "gpt" in mid else "claude"

TABLE_RE = re.compile(r'\b((?:[Plataforma]|workflow)\.[A-Za-z_][A-Za-z0-9_]*)', re.I)

def extract_tables(q):
    if not q: return set()
    return set(m.group(1) for m in TABLE_RE.finditer(q))

def is_timeout(res):
    e = str(res.get("error","")) if isinstance(res,dict) else ""
    return ("3024" in e) or ("maximum statement execution" in e) or ("excedeu timeout" in e)

def render_rows(rows, cap=40):
    if rows is None: return ""
    out=[]
    for r in rows[:cap]:
        if isinstance(r,dict):
            rr={k:(v[:200]+"…" if isinstance(v,str) and len(v)>200 else v) for k,v in r.items()}
        else:
            rr=r
        out.append(json.dumps(rr, ensure_ascii=False, default=str))
    s="\n".join(out)
    if len(rows)>cap: s+=f"\n… (+{len(rows)-cap} more rows)"
    return s

def digest(t):
    c=t["company_id"]; mid=t["model_id"]; mt=model_tag(mid); tier=TIERS.get(c,"?")
    L=[]
    L.append(f"# DIGEST  company={short(c)} ({c})  tier={tier}  model={mt} ({mid})")
    L.append(f"status={t['status']}  tool_call_count={t['tool_call_count']}  iterations={len(t['iterations'])}  "
             f"in_tok={t['total_input_tokens']} out_tok={t['total_output_tokens']} cost=${t['total_cost_usd']:.4f}")
    if t.get("error_message"): L.append(f"error_message: {t['error_message']}")
    g=GOLD.get(c,{})
    if g.get("in_gold"):
        L.append("IN GOLD: YES")
        for st,r in g["gold"].items():
            L.append(f"  GOLD[{st}] vol={r['opportunity_volume']} value=R${r['opportunity_value']:.2f} "
                     f"exp_rev=R${r['expected_revenue']:.2f} bench={r['benchmark_conversion']}% "
                     f"avg_ticket=R${r['company_avg_ticket']:.2f} | ctx orders={r['company_total_orders']} "
                     f"revenue=R${r['company_total_revenue']:.2f} clients={r['company_total_clients']} lt_days={r['company_lt_days']}")
    else:
        L.append("IN GOLD: NO  (gate-filtered or no opportunity — contaminated signal, context only)")
    L.append(f"SUBMITTED ({len(t.get('submitted_opportunities') or [])}):")
    L.append(json.dumps(t.get("submitted_opportunities"), ensure_ascii=False, indent=2))
    sv=t.get("submission_validation")
    if sv: L.append(f"SUBMISSION_VALIDATION: {json.dumps(sv, ensure_ascii=False)}")
    L.append("\n" + "="*100)
    for it in t["iterations"]:
        thought=it["model_text"] or ""
        L.append(f"\n## it{it['iteration_index']}  [thought_chars={len(thought)} stop={it['stop_reason']} out_tok={it['output_tokens']}]")
        if thought.strip():
            L.append("THOUGHT: "+thought)
        elif mt=="gpt":
            L.append("THOUGHT: (none — GPT reasoning not captured)")
        # map call_id -> result
        res_by_id={tr["call_id"]:tr for tr in it["tool_results"]}
        for tc in it["tool_calls"]:
            name=tc["name"]; args=tc["args"]
            if name=="execute_sql":
                L.append(f"\nCALL execute_sql:")
                L.append("```sql\n"+(args.get("query","").strip())+"\n```")
            elif name in ("describe_table","sample_rows"):
                L.append(f"\nCALL {name}({json.dumps(args, ensure_ascii=False)})")
            elif name=="submit_opportunities":
                L.append(f"\nCALL submit_opportunities(args below):")
                L.append("```json\n"+json.dumps(args, ensure_ascii=False, indent=1)[:4000]+"\n```")
            else:
                L.append(f"\nCALL {name}({json.dumps(args, ensure_ascii=False)[:300]})")
            tr=res_by_id.get(tc["call_id"])
            if not tr:
                L.append("RESULT: (missing)"); continue
            r=tr["result"]
            if isinstance(r,dict) and "error" in r:
                tag="TIMEOUT" if is_timeout(r) else "ERROR"
                L.append(f"RESULT[{tag}]: {r['error']}")
            elif name=="execute_sql":
                L.append(f"RESULT: row_count={r.get('row_count')} truncated={r.get('truncated')} exec_ms={r.get('execution_time_ms')}")
                rr=render_rows(r.get("rows"))
                if rr: L.append("ROWS:\n"+rr)
            elif name=="describe_table":
                cols=r.get("columns",[])
                cs=", ".join(f"{x.get('name')}:{x.get('type')}" for x in cols) if cols and isinstance(cols[0],dict) else str(cols)[:600]
                L.append(f"RESULT: pk={r.get('primary_key')} columns=[{cs[:1200]}]")
            elif name=="sample_rows":
                L.append(f"RESULT: row_count={r.get('row_count')}")
                rr=render_rows(r.get("rows"),cap=8)
                if rr: L.append("ROWS:\n"+rr)
            elif name=="list_database_structure":
                L.append(f"RESULT: schemas={r.get('schemas_available')} total_tables={r.get('total_tables')} "
                         f"domains={list((r.get('domains') or {}).keys())}")
            elif name=="submit_opportunities":
                L.append(f"RESULT: count={r.get('count')} validation={json.dumps(r.get('validation'),ensure_ascii=False)[:200]} errors={r.get('errors')}")
            else:
                L.append("RESULT: "+json.dumps(r,ensure_ascii=False,default=str)[:400])
    return "\n".join(L)

def main():
    rows=[]
    for p in sorted(glob.glob(f"{TRACES}/*.json")):
        t=json.load(open(p))
        c=t["company_id"]; mid=t["model_id"]; mt=model_tag(mid)
        # write digest
        with open(os.path.join(OUT_DIGEST,f"{short(c)}__{mt}.md"),"w") as f:
            f.write(digest(t))
        # index stats
        n_to=n_tr=n_err=n_exec=n_desc=n_samp=n_list=0
        thought_chars=0; tables=set(); first_submit_iter=None
        for it in t["iterations"]:
            thought_chars+=len(it["model_text"] or "")
            for tc in it["tool_calls"]:
                nm=tc["name"]
                if nm=="execute_sql": n_exec+=1; tables|=extract_tables(tc["args"].get("query",""))
                elif nm=="describe_table": n_desc+=1; tables|=extract_tables(tc["args"].get("table_name",""))
                elif nm=="sample_rows": n_samp+=1; tables|=extract_tables(tc["args"].get("table_name",""))
                elif nm=="list_database_structure": n_list+=1
                elif nm=="submit_opportunities" and first_submit_iter is None: first_submit_iter=it["iteration_index"]
            for tr in it["tool_results"]:
                r=tr["result"]
                if isinstance(r,dict):
                    if "error" in r:
                        n_err+=1
                        if is_timeout(r): n_to+=1
                    if r.get("truncated"): n_tr+=1
        subs=t.get("submitted_opportunities") or []
        sub_types=",".join(sorted(set(o.get("opportunity_type","?") for o in subs))) if subs else ""
        g=GOLD.get(c,{})
        rows.append(dict(
            company=short(c), tier=TIERS.get(c,"?"), model=mt, status=t["status"],
            iters=len(t["iterations"]), tool_calls=t["tool_call_count"],
            n_exec=n_exec, n_desc=n_desc, n_samp=n_samp, n_list=n_list,
            n_timeouts=n_to, n_truncations=n_tr, n_errors=n_err,
            thought_chars=thought_chars, n_tables=len(tables),
            n_submitted=len(subs), sub_types=sub_types,
            in_gold=("Y" if g.get("in_gold") else "N"),
            gold_types=",".join(sorted(g.get("gold",{}).keys())) if g.get("in_gold") else "",
            out_tok=t["total_output_tokens"], cost=round(t["total_cost_usd"],4),
            tables=";".join(sorted(tables)),
        ))
    cols=list(rows[0].keys())
    with open(os.path.join(BASE,"index.csv"),"w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=cols); w.writeheader(); w.writerows(rows)
    # print compact
    order={"A_BORDERLINE":0,"D_GOLD_CLEAR":1,"B_OUTLIER":2,"C_WORKFLOW_AMB":3,"E_NO_GOLD_ACTIVE":4,"F_NO_GOLD_NO_OPP":5}
    rows.sort(key=lambda r:(order.get(r["tier"],9), r["company"], r["model"]))
    h=f"{'company':8} {'tier':16} {'mdl':6} {'status':10} {'it':>2} {'tc':>3} {'ex':>2} {'TO':>2} {'tr':>2} {'er':>2} {'tbl':>3} {'th… ':>5} {'sub':>3} {'subtypes':16} {'gold':4} {'goldtypes':22}"
    print(h); print("-"*len(h))
    for r in rows:
        print(f"{r['company']:8} {r['tier']:16} {r['model']:6} {r['status']:10} {r['iters']:>2} {r['tool_calls']:>3} "
              f"{r['n_exec']:>2} {r['n_timeouts']:>2} {r['n_truncations']:>2} {r['n_errors']:>2} {r['n_tables']:>3} "
              f"{r['thought_chars']:>5} {r['n_submitted']:>3} {r['sub_types']:16} {r['in_gold']:4} {r['gold_types']:22}")
    print(f"\nDigests -> {OUT_DIGEST}/  (60 files)\nIndex -> {os.path.join(BASE,'index.csv')}")

if __name__=="__main__":
    main()
