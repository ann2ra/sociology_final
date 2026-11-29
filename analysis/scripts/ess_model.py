import pandas as pd, numpy as np, statsmodels.api as sm, json
d=pd.read_csv('/home/claude/essfull/data/raw/ESS11e04_2.csv',low_memory=False)
RR={'AT':('prtvtdat',[3]),'BE':('prtvtebe',[6]),'CH':('prtvthch',[1,15]),'DE':('prtvgde2',[6]),
    'ES':('prtvtges',[3]),'FI':('prtvtffi',[8]),'FR':('prtvtffr',[8,9]),'GB':('prtvtdgb',[7,8]),
    'IT':('prtvteit',[1,4]),'NL':('prtvtinl',[3,13]),'NO':('prtvtcno',[8]),'PT':('prtvtept',[5]),
    'SE':('prtvtese',[8]),'GR':('prtvtegr',[5,6])}
rows=[]
for c,(v,codes) in RR.items():
    s=d[d.cntry==c].copy(); p=s[v]
    s=s[(s.vote==1)&(p<60)].copy()   # voters with a valid party answer (excludes refusal/DK/NA)
    s['rr']=s[v].isin(codes).astype(int); rows.append(s)
e=pd.concat(rows)
def clean(x,mx): x=x.astype(float); return x.where(x<=mx)
e['imm']=(clean(e.imbgeco,10)+clean(e.imueclt,10)+clean(e.imwbcnt,10))/3   # 0 bad .. 10 good
e['imm_neg']=10-e['imm']
e['trust_pol']=(clean(e.trstplt,10)+clean(e.trstprl,10)+clean(e.trstprt,10))/3
e['stfdem']=clean(e.stfdem,10); e['stfeco']=clean(e.stfeco,10)
e['lr']=clean(e.lrscale,10)
e['gay_rights']=clean(e.freehms,5)   # 1 agree strongly .. 5 disagree strongly
e['redistr']=clean(e.gincdif,5)      # 1 agree strongly gov should reduce inequality .. 5 disagree
e['age']=clean(e.agea,110)
e['female']=(e.gndr==2).astype(float).where(e.gndr.isin([1,2]))
e['edu']=clean(e.eisced,7).where(e.eisced>0)  # ISCED 1-7
e['tertiary']=(e.edu>=6).astype(float).where(e.edu.notna())
e['hard_income']=clean(e.hincfel,4)   # 1 living comfortably .. 4 very difficult
e['rural']=e.domicil.isin([4,5]).astype(float).where(e.domicil<=5)
e['relig']=clean(e.rlgdgr,10)
e['native']=(e.brncntr==1).astype(float).where(e.brncntr.isin([1,2]))
e['w']=e.anweight
X=['imm_neg','trust_pol','stfdem','stfeco','lr','gay_rights','redistr','age','female','tertiary','hard_income','rural','relig','native']
m=e.dropna(subset=X+['rr','w']).copy()
print('N voters',len(e),'complete',len(m)); 
summ=m.groupby('cntry').apply(lambda g: pd.Series({'n':len(g),'rr_share_w':np.average(g.rr,weights=g.w)})).round(3); print(summ)
def fit(cols, data):
    Xm=pd.get_dummies(data[cols+['cntry']],columns=['cntry'],drop_first=True,dtype=float)
    Xm=sm.add_constant(Xm)
    w=data.w/data.w.mean()
    r=sm.GLM(data.rr,Xm,family=sm.families.Binomial(),var_weights=w).fit(cov_type='HC1')
    return r,Xm
full,Xf=fit(X,m)
print(full.summary2().tables[1][['Coef.','Std.Err.','P>|z|']].round(3))
# model without left-right self-placement (to see "causes" not identity)
nolr,_=fit([x for x in X if x!='lr'],m)
print(nolr.summary2().tables[1][['Coef.','Std.Err.','P>|z|']].round(3).head(15))
# standardized: change in predicted prob from 25th to 75th percentile of each var (average marginal)
def iqr_effect(res,Xm,var):
    lo,hi=m[var].quantile([.25,.75]); 
    if lo==hi: lo,hi=m[var].min(),m[var].max()
    a=Xm.copy(); a[var]=lo; b=Xm.copy(); b[var]=hi
    w=m.w/m.w.mean()
    return float(np.average(res.predict(b)-res.predict(a),weights=w)),float(lo),float(hi)
eff={v:iqr_effect(nolr,sm.add_constant(pd.get_dummies(m[[x for x in X if x!='lr']+['cntry']],columns=['cntry'],drop_first=True,dtype=float)),v) for v in X if v!='lr'}
for k,v in sorted(eff.items(),key=lambda kv:-abs(kv[1][0])): print(f'{k:12s} {v[0]*100:+.1f} pp  ({v[1]}->{v[2]})')
# AUC
from sklearn.metrics import roc_auc_score
print('AUC full',roc_auc_score(m.rr,full.predict(Xf)),'AUC noLR',roc_auc_score(m.rr,nolr.predict(sm.add_constant(pd.get_dummies(m[[x for x in X if x!='lr']+['cntry']],columns=['cntry'],drop_first=True,dtype=float)))))
out={'coef':full.params.to_dict(),'se':full.bse.to_dict(),'p':full.pvalues.to_dict(),
     'coef_nolr':nolr.params.to_dict(),'p_nolr':nolr.pvalues.to_dict(),'effects_nolr':eff,
     'country_share':summ.to_dict(orient='index'),'n':len(m),'vars':X,
     'means':m[X].mean().to_dict()}
# descriptive gaps RR vs others (weighted means)
desc={}
for v in X:
    desc[v]={'rr':float(np.average(m[m.rr==1][v],weights=m[m.rr==1].w)),'other':float(np.average(m[m.rr==0][v],weights=m[m.rr==0].w))}
out['desc']=desc
json.dump(out,open('/home/claude/analysis/ess_results.json','w'),indent=1,default=float)
print(pd.DataFrame(desc).T.round(2))
