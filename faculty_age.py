from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

f = Path(__file__).resolve().parent / "Информация/Панель российских вузов,2018-2024/Панель_вузы_Мониторинг_2018-2024.xlsx"
d = pd.read_excel(f, sheet_name="panel").query("balanced == 1")

a = d.groupby("year")[["facultyYoungShare", "faculty40_64Share", "faculty65plusShare"]].mean()
a.columns = ["До 40 лет", "40–64 года", "65 лет и старше"]
a.index.name = "Год"
print(a.round(2).to_string())
a.plot.bar(stacked=True, rot=0, ylim=(0, 100),
           ylabel="Доля преподавателей, %", title="Возраст преподавателей по годам")

b = d[d.year.isin([2018, 2024])].copy()
b["v"] = (b.faculty65plusShare - b.facultyYoungShare).round(8) > 0
t = b.groupby(["filial", "year"])["v"].agg(["sum", "size"])
t["Доля"] = t["sum"] / t["size"]
t["v"] = t.apply(
    lambda r: f"{int(r['sum'])} из {int(r['size'])} ({r['Доля']:.1%})".replace(".", ","), axis=1
)
s = t["v"].unstack().rename(index={0: "Головные вузы", 1: "Филиалы"})
s.index.name = "Вузы и филиалы"
print(s.to_string())
g = (100 * t["Доля"]).unstack().rename(index={0: "Головные вузы", 1: "Филиалы"})
g.plot.bar(rot=0, xlabel="", ylabel="Доля организаций, %",
           title="Где доля преподавателей 65+ выше доли преподавателей до 40 лет")

u = b.pivot(index="ID", columns="year", values="v")
k = b.drop_duplicates("ID").set_index("ID")["filial"]
q = pd.DataFrame({
    "Доля 65+ стала выше доли до 40 лет": ~u[2018] & u[2024],
    "Доля 65+ перестала быть выше доли до 40 лет": u[2018] & ~u[2024],
}).groupby(k).sum().rename(index={0: "Головные вузы", 1: "Филиалы"})
q.index.name = "Вузы и филиалы, 2018–2024"
print(q.to_string())

plt.show()
