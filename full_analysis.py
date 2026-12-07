import os, warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
import statsmodels.formula.api as smf
warnings.filterwarnings("ignore")

FILE = "Панель_вузы_Мониторинг_2018-2024 (3).xlsx"
OUT  = "output"
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"figure.dpi":110,"savefig.dpi":300,"font.size":10,
                     "axes.grid":True,"grid.alpha":0.3,"axes.spines.top":False,
                     "axes.spines.right":False})
COL = {"blue":"#2E5EAA","red":"#C0392B","green":"#1E8449","orange":"#E67E22","grey":"#7F8C8D"}

def save(fig,name):
    fig.tight_layout(); fig.savefig(f"{OUT}/{name}.png",bbox_inches="tight"); plt.close(fig)

def hr(t): print("\n"+"="*74+"\n"+t+"\n"+"="*74)

def gini(x):
    x=np.sort(np.asarray(x,float)); x=x[np.isfinite(x)]
    if len(x)==0 or x.sum()<=0: return np.nan
    n=len(x); c=np.cumsum(x)
    return (n+1-2*np.sum(c)/c[-1])/n

def theil(x):
    x=np.asarray(x,float); x=x[np.isfinite(x)&(x>0)]
    if len(x)==0: return np.nan
    m=x.mean(); return float(np.mean(x/m*np.log(x/m)))

def theil_decomp(x,g):
    df=pd.DataFrame({"x":np.asarray(x,float),"g":np.asarray(g)}).dropna()
    df=df[df.x>0]; Y=df.x.sum(); mu=df.x.mean()
    between=0.0; within=0.0
    for k,s in df.groupby("g"):
        w=s.x.sum()/Y
        between+=w*np.log(s.x.mean()/mu)
        within +=w*theil(s.x.values)
    return theil(df.x.values), between, within

def topshare(x,q):
    x=np.sort(np.asarray(x,float)); x=x[np.isfinite(x)][::-1]
    k=max(1,int(round(len(x)*q)))
    return 100*x[:k].sum()/x.sum()

def lorenz(x):
    x=np.sort(np.asarray(x,float)); x=x[np.isfinite(x)]
    return np.concatenate([[0],np.cumsum(x)/x.sum()]), np.linspace(0,1,len(x)+1)

def shorrocks(P):
    n=P.shape[0]; return (n-np.trace(P))/(n-1)

hr("1. ЗАГРУЗКА И СТРУКТУРА")
xl=pd.ExcelFile(FILE)
print("Листы файла:",xl.sheet_names)
df=pd.read_excel(FILE,sheet_name="panel")
d=df[df.filial==0].copy()
print(f"Панель: {df.shape[0]} строк x {df.shape[1]} колонок")
print(f"Вузов: {df.ID.nunique()} | годы: {df.year.min()}-{df.year.max()}")
print(f"Головные: {len(d)} наблюдений | филиалы: {int(df.filial.sum())}")
d["RINZ_abs"]=d.RINZPapersPer100Faculty*d.facultyTeaching/100
d["ln_inc"]=np.log(d.uniIncomeAll)
d["ln_rnd"]=np.log(d.RnDVolume.replace(0,np.nan))
d["ln_rinz"]=np.log1p(d.RINZPapersPer100Faculty)
d["ln_rinz_abs"]=np.log1p(d.RINZ_abs)
d=d.sort_values(["ID","year"])

hr("2. АУДИТ КАЧЕСТВА ДАННЫХ")
miss=(df.isna().mean()*100).round(1).sort_values(ascending=False)
print("Пропуски, % (топ-10):"); print(miss[miss>0].head(10).to_string())
print("\nНепустые значения по годам:")
chk=["WoSPapersPer100Faculty","RnDIncomesPerFaculty","RnDIncomesOutBudgetPerFaculty",
     "uniIncomeAll","facultyWageToRegionalAverage"]
print(df.groupby("year")[chk].count().to_string())
print("\nИнвариантность статусов (nunique внутри ID):")
for c in ["priority2030","leading","FU","NIU","opornyVuz"]:
    print(f"  {c}: {df.groupby('ID')[c].nunique().value_counts().to_dict()}")
