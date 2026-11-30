"""Teste de regressão temporal sobre o módulo profissional existente.
Não altera dados nem código original. Fixture sintética separada da base experimental.
"""
import argparse, copy, hashlib, json, sys
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[2]
START='2026-05-01'; END='2026-05-30'; AFTER='2026-06-02'
TZ=ZoneInfo('America/Sao_Paulo')


def load(p):return json.loads(p.read_text(encoding='utf-8'))
def day(a):return datetime.fromisoformat(a['date'].replace('Z','+00:00')).astimezone(TZ).date().isoformat()
def fixture():
    lists=[{'id':str(i),'name':n,'pos':i,'closed':False} for i,n in enumerate(['A Fazer','Em Andamento','Em Teste','Concluído'])]
    member={'id':'temporal-A','fullName':'Teste A','username':'teste_a'}; other={'id':'temporal-B','fullName':'Teste B','username':'teste_b'}
    board={'id':'fixture-temporal','lists':lists,'members':[member,other],'cards':[],'checklists':[],'actions':[]}
    def act(cid,at,kind,**data):
        board['actions'].append({'id':f'fx-{len(board["actions"])+1:03}','type':kind,'date':at,'memberCreator':member,'data':{'card':{'id':cid,'name':cid},**data}})
    def move(card,at,a,b):act(card,at,'updateCard',old={'idList':str(a)},listBefore=lists[a],listAfter=lists[b])
    for card,completed in [('fx-done',True),('fx-open',False)]:
        act(card,'2026-05-28T12:00:00Z','createCard',list=lists[0])
        act(card,'2026-05-28T12:01:00Z','addMemberToCard',idMember=member['id'],member=member)
        act(card,'2026-05-28T12:02:00Z','updateCard',old={'due':None},card={'id':card,'name':card,'due':'2026-05-29T18:00:00Z'})
        act(card,'2026-05-28T12:03:00Z','addChecklistToCard',checklist={'id':card+'-ch','name':'Teste','checkItems':[{'id':card+'-1','state':'incomplete'}]})
        move(card,'2026-05-28T13:00:00Z',0,1);move(card,'2026-05-28T14:00:00Z',1,2)
        if completed:move(card,'2026-05-29T17:00:00Z',2,3)
        board['cards'].append({'id':card,'name':card,'idList':'3' if completed else '2','idMembers':[member['id']],'due':'2026-05-29T18:00:00Z'})
    initial=copy.deepcopy(board); initial_len=len(board['actions']); variants={}
    def capture(name):
        variants[name]=copy.deepcopy(board);board['actions']=copy.deepcopy(initial['actions']);board['cards']=copy.deepcopy(initial['cards'])
    # 00:00 local do dia seguinte; verifica fronteira de fuso e conclusão futura.
    move('fx-open','2026-05-31T03:00:00Z',2,3);board['cards'][1]['idList']='3';capture('entrega_futura')
    move('fx-done','2026-05-31T03:01:00Z',3,2);board['cards'][0]['idList']='2';capture('reabertura_futura')
    act('fx-open','2026-05-31T03:02:00Z','updateCard',old={'due':'2026-05-29T18:00:00Z'},card={'id':'fx-open','name':'fx-open','due':'2026-06-10T18:00:00Z'});board['cards'][1]['due']='2026-06-10T18:00:00Z';capture('prazo_futuro')
    act('fx-open','2026-05-31T03:03:00Z','removeMemberFromCard',idMember=member['id'],member=member);act('fx-open','2026-05-31T03:04:00Z','addMemberToCard',idMember=other['id'],member=other);board['cards'][1]['idMembers']=[other['id']];capture('responsavel_futuro')
    act('fx-open','2026-05-31T03:05:00Z','updateCheckItemStateOnCard',checkItem={'id':'fx-open-1','state':'complete'},checklist={'id':'fx-open-ch'});move('fx-open','2026-05-31T03:06:00Z',2,3);board['cards'][1]['idList']='3';capture('checklist_e_entrega_futuros')
    # Controle de que o último instante do dia de referência é aceito.
    move('fx-open','2026-05-31T02:59:59Z',2,3);board['cards'][1]['idList']='3';boundary=copy.deepcopy(board)
    assert all(len(v['actions'])>initial_len for v in variants.values())
    return initial,variants,boundary

def run(logs,modules):
    sys.path.insert(0,str(modules.resolve()))
    import trello_funcoes_originais as t
    from score_funcoes_originais import calculate_professional_score
    def analyze(board,end=END):
        ev=t.extract_trello_events(board); stages=t.infer_workflow_intermediate_stages(board)
        m=t.aggregate_trello_indicators_by_user(ev,start_date=START,end_date=end,workflow_intermediate_stages=stages)
        scores={u:calculate_professional_score({'userId':u,**v}).to_dict() for u,v in m.items()}
        return ev,m,scores
    def eq(a,b):return {'eventos_ate_corte': [e for e in a[0] if e['date']<=END]==[e for e in b[0] if e['date']<=END], 'indicadores':a[1]==b[1], 'scores':a[2]==b[2]}
    out=[]
    for path in logs:
        full=load(path);cut=copy.deepcopy(full);cut['actions']=[a for a in full['actions'] if day(a)<=END]
        a=analyze(full);b=analyze(cut);checks=eq(a,b)
        out.append({'test':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'actions_full':len(full['actions']),'actions_truncated':len(cut['actions']),'profiles':len(a[1]),'checks':checks,'passed':len(full['actions'])>len(cut['actions']) and bool(a[1]) and all(checks.values())})
    initial,variants,boundary=fixture();a=analyze(initial); m0=a[1]['temporal-A']['professionalMetrics'];d0=m0['deadline'];assert d0['deliveryEligibleCards']==2 and d0['deliveredCards']==1 and d0['overdueOpenCards']==1
    for name,board in variants.items():
        b=analyze(board);checks=eq(a,b);extended=analyze(board,AFTER);control=analyze(initial,AFTER)
        m=extended[1]['temporal-A']['professionalMetrics']; cm=control[1]['temporal-A']['professionalMetrics']
        # Controle positivo: efeito no indicador pertinente quando a janela inclui a ação.
        if name=='entrega_futura':active=m['deadline']['deliveredCards']==2 and cm['deadline']['deliveredCards']==1
        elif name=='reabertura_futura':active=m['quality']['reopenedCards']==1 and cm['quality']['reopenedCards']==0
        elif name=='prazo_futuro':active=m['deadline']['deliveryEligibleCards']==1 and cm['deadline']['deliveryEligibleCards']==2
        elif name=='responsavel_futuro':active=m['deadline']['deliveryEligibleCards']==1 and extended[1]['temporal-B']['professionalMetrics']['deadline']['deliveryEligibleCards']==1
        else:active=m['quality']['completedWithIncompleteChecklist']==1 and m['quality']['completedWithChecklist']==2 and m['deadline']['deliveredCards']==2
        out.append({'test':name,'checks':checks,'positive_control':active,'baseline_score_before':a[2]['temporal-A']['score'],'baseline_score_after':b[2]['temporal-A']['score'],'extended_metrics':m,'passed':all(checks.values()) and active})
    b=analyze(boundary); active=b[1]['temporal-A']['professionalMetrics']['deadline']['deliveredCards']==2
    out.append({'test':'ultimo_segundo_do_dia_local','included':active,'passed':active})
    return {'window':[START,END],'timezone':str(TZ),'modules':{n:hashlib.sha256((modules/n).read_bytes()).hexdigest() for n in ['trello_funcoes_originais.py','score_funcoes_originais.py']},'tests':out,'passed':all(x['passed'] for x in out),'fixture_baseline':a[1]}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--logs',type=Path,nargs='+',required=True);p.add_argument('--modulos',type=Path,default=ROOT/'Gerador');p.add_argument('--saida',type=Path,required=True);a=p.parse_args()
    if a.saida.exists():raise SystemExit('Saída existente; não sobrescrever.')
    out=run(a.logs,a.modulos);a.saida.parent.mkdir(parents=True,exist_ok=True);a.saida.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for row in out['tests']:print(('OK' if row['passed'] else 'FALHOU'),row['test'])
    if not out['passed']:raise SystemExit(1)
if __name__=='__main__':main()
