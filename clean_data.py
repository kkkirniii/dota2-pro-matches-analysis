import json
import csv


def load_matches(filename):
    with open(filename, encoding="utf-8") as file:
        return json.load(file)


def clean_matches(matches):
    unique_matches = {}

    for match in matches:
        if match["duration"] < 1200:
            continue

        if match["radiant_win"] is None:
            continue

        unique_matches[match["match_id"]] = match

    return list(unique_matches.values())


def save_matches(matches, filename):
    fields = [
        "match_id",
        "radiant_win",
        "start_time",
        "duration",
        "leagueid",
        "radiant_score",
        "dire_score"
    ]

    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()

        for match in matches:
            writer.writerow({
                field: match.get(field)
                for field in fields
            })


all_matches = load_matches("collected_pro_matches.json")
cleaned = clean_matches(all_matches)

save_matches(cleaned, "matches.csv")

radiant_wins = sum(1 for m in cleaned if m["radiant_win"])
dire_wins = len(cleaned) - radiant_wins

print("Всего получено:", len(all_matches))
print("После очистки:", len(cleaned))
print("Побед Radiant:", radiant_wins)
print("Побед Dire:", dire_wins)