print(f"  profile меняется у {(df.groupby('ID')['profile'].nunique()>1).sum()} вузов")
print("\nКомпозиционная замкнутость:")
print("  возрастные доли, сумма:",round(df[["facultyYoungShare","faculty40_64Share","faculty65plusShare"]].sum(axis=1).mean(),6))
print("  Under65 = Young+40_64, max|diff| =",float((df.facultyUnder65Share-(df.facultyYoungShare+df.faculty40_64Share)).abs().max()))
sh=d[["uniIncomeOutBudgetShare","uniIncomeGovBudgetShare","uniIncomeRegBudgetShare"]].sum(axis=1)
print("  доли доходов, сумма (головные):",round(sh.mean(),4))
print("\nНули (доля, %):")
for c in ["olympiadStudentsEnrolledNumber","papersWithForeignAuthors","defendedFacultyShare","grantsPer100Faculty","aspStudents"]:
    print(f"  {c}: {100*(df[c]==0).mean():.1f}")
br=df[df.filial==1]
inc_b=int(((br.totalPublicationsPer100Faculty==0)&(br.RINZPapersPer100Faculty>0)).sum())
inc_h=int(((d.totalPublicationsPer100Faculty==0)&(d.RINZPapersPer100Faculty>0)).sum())
print(f"\nАртефакт филиалов: totalPub=0 при RINZ>0 -> филиалы {inc_b}/{len(br)} ({100*inc_b/len(br):.1f}%), головные {inc_h}/{len(d)} ({100*inc_h/len(d):.1f}%)")
print(f"Медиана RINZ/100 НПР: филиалы {br.RINZPapersPer100Faculty.median():.1f} | головные {d.RINZPapersPer100Faculty.median():.1f}")

fig,ax=plt.subplots(1,2,figsize=(12,4.2))
m=miss[miss>0].head(10)[::-1]
ax[0].barh(m.index,m.values,color=COL["red"]); ax[0].set_title("Пропуски, % (топ-10)"); ax[0].set_xlabel("%")
ax[1].bar(["Филиалы","Головные"],[100*inc_b/len(br),100*inc_h/len(d)],color=[COL["red"],COL["blue"]])
ax[1].set_title("Несогласованность: totalPub=0 при RINZ>0"); ax[1].set_ylabel("% наблюдений")
for i,v in enumerate([100*inc_b/len(br),100*inc_h/len(d)]): ax[1].text(i,v+1,f"{v:.1f}%",ha="center",fontweight="bold")
save(fig,"01_data_audit")

hr("3. НЕРАВЕНСТВО: ДЖИНИ, ТЕЙЛ, ДОЛИ ТОПА")
RES={"uniIncomeAll":"Доходы","RnDVolume":"Объём НИОКР","RINZ_abs":"Публикации РИНЦ (абс.)"}
rows=[]
for yr,g in d.groupby("year"):
    r={"year":yr}
    for k,lab in RES.items():
        v=g[k].dropna().values
        r[f"Gini_{lab}"]=gini(v); r[f"Top10_{lab}"]=topshare(v,.10); r[f"Theil_{lab}"]=theil(v)
    rows.append(r)
ineq=pd.DataFrame(rows).set_index("year")
ineq.to_csv(f"{OUT}/table_inequality.csv")
print(ineq[[c for c in ineq.columns if c.startswith("Gini")]].round(3).to_string())
print()
print(ineq[[c for c in ineq.columns if c.startswith("Top10")]].round(1).to_string())

hr("3b. ТЕЙЛ: РАЗЛОЖЕНИЕ ВНУТРИ / МЕЖДУ ГРУППАМИ (2024)")
g24=d[d.year==2024]
dec=[]
for grp,lab in [("fedDistrict","Федеральный округ"),("type","Ведомство"),("profile","Профиль"),("regionDummy","Столицы vs регионы")]:
    T,B,W=theil_decomp(g24.RnDVolume.values,g24[grp].values)
    dec.append({"Группировка":lab,"Theil":T,"Между":B,"Внутри":W,"Доля между, %":100*B/T})
