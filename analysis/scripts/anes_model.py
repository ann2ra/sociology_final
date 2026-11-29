import pandas as pd, numpy as np, statsmodels.api as sm, json
from sklearn.metrics import roc_auc_score
cols=['V242096x','V240108b','V242227','V241393','V241229','V241233','V241294x','V241463','V241458x','V241550','V242341','V241566x','V241440','V241117']
a=pd.read_csv('/mnt/user-data/uploads/FInal_sociology/anes_timeseries_2024_csv_20260519/anes_timeseries_2024_csv_20260519.csv',usecols=lambda c:c in cols,low_memory=False)
a=a.apply(lambda s: pd.to_numeric(s.astype(str).str.strip().str.replace(',','.'),errors='coerce'))
print(a.shape)
d=a[a.V242096x.isin([1,2])&(a.V240108b>0)].copy()
d['trump']=(d.V242096x==2).astype(int)
v=lambda c,lo,hi: d[c].where(d[c].between(lo,hi))
d['imm_level']=v('V242227',1,5)                    # 1 increase a lot .. 5 decrease a lot
d['wall']=v('V241393',1,3).map({1:1.0,3:0.5,2:0.0})
d['distrust_gov']=v('V241229',1,5)                 # 1 always .. 5 never
d['corrupt']=6-v('V241233',1,5)                    # 1 none .. 5 all corrupt
d['econ_worse']=v('V241294x',1,5)                  # 1 much better .. 5 much worse
ed=v('V241463',1,16); d['college']=(ed>=13).astype(float).where(ed.notna())
d['age']=v('V241458x',18,80)
d['female']=(d.V241550==2).astype(float).where(d.V241550.isin([1,2]))
d['rural']=d.V242341.isin([3,4]).astype(float).where(d.V242341.between(1,5))
d['income']=v('V241566x',1,28)
r=d.V241440.copy(); r=r.where(r>=1); r[d.V241440==-1]=5   # -1 = does not attend -> never
d['church']=6-r                                     # 1 never .. 5 every week
d['w']=d.V240108b
X=['imm_level','wall','distrust_gov','corrupt','econ_worse','college','age','female','rural','income','church']
m=d.dropna(subset=X+['w']).copy(); print('N two-party voters',len(d),'complete',len(m),'Trump share w',np.average(m.trump,weights=m.w).round(3))
Xm=sm.add_constant(m[X]); w=m.w/m.w.mean()
res=sm.GLM(m.trump,Xm,family=sm.families.Binomial(),var_weights=w).fit(cov_type='HC1')
print(res.summary2().tables[1][['Coef.','Std.Err.','P>|z|']].round(3)); print('AUC',roc_auc_score(m.trump,res.predict(Xm)))
eff={}
for x in X:
    lo,hi=m[x].quantile([.25,.75])
    if lo==hi: lo,hi=m[x].min(),m[x].max()
    A=Xm.copy();A[x]=lo;B=Xm.copy();B[x]=hi
    eff[x]=(float(np.average(res.predict(B)-res.predict(A),weights=w)),float(lo),float(hi))
for k,vv in sorted(eff.items(),key=lambda kv:-abs(kv[1][0])): print(f'{k:13s} {vv[0]*100:+.1f} pp ({vv[1]}->{vv[2]})')
desc={x:{'trump':float(np.average(m[m.trump==1][x],weights=m[m.trump==1].w)),'harris':float(np.average(m[m.trump==0][x],weights=m[m.trump==0].w))} for x in X}
print(pd.DataFrame(desc).T.round(2))
json.dump({'coef':res.params.to_dict(),'se':res.bse.to_dict(),'p':res.pvalues.to_dict(),'effects':eff,'desc':desc,'n':len(m),'trump_share':float(np.average(m.trump,weights=m.w)),'vars':X,'auc':roc_auc_score(m.trump,res.predict(Xm))},open('/home/claude/analysis/anes_results.json','w'),indent=1)
j=json.load(open('/home/claude/analysis/anes_results.json')); j['means']={x:float(np.average(m[x],weights=m.w)) for x in X}; json.dump(j,open('/home/claude/analysis/anes_results.json','w'),indent=1); print(j['means'])
