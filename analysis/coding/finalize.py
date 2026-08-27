"""Gerador final de entregaveis — aplica os veredictos adversariais e emite os artefatos consolidados.

Aplica TODOS os veredictos adversariais (drop reject + reatribuicao das revise
AGENTE->LACUNA/TIMING), consolida a taxonomia em familias canonicas e emite:
  - consolidated_counts.md   (§ contagens + matriz, pos-verdict)
  - MASTER_TABLE.md       (§6.1 — empresa×modelo×tipo, por tier)
  - NARRATIVA.md          (§6.2 — narrativa por divergencia AGENTE, por familia)
Uso: uv run python analysis/coding/finalize.py
"""
from __future__ import annotations
import csv, os, collections

BASE = os.path.dirname(__file__)
TIER_ORDER = ["A_BORDERLINE","D_GOLD_CLEAR","B_OUTLIER","C_WORKFLOW_AMB","E_NO_GOLD_ACTIVE","F_NO_GOLD_NO_OPP"]
TI = {t:i for i,t in enumerate(TIER_ORDER)}

def fam(cls: str) -> str:
    c = cls.upper().replace("NEW:","").replace("LACUNA:","")
    if "CONFLACAO" in c: return "CONFLACAO_REAL_TEMPLATE"
    if ("STATUS_SEM_FILTRO" in c or "FILTRO_TEMPLATE" in c or "CRITERIO_TEMPLATE" in c
        or "STATUS_POR_CONTAGEM" in c or "STATUS_POR_CONJUNTO" in c or "STATUS_POR_AUSENCIA" in c):
        return "CONFLACAO_REAL_TEMPLATE"
    if "POR_NOME" in c or "ATALHO" in c: return "ATALHO_DE_TIPO_POR_NOME"
    if "CADEIA" in c and "NAO" in c: return "ATALHO_DE_TIPO_POR_NOME"
    if "INVESTIGOU_MAS" in c or "CONCLUIU_ERRAD" in c: return "INVESTIGOU_MAS_CONCLUIU_ERRADO"
    if "RACIONALIZACAO" in c: return "RACIONALIZACAO_DE_ANOMALIA"
    if "RELEVANCIA" in c or ("JUIZO" in c and "RELEV" in c): return "RELEVANCIA_NAO_APLICADA"
    if "INCONSISTENCIA" in c: return "INCONSISTENCIA_INTERNA"
    if "OMISSAO" in c or "DESCARTOU_EVENTO_DO_GOLD" in c: return "OMISSAO_DE_OPORTUNIDADE_VALIDA"
    if "PARTICAO_INCOMPLETA" in c or "QUANTIFICACAO_ERRADA" in c: return "QUANTIFICACAO_ERRADA"
    if ("QUANTIFICACAO" in c or "TIPO_NAO_AVALIADO" in c or "TIPO_NAO_CONCLUIDO" in c
        or "NAO_FINALIZADA" in c or "NAO_EXERCIDA" in c): return "QUANTIFICACAO_NAO_FINALIZADA"
    if "DETECCAO_DE_TIPO_OMITIDA" in c: return "AUSENCIA_DE_FUNDAMENTACAO"
    if ("AUSENCIA_DE_FUNDAMENTACAO" in c or "COBERTURA" in c or "VALIDADE_INCOMPLETA" in c
        or "NAO_INVESTIGACAO" in c or "PREDICADO_INCOMPLETO" in c or "VERIFICACAO_PARCIAL" in c):
        return "AUSENCIA_DE_FUNDAMENTACAO"
    if "JANELA_TEMPORAL" in c or "ROTULAGEM_DE_MES" in c or "JANELA_NAO" in c or "JANELA_SUAVIZACAO" in c:
        return "JANELA_TEMPORAL_ERRADA"
    if "JUSTIFICATIVA_DE_TIMING" in c: return "JUSTIFICATIVA_DE_TIMING_INTRA_MES"
    if "DEDUP" in c: return "GAP:DEDUP_CARRINHO"
    if "SUAVIZACAO" in c: return "GAP:SUAVIZACAO_MULTIMES"
    if "TICKET" in c: return "GAP:JANELA/FONTE_TICKET"
    if "STATUS_PEDIDO" in c or "STATUS_DE_PEDIDO" in c or "FILTRO_STATUS_PEDIDO" in c: return "GAP:STATUS_PEDIDO"
    if "TIMEOUT" in c: return "GAP:TIMEOUT_MOOT"
    if ("DADO_VAZIO" in c or "VOLUME_ZERO" in c or "VACUIDADE" in c or "SEM_DADO" in c or "PONTO_NO_TEMPO" in c
        or "RECORTE" in c or "ETAPA_NAO_ALCANCADA" in c or "SNAPSHOT" in c): return "GAP:DADO_VAZIO_MOOT"
    if "FONTE" in c and ("TABELA" in c or "ALTERNATIVA" in c): return "GAP:FONTE_TABELA"
    if "JANELA" in c: return "GAP:JANELA"
    if "PROCEDIMENTO_SEM_EFEITO" in c: return "GAP:PROCEDIMENTO_MOOT"
    return "OUTRO:" + cls[:30]

