import json, re, math, collections, pandas as pd
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS as ESW
PROC = set("""mr mrs ms madam president speaker minister ministers member members honourable hon colleagues colleague ladies gentlemen thank thanks applause laughter sir dear
question questions motion motions proposal proposals amendment amendments bill bills committee debate debates say said says think just like know want wants going make made need needs today year years
also would could should shall will can may might must one two three first second well yes no now way really quite actually course fact point points time times lot let get got put
government parliament party parties chamber house speech speak speaking spoke vote voting report reports matter issue issues case cases thing things area areas part order regard regarding
think believe mean important clear clearly different able given good great new number per cent percent including include includes example especially many much more most less little
ve don didn doesn isn aren won ll re s t m d don't it's we're they're that's i'm let's we've you're there's can't won't i've he's she's applause laughs
gotten okay oh yeah wow""".split())
STOP = set(ESW) | PROC
FRSTOP = set("""au aux avec ce ces dans de des du elle en et eux il ils je la le les leur lui ma mais me même mes moi mon ne nos notre nous on ou par pas pour qu que qui sa se ses son sur ta te tes toi ton tu un une vos votre vous c d j l à m n s t y été être avoir ai as avons avez ont est sont était sera seront fait faire plus moins tout tous toute toutes cette cet ceux celle celles dont où si sans sous entre aussi ainsi afin lors leurs très bien car donc comme chaque ils elles nos nouvelle nouveau nouveaux nouvelles mettre mise mis place permettre permettra notamment ensemble également leur ans an fois peut doit doivent faut sera seront ont aura auront aurons sommes serons ferons mettrons engagement engagements mesure mesures politique politiques proposons propose proposer national nationale nationaux nationales pays france français française françaises
plan programme projet faire""".split())
def lor(a, b, prior_scale=1.0, minc=30):
    """Monroe et al. (2008) weighted log-odds with informative Dirichlet prior. Returns z-scores (positive = distinctive of a)."""
    na, nb = sum(a.values()), sum(b.values())
    allc = collections.Counter(); allc.update(a); allc.update(b); n0 = sum(allc.values())
    out = {}
    for w, c in allc.items():
        if c < minc: continue
        aw = allc[w] / n0 * 1000 * prior_scale; a0 = 1000 * prior_scale
        ya, yb = a.get(w, 0), b.get(w, 0)
        d = math.log((ya + aw) / (na + a0 - ya - aw)) - math.log((yb + aw) / (nb + a0 - yb - aw))
        var = 1 / (ya + aw) + 1 / (yb + aw)
        out[w] = d / math.sqrt(var)
    return out
def clean(c, stop):
    return collections.Counter({w: n for w, n in c.items() if w not in stop and len(w) > 2 and not w.isdigit() and "'" not in w and not w.startswith('-')})
res = {}
# ---------- Europe: translated parliamentary speeches ----------
ps = json.load(open('/mnt/user-data/uploads/FInal_sociology/analysis_outputs/parlspeech_wordcounts.json'))
NAMES = {'Germany': 'AfD', 'Sweden': 'Sweden Democrats', 'Czechia': 'SPR-RSČ / Dawn (Úsvit)', 'Denmark': "Danish People's Party"}
pooled_rr, pooled_ot = collections.Counter(), collections.Counter()
res['europe'] = {}
for c, v in ps.items():
    rr, ot = clean(collections.Counter(v['cnt']['rr']), STOP), clean(collections.Counter(v['cnt']['other']), STOP)
    # normalise each country to equal weight in pooled data
    sr, so = sum(rr.values()), sum(ot.values())
    for w, n in rr.items(): pooled_rr[w] += n / sr * 1e6
    for w, n in ot.items(): pooled_ot[w] += n / so * 1e6
    z = lor(rr, ot, minc=40)
    top = sorted(z.items(), key=lambda x: -x[1])
    yr = {y: {'rr_share': (a[1] / a[0] if a[0] else None), 'other_share': (a[3] / a[2] if a[2] else None), 'rr_n': a[0], 'other_n': a[2]} for y, a in sorted(v['year'].items())}
    res['europe'][c] = {'party': NAMES[c], 'years': v['yrs'], 'n_speeches': v['nd'],
        'rr_words': [(w, round(s, 1), rr[w]) for w, s in top[:40]],
        'other_words': [(w, round(s, 1), ot[w]) for w, s in top[::-1][:40]],
        'migration_by_year': yr}
pooled_rr = collections.Counter({w: int(n) for w, n in pooled_rr.items()}); pooled_ot = collections.Counter({w: int(n) for w, n in pooled_ot.items()})
z = lor(pooled_rr, pooled_ot, minc=200); top = sorted(z.items(), key=lambda x: -x[1])
res['europe_pooled'] = {'rr_words': [(w, round(s, 1), pooled_rr[w]) for w, s in top[:60]], 'other_words': [(w, round(s, 1), pooled_ot[w]) for w, s in top[::-1][:40]]}
# ---------- USA ----------
tokre = re.compile(r"[a-z][a-z'\-]+")
def toks(path):
    t = open(path, encoding='utf-8', errors='ignore').read().lower()
    t = re.sub(r'\[(applause|laughter|laughs\.?|cheers)\]', ' ', t)
    return collections.Counter(tokre.findall(t))
