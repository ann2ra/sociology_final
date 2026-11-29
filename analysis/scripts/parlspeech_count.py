# Counts words in machine-translated ParlSpeech V2 speeches, radical right vs other parties.
# Usage: python3 parlspeech_count.py Corp_Bundestag_Germany_Translated.parquet Germany
import pyarrow.parquet as pq, sys, re, collections, time, pickle
fn, country = sys.argv[1], sys.argv[2]
RR = {'Germany':{'AfD'}, 'Denmark':{'DF','FP'}, 'Sweden':{'SD'}, 'Czechia':{'SPR-RSČ','Úsvit'}}[country]
YRS = {'Germany':('2017','2018'),'Denmark':('2014','2018'),'Sweden':('2014','2018'),'Czechia':('2013','2015')}[country]
MIG = re.compile(r'\b(immigra\w*|migra\w*|refugee\w*|asylum\w*|foreigner\w*|islam\w*|muslim\w*)\b')
tok = re.compile(r"[a-z][a-z'\-]+")
t0=time.time()
tb = pq.read_table(fn, columns=['date','party','chair','translated_text'])
cnt={'rr':collections.Counter(),'other':collections.Counter()}
year=collections.defaultdict(lambda:[0,0,0,0]); nd={'rr':0,'other':0}
D=tb.column('date').to_pylist(); P=tb.column('party').to_pylist(); C=tb.column('chair').to_pylist()
T=tb.column('translated_text')
for i in range(len(D)):
    dt,p,ch=D[i],P[i],C[i]
    if ch or not dt or p is None: continue          # skip chair (speaker) remarks and unknown party
    t=T[i].as_py()
    if not t: continue
    g='rr' if p in RR else 'other'; y=dt[:4]; t=t.lower(); k=0 if g=='rr' else 2
    year[y][k]+=1; year[y][k+1]+= 1 if MIG.search(t) else 0   # speeches / speeches mentioning migration
    if YRS[0]<=y<=YRS[1]:
        cnt[g].update(tok.findall(t)); nd[g]+=1
pickle.dump(({g:dict(c.most_common(30000)) for g,c in cnt.items()},dict(year),nd,YRS),open(f'res_{country}.pkl','wb'))
print(country,'secs',round(time.time()-t0,1),nd)