dec=pd.DataFrame(dec).set_index("Группировка")
dec.to_csv(f"{OUT}/table_theil_decomposition.csv")
print(dec.round(3).to_string())

fig,ax=plt.subplots(1,3,figsize=(15,4.4))
for k,lab in RES.items():
    ax[0].plot(ineq.index,ineq[f"Gini_{lab}"],marker="o",label=lab)
ax[0].set_title("Джини по годам"); ax[0].set_ylabel("Джини"); ax[0].legend(fontsize=8)
for k,lab in RES.items():
    ax[1].plot(ineq.index,ineq[f"Top10_{lab}"],marker="s",label=lab)
ax[1].set_title("Доля топ-10% вузов, %"); ax[1].set_ylabel("%")
for k,lab,col in [("uniIncomeAll","Доходы",COL["blue"]),("RnDVolume","НИОКР",COL["red"])]:
    for yr,st in [(2018,"-"),(2024,"--")]:
        y,x=lorenz(d[d.year==yr][k].dropna().values)
        ax[2].plot(x,y,st,color=col,label=f"{lab} {yr}")
ax[2].plot([0,1],[0,1],":",color=COL["grey"]); ax[2].set_title("Кривые Лоренца"); ax[2].legend(fontsize=8)
ax[2].set_xlabel("доля вузов"); ax[2].set_ylabel("доля ресурса")
save(fig,"02_inequality")

fig,ax=plt.subplots(figsize=(8,4.4))
ax.bar(dec.index,dec["Внутри"],label="Внутри групп",color=COL["blue"])
ax.bar(dec.index,dec["Между"],bottom=dec["Внутри"],label="Между группами",color=COL["orange"])
ax.set_title("Разложение Тейла: объём НИОКР, 2024"); ax.set_ylabel("Theil")
ax.legend(); plt.setp(ax.get_xticklabels(),rotation=15,ha="right")
save(fig,"03_theil_decomposition")

hr("4. КОНВЕРГЕНЦИЯ / ДИВЕРГЕНЦИЯ")
sig=d.groupby("year").agg(std_ln_rinz=("ln_rinz","std"),
                          p10=("RINZPapersPer100Faculty",lambda s:s.quantile(.10)),
                          p90=("RINZPapersPer100Faculty",lambda s:s.quantile(.90)))
sig["p90_p10"]=sig.p90/sig.p10
cnt=d.groupby("ID").size(); bal_ids=cnt[cnt==7].index
b=d[d.ID.isin(bal_ids)]
sig["std_ln_matched"]=b.groupby("year")["ln_rinz"].std()
sig.to_csv(f"{OUT}/table_convergence.csv")
print(sig.round(3).to_string())
print(f"\nСбалансированная выборка: {len(bal_ids)} вузов")

w=d[d.year.isin([2018,2024])].pivot_table(index="ID",columns="year",values=["ln_rinz","ln_rinz_abs","ln_inc","priority2030"],aggfunc="first")
conv=w.dropna(subset=[("ln_rinz",2018),("ln_rinz",2024)]).copy()
conv["growth"]=(conv[("ln_rinz",2024)]-conv[("ln_rinz",2018)])/6
conv["init"]=conv[("ln_rinz",2018)]
m=smf.ols("growth ~ init",data=conv).fit(cov_type="HC1")
beta=m.params["init"]; p=m.pvalues["init"]
print(f"\nBeta-конвергенция (ln RINZ/100 НПР, 2018->2024, n={len(conv)}):")
print(f"  beta = {beta:.4f}, p = {p:.4g}, R2 = {m.rsquared:.3f}")
print("  вывод:", "конвергенция" if beta<0 and p<.05 else ("дивергенция" if beta>0 and p<.05 else "нет значимой связи"))

