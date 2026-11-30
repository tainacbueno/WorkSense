"""Sensibilidade complementar TST; mesmas variacoes unifatoriais da DEV.
Limiar principal fixo; nenhuma selecao de parametros. Nao altera arquivos congelados.
Executar na raiz do WorkSense: python -B Gerador/sensibilidade_tst.py
"""
import argparse
import csv
from pathlib import Path
from decimal import Decimal
from contextlib import ExitStack
from unittest.mock import patch
import score_funcoes_originais as s
from calcular_score_comunicacional import calculate
from avaliar_sinalizacoes import load, save, sha, predict, drops
from avaliar_sinalizacoes_v2 import verified_prediction, truth_from_profiles
from preparar_experimento_v2 import verify_freeze, require
from comparar_indicadores_isolados import metrics

ROOT=Path(__file__).resolve().parent.parent
TST=ROOT/'Gerador/teste'
COM=TST/'comunicacional/resultados'
PROF=TST/'profissional/validado'

# Cada alternativa modifica apenas o parametro indicado. Valores principais
# aparecem uma unica vez, tal como na tabela de metodologia.
COMM=[('escala_palavras',2,[1,2,3,4,5,6]),
      ('escala_sentencas',.25,[.15,.25,.35,.45,.55]),
      ('escala_mattr',.08,[.04,.08,.12,.16,.20]),
      ('escala_proporcional',.20,[.10,.15,.20,.25,.30]),
      ('divisor_distancia',3,[2,2.5,3,3.5,4]),
      ('fator_mad',1.4826,[1,1.25,1.4826,1.75,2]),
      ('peso_mattr',.45,[.30,.45,.60])]
PRO=[('peso_prazo',.40,[.20,.30,.40,.50,.60]),
     ('peso_progresso',.25,[0,.15,.25,.35]),
     ('peso_qualidade',.35,[.20,.35,.50]),
     ('limite_atraso_h',48,[12,24,36,48,72,96,144]),
     ('peso_gravidade',.20,[.10,.20,.30,.40]),
     ('peso_retrabalho',.60,[.40,.60,.80])]

def variants(spec):
    return [('principal',None)]+[(k,v) for k,base,values in spec for v in values if v!=base]

def redistribute(weights,key,value):
    return {k:(value if k==key else w*(1-value)/(1-weights[key])) for k,w in weights.items()}

def professional(ind):
    result=[]
    for period,users in ind.items():
        for uid,item in users.items():
            r=s.calculate_professional_score({'userId':uid,**item}).to_dict()
            r['period']=period
            result.append(r)
    drops(result,'profissional')
    return result

