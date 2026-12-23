import json
import time
import urllib.request
import urllib.parse


TARGET_MATCHES = 1000
BATCH_SIZE = 100
API_URL = "https://api.opendota.com/api/proMatches"
OUTPUT_FILE = "collected_pro_matches.json"

def get_matches(last_match_id=None):
    params = {}

    if last_match_id is not None:
        params["less_than_match_id"] = last_match_id

    url = API_URL + "?" + urllib.parse.urlencode(params)

    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0"
        }
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        data = json.loads(response.read().decode("utf-8"))

    return data


def collect_data():
    matches = []
    last_match_id = None

    while len(matches) < TARGET_MATCHES:
        try:
            batch = get_matches(last_match_id)

            if not batch:
                print("API больше не возвращает записи.")
                break

            matches.extend(batch)

            last_match_id = batch[-1]["match_id"]

            print(
                f"Получено: {len(matches)} / {TARGET_MATCHES}"
            )

            time.sleep(1)

        except Exception as error:
            print("Ошибка:", error)
            break

    unique_matches = {
        match["match_id"]: match
        for match in matches
    }

    return list(unique_matches.values())


def save_data(matches):
    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(matches, file, ensure_ascii=False, indent=4)


def main():
    matches = collect_data()

    save_data(matches)

    print("\nСбор завершён!")
    print("Всего уникальных записей:", len(matches))


if __name__ == "__main__":
    main()