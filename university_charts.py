from pathlib import Path
import sys

import numpy as np
import pandas as pd
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas


path = Path(sys.argv[1]) if len(sys.argv) > 1 else next(Path("Информация").rglob("*2018-2024.xlsx"))
d = pd.read_excel(path, "panel").query("balanced == 1 and filial == 0")
a, b = [d[d.year.eq(y)].set_index("ID") for y in (2020, 2024)]
font = next(p for p in (Path("C:/Windows/Fonts/arial.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")) if p.exists())
pdfmetrics.registerFont(TTFont("Chart", str(font)))
pdf = Canvas("Графики — из кода.pdf")


def graph(title, t, unit="", interval=None):
    t = t.dropna(how="all")
    height = 100 + 26 * len(t)
    pdf.setPageSize((820, height))
    pdf.setFont("Chart", 15)
    pdf.drawString(35, height - 31, title)
    low, high = min(0, t.min().min()), max(0, t.max().max())
    if interval is not None:
        low, high = min(low, interval.min().min()), max(high, interval.max().max())
    x = lambda v: 300 + 420 * (v-low)/(high-low or 1)
    pdf.setStrokeColorRGB(.82, .86, .89)
    pdf.line(x(0), 26, x(0), height-68)
    colors = ["#245BA5", "#127B71", "#A5422C"]
    for j, name in enumerate(t.columns):
        pdf.setFillColor(colors[j])
        pdf.setFont("Chart", 9)
        pdf.drawString(35 + j*250, height-53, str(name))
    for i, (name, row) in enumerate(t.iterrows()):
        y = height - 83 - i*26
        pdf.setFillColor("#14283C")
        pdf.drawString(35, y, str(name))
        for j, v in enumerate(row):
            if pd.notna(v):
                pdf.setFillColor(colors[j])
                yy = y-8*j
                pdf.rect(min(x(0),x(v)), yy, abs(x(v)-x(0)), 6, stroke=0, fill=1)
                label = f"{v:.1f}{unit}".replace(".", ",")
                if v < 0:
                    pdf.drawRightString(x(v)-4, yy, label)
                else:
                    pdf.drawString(x(v)+4, yy, label)
        if interval is not None:
            lo, hi = interval.loc[name]
            pdf.line(x(lo), y+8, x(hi), y+8)
    pdf.showPage()


def growth(x, y):
    return 100 * (y / x.where(x > 0) - 1)


def four(s):
    return pd.qcut(s, 4)


# Группы по численности населения на 1 января 2021 года, Росстат.
regions = [
    """Магаданская область|Республика Алтай|Камчатский край|Республика Тыва|Республика Адыгея|
Карачаево-Черкесская Республика|Севастополь|Республика Ингушетия|Республика Хакасия|Новгородская область|
Республика Карелия|Псковская область|Костромская область|Республика Марий Эл|
Республика Северная Осетия — Алания|Орловская область|Республика Мордовия|Амурская область|Республика Коми|
Курганская область""",
    """Кабардино-Балкарская Республика|Смоленская область|Республика Саха (Якутия)|Республика Бурятия|
Ивановская область|Тамбовская область|Астраханская область|Калужская область|Калининградская область|
Забайкальский край|Томская область|Архангельская область|Курская область|Рязанская область|Липецкая область|
Вологодская область|Брянская область|Чувашская Республика|Ульяновская область""",
    """Ярославская область|Тверская область|Кировская область|Пензенская область|Хабаровский край|
Владимирская область|Удмуртская Республика|Чеченская Республика|Белгородская область|Тюменская область|
Ханты-Мансийский автономный округ — Югра|Приморский край|Ленинградская область|Республика Крым|Омская область|
Оренбургская область|Алтайский край|Воронежская область|Иркутская область""",
    """Саратовская область|Волгоградская область|Пермский край|Кемеровская область|Новосибирская область|
Ставропольский край|Красноярский край|Республика Дагестан|Самарская область|Нижегородская область|
Челябинская область|Республика Татарстан|Республика Башкортостан|Ростовская область|Свердловская область|
Санкт-Петербург|Краснодарский край|Московская область|Москва""",
]
groups = {region: i for i, names in enumerate(regions, 1) for region in names.replace("\n","").split("|")}

f = d.query("priority2030_stage1 == 1 or priority2030 == 0")
t = f.pivot(index=["region", "priority2030_stage1", "ID"], columns="year", values="uniIncomeAll")
r = growth(t[2020],t[2024])
m = r.groupby(level=[0,1]).median().unstack().rename(columns={0:"Вне программы",1:"Первая волна"})
for start in range(0,len(m),20):
    graph("Рост доходов по регионам, 2020–2024", m.iloc[start:start+20], "%")
graph("Рост доходов в четырёх группах регионов", m.dropna().groupby(groups).median(), "%")
w, u = t.xs(1,level=1), t.xs(0,level=1)
for name, z in [("Первая волна",w),("Вне программы",u)]:
    annual = pd.DataFrame({"До 2021":100*((z[2020]/z[2018])**.5-1),
                           "После 2020":100*((z[2024]/z[2020])**.25-1)})
    annual = annual.groupby(level="region").median()
    for start in range(0,len(annual),20):
        graph(f"Годовой рост — {name}", annual.iloc[start:start+20], "%")
total = u.groupby(level="region").sum()
ctrl = pd.DataFrame({"Медианный рост":m["Вне программы"], "Рост суммы":growth(total[2020],total[2024])}).dropna()
for start in range(0,len(ctrl),20):
    graph("Рост доходов вузов вне программы", ctrl.iloc[start:start+20], "%")
factor = (u[2024]/u[2020]).groupby(level="region").median()
w = w.join(factor.rename("Темп"), on="region").dropna()
s = pd.Series({"2020, факт":w[2020].sum(), "2024, по местным темпам":(w[2020]*w.Темп).sum(),
               "2024, по прежним темпам":(w[2020]*(w[2020]/w[2018])**2).sum(), "2024, факт":w[2024].sum()})
graph("Сценарии роста без программы", (s/1e6).to_frame("Млрд рублей"))


def did(metric):
    v = f[f[metric].gt(0).groupby(f.ID).transform("all")]
    v = v[v.groupby("region").priority2030_stage1.transform("nunique").eq(2)]
    z = v.priority2030_stage1
    years = [2018,2019,2021,2022,2023,2024]
    x = pd.DataFrame({y:z*v.year.eq(y) for y in years})
    y = np.log(v[metric])
    center = lambda a: a-a.groupby(v.ID).transform("mean")-a.groupby([v.region,v.year]).transform("mean")+a.groupby(v.region).transform("mean")
    avg = np.linalg.lstsq(center((z*v.year.ge(2021)).to_frame()),center(y),rcond=None)[0][0]
    X, Y = center(x).to_numpy(), center(y).to_numpy()
    inv = np.linalg.inv(X.T@X)
    coef = inv@X.T@Y
    score = pd.DataFrame(X*(Y-X@coef)[:,None],index=v.index).groupby(v.region).sum().to_numpy()
    n,k = X.shape
    g = len(score)
    se = np.sqrt(np.diag((g/(g-1))*((n-1)/(n-k))*inv@(score.T@score)@inv))
    ci = pd.DataFrame(100*np.expm1(np.column_stack((coef-2.0211*se,coef+2.0211*se))),
                      index=years).reindex(range(2018,2025),fill_value=0)
    out = pd.Series(100*np.expm1(coef), index=years).reindex(range(2018,2025),fill_value=0)
    return out.to_frame(f"Относительно 2020 года. После запуска: {100*np.expm1(avg):+.1f}%"), ci


for title, metric in {"Общие доходы":"uniIncomeAll", "Объём НИОКР":"RnDVolume",
                      "Зарплата преподавателей":"averageWageFacultyTeaching"}.items():
    points, intervals = did(metric)
    graph(f"Разности разностей — {title}", points, "%", intervals)

def compare(group, axes):
    for name, value in axes.items():
        graph(name, value.groupby(group,observed=True).median().to_frame(""))


founder = a.type.str.replace(" Российской Федерации", "", regex=False).replace({
    "Министерство науки и высшего образования":"Минобрнауки", "Министерство сельского хозяйства":"Минсельхоз",
    "Министерство здравоохранения":"Минздрав", "Министерство культуры":"Минкультуры",
    "Министерство просвещения":"Минпросвещения",
})
founder = founder.where(founder.isin(founder.value_counts().head(6).index),"Другие")
profile = {k:"Право, гуманитарные и прочие" for k in ["profileLaw","profileHum","profileOther"]}
profile.update(zip(["profileHard","profileMed","profileAgro","profileEcon","profilePedagogy","profileArtSport"],
                   ["Технические науки","Медицина","Сельское хозяйство","Экономика","Педагогика","Искусство и спорт"]))
compare(founder, {"Доходы по учредителю, %":growth(a.uniIncomeAll,b.uniIncomeAll),
                  "Зарплаты по учредителю, %":growth(a.averageWageFacultyTeaching,b.averageWageFacultyTeaching)})
compare(a[list(profile)].idxmax(axis=1).map(profile), {
    "Доля магистрантов по профилям, изменение в п. п.":b.studentsMAShare-a.studentsMAShare,
    "Аспиранты и ординаторы на 100 студентов, изменение":b.aspStudentsPer100Students-a.aspStudentsPer100Students,
})
compare(four(100*a.offlineShare), {"Рост очников по исходной доле очников, %":growth(a.offlineStudents,b.offlineStudents),
    "Рост остальных форм, %":growth(a.students-a.offlineStudents,b.students-b.offlineStudents)})
compare(four(a.permanentFacultyShare), {"Число преподавателей по доле штатных, изменение в %":growth(a.facultyTeaching,b.facultyTeaching),
    "Студенты на преподавателя, изменение":b.studentsPerFaculty-a.studentsPerFaculty})
compare(four(a.RnDIncomesInTotalIncomes), {"Публикации на 100 НПР по доле НИОКР в доходах, изменение":b.RINZPapersPer100Faculty-a.RINZPapersPer100Faculty,
    "Гранты на 100 НПР, изменение":b.grantsPer100Faculty-a.grantsPer100Faculty})
compare(four(a.aspStudentsPer100Students), {"Доля преподавателей со степенью, изменение в п. п.":b.PhDFacultyTeachingShare-a.PhDFacultyTeachingShare,
    "Рост НИОКР по исходной доле аспирантов и ординаторов, %":growth(a.RnDVolume,b.RnDVolume)})
compare(four(a.averageScore.where(a.averageScore>0)), {"Рост числа студентов по исходному ЕГЭ, %":growth(a.students,b.students)})
g = b.olympiadStudentsEnrolledNumber.gt(a.olympiadStudentsEnrolledNumber).groupby(four(a.averageScore),observed=True).mean()
graph("Вузы, где стало больше олимпиадников, по исходному ЕГЭ", (100*g).to_frame("Доля вузов"), "%")
g = growth(a.uniIncomeAll,b.uniIncomeAll)
compare(four(a.uniIncomeGovBudgetShare), {"Рост доходов первой волны по доле федеральных средств, %":g.where(a.priority2030_stage1.eq(1)),
    "Рост доходов вне программы по доле федеральных средств, %":g.where(a.priority2030.eq(0))})
pdf.save()