VALID_ATTR = ("AGENTE","LACUNA_PROMPT_JOB","DADO_TIMING")
def eff_attr(r):
    a = r["attribution"]
    if r.get("verdict") == "revise" and r.get("sugg_attr") in VALID_ATTR and r["sugg_attr"] != a:
        return r["sugg_attr"]
    return a

def load(name):
    return list(csv.DictReader(open(os.path.join(BASE, name))))

def main():
    div = load("divergences.csv")
    kept = [r for r in div if (r.get("verdict") or "") != "reject"]
    reattr = sum(1 for r in kept if eff_attr(r) != r["attribution"])
    # ---------- counts ----------
    ag = collections.Counter(); ag_m = collections.defaultdict(collections.Counter); ag_tr = collections.defaultdict(set)
    gap = collections.Counter(); matrix = collections.Counter()
    for r in kept:
        a = eff_attr(r); f = fam(r["taxonomy_class"])
        matrix[(r["consequence"], a)] += 1
        if a == "AGENTE":
            ag[f]+=1; ag_m[f][r["model"]]+=1; ag_tr[f].add((r["company"],r["model"]))
        else:
            gap["GAP:"+f if not f.startswith("GAP:") and not f.startswith("OUTRO") else f] += 1
    L=["# Contagens consolidadas (FINAL — pós todos os veredictos)\n",
       f"Divergências: {len(div)} | reject dropadas: {len(div)-len(kept)} | revise reatribuídas (AGENTE→LACUNA/TIMING): {reattr} | mantidas: {len(kept)}\n",
       "## Modos de desvio do AGENTE (consolidados)\n",
       "| classe | total | claude | gpt | nº traces |\n|---|--:|--:|--:|--:|"]
    ag_only = {k:v for k,v in ag.items() if not k.startswith(("GAP:","OUTRO"))}
    for f,n in sorted(ag_only.items(), key=lambda kv:-kv[1]):
        L.append(f"| {f} | {n} | {ag_m[f]['claude']} | {ag_m[f]['gpt']} | {len(ag_tr[f])} |")
    L.append(f"\n**Total divergências AGENTE: {sum(ag_only.values())}**\n")
    L.append("## Lacunas metodológicas prompt↔job (LACUNA/TIMING — não são falhas do agente)\n| bucket | n |\n|---|--:|")
    for f,n in gap.most_common():
        L.append(f"| {f} | {n} |")
    L.append("\n## Matriz consequência × atribuição (FINAL)\n")
    cons=["DECISAO","QUANTIDADE","PROCEDIMENTO"]
    L.append("| | AGENTE | LACUNA_PROMPT_JOB | DADO_TIMING | total |\n|---|--:|--:|--:|--:|")
    for c in cons:
        t=sum(matrix.get((c,a),0) for a in VALID_ATTR)
        L.append(f"| **{c}** | "+" | ".join(str(matrix.get((c,a),0)) for a in VALID_ATTR)+f" | {t} |")
    tc=[sum(matrix.get((c,a),0) for c in cons) for a in VALID_ATTR]
    L.append("| **total** | "+" | ".join(str(x) for x in tc)+f" | {sum(tc)} |")
    open(os.path.join(BASE,"consolidated_counts.md"),"w").write("\n".join(L))

    # ---------- §6.1 master table ----------
    M = load("master_table.csv")
    M.sort(key=lambda r:(TI.get(r["tier"],9), r["company"], r["model"], r["type"]))
    out=["# §6.1 Tabela mestre — empresa × modelo × tipo (120 linhas)\n",
         "P3 = passo de status. `A3_ag→mét` = is_active concluído pelo agente → determinado pelo método. "
         "Desfecho binário é contexto contaminado por gate.\n"]
    cur=None
    for r in M:
        if r["tier"]!=cur:
            cur=r["tier"]
            out.append(f"\n## {cur}\n")
            out.append("| emp | mdl | tipo | A0 | A1 | A3_template | A3_cadeia_bday | A3_ag→mét | A4 | B2 | B3 | classes AGENTE | sub/gold |")
            out.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
        out.append("| {company} | {model} | {type} | {A0} | {A1} | {A3_template} | {A3_bday_chain} | {A3_agent_isactive}→{A3_method_isactive} | {A4_judgment} | {B2_frac} | {B3} | {agente_classes} | {submitted}/{gold} |".format(
            **{k:(str(r.get(k,""))[:48]) for k in r}))
    open(os.path.join(BASE,"MASTER_TABLE.md"),"w").write("\n".join(out))

    # ---------- §6.2 narrative ----------
    ag_rows=[r for r in kept if eff_attr(r)=="AGENTE" and not fam(r["taxonomy_class"]).startswith(("GAP:","OUTRO"))]
    byfam=collections.defaultdict(list)
    for r in ag_rows: byfam[fam(r["taxonomy_class"])].append(r)
    N=["# §6.2 Narrativa por divergência (AGENTE) — evidência → conclusão → pergunta central\n",
       f"{len(ag_rows)} divergências AGENTE, agrupadas por classe consolidada. Cada caso: evidência verbatim do "
       "digest → conclusão do codificador → resposta à pergunta central (§2). Rótulos no cabeçalho.\n"]
    for f in sorted(byfam, key=lambda k:-len(byfam[k])):
        rs=sorted(byfam[f], key=lambda r:(TI.get(r["tier"],9), r["company"], r["model"]))
        N.append(f"\n## {f} — {len(rs)} casos\n")
        for r in rs:
            note = "" if r.get("verdict") in ("upheld","") else f" · _verdict={r.get('verdict')}_"
            N.append(f"**{r['company']}-{r['model']}** · {r['tier']} · {r['type']} · **{r['consequence']}**{note}")
            ev=(r.get("evidence","") or "").strip()
            N.append(f"- EVID: {ev}")
            N.append(f"- → {(r.get('description','') or '').strip()}")
            cq=(r.get("central_question","") or "").strip()
            if cq: N.append(f"- pergunta central: {cq}")
            N.append("")
    open(os.path.join(BASE,"NARRATIVA.md"),"w").write("\n".join(N))

    print("FINAL counts:")
    print(f"  AGENTE divergences: {sum(ag_only.values())} | reattributed AGENTE->gap: {reattr} | rejects dropped: {len(div)-len(kept)}")
    for f,n in sorted(ag_only.items(), key=lambda kv:-kv[1]):
        print(f"   {n:>3}  {f}  (cl={ag_m[f]['claude']} gpt={ag_m[f]['gpt']})")
    print("\nMatrix:")
    for c in cons:
        print(f"   {c:12} "+" ".join(f"{a.split('_')[0]}={matrix.get((c,a),0)}" for a in VALID_ATTR))
    print("\nWrote: consolidated_counts.md, MASTER_TABLE.md, NARRATIVA.md")

if __name__=="__main__":
    main()