fig,ax=plt.subplots(1,2,figsize=(12,4.4))
ax[0].plot(sig.index,sig.std_ln_rinz,marker="o",color=COL["blue"],label="все головные")
ax[0].plot(sig.index,sig.std_ln_matched,marker="s",color=COL["green"],label=f"сбаланс. {len(bal_ids)}")
ax[0].set_title("Sigma: разброс ln(публикации/100 НПР)"); ax[0].set_ylabel("std"); ax[0].legend(fontsize=8)
ax[1].scatter(conv.init,conv.growth,s=14,alpha=.5,color=COL["blue"])
xs=np.linspace(conv.init.min(),conv.init.max(),50)
ax[1].plot(xs,m.params["Intercept"]+beta*xs,color=COL["red"],lw=2)
ax[1].axhline(0,color=COL["grey"],ls=":")
ax[1].set_title(f"Beta-конвергенция: beta={beta:.3f}, p={p:.3g}")
ax[1].set_xlabel("ln(публикации/100 НПР), 2018"); ax[1].set_ylabel("среднегодовой темп роста")
save(fig,"04_convergence")

hr("5. МОБИЛЬНОСТЬ И ПЕРСИСТЕНТНОСТЬ")
a=d[d.year==2018].set_index("ID"); z=d[d.year==2024].set_index("ID")
mob={}
for k,lab in [("RnDVolume","НИОКР"),("uniIncomeAll","Доходы"),("RINZ_abs","Публикации (абс.)")]:
    j=a[[k]].join(z[[k]],rsuffix="_24").dropna()
    j=j[(j[k]>0)&(j[k+"_24"]>0)]
    j["q18"]=pd.qcut(j[k],4,labels=["Q1","Q2","Q3","Q4"])
    j["q24"]=pd.qcut(j[k+"_24"],4,labels=["Q1","Q2","Q3","Q4"])
    P=pd.crosstab(j.q18,j.q24,normalize="index").values*100
    rho=j[k].corr(j[k+"_24"],method="spearman")
    stay=100*np.mean(j.q18.astype(str)==j.q24.astype(str))
    mob[lab]=(P,rho,stay,len(j))
    print(f"\n{lab} (n={len(j)}): Спирмен={rho:.3f} | остались в квартиле={stay:.1f}% | Shorrocks={shorrocks(P/100):.3f}")
    print(pd.DataFrame(P,index=["Q1","Q2","Q3","Q4"],columns=["Q1","Q2","Q3","Q4"]).round(1).to_string())
    print(f"  Q1->Q4 = {P[0,3]:.1f}% | Q4->Q4 = {P[3,3]:.1f}%")
pd.DataFrame({k:{"spearman":v[1],"stay_%":v[2],"shorrocks":shorrocks(v[0]/100),"n":v[3]} for k,v in mob.items()}).T.to_csv(f"{OUT}/table_mobility.csv")

fig,ax=plt.subplots(1,3,figsize=(15,4.4))
for i,(lab,(P,rho,stay,n)) in enumerate(mob.items()):
    im=ax[i].imshow(P,cmap="Blues",vmin=0,vmax=100)
    ax[i].set_xticks(range(4)); ax[i].set_yticks(range(4))
    ax[i].set_xticklabels(["Q1","Q2","Q3","Q4"]); ax[i].set_yticklabels(["Q1","Q2","Q3","Q4"])
    ax[i].set_xlabel("2024"); ax[i].set_ylabel("2018")
    ax[i].set_title(f"{lab}\nSpearman={rho:.3f}, Q1->Q4={P[0,3]:.1f}%",fontsize=10)
    for r in range(4):
        for c in range(4):
            ax[i].text(c,r,f"{P[r,c]:.0f}",ha="center",va="center",
                       color="white" if P[r,c]>50 else "black",fontsize=9)
    ax[i].grid(False)
save(fig,"05_mobility")

hr("6. ЭФФЕКТ ПРОГРАММЫ: EVENT STUDY + DiD")
e=d.dropna(subset=["ln_inc"]).copy()
e["treat_post"]=e.priority2030*(e.year>=2021).astype(int)
years=sorted(e.year.unique()); base=2020
for y in years:
    if y!=base: e[f"P_x_{y}"]=e.priority2030*(e.year==y).astype(int)
