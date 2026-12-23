import csv
import os
from collections import defaultdict

import matplotlib.pyplot as plt


def load_data(filename):
    with open(filename, encoding="utf-8") as file:
        return list(csv.DictReader(file))


def create_charts(matches):
    os.makedirs("charts", exist_ok=True)

    # Подготовка данных
    monthly_kills = defaultdict(list)
    tournament_kills = defaultdict(list)

    durations = []
    total_kills = []

    for match in matches:
        month = match["month"]
        league = match["league_name"]
        kills = int(match["total_kills"])
        duration = float(match["duration_minutes"])

        monthly_kills[month].append(kills)
        tournament_kills[league].append(kills)

        durations.append(duration)
        total_kills.append(kills)

    # 1. Линейный график: среднее количество убийств по месяцам
    months = sorted(monthly_kills.keys())
    monthly_averages = [
        sum(monthly_kills[month]) / len(monthly_kills[month])
        for month in months
    ]

    plt.figure(figsize=(10, 5))
    plt.plot(months, monthly_averages, marker="o")
    plt.title("Average kills by month")
    plt.xlabel("Month")
    plt.ylabel("Average kills")
    plt.xticks(rotation=45)
    plt.grid()
    plt.tight_layout()
    plt.savefig("charts/line_over_time.png")
    plt.close()

    # 2. Столбчатая диаграмма: среднее количество убийств по турнирам
    # Учитываем только турниры минимум с 20 матчами
    tournament_averages = {
        league: sum(kills) / len(kills)
        for league, kills in tournament_kills.items()
        if len(kills) >= 20
    }

    top_tournaments = sorted(
        tournament_averages.items(),
        key=lambda item: item[1],
        reverse=True
    )[:10]

    names = [item[0] for item in top_tournaments]
    averages = [item[1] for item in top_tournaments]

    plt.figure(figsize=(12, 6))
    plt.bar(names, averages)
    plt.title("Top 10 tournaments by average kills")
    plt.xlabel("Tournament")
    plt.ylabel("Average kills")
    plt.xticks(rotation=45, ha="right")
    plt.ylim(bottom=0)
    plt.grid(axis="y")
    plt.tight_layout()
    plt.savefig("charts/bar_by_tournament.png")
    plt.close()

    # 3. Гистограмма: распределение количества убийств
    plt.figure(figsize=(10, 5))
    plt.hist(total_kills, bins=20, edgecolor="black")
    plt.title("Distribution of total kills")
    plt.xlabel("Total kills")
    plt.ylabel("Number of matches")
    plt.grid(axis="y")
    plt.tight_layout()
    plt.savefig("charts/histogram_total_kills.png")
    plt.close()

    # 4. Диаграмма рассеяния: длительность и количество убийств
    plt.figure(figsize=(10, 5))
    plt.scatter(durations, total_kills, alpha=0.5)
    plt.title("Match duration vs total kills")
    plt.xlabel("Duration (minutes)")
    plt.ylabel("Total kills")
    plt.grid()
    plt.tight_layout()
    plt.savefig("charts/scatter_duration_kills.png")
    plt.close()

    print("Все четыре графика успешно сохранены в папке charts.")


def main():
    matches = load_data("matches.csv")
    create_charts(matches)


if __name__ == "__main__":
    main()