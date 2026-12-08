from pathlib import Path

import numpy as np
import pandas as pd


_name = "Панель_вузы_Мониторинг_2018-2024.xlsx"
_path = (Path(__file__).resolve().parent / "Информация" /
         "Панель российских вузов,2018-2024" / _name)
if not _path.exists():
    _path = Path.home() / "Downloads" / "Панель_вузы_Мониторинг_2018-2024 (2).xlsx"

_d = pd.read_excel(_path, sheet_name="panel")
_d = _d.query("balanced == 1 and filial == 0")
_d = _d.query("priority2030_stage1 == 1 or priority2030 == 0")
_u = _d.query("year == 2020").set_index("ID")
_group = _u.priority2030_stage1
_names = {
    "uniIncomeAll": "Доходы",
    "uniAllIncomesPerStudent": "Доходы на студента",
    "RnDVolume": "НИОКР",
    "RnDIncomesInTotalIncomes": "Доля НИОКР",
    "averageWageFacultyTeaching": "Зарплаты",
    "uniIncomeGovBudgetShare": "Федеральные",
    "uniIncomeOutBudgetShare": "Внебюджетные",
}
_p = _d.rename(columns=_names).pivot(index="ID", columns="year", values=list(_names.values()))
_x, _y = (_p.xs(t, level="year", axis=1) for t in (2020, 2024))


def _рост(x, y, лет=1):
    return 100 * ((y / x.where(x > 0)) ** (1 / лет) - 1)


рост = _рост(_x, _y)[["Доходы", "Доходы на студента", "НИОКР", "Зарплаты"]]
доля = _y["Доля НИОКР"] - _x["Доля НИОКР"]
_m = _p["Доходы"].groupby(_group).median()
разрыв = _m.loc[1] / _m.loc[0]
темпы = pd.DataFrame({
    "2018–2020": _рост(_p["Доходы"][2018], _x["Доходы"], 2),
    "2020–2024": _рост(_x["Доходы"], _y["Доходы"], 4),
})
без_5_100 = _u.top5_100.eq(0)
крупные = _u.students.gt(_u.students.quantile(2 / 3))
_f = ["Федеральные", "Внебюджетные"]
источники = _рост(_x[_f].mul(_x["Доходы"], axis=0), _y[_f].mul(_y["Доходы"], axis=0))


def интервал(v):
    rng = np.random.default_rng(42)

    def медианы(z):
        z = z.dropna().to_numpy()
        return np.median(rng.choice(z, (20000, len(z))), axis=1)

    z = медианы(v[_group.eq(1)]) - медианы(v[_group.eq(0)])
    return np.quantile(z, [.025, .975, .05, .95]).reshape(2, 2).round(2)


def график(v, единица="Рост, %", интервалы=0):
    import matplotlib.pyplot as plt

    m = v.groupby(_group).median().reindex([1, 0])
    m = m.rename(index={1: "Первая волна", 0: "Вне программы"})
    with plt.style.context("default"):
        ax = m.T.plot.barh(xlabel=единица, ylabel="", color=["#2364A3", "#148079"])
        ax.invert_yaxis()
        for b in ax.containers:
            ax.bar_label(b, fmt="%.2f", padding=3)
        plt.tight_layout()
        plt.show()
    if интервалы:
        print(интервал(v)[:интервалы])


def линия(v, единица):
    import matplotlib.pyplot as plt

    with plt.style.context("default"):
        v.plot(marker="o", ylabel=единица, xlabel="Год", color="#2364A3")
        plt.tight_layout()
        plt.show()
