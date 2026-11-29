import pandas as pd,numpy as np,statsmodels.api as sm,json
exec(open('/home/claude/analysis/ess_model.py').read().split("X=['imm_neg'")[0])
e['imbgeco_']=clean(e.imbgeco,10); e['imueclt_']=clean(e.imueclt,10); e['imwbcnt_']=clean(e.imwbcnt,10); e['trstplt_']=clean(e.trstplt,10)
Q=['imbgeco_','imueclt_','imwbcnt_','trstplt_','stfdem','redistr','age','female','tertiary','hard_income','rural']
m=e.dropna(subset=Q+['rr','w']).copy()
Xm=sm.add_constant(pd.get_dummies(m[Q+['cntry']],columns=['cntry'],drop_first=False,dtype=float).drop(columns=['cntry_DE']))
r=sm.GLM(m.rr,Xm,family=sm.families.Binomial(),var_weights=m.w/m.w.mean()).fit(cov_type='HC1')
from sklearn.metrics import roc_auc_score
print(r.params.round(3).to_dict()); print('AUC',roc_auc_score(m.rr,r.predict(Xm)),'N',len(m))
# share of RR voters among voters by country (weighted, from model sample) for display
share={c:float(np.average(g.rr,weights=g.w)) for c,g in m.groupby('cntry')}
json.dump({'coef':r.params.to_dict(),'n':len(m),'auc':roc_auc_score(m.rr,r.predict(Xm)),'share':share,'base':'DE'},open('/home/claude/analysis/ess_quiz.json','w'),indent=1)
mu={q:float(np.average(m[q],weights=m.w)) for q in Q}
j=json.load(open('/home/claude/analysis/ess_quiz.json')); j['means']=mu; json.dump(j,open('/home/claude/analysis/ess_quiz.json','w'),indent=1)
print(mu)