terms=[f"P_x_{y}" for y in years if y!=base]
es=smf.ols("ln_inc ~ C(ID) + C(year) + "+" + ".join(terms),data=e).fit(cov_type="cluster",
        cov_kwds={"groups":e.ID})
print("Event study: ln(доходы), база = 2020, FE вуза и года, кластерные SE по вузу")
print(f"{'год':>6} {'coef':>9} {'SE':>8} {'p':>9}  значимость")
for y in years:
    if y==base: print(f"{y:>6} {0.0:>9.3f} {'-':>8} {'-':>9}  (база)")
    else:
        t=f"P_x_{y}"; cf=es.params[t]; se=es.bse[t]; pv=es.pvalues[t]
        print(f"{y:>6} {cf:>9.3f} {se:>8.3f} {pv:>9.4f}  {'***' if pv<.01 else '**' if pv<.05 else '*' if pv<.1 else 'нет'}")
pre=[es.pvalues[f"P_x_{y}"] for y in years if y<base]
print(f"\nПредтренды (2018,2019): минимальный p = {min(pre):.4f} ->",
      "параллельность НЕ отвергается" if min(pre)>.1 else "ВНИМАНИЕ: предтренды значимы")

did=smf.ols("ln_inc ~ C(ID) + C(year) + treat_post",data=e).fit(cov_type="cluster",cov_kwds={"groups":e.ID})
print(f"\nDiD (treat_post = priority2030 x year>=2021): coef={did.params['treat_post']:.4f}, "
      f"SE={did.bse['treat_post']:.4f}, p={did.pvalues['treat_post']:.4f}")
print(f"  интерпретация: {100*(np.exp(did.params['treat_post'])-1):+.1f}% к доходам")
print("\nРобастность по подвыборкам:")
rob=[]
for lab,sub in [("все",e),("не столицы",e[e.regionDummy==0]),("столицы",e[e.regionDummy==1]),
                ("техн. профиль",e[e.profileHard==1]),("пед. профиль",e[e.profilePedagogy==1])]:
    if sub.ID.nunique()<20: continue
    mm=smf.ols("ln_inc ~ C(ID) + C(year) + treat_post",data=sub).fit(cov_type="cluster",cov_kwds={"groups":sub.ID})
    rob.append({"подвыборка":lab,"n":len(sub),"coef":mm.params["treat_post"],"p":mm.pvalues["treat_post"]})
rob=pd.DataFrame(rob).set_index("подвыборка"); print(rob.round(4).to_string())
rob.to_csv(f"{OUT}/table_did_robustness.csv")

gap=d.groupby(["year","priority2030"]).uniIncomeAll.median().unstack()
gap["ratio"]=gap[1]/gap[0]
print("\nМедианный доход: участники / остальные")
print(gap.round(2).to_string())
pre_r=gap.loc[2018:2020,"ratio"].mean(); post_r=gap.loc[2021:2024,"ratio"].mean()
print(f"до программы {pre_r:.2f}x | после {post_r:.2f}x | доля предсуществующего = {100*pre_r/post_r:.0f}%")

fig,ax=plt.subplots(1,2,figsize=(12,4.4))
ys=[y for y in years if y!=base]; cf=[es.params[f"P_x_{y}"] for y in ys]; se=[es.bse[f"P_x_{y}"] for y in ys]
ax[0].errorbar(ys,cf,yerr=1.96*np.array(se),fmt="o",color=COL["blue"],capsize=4)
ax[0].axhline(0,color=COL["grey"],ls=":"); ax[0].axvline(2020.5,color=COL["red"],ls="--",alpha=.6)
ax[0].set_title("Event study: ln(доходы), база 2020"); ax[0].set_ylabel("коэффициент +- 95% ДИ")
ax[1].plot(gap.index,gap["ratio"],marker="o",color=COL["red"])
ax[1].axvline(2020.5,color=COL["grey"],ls="--"); ax[1].axhline(1,color=COL["grey"],ls=":")
ax[1].set_title(f"Разрыв доходов: {pre_r:.2f}x до / {post_r:.2f}x после"); ax[1].set_ylabel("отношение медиан")
save(fig,"06_effect")

