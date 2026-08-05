import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import mannwhitneyu

# -----------------------------
# Исходные данные
# -----------------------------
group1 = [12, 15, 14, 18, 19, 21, 20, 17, 16, 18, 22, 23, 24]
group2 = [8, 10, 11, 12, 13, 14, 15, 11, 10, 9, 12, 13, 14]

# -----------------------------
# Построение Boxplot
# -----------------------------
fig, ax = plt.subplots(figsize=(8, 6))

fig.canvas.manager.set_window_title("Boxplot Analysis")

box = ax.boxplot(
    [group1, group2],
    tick_labels=["Выборка 1", "Выборка 2"],
    patch_artist=True,
    notch=True,              # необычный Boxplot с выемкой
    showmeans=True           # отображение среднего значения
)

# Цвета ящиков
colors = ["skyblue", "lightgreen"]
for patch, color in zip(box["boxes"], colors):
    patch.set_facecolor(color)

ax.set_title("Диаграмма размаха")
ax.set_ylabel("Значение")
ax.grid(True, linestyle="--", alpha=0.6)

# -----------------------------
# U-критерий Манна—Уитни
# -----------------------------
u_stat, p_value = mannwhitneyu(group1, group2, alternative="two-sided")

print(f"U-статистика = {u_stat:.3f}")
print(f"p-value = {p_value:.5f}")

alpha = 0.05

if p_value < alpha:
    print(f"Различия статистически значимы (p < {alpha})")
else:
    print(f"Статистически значимых различий нет (p ≥ {alpha})")

plt.show()
