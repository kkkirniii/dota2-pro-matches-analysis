import json
import csv


def load_matches(filename):
    with open(filename, encoding="utf-8") as file:
        return json.load(file)


def clean_matches(matches):
    unique_matches = {}

    for match in matches:
        if match["duration"] < 600:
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
        "game_mode",
        "lobby_type",
        "avg_rank_tier",
        "num_rank_tier"
    ]

    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()

        for match in matches:
            writer.writerow({field: match.get(field) for field in fields})


first = load_matches("source.json")
second = load_matches("source_old.json")

all_matches = first + second
cleaned = clean_matches(all_matches)

save_matches(cleaned, "matches.csv")

print("Всего получено:", len(all_matches))
print("После очистки:", len(cleaned))