hr("7. FUZZY RDD ВОКРУГ ПОРОГА ДОХОДА 1 МЛРД РУБ.")
r=d[d.year==2020].dropna(subset=["uniIncomeAll","RnDIncomesInTotalIncomes","offlineStudents"]).copy()
z24=d[d.year==2024].set_index("ID")
r["inc24"]=r.ID.map(z24.uniIncomeAll); r=r.dropna(subset=["inc24"])
THR=1_000_000.0
r["x"]=(r.uniIncomeAll-THR)/THR
r["elig"]=(r.uniIncomeAll>=THR).astype(int)
r["growth"]=np.log(r.inc24)-np.log(r.uniIncomeAll)
print(f"Порог = {THR:,.0f} тыс. руб. | n = {len(r)}")
print(f"Соответствие всех 3 критериев vs статус:")
r["elig3"]=((r.offlineStudents>=4000)&(r.uniIncomeAll>=THR)&(r.RnDIncomesInTotalIncomes>=5)).astype(int)
print(pd.crosstab(r.elig3,r.priority2030,rownames=["3 критерия"],colnames=["priority2030"]).to_string())
rows=[]
for h in [0.20,0.30,0.40]:
    s=r[r.x.abs()<=h].copy()
    if len(s)<30: continue
    fs=smf.ols("priority2030 ~ elig",data=s).fit(cov_type="HC1")
    rf=smf.ols("growth ~ elig",data=s).fit(cov_type="HC1")
    wald=rf.params["elig"]/fs.params["elig"]
    rows.append({"окно":f"+-{int(h*100)}%","n":len(s),"участников":int(s.priority2030.sum()),
                 "1-я ступень":fs.params["elig"],"p_1st":fs.pvalues["elig"],
                 "привед. форма":rf.params["elig"],"p_rf":rf.pvalues["elig"],"Wald":wald})
rdd=pd.DataFrame(rows).set_index("окно"); print("\n"+rdd.round(4).to_string())
rdd.to_csv(f"{OUT}/table_rdd.csv")
print("Плотность вокруг порога (слева/справа):")
for h in [.2,.3,.4]:
    s=r[r.x.abs()<=h]; print(f"  +-{int(h*100)}%: слева {(s.x<0).sum()}, справа {(s.x>=0).sum()}")

fig,ax=plt.subplots(1,2,figsize=(12,4.4))
s=r[r.x.abs()<=.4]
for side,mask,col in [("ниже",s.x<0,COL["grey"]),("выше",s.x>=0,COL["blue"])]:
    ss=s[mask]
    ax[0].scatter(ss.x,ss.priority2030+np.random.uniform(-.03,.03,len(ss)),s=14,alpha=.5,color=col)
    mm=smf.ols("priority2030 ~ x",data=ss).fit(); xs=np.linspace(ss.x.min(),ss.x.max(),20)
    ax[0].plot(xs,mm.params["Intercept"]+mm.params["x"]*xs,color=col,lw=2)
ax[0].axvline(0,color=COL["red"],ls="--"); ax[0].set_title("1-я ступень: вероятность статуса")
ax[0].set_xlabel("(доход - порог)/порог"); ax[0].set_ylabel("priority2030")
ax[1].scatter(s.x,s.growth,s=14,alpha=.5,color=COL["green"])
for mask,col in [(s.x<0,COL["grey"]),(s.x>=0,COL["blue"])]:
    ss=s[mask]; mm=smf.ols("growth ~ x",data=ss).fit(); xs=np.linspace(ss.x.min(),ss.x.max(),20)
    ax[1].plot(xs,mm.params["Intercept"]+mm.params["x"]*xs,color=col,lw=2)
ax[1].axvline(0,color=COL["red"],ls="--"); ax[1].set_title("Приведённая форма: ln-рост дохода 2020->2024")
ax[1].set_xlabel("(доход - порог)/порог")
save(fig,"07_rdd")

