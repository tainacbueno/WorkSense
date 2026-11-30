"""Fixtures sintéticas, sem API; não são bases oficiais."""
import sys, unittest
from decimal import Decimal as D
from pathlib import Path
from analisar_alternativas import C,F,threshold,calibrate,predictions,evaluate

class Tests(unittest.TestCase):
    def rows(self,prefix,names):
        return {f'{prefix}{i:03}':{name:{'reference':'50','comparison':str(50-i%5),'drop':str(i%5)} for name in names} for i in range(1,41)}
    def test_threshold_ties(self):
        self.assertEqual(threshold([D(0)]*38+[D(3),D(3)]),D(3))
        self.assertEqual(threshold([D(-1)]*40),D(0))
        with self.assertRaises(ValueError):threshold([D(1)]*39)
    def test_comm(self):
        t=calibrate('comunicacional',self.rows('CAL',C));self.assertEqual(set(t.values()),{'4'})
        r=self.rows('TST',C);r['TST001']['composto']={'reference':'50','comparison':'45','drop':'5'}
        p=predictions('comunicacional',r,t);self.assertTrue(p['composto']['TST001']['flag']);self.assertFalse(p['sentimento']['TST004']['flag'])
        with self.assertRaises(ValueError):calibrate('comunicacional',r)
    def test_professional_fixed(self):
        r=self.rows('TST',F)
        for n in F:
            for i,d in enumerate(('6.99','7','7.01','0','-7'),1):
                r[f'TST{i:03}'][n]={'reference':'50','comparison':str(D(50)-D(d)),'drop':d}
        p=predictions('profissional',r)
        self.assertEqual(set(p),set(F))
        for n in F:
            self.assertEqual([p[n][f'TST{i:03}']['flag'] for i in range(1,6)],[False,True,True,False,False])
            self.assertTrue(all(x['threshold']=='7' and x['rule']=='>=' for x in p[n].values()))
        labels={'profiles':{f'TST{i:03}':{'group':'ABCD'[(i-1)//10]} for i in range(1,41)}}
        result=evaluate('profissional',p,labels)
        for n in F:self.assertEqual(result[n]['matrix'],{'TP':0,'FN':20,'FP':2,'TN':18})
        labels['profiles'].pop('TST040')
        with self.assertRaises(ValueError):evaluate('profissional',p,labels)
    def test_professional_no_auxiliary_calibration(self):
        with self.assertRaises(ValueError):calibrate('profissional',self.rows('CAL',F))
        with self.assertRaises(ValueError):predictions('profissional',self.rows('TST',F),{n:'7' for n in F})
        with self.assertRaises(ValueError):predictions('comunicacional',self.rows('TST',C))
if __name__=='__main__':
    # Caminho dos módulos reais do projeto; argumento opcional apenas para teste externo.
    sys.path.insert(0,sys.argv.pop(1) if len(sys.argv)>1 else str(Path(__file__).resolve().parents[2]/'Gerador'))
    unittest.main(verbosity=2)
