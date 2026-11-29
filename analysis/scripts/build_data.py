import json
r=json.load(open('text_results.json')); ess=json.load(open('ess_results.json')); essq=json.load(open('ess_quiz.json')); an=json.load(open('anes_results.json'))
EX=set("""afd merkel ewf according democrats reservation reservations fven stefan favour dawn karel fiedler tomio okamura marek havel radim olga hnykov svit eru tina dner lank hol fiala adam seminar heard black
ask come does relation blah whoa look rapporteur simply person rgensen grimh lahn zenia interpellation questioner asked vice-president deputies procedure clav petr jan miroslav kalousek stanjura prague stockholm greenland draft pleased
clinton hillary tonight everybody doing seen gave happen called soon single place republican republicans vice audience booo usa donald kamala trump evening words taught consider chapter offer base commit commitment ensure policies policy biden democrats administration signed office act making big certain resolution senate""".split())
def pick(lst,n=28): return [[w,s] for w,s,_ in lst if w not in EX][:n]
FR={'immigration':'immigration','étrangers':'foreigners','nations':'nations','souhaite':'wish','civilisation':'civilisation','excellence':'excellence','transmission':'transmission','familles':'families','patrimoine':'heritage','état':'the state','bruxelles':'Brussels','idéologie':'ideology','euros':'euros','déloyale':'unfair competition','achat':'purchasing power','préserver':'preserve','peuple':'the people','supprimer':'abolish','nucléaire':'nuclear','délinquants':'offenders','identité':'identity','migratoire':'migratory','mettrai':'I will put in place','assimilation':'assimilation','prospérité':'prosperity','veux':'I want','compatriotes':'compatriots','refaire':'remake','revaloriser':'raise pensions','nation':'nation','campagnes':'countryside','clandestins':'illegal migrants','milliards':'billions','référendum':'referendum','modèle':'model','réserver':'reserve for nationals','islamistes':'Islamists','étranger':'foreign','criminels':'criminals','déclassement':'decline','menace':'threat','fraude':'fraud','histoire':'history','rétablir':'restore',
'écologique':'ecological','droits':'rights','travail':'work','transition':'transition','climatique':'climate','publics':'public services','développement':'development','égalité':'equality','république':'republic','garantir':'guarantee','voulons':'we want','formation':'training','autonomie':'autonomy','femmes':'women','travailleurs':'workers','climat':'climate','droit':'right','citoyens':'citizens','biodiversité':'biodiversity','construire':'build','services':'services','sociaux':'social','territoires':'territories','eau':'water','progrès':'progress'}
fr_rr=[[FR[w],s] for w,s,_ in r['france']['rr_words'] if w in FR][:30]
fr_ot=[[FR[w],s] for w,s,_ in r['france']['other_words'] if w in FR][:24]
words={
 'DE':{'label':'Germany','rr':'AfD','ot':'other Bundestag parties','src':'Bundestag speeches 2017–2018, machine-translated','n':r['europe']['Germany']['n_speeches'],'rrw':pick(r['europe']['Germany']['rr_words']),'otw':pick(r['europe']['Germany']['other_words'])},
 'SE':{'label':'Sweden','rr':'Sweden Democrats','ot':'other Riksdag parties','src':'Riksdag speeches 2014–2018, machine-translated','n':r['europe']['Sweden']['n_speeches'],'rrw':pick(r['europe']['Sweden']['rr_words']),'otw':pick(r['europe']['Sweden']['other_words'])},
 'DK':{'label':'Denmark','rr':"Danish People's Party",'ot':'other Folketing parties','src':'Folketing speeches 2014–2018, machine-translated','n':r['europe']['Denmark']['n_speeches'],'rrw':pick(r['europe']['Denmark']['rr_words']),'otw':pick(r['europe']['Denmark']['other_words'])},
 'CZ':{'label':'Czechia','rr':'Dawn (Úsvit) & SPR-RSČ','ot':'other parties','src':'Chamber of Deputies speeches 2013–2015, machine-translated','n':r['europe']['Czechia']['n_speeches'],'rrw':pick(r['europe']['Czechia']['rr_words']),'otw':pick(r['europe']['Czechia']['other_words'])},
 'FR':{'label':'France','rr':'RN / FN & Reconquête','ot':'all other parties','src':'Election manifestos 2017–2024 (French, glossed in English)','n':None,'rrw':fr_rr,'otw':fr_ot},
 'US':{'label':'USA · speeches','rr':'Trump','ot':'Biden 2020, Harris 2024','src':'Convention acceptance speeches (2016, 2024) and inaugural addresses (2017, 2025) vs Democratic acceptance speeches','n':None,'rrw':pick(r['usa']['speeches']['rr_words']),'otw':pick(r['usa']['speeches']['other_words'])},
 'USP':{'label':'USA · platforms','rr':'GOP platform 2024','ot':'Democratic platform 2024','src':'2024 party platforms','n':None,'rrw':pick(r['usa']['platforms_2024']['rr_words']),'otw':pick(r['usa']['platforms_2024']['other_words'])},
}
mig={c:{y:[a['rr_share'],a['other_share']] for y,a in r['europe'][c]['migration_by_year'].items() if '2005'<=y<='2018'} for c in ['Denmark','Sweden','Germany']}
ches={'years':[1999,2002,2006,2010,2014,2019,2024],'avg':[6.6,5.6,5.9,7.1,9.1,12.4,19.6],
 'rows':{'Austria':[26.9,10.0,15.1,28.2,24.0,16.2,28.8],'France':[17.3,11.1,12.3,5.9,13.8,14.4,37.8],'Italy':[16.6,12.0,12.3,0.0,2.0,21.7,34.8],'Netherlands':[0.0,17.0,5.9,15.5,10.1,14.9,25.7],'Sweden':[0.0,None,None,5.7,12.9,17.5,20.5],'Finland':[None,None,1.6,4.1,19.1,17.5,20.1],'Portugal':[None,None,None,None,None,None,18.1],'Denmark':[9.8,12.4,13.2,13.9,12.2,11.1,14.4],'United Kingdom':[0.3,None,2.2,5.0,3.1,2.1,14.3],'Belgium':[11.4,9.9,11.6,8.3,3.7,12.0,13.8],'Spain':[None,None,None,None,None,15.1,12.4],'Germany':[3.0,None,None,None,1.3,12.6,10.3],'Greece':[None,None,2.2,5.6,16.0,6.6,4.4]}}
