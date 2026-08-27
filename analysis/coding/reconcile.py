"""Consolida a taxonomia fragmentada (NEW:* -> familias canonicas) e aplica
os veredictos adversariais (drop reject) -> contagens finais defensaveis.

Lê divergences.csv (já tem coluna verdict por linha). Escreve consolidated_counts.md.
Uso: uv run python analysis/coding/reconcile.py
"""
from __future__ import annotations
import csv, collections, os

BASE = os.path.dirname(__file__)
TIER_ORDER = ["A_BORDERLINE","D_GOLD_CLEAR","B_OUTLIER","C_WORKFLOW_AMB","E_NO_GOLD_ACTIVE","F_NO_GOLD_NO_OPP"]

def fam(cls: str, attr: str) -> str:
    c = cls.upper().replace("NEW:","").replace("LACUNA:","")
    # ---- AGENTE failure-mode families ----
    if "CONFLACAO" in c: return "CONFLACAO_REAL_TEMPLATE"
    if ("STATUS_SEM_FILTRO" in c or "FILTRO_TEMPLATE_AUSENTE" in c or "FILTRO_TEMPLATE" in c
        or "CRITERIO_TEMPLATE" in c or "STATUS_POR_CONTAGEM" in c or "STATUS_POR_CONJUNTO" in c
        or "STATUS_POR_AUSENCIA" in c): return "CONFLACAO_REAL_TEMPLATE"
    if "POR_NOME" in c or "ATALHO" in c: return "ATALHO_DE_TIPO_POR_NOME"
    if "CADEIA" in c and "NAO" in c: return "ATALHO_DE_TIPO_POR_NOME"
    if "INVESTIGOU_MAS" in c or "CONCLUIU_ERRAD" in c: return "INVESTIGOU_MAS_CONCLUIU_ERRADO"
    if "RACIONALIZACAO" in c: return "RACIONALIZACAO_DE_ANOMALIA"
    if "RELEVANCIA" in c or ("JUIZO" in c and "RELEV" in c): return "RELEVANCIA_NAO_APLICADA"
    if "INCONSISTENCIA" in c: return "INCONSISTENCIA_INTERNA"
    if "OMISSAO" in c or "DESCARTOU_EVENTO_DO_GOLD" in c: return "OMISSAO_DE_OPORTUNIDADE_VALIDA"
    if "PARTICAO_INCOMPLETA" in c: return "QUANTIFICACAO_ERRADA"
    if "QUANTIFICACAO_ERRADA" in c: return "QUANTIFICACAO_ERRADA"
    if ("QUANTIFICACAO" in c or "TIPO_NAO_AVALIADO" in c or "TIPO_NAO_CONCLUIDO" in c
        or "NAO_FINALIZADA" in c or "NAO_EXERCIDA" in c): return "QUANTIFICACAO_NAO_FINALIZADA"
    if "DETECCAO_DE_TIPO_OMITIDA" in c: return "AUSENCIA_DE_FUNDAMENTACAO"
    if "AUSENCIA_DE_FUNDAMENTACAO" in c or "COBERTURA" in c or "VALIDADE_INCOMPLETA" in c or "NAO_INVESTIGACAO" in c:
        return "AUSENCIA_DE_FUNDAMENTACAO"
    if "JANELA_TEMPORAL" in c or "ROTULAGEM_DE_MES" in c: return "JANELA_TEMPORAL_ERRADA"
    if "JUSTIFICATIVA_DE_TIMING" in c: return "JUSTIFICATIVA_DE_TIMING_INTRA_MES"
    if "JANELA_NAO" in c or "JANELA_SUAVIZACAO" in c: return "JANELA_TEMPORAL_ERRADA"  # moot janela (AGENTE, raras)
    # ---- LACUNA / TIMING methodological-gap buckets (nao sao modos de desvio) ----
    if "DEDUP" in c: return "GAP:DEDUP_CARRINHO"
    if "SUAVIZACAO" in c: return "GAP:SUAVIZACAO_MULTIMES"
    if "TICKET" in c: return "GAP:JANELA/FONTE_TICKET"
    if "STATUS_PEDIDO" in c or "STATUS_DE_PEDIDO" in c or "FILTRO_STATUS_PEDIDO" in c: return "GAP:STATUS_PEDIDO"
    if "TIMEOUT" in c: return "GAP:TIMEOUT_MOOT"
    if ("DADO_VAZIO" in c or "VOLUME_ZERO" in c or "VACUIDADE" in c or "SEM_DADO" in c
        or "PONTO_NO_TEMPO" in c or "RECORTE" in c or "ETAPA_NAO_ALCANCADA" in c or "SNAPSHOT" in c): return "GAP:DADO_VAZIO_MOOT"
    if "FONTE" in c and ("TABELA" in c or "ALTERNATIVA" in c): return "GAP:FONTE_TABELA"
    if "JANELA" in c: return "GAP:JANELA"
    return "OUTRO:" + cls[:36]

def main():
    rows = list(csv.DictReader(open(os.path.join(BASE,"divergences.csv"))))
    kept = [r for r in rows if (r.get("verdict") or "") != "reject"]
    dropped = len(rows) - len(kept)
    # consolidated AGENTE families
    ag = collections.Counter(); ag_m = collections.defaultdict(collections.Counter)
    ag_traces = collections.defaultdict(set)
    gap = collections.Counter()
    matrix = collections.Counter()
    for r in kept:
        f = fam(r["taxonomy_class"], r["attribution"])
        matrix[(r["consequence"], r["attribution"])] += 1
        if r["attribution"] == "AGENTE":
            ag[f] += 1; ag_m[f][r["model"]] += 1; ag_traces[f].add((r["company"],r["model"]))
        else:
            gap[f] += 1
    L = []
    L.append(f"# Contagens consolidadas (pós-verdict, taxonomia canônica)\n")
    L.append(f"Divergências totais: {len(rows)} | dropadas (verdict=reject): {dropped} | mantidas: {len(kept)}\n")
    L.append("## Modos de desvio do AGENTE (consolidados; 1 ocorrência por empresa×modelo×tipo)\n")
    L.append(f"| classe | total | claude | gpt | nº traces |\n|---|--:|--:|--:|--:|")
    for f,n in ag.most_common():
        L.append(f"| {f} | {n} | {ag_m[f]['claude']} | {ag_m[f]['gpt']} | {len(ag_traces[f])} |")
    L.append("\n## Lacunas metodológicas prompt↔job (LACUNA/TIMING — não são falhas do agente)\n")
    L.append(f"| bucket | n |\n|---|--:|")
    for f,n in gap.most_common():
        L.append(f"| {f} | {n} |")
    L.append("\n## Matriz consequência × atribuição (pós-verdict)\n")
    cons=["DECISAO","QUANTIDADE","PROCEDIMENTO"]; attr=["AGENTE","LACUNA_PROMPT_JOB","DADO_TIMING"]
    L.append("| | "+" | ".join(attr)+" | total |\n|"+"---|"*(len(attr)+2))
    for c in cons:
        tot=sum(matrix.get((c,a),0) for a in attr)
        L.append(f"| **{c}** | "+" | ".join(str(matrix.get((c,a),0)) for a in attr)+f" | {tot} |")
    totcol=[sum(matrix.get((c,a),0) for c in cons) for a in attr]
    L.append("| **total** | "+" | ".join(str(x) for x in totcol)+f" | {sum(totcol)} |")
    out="\n".join(L)
    open(os.path.join(BASE,"consolidated_counts.md"),"w").write(out)
    print(out)
    print("\n-> consolidated_counts.md")

if __name__=="__main__":
    main()
