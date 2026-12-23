import json
import csv
from datetime import datetime


INPUT_FILE = "collected_pro_matches.json"
OUTPUT_FILE = "matches.csv"


def load_matches(filename):
    with open(filename, encoding="utf-8") as file:
        return json.load(file)


def clean_matches(matches):
    unique_matches = {}

    for match in matches:
        try:
            match_id = match["match_id"]
            duration = int(match["duration"])
            start_time = int(match["start_time"])
            radiant_score = int(match["radiant_score"])
            dire_score = int(match["dire_score"])

            radiant_win = match["radiant_win"]

            if duration < 1200:
                continue

            if radiant_win not in (True, False):
                continue

            if radiant_score < 0 or dire_score < 0:
                continue

            if start_time <= 0:
                continue

            date = datetime.fromtimestamp(start_time).strftime("%Y-%m-%d")
            month = datetime.fromtimestamp(start_time).strftime("%Y-%m")
            year = datetime.fromtimestamp(start_time).year

            total_kills = radiant_score + dire_score

            if radiant_win:
                winner = "Radiant"
                winner_kills = radiant_score
                loser_kills = dire_score
            else:
                winner = "Dire"
                winner_kills = dire_score
                loser_kills = radiant_score

            unique_matches[match_id] = {
                "match_id": match_id,
                "date": date,
                "month": month,
                "year": year,
                "duration": duration,
                "duration_minutes": round(duration / 60, 2),
                "radiant_win": radiant_win,
                "winner": winner,
                "radiant_score": radiant_score,
                "dire_score": dire_score,
                "total_kills": total_kills,
                "kill_difference": abs(radiant_score - dire_score),
                "kills_per_minute": round(total_kills / (duration / 60), 3),
                "winner_kills": winner_kills,
                "loser_kills": loser_kills,
                "league_name": match.get("league_name") or "Unknown",
                "leagueid": match.get("leagueid"),
                "version": match.get("version")
            }

        except (KeyError, TypeError, ValueError, ZeroDivisionError):
            continue

    return list(unique_matches.values())


def save_matches(matches, filename):
    if not matches:
        raise ValueError("После очистки не осталось данных!")

    fields = list(matches[0].keys())

    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(matches)


def main():
    all_matches = load_matches(INPUT_FILE)

    cleaned = clean_matches(all_matches)

    save_matches(cleaned, OUTPUT_FILE)

    radiant_wins = sum(
        1 for match in cleaned
        if match["radiant_win"]
    )

    dire_wins = len(cleaned) - radiant_wins

    print("Исходных записей:", len(all_matches))
    print("После очистки:", len(cleaned))
    print("Исключено:", len(all_matches) - len(cleaned))

    print("\nРаспределение побед:")
    print("Radiant:", radiant_wins)
    print("Dire:", dire_wins)

    print("\nСредняя длительность:",
          round(sum(m["duration_minutes"] for m in cleaned) / len(cleaned), 2))

    print("Среднее количество убийств:",
          round(sum(m["total_kills"] for m in cleaned) / len(cleaned), 2))

    print("\nCSV сохранён:", OUTPUT_FILE)


if __name__ == "__main__":
    main()