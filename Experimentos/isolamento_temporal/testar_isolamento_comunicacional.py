"""Verificação complementar (não exigida na correção 20): PLN retrospectivo.
Execute no ambiente real do pipeline, sem chamadas à API de geração.
"""
import argparse, hashlib, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
END='2026-05-30'

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--mensagens',type=Path,required=True);p.add_argument('--saida',type=Path,required=True);p.add_argument('--modulos',type=Path,default=ROOT/'Gerador');a=p.parse_args()
    if a.saida.exists():raise SystemExit('Saída existente; não sobrescrever.')
    sys.path.insert(0,str(a.modulos.resolve()))
    from preprocessar_comunicacional import process,validate_messages
    import pln_funcoes_originais as f
    from score_funcoes_originais import calculate_chat_score
    rows=validate_messages(json.loads(a.mensagens.read_text(encoding='utf-8')),'piloto')
    baseline=[r for r in rows if f.get_date(r['createdAt'])<=END]
    assert 0<len(baseline)<len(rows)
    full,identity=process(rows);cut,identity_cut=process(baseline,identity)
    def only_ref(data):
        return {k:{u:[r for r in rr if r.get('date',r.get('endDate',''))<=END] for u,rr in users.items()} for k,users in data.items()}
    full=only_ref(full);cut=only_ref(cut)
    def score(data):
        daily={k:{(u,r['date']):r for u,rr in data[k].items() for r in rr} for k in ['basicLinguistic','sentimentAnalysis','semanticShift']}
        lex={(u,day):r for u,rr in data['lexicalDiversityByPeriod'].items() for r in rr for day in r['dates']}
        return {k:calculate_chat_score({'userId':k[0],**v},{'userId':k[0],**daily['sentimentAnalysis'][k]},{'userId':k[0],**daily['semanticShift'][k]},lex[k]).to_dict() for k,v in daily['basicLinguistic'].items()}
    first,second=score(full),score(cut)
    assert set(first)==set(second) and len(first)==80
    # Semântica é somente diagnóstico; diferenças não equivalem a alteração do score final.
    indicators={k:full[k]==cut[k] for k in full}
    mismatches=[{'userId':k[0],'date':k[1],'full':first[k]['score'],'truncated':second[k]['score']} for k in sorted(first) if first[k]['score']!=second[k]['score']]
    out={'input_sha256':hashlib.sha256(a.mensagens.read_bytes()).hexdigest(),'model_identity':identity,'baseline_messages':len(baseline),'full_messages':len(rows),'baseline_scores':len(first),'indicators_exact':indicators,'final_score_mismatches':mismatches,'passed_exact':all(indicators.values()) and not mismatches,'full_baseline':full,'truncated_baseline':cut}
    a.saida.parent.mkdir(parents=True,exist_ok=True);a.saida.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Indicadores:',indicators,'; scores diferentes:',len(mismatches))
    if not out['passed_exact']:raise SystemExit(1)
if __name__=='__main__':main()