hr("8. АРТЕФАКТЫ: ЗНАМЕНАТЕЛЬ, ДОЛИ, РАЗРЫВ 2024")
for c in ["facultyTeaching","RINZ_abs","RINZPapersPer100Faculty","uniIncomeAll","uniIncomeOutBudgetShare"]:
    d["d_"+c]=d.groupby("ID")[c].diff()
sab=(d.d_facultyTeaching<0)&(d.d_RINZ_abs<=0)&(d.d_RINZPapersPer100Faculty>0)
print(f"Парадокс знаменателя: {int(sab.sum())} наблюдений, {d.loc[sab,'ID'].nunique()} вузов")
cut=d[d.d_facultyTeaching<0]; gro=d[d.d_facultyTeaching>0]
print(f"  при сокращении штата per-100 растёт в {100*(cut.d_RINZPapersPer100Faculty>0).mean():.1f}% (n={len(cut)})")
print(f"  при увеличении штата — в {100*(gro.d_RINZPapersPer100Faculty>0).mean():.1f}% (n={len(gro)})")
ok=d.dropna(subset=["d_uniIncomeAll","d_uniIncomeOutBudgetShare"])
fin=(ok.d_uniIncomeAll>0)&(ok.d_uniIncomeOutBudgetShare<0)
print(f"\nФинансовая иллюзия YoY: {int(fin.sum())}/{len(ok)} = {100*fin.mean():.1f}%")
jj=a[["uniIncomeAll","uniIncomeOutBudgetShare"]].join(z[["uniIncomeAll","uniIncomeOutBudgetShare"]],rsuffix="_24").dropna()
f2=(jj.uniIncomeAll_24>jj.uniIncomeAll)&(jj.uniIncomeOutBudgetShare_24<jj.uniIncomeOutBudgetShare)
print(f"2018->2024: {int(f2.sum())}/{len(jj)} = {100*f2.mean():.1f}% | медианный рост дохода {100*(jj.uniIncomeAll_24/jj.uniIncomeAll-1).median():.1f}%")
a23=d[d.year==2023].set_index("ID")
k=a23[["RINZPapersPer100Faculty","facultyTeaching"]].join(z[["RINZPapersPer100Faculty","facultyTeaching"]],rsuffix="_24").dropna()
k["chg"]=100*(k.RINZPapersPer100Faculty_24/k.RINZPapersPer100Faculty-1)
k["q23"]=pd.qcut(k.RINZPapersPer100Faculty,4,labels=["Q1","Q2","Q3","Q4"])
agg23=d[d.year==2023].RINZPapersPer100Faculty.median(); agg24=d[d.year==2024].RINZPapersPer100Faculty.median()
print(f"\nРазрыв 2024: агрегированная медиана {agg23:.1f} -> {agg24:.1f} ({100*(agg24/agg23-1):.1f}%)")
print(f"  медиана ИНДИВИДУАЛЬНЫХ изменений: {k.chg.median():.1f}% | вузов с падением {100*(k.chg<0).mean():.1f}%")
print(f"  медианное изменение ППС: {100*(k.facultyTeaching_24/k.facultyTeaching-1).median():.1f}%")
qd=k.groupby("q23",observed=True).agg(n=("chg","size"),median_chg=("chg","median"))
print(qd.round(1).to_string()); qd.to_csv(f"{OUT}/table_2024_break.csv")

fig,ax=plt.subplots(1,2,figsize=(12,4.4))
ax[0].bar(qd.index.astype(str),qd.median_chg,color=[COL["green"] if v>0 else COL["red"] for v in qd.median_chg])
ax[0].axhline(0,color="black",lw=.8); ax[0].set_title("Изменение публикаций/100 НПР 2024 по квартилям 2023")
ax[0].set_ylabel("медианное изменение, %"); ax[0].set_xlabel("квартиль продуктивности 2023")
for i,v in enumerate(qd.median_chg): ax[0].text(i,v+(1 if v>0 else -3),f"{v:.1f}%",ha="center",fontweight="bold")
ax[1].bar(["Агрегированная\nмедиана","Медиана индивид.\nизменений"],[100*(agg24/agg23-1),k.chg.median()],
          color=[COL["red"],COL["orange"]])
