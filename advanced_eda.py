import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid", palette="muted", font_scale=1.1)
plt.rcParams['figure.dpi'] = 150
plt.rcParams['savefig.dpi'] = 300
plt.rcParams['font.family'] = 'sans-serif'

DATA_PATH = "data/Панель_вузы_Мониторинг_2018-2024 (3).xlsx"

print("Загрузка данных...")
df = pd.read_excel(DATA_PATH)
print(f"Загружено: {df.shape[0]} строк, {df.shape[1]} колонок")

print("\n1. СБАЛАНСИРОВАННОСТЬ ПАНЕЛИ")
years_present = df.groupby('ID')['year'].nunique()
panel_balance = years_present.value_counts().sort_index(ascending=False)
print("Распределение вузов по количеству лет в выборке:")
print(panel_balance)

plt.figure(figsize=(8, 5))
sns.barplot(x=panel_balance.index.astype(str), y=panel_balance.values, palette="Blues_r")
plt.title('Сбалансированность панели', fontweight='bold')
plt.xlabel('Количество лет в датасете')
plt.ylabel('Количество вузов')
plt.savefig('01_panel_balance.png', bbox_inches='tight')
plt.show()

print("\n2. АНАЛИЗ КОНЦЕНТРАЦИИ РЕСУРСОВ (2024 год)")
df_2024 = df[df['year'] == 2024].dropna(subset=['uniIncomeAll', 'RINZPapersPer100Faculty', 'workers'])
top_10_pct = int(len(df_2024) * 0.1)

df_sorted_income = df_2024.sort_values('uniIncomeAll', ascending=False)
top_income_share = df_sorted_income['uniIncomeAll'].iloc[:top_10_pct].sum() / df_sorted_income['uniIncomeAll'].sum() * 100

df_2024['RINZ_Absolute'] = (df_2024['RINZPapersPer100Faculty'] * df_2024['workers']) / 100
df_sorted_papers = df_2024.sort_values('RINZ_Absolute', ascending=False)
top_papers_share = df_sorted_papers['RINZ_Absolute'].iloc[:top_10_pct].sum() / df_sorted_papers['RINZ_Absolute'].sum() * 100

print(f"Топ-10% вузов концентрируют {top_income_share:.1f}% всех доходов.")
print(f"Топ-10% вузов концентрируют {top_papers_share:.1f}% всех статей RINZ.")

fig, ax = plt.subplots(figsize=(8, 5))
sns.barplot(x=['Доходы', 'Публикации RINZ'], y=[top_income_share, top_papers_share], palette=['#FF9999', '#66B2FF'], ax=ax)
ax.set_ylim(0, 100)
ax.set_title('Доля ресурсов в топ-10% вузов (2024 г.)', fontweight='bold')
for i, v in enumerate([top_income_share, top_papers_share]):
    ax.text(i, v + 2, f"{v:.1f}%", ha='center', fontweight='bold', fontsize=12)
plt.savefig('02_concentration.png', bbox_inches='tight')
plt.show()

print("\n3. ПРОВЕРКА ЛОВУШКИ НОРМИРОВКИ")
corr_size_eff = df_2024['workers'].corr(df_2024['RINZPapersPer100Faculty'])
print(f"Корреляция между размером вуза и статьями на 100 НПР: {corr_size_eff:.3f}")

plt.figure(figsize=(8, 5))
sns.regplot(data=df_2024, x='workers', y='RINZPapersPer100Faculty', scatter_kws={'alpha':0.3, 's':20}, line_kws={'color':'red'})
plt.xscale('log')
plt.title('Размер вуза (лог) vs Научная отдача на 100 сотрудников', fontweight='bold')
plt.xlabel('Численность НПР (логарифмическая шкала)')
plt.ylabel('Статьи RINZ на 100 НПР')
plt.savefig('03_normalization_trap.png', bbox_inches='tight')
plt.show()

print("\n4. ВРЕМЕННАЯ ДИНАМИКА (2018-2024)")
plt.figure(figsize=(10, 6))
sns.lineplot(data=df, x='year', y='RINZPapersPer100Faculty', errorbar=('ci', 95), marker='o', linewidth=2.5)
plt.title('Динамика научной продуктивности (медиана с 95% ДИ)', fontweight='bold')
plt.xlabel('Год')
plt.ylabel('Статьи RINZ на 100 НПР')
plt.xticks(df['year'].unique())
plt.savefig('04_temporal_dynamics.png', bbox_inches='tight')
plt.show()

print("\nРЕЗЮМЕ РАЗВЕДОЧНОГО АНАЛИЗА")
print(f"1. Панель частично сбалансирована: {panel_balance.get(7, 0)} вузов присутствуют все 7 лет.")
print(f"2. Высокая концентрация: Топ-10% вузов забирают >{top_income_share:.0f}% доходов.")
print(f"3. Ловушка нормировки: Корреляция размера и эффективности = {corr_size_eff:.3f}.")
print("Анализ завершен успешно!")
