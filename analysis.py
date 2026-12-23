import csv
import os
from collections import defaultdict


INPUT_FILE = "matches.csv"
OUTPUT_FILE = "results/answers.txt"


def load_data(filename):
    """Загружает данные из CSV."""

    with open(filename, encoding="utf-8") as file:
        reader = csv.DictReader(file)
        return list(reader)


def calculate_basic_stats(matches):
    """Количество матчей, сумма и среднее числовых показателей."""

    count = len(matches)

    total_kills = sum(
        int(match["total_kills"])
        for match in matches
    )

    average_kills = total_kills / count

    average_duration = sum(
        float(match["duration_minutes"])
        for match in matches
    ) / count

    return count, total_kills, average_kills, average_duration


def find_top_league(matches):
    """Находит турнир с наибольшим средним количеством убийств."""

    league_stats = defaultdict(list)

    for match in matches:
        league_stats[match["league_name"]].append(
            int(match["total_kills"])
        )

    averages = {
        league: sum(kills) / len(kills)
        for league, kills in league_stats.items()
    }

    return max(averages.items(), key=lambda item: item[1])


def analyze_by_month(matches):
    """Считает количество матчей по месяцам."""

    monthly_stats = defaultdict(int)

    for match in matches:
        monthly_stats[match["month"]] += 1

    return sorted(monthly_stats.items())


def compare_winners(matches):
    """Сравнивает показатели матчей по победившей стороне."""

    groups = defaultdict(list)

    for match in matches:
        groups[match["winner"]].append(
            int(match["total_kills"])
        )

    result = {}

    for winner, kills in groups.items():
        result[winner] = {
            "matches": len(kills),
            "average_kills": sum(kills) / len(kills)
        }

    return result


def calculate_kills_per_minute(matches):
    """Рассчитывает среднее количество убийств в минуту."""

    values = []

    for match in matches:
        total_kills = (
            int(match["radiant_score"])
            + int(match["dire_score"])
        )

        duration = float(match["duration_minutes"])

        values.append(total_kills / duration)

    return sum(values) / len(values)


def format_results(matches):
    """Формирует текстовый отчёт."""

    count, total_kills, average_kills, average_duration = (
        calculate_basic_stats(matches)
    )

    top_league, top_average = find_top_league(matches)

    monthly_stats = analyze_by_month(matches)

    winner_stats = compare_winners(matches)

    average_kpm = calculate_kills_per_minute(matches)

    lines = []

    lines.append("АНАЛИЗ ПРОФЕССИОНАЛЬНЫХ МАТЧЕЙ DOTA 2")
    lines.append("=" * 50)

    lines.append("\n1. ОБЩАЯ СТАТИСТИКА")
    lines.append(f"Количество матчей: {count}")
    lines.append(f"Суммарное количество убийств: {total_kills}")
    lines.append(f"Среднее количество убийств: {average_kills:.2f}")
    lines.append(f"Средняя длительность: {average_duration:.2f} минут")

    lines.append("\n2. ТУРНИР С НАИБОЛЬШИМ СРЕДНИМ КОЛИЧЕСТВОМ УБИЙСТВ")
    lines.append(f"Турнир: {top_league}")
    lines.append(f"Среднее количество убийств: {top_average:.2f}")

    lines.append("\n3. КОЛИЧЕСТВО МАТЧЕЙ ПО МЕСЯЦАМ")

    for month, matches_count in monthly_stats:
        lines.append(f"{month}: {matches_count}")

    lines.append("\n4. СРАВНЕНИЕ ПОБЕДИВШИХ СТОРОН")

    for winner, stats in winner_stats.items():
        lines.append(
            f"{winner}: {stats['matches']} матчей, "
            f"среднее количество убийств: "
            f"{stats['average_kills']:.2f}"
        )

    lines.append("\n5. СРАВНЕНИЕ ПОКАЗАТЕЛЕЙ")
    if "Radiant" in winner_stats and "Dire" in winner_stats:
        difference = (
            winner_stats["Radiant"]["average_kills"]
            - winner_stats["Dire"]["average_kills"]
        )

        lines.append(
            f"Разница среднего количества убийств "
            f"между победителями Radiant и Dire: {difference:.2f}"
        )

    lines.append("\n6. ПРОИЗВОДНАЯ МЕТРИКА")
    lines.append(
        f"Среднее количество убийств в минуту: {average_kpm:.2f}"
    )

    return "\n".join(lines)


def save_results(text, filename):
    """Сохраняет результаты в текстовый файл."""

    os.makedirs(os.path.dirname(filename), exist_ok=True)

    with open(filename, "w", encoding="utf-8") as file:
        file.write(text)


def main():
    matches = load_data(INPUT_FILE)

    if not matches:
        print("CSV не содержит данных.")
        return

    results = format_results(matches)

    print(results)

    save_results(results, OUTPUT_FILE)

    print(f"\nРезультаты сохранены в {OUTPUT_FILE}")


if __name__ == "__main__":
    main()