def calculate_variant(dim,ind,param,value):
    if param=='principal':
        return calculate(ind,'teste') if dim=='comunicacional' else professional(ind)
    original_weighted=s.weighted_score
    original_pattern=s.baseline_pattern_score
    original_lex=s.baseline_value_pattern_score
    ling_weights={'messageLengthPatternScore':.35,'lexicalDiversityMattrPatternScore':.45,'sentencePatternScore':.20}
    deadline_weights={'deliveryScore':.40,'deadlineOnTimeScore':.40,'deadlineLateSeverityScore':.20}
    quality_weights={'reworkScore':.60,'checklistScore':.40}
    def weighted(components):
        weights=None
        if param=='peso_mattr' and components.keys()==ling_weights.keys():
            weights=redistribute(ling_weights,'lexicalDiversityMattrPatternScore',value)
        elif param=='peso_gravidade' and components.keys()==deadline_weights.keys():
            weights=redistribute(deadline_weights,'deadlineLateSeverityScore',value)
        elif param=='peso_retrabalho' and components.keys()==quality_weights.keys():
            weights=redistribute(quality_weights,'reworkScore',value)
        if weights is not None:
            components={k:(v[0],weights[k]) for k,v in components.items()}
        return original_weighted(components)
    def pattern(x,reference,minimum_scale):
        if param=='escala_palavras' and minimum_scale==2: minimum_scale=value
        elif param=='escala_sentencas' and minimum_scale==.25: minimum_scale=value
        if param not in ('escala_proporcional','divisor_distancia','fator_mad'):
            return original_pattern(x,reference,minimum_scale)
        if x is None or not reference:return None
        center=reference.get('median');mad=reference.get('mad')
        if not isinstance(center,(int,float)):return None
        factor=value if param=='fator_mad' else 1.4826
        ratio=value if param=='escala_proporcional' else .20
        divisor=value if param=='divisor_distancia' else 3.0
        robust=factor*float(mad) if isinstance(mad,(int,float)) else 0.0
        scale=max(robust,minimum_scale,abs(float(center))*ratio)
        return s.clamp((1.0-min(abs(float(x)-float(center))/scale/divisor,1.0))*100.0)
    def lexical(x,baseline_value,minimum_scale):
        if param=='escala_mattr':minimum_scale=value
        if param not in ('escala_proporcional','divisor_distancia'):
            return original_lex(x,baseline_value,minimum_scale)
        if not isinstance(x,(int,float)) or not isinstance(baseline_value,(int,float)):return None
        ratio=value if param=='escala_proporcional' else .20
        divisor=value if param=='divisor_distancia' else 3.0
        scale=max(minimum_scale,abs(float(baseline_value))*ratio)
        return s.clamp((1.0-min(abs(float(x)-float(baseline_value))/scale/divisor,1.0))*100.0)
    with ExitStack() as stack:
        stack.enter_context(patch.object(s,'weighted_score',weighted))
        stack.enter_context(patch.object(s,'baseline_pattern_score',pattern))
        stack.enter_context(patch.object(s,'baseline_value_pattern_score',lexical))
        external={'peso_prazo':'deadlineScore','peso_progresso':'workflowProgressionScore','peso_qualidade':'qualityScore'}
        if param in external:
            stack.enter_context(patch.object(s,'PROFESSIONAL_SCORE_WEIGHTS',redistribute(s.PROFESSIONAL_SCORE_WEIGHTS,external[param],value)))
        if param=='limite_atraso_h':
            stack.enter_context(patch.object(s,'MAX_LATE_HOURS_FOR_SCORE',float(value)))
        return calculate(ind,'teste') if dim=='comunicacional' else professional(ind)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--saida',type=Path,default=TST/'sensibilidade')
    a=p.parse_args()
    require(not a.saida.exists(),'Pasta de saida existente; preservar resultados')
    freeze_path=TST/'congelamento_integrado.json'; freeze=verify_freeze(load(freeze_path))
    labels_path=TST/'rotulos_revelados.json'; labels=load(labels_path)
    official_path=TST/'avaliacao_integrada.json'; official=load(official_path)
    require(official['labels_sha256']==sha(labels_path) and official['freeze_sha256']==labels['freeze_sha256']==sha(freeze_path),'Rotulos/congelamento divergentes')
    hashes=official['prediction_hashes']; require(hashes==labels['prediction_hashes'],'Hashes divergentes')
    truth=truth_from_profiles(labels['profiles'])
    source={};results=[];ranges={}
    for dim,spec,ip,sp,pp in [('comunicacional',COMM,COM/'indicadores_chat.json',COM/'chat_scores.json',COM/'pred_com.json'),('profissional',PRO,PROF/'indicadores_profissional_periodos.json',PROF/'professional_period_scores.json',PROF/'pred_prof.json')]:
        source[dim]={'indicators_sha256':sha(ip),'scores_sha256':sha(sp)}
        if dim=='comunicacional':
            rec=load(COM/'chat_scores_execucao.json')
            require(rec['indicators_sha256']==sha(ip) and rec['scores_sha256']==sha(sp) and rec['freeze_sha256']==sha(freeze_path),'Registro comunicacional divergente')
        else:
            rec=load(PROF/'integridade.json')
            require(rec['files'][ip.name]==sha(ip) and rec['files'][sp.name]==sha(sp) and rec['freeze_sha256']==sha(freeze_path),'Registro profissional divergente')
        orig=verified_prediction(pp,hashes[dim],dim,freeze_path)
        require(load(pp)['source_sha256']==sha(sp),'Scores oficiais divergentes das predicoes')
        ind=load(ip); official_rows=load(sp)
        def keyed(rows):return {(r['userId'],r['period'],r.get('date','')):r for r in rows}
        main_rows=calculate_variant(dim,ind,'principal',None)
        require(keyed(main_rows)==keyed(official_rows),'Configuracao principal nao reproduziu todos os scores/componentes')
        t=freeze['thresholds'][dim]; vr=variants(spec)
        require(len(vr)==(28 if dim=='comunicacional' else 21),'Quantidade de configuracoes inesperada')
        by_profile={uid:[] for uid in orig}
        for param,v in vr:
            rows=main_rows if param=='principal' else calculate_variant(dim,ind,param,v)
            pred=predict(rows,dim,t)
            m=metrics(pred,truth[dim])
            changed=sum(x['flag']!=orig[uid]['flag'] for uid,x in pred.items())
            if param=='principal':require(pred==orig and m['matrix']==official['dimensions'][dim]['matrix'],'Predicoes principais nao reproduzidas')
            for uid,x in pred.items():by_profile[uid].append((Decimal(x['drop']),x['flag']))
            results.append({'dimension':dim,'parameter':param,'value':v,'threshold':t,'rule':freeze['rules'][dim],**m,'changed_flags':changed,'predictions':pred})
            print(f"{dim:14} {param:22} {str(v):7} sens={m['sensitivity']['estimate']:.0%} esp={m['specificity']['estimate']:.0%} mudancas={changed}")
        ranges[dim]={uid:{'group':labels['profiles'][uid]['group'],'principal':orig[uid]['drop'],'min':str(min(d for d,_ in vals)),'max':str(max(d for d,_ in vals)),'changed_configurations':sum(flag!=orig[uid]['flag'] for _,flag in vals)} for uid,vals in by_profile.items()}
    a.saida.mkdir(parents=True,exist_ok=False)
    save(a.saida/'sensibilidade.json',{'analysis':'exploratory_after_label_disclosure','notes':'Mesma grade unifatorial DEV, limiares principais fixos, sem recalibracao por variante e sem selecao retrospectiva. Pesos restantes redistribuidos proporcionalmente. Recalculo a partir dos indicadores nao arredondados como no pipeline oficial.','freeze_sha256':sha(freeze_path),'official_evaluation_sha256':sha(official_path),'labels_sha256':sha(labels_path),'prediction_hashes':hashes,'source_sha256':source,'script_sha256':sha(Path(__file__)),'results':results,'profile_ranges':ranges})
    with (a.saida/'configuracoes.csv').open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,delimiter=';');w.writerow(['dimensao','parametro','valor','limiar','VP','FN','FP','VN','sensibilidade','especificidade','sinalizacoes_alteradas'])
        for r in results:
            m=r['matrix'];w.writerow([r['dimension'],r['parameter'],r['value'],r['threshold'],m['TP'],m['FN'],m['FP'],m['TN'],r['sensitivity']['estimate'],r['specificity']['estimate'],r['changed_flags']])
    with (a.saida/'amplitudes.csv').open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,delimiter=';');w.writerow(['dimensao','perfil','grupo','queda_minima','queda_principal','queda_maxima','configuracoes_com_sinalizacao_alterada'])
        for dim,profiles in ranges.items():
            for uid,r in sorted(profiles.items()):w.writerow([dim,uid,r['group'],r['min'],r['principal'],r['max'],r['changed_configurations']])
    print('SHA256',sha(a.saida/'sensibilidade.json'))

if __name__=='__main__':main()
