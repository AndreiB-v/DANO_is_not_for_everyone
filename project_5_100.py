from pathlib import Path
import sys

import pandas as pd
from reportlab.graphics import renderPDF
from reportlab.graphics.charts.lineplots import LinePlot
from reportlab.graphics.shapes import Drawing, String
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

f = Path(sys.argv[1]) if len(sys.argv) > 1 else next(Path("Информация").rglob("*2018-2024.xlsx"))
d = pd.read_excel(f, "panel").query("balanced == 1 and filial == 0").assign(
    wave=lambda x: x.top5_100_1stage + 2*x.top5_100_2stage,
    foreign=lambda x: x.SNGStudentsShare + x.foreignFarStudentsShare,
)
m = d.groupby(["year", "wave"]).median(numeric_only=True)
font = next(p for p in (Path("C:/Windows/Fonts/arial.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")) if p.exists())
pdfmetrics.registerFont(TTFont("Vuz", str(font)))
g = Drawing(1080, 620)
colors = list(map(HexColor, ["#245BA5", "#127B71", "#707E8C"]))
g.add(String(36, 584, "Проект 5-100", fontName="Vuz", fontSize=22))
for i, title in enumerate(["Первая волна", "Вторая волна", "Остальные"]):
    g.add(String(36 + 170*i, 552, title, fontName="Vuz", fillColor=colors[i], fontSize=11))
for i, (metric, title) in enumerate({
    "foreign": "Иностранные студенты, %",
    "foreignFacultyShare": "Иностранные НПР, %",
    "ScopusPapersPer100Faculty": "Публикации Scopus на 100 НПР",
    "RINZPapersPer100Faculty": "Публикации РИНЦ на 100 НПР",
    "RINZCitesPer100Faculty": "Цитирования РИНЦ на 100 НПР",
    "studentsPerFaculty": "Студентов на преподавателя",
}.items()):
    x, y = 44 + 350*(i % 3), 65 + 245*(1 - i//3)
    a = m[metric].unstack().dropna(how="all")
    p = LinePlot()
    p.x, p.y, p.width, p.height = x, y, 288, 179
    p.data = [list(a[k].dropna().items()) for k in (1, 2, 0)]
    p.xValueAxis.valueSteps = list(a.index)
    p.xValueAxis.labelTextFormat = "%d"
    for j, color in enumerate(colors):
        p.lines[j].strokeColor = color
        p.lines[j].strokeWidth = 2
    g.add(p)
    g.add(String(x, y+195, title, fontName="Vuz", fontSize=12))
renderPDF.drawToFile(g, "Проект 5-100.pdf")

t = d.pivot(index=["wave", "ID"], columns="year",
            values=["uniIncomeAll", "RnDVolume", "students", "grantsPer100Faculty"])
a, b = [t.xs(year, axis=1, level="year") for year in (2020, 2024)]
print((100*(b/a.where(a > 0) - 1)).groupby(level="wave").median().round(1))