ax[1].axhline(0,color="black",lw=.8); ax[1].set_title("Два разных ответа на один вопрос")
ax[1].set_ylabel("%")
for i,v in enumerate([100*(agg24/agg23-1),k.chg.median()]): ax[1].text(i,v-3,f"{v:.1f}%",ha="center",fontweight="bold")
save(fig,"08_break_2024")

hr("9. РЕСУРСЫ И ПРОДУКТИВНОСТЬ")
s=d.dropna(subset=["facultyWageToRegionalAverage","RINZPapersPer100Faculty"]).copy()
s["wq"]=pd.qcut(s.facultyWageToRegionalAverage,4,labels=["Q1","Q2","Q3","Q4"],duplicates="drop")
wt=s.groupby("wq",observed=True)[["RINZPapersPer100Faculty","grantsPer100Faculty"]].median()
print("Квартили относительной зарплаты НПР (пул 2018-2023):"); print(wt.round(2).to_string())
print(f"Спирмен зарплата -> публикации: {s.facultyWageToRegionalAverage.corr(s.RINZPapersPer100Faculty,method='spearman'):.3f}")
s24=d[d.year==2024].dropna(subset=["studentsPerFaculty","averageScore"]).copy()
s24["lq"]=pd.qcut(s24.studentsPerFaculty,4,labels=["Q1","Q2","Q3","Q4"])
s24["eq"]=pd.qcut(s24.averageScore,4,labels=["Q1","Q2","Q3","Q4"])
lt=s24.groupby("lq",observed=True).RINZPapersPer100Faculty.median()
et=s24.groupby("eq",observed=True).RINZPapersPer100Faculty.median()
print("\nНагрузка (студентов/НПР), 2024:"); print(lt.round(1).to_string())
print(f"Спирмен: {s24.studentsPerFaculty.corr(s24.RINZPapersPer100Faculty,method='spearman'):.3f}")
print("\nСредний балл ЕГЭ, 2024:"); print(et.round(1).to_string())
print(f"Спирмен: {s24.averageScore.corr(s24.RINZPapersPer100Faculty,method='spearman'):.3f}")
wt.to_csv(f"{OUT}/table_wage_quartiles.csv")

fig,ax=plt.subplots(1,3,figsize=(15,4.2))
ax[0].plot(range(1,5),wt.RINZPapersPer100Faculty,marker="o",color=COL["blue"],label="публикации/100 НПР")
ax0=ax[0].twinx(); ax0.plot(range(1,5),wt.grantsPer100Faculty,marker="s",color=COL["red"],label="гранты/100 НПР")
ax0.grid(False); ax[0].set_xticks(range(1,5)); ax[0].set_title("Зарплата: гранты растут, статьи нет")
ax[0].set_xlabel("квартиль зарплаты"); ax[0].set_ylabel("публикации",color=COL["blue"]); ax0.set_ylabel("гранты",color=COL["red"])
ax[1].bar(lt.index.astype(str),lt.values,color=COL["green"]); ax[1].set_title("Нагрузка vs продуктивность (U-образно)")
ax[1].set_xlabel("квартиль нагрузки"); ax[1].set_ylabel("публикации/100 НПР")
ax[2].bar(et.index.astype(str),et.values,color=COL["orange"]); ax[2].set_title("ЕГЭ vs продуктивность (U-образно)")
ax[2].set_xlabel("квартиль ЕГЭ"); ax[2].set_ylabel("публикации/100 НПР")
save(fig,"09_resources_productivity")

hr("ИТОГ")
print("Таблицы:")
for f in sorted(os.listdir(OUT)):
    if f.endswith(".csv"): print("  ",f)
print("Графики (300 DPI):")
for f in sorted(os.listdir(OUT)):
    if f.endswith(".png"): print("  ",f)
print("\nАнализ завершён.")