U = '/home/claude/analysis/us/'
groups = {'trump_speeches': ['Trump_2016.txt', 'Trump_2024.txt', 'trump_i_2017.txt', 'trump_i_2025.txt'],
          'dem_speeches': ['biden_2020.txt', 'Kamala_2024.txt'],
          'gop_platform_2024': ['Untitled.txt'], 'gop_platform_2016': ['RP_2016.txt'], 'dem_platform_2024': ['DEM_platform_2024.txt']}
G = {g: sum((toks(U + f) for f in fs), collections.Counter()) for g, fs in groups.items()}
G = {g: clean(c, STOP | {'america', 'american', 'americans'} if False else STOP) for g, c in G.items()}
res['usa'] = {}
for name, a, b, mc in [('speeches', 'trump_speeches', 'dem_speeches', 8), ('platforms_2024', 'gop_platform_2024', 'dem_platform_2024', 8)]:
    z = lor(G[a], G[b], minc=mc); top = sorted(z.items(), key=lambda x: -x[1])
    res['usa'][name] = {'rr_words': [(w, round(s, 1), G[a][w]) for w, s in top[:40]], 'other_words': [(w, round(s, 1), G[b][w]) for w, s in top[::-1][:40]],
                        'n_words': {a: sum(G[a].values()), b: sum(G[b].values())}}
# migration-term rate per 10k words in each US document
MIG = re.compile(r'\b(immigra\w*|migra\w*|illegal aliens?|aliens?|border\w*|deport\w*|asylum\w*|refugee\w*)\b')
rates = {}
for g, fs in groups.items():
    for f in fs:
        t = open(U + f, encoding='utf-8', errors='ignore').read().lower(); n = len(tokre.findall(t))
        rates[f] = {'group': g, 'words': n, 'migration_per_10k': round(len(MIG.findall(t)) / n * 1e4, 1)}
res['usa']['migration_rates'] = rates
# ---------- France: manifestos (French; distinctive words glossed to English later) ----------
fr = pd.read_csv('/home/claude/fm/data/manifestos-cap/manifestos_cap_classified_2017_2024.csv')
fr['rr'] = fr.party.isin(['RN', 'FN', 'REC'])
frt = re.compile(r"[a-zàâçéèêëîïôûùüÿœæ][a-zàâçéèêëîïôûùüÿœæ\-]+")
def frc(s): c = collections.Counter(); [c.update(frt.findall(str(x).lower().replace('’', "'").replace("l'", ' ').replace("d'", ' ').replace("qu'", ' ').replace("n'", ' ').replace("s'", ' ').replace("c'", ' ').replace("j'", ' '))) for x in s]; return clean(c, FRSTOP)
a, b = frc(fr[fr.rr].sentence), frc(fr[~fr.rr].sentence)
z = lor(a, b, minc=15); top = sorted(z.items(), key=lambda x: -x[1])
res['france'] = {'rr_words': [(w, round(s, 1), a[w]) for w, s in top[:50]], 'other_words': [(w, round(s, 1), b[w]) for w, s in top[::-1][:30]]}
# topic shares (CAP) by party group and election
fr['grp'] = fr.party.map(lambda p: 'Radical right (RN/FN, Reconquête)' if p in ('RN', 'FN', 'REC') else ('Radical left (LFI, PCF, LO)' if p in ('LFI', 'PCF', 'LO', 'NUPES', 'FP') else 'Mainstream (PS, LR, Renaissance, Greens…)'))
ts = fr.groupby('grp').policy_cap_predicted.value_counts(normalize=True).rename('share').reset_index()
res['france']['topics'] = ts.to_dict(orient='records')
imm = fr.assign(imm=fr.policy_cap_predicted.eq('Immigration')).groupby(['party', 'year']).imm.mean().reset_index()
res['france']['immigration_share_by_party_year'] = imm.to_dict(orient='records')
json.dump(res, open('/home/claude/analysis/text_results.json', 'w'), ensure_ascii=False, indent=1)
for c, v in res['europe'].items(): print(c, v['n_speeches'], [w for w, _, _ in v['rr_words'][:25]])
print('POOLED RR', [w for w, _, _ in res['europe_pooled']['rr_words'][:40]])
print('POOLED OTHER', [w for w, _, _ in res['europe_pooled']['other_words'][:25]])
for k in ['speeches', 'platforms_2024']: print('US', k, [w for w, _, _ in res['usa'][k]['rr_words'][:30]], '\n   DEM', [w for w, _, _ in res['usa'][k]['other_words'][:20]])
print(res['usa']['migration_rates'])
print('FR RR', [w for w, _, _ in res['france']['rr_words'][:50]]); print('FR other', [w for w, _, _ in res['france']['other_words'][:20]])
print(ts[ts.policy_cap_predicted.isin(['Immigration', 'Law and Crime', 'Defense', 'Macroeconomics', 'Social Welfare', 'Environment', 'Civil Rights'])].round(3).to_string())