frimm={}
for d in r['france']['immigration_share_by_party_year']: frimm.setdefault(d['party'],{})[str(d['year'])]=round(d['imm'],3)
topics={}
for d in r['france']['topics']:
    if d['policy_cap_predicted'] in ['Immigration','Law and Crime','Defense','Social Welfare','Environment','Macroeconomics','Civil Rights']: topics.setdefault(d['grp'],{})[d['policy_cap_predicted']]=round(d['share'],3)
LAB={'imm_neg':'Negative view of immigration','tertiary':'University degree','redistr':'Opposes income redistribution','age':'Older age','stfdem':'Satisfied with democracy','trust_pol':'Trust in politicians','female':'Woman','rural':'Lives in countryside','relig':'Religiosity','gay_rights':'Opposes gay rights','stfeco':'Satisfied with economy','hard_income':'Struggles on current income','native':'Born in the country'}
eu_eff=[[LAB[k],round(v[0]*100,1),ess['p_nolr'][k]<.05] for k,v in sorted(ess['effects_nolr'].items(),key=lambda kv:-abs(kv[1][0]))]
LABU={'wall':'Favours a border wall','econ_worse':'Thinks the economy got worse','female':'Woman','church':'Attends church more often','rural':'Rural / small-town identity','distrust_gov':'Distrusts federal government','age':'Older age','corrupt':'Thinks most officials are corrupt','imm_level':'Wants less immigration','college':'University degree','income':'Higher household income'}
us_eff=[[LABU[k],round(v[0]*100,1),an['p'][k]<.05] for k,v in sorted(an['effects'].items(),key=lambda kv:-abs(kv[1][0]))]
eu_desc={LAB[k]:[round(v['rr'],2),round(v['other'],2)] for k,v in ess['desc'].items() if k in LAB}
us_desc={LABU[k]:[round(v['trump'],2),round(v['harris'],2)] for k,v in an['desc'].items()}
out={'words':words,'mig':mig,'ches':ches,'frimm':frimm,'topics':topics,'eu_eff':eu_eff,'us_eff':us_eff,'eu_desc':eu_desc,'us_desc':us_desc,
 'eu_model':{'coef':essq['coef'],'share':essq['share'],'n':essq['n'],'auc':round(essq['auc'],3)},
 'us_model':{'coef':an['coef'],'n':an['n'],'auc':round(an['auc'],3),'share':an['trump_share']},
 'eu_n':ess['n'],'country_share':ess['country_share']}
json.dump(out,open('site_data.json','w'),ensure_ascii=False)
print(len(json.dumps(out,ensure_ascii=False))//1024,'KB')
for k,v in words.items(): print(k,[w for w,_ in v['rrw'][:14]])
print(eu_eff); print(us_eff)
