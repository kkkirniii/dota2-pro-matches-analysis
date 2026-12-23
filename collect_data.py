import json
import os
import time
import ssl
import urllib.request
import urllib.parse
import urllib.error


API_URL = "https://api.opendota.com/api/proMatches"

OUTPUT_FILE = "collected_pro_matches.json"

TARGET_MATCHES = 3000
REQUEST_TIMEOUT = 60
MAX_RETRIES = 5
PAUSE_BETWEEN_REQUESTS = 1


def load_saved_matches():
    """Загружает уже собранные матчи, если файл существует."""

    if not os.path.exists(OUTPUT_FILE):
        return {}

    with open(OUTPUT_FILE, encoding="utf-8") as file:
        matches = json.load(file)

    return {
        match["match_id"]: match
        for match in matches
    }


def save_matches(matches):
    """Безопасно сохраняет текущую выборку."""

    temporary_file = OUTPUT_FILE + ".tmp"

    with open(temporary_file, "w", encoding="utf-8") as file:
        json.dump(
            list(matches.values()),
            file,
            ensure_ascii=False,
            indent=4
        )

    os.replace(temporary_file, OUTPUT_FILE)


def fetch_batch(last_match_id=None):
    """Получает одну страницу матчей."""

    params = {}

    if last_match_id is not None:
        params["less_than_match_id"] = last_match_id

    url = API_URL + "?" + urllib.parse.urlencode(params)

    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0",
            "Accept": "application/json"
        }
    )

    with urllib.request.urlopen(
        request,
        timeout=REQUEST_TIMEOUT
    ) as response:

        data = json.loads(
            response.read().decode("utf-8")
        )

    if not isinstance(data, list):
        raise ValueError("API вернул данные неожиданного формата")

    return data


def fetch_with_retry(last_match_id):
    """Повторяет запрос при временной сетевой ошибке."""

    for attempt in range(1, MAX_RETRIES + 1):

        try:
            return fetch_batch(last_match_id)

        except urllib.error.HTTPError as error:

            if error.code not in (429, 500, 502, 503, 504):
                raise

            print(f"HTTP {error.code}. Попытка {attempt}/{MAX_RETRIES}")

        except (
            urllib.error.URLError,
            TimeoutError,
            ssl.SSLError
        ) as error:

            print(
                f"Сетевая ошибка: {error}. "
                f"Попытка {attempt}/{MAX_RETRIES}"
            )

        if attempt < MAX_RETRIES:
            delay = 2 ** attempt
            print(f"Повтор через {delay} сек.")
            time.sleep(delay)

    raise RuntimeError("Не удалось получить данные после повторных попыток")


def collect_data():

    matches = load_saved_matches()

    print("Уже сохранено:", len(matches))

    if len(matches) >= TARGET_MATCHES:
        print("Целевой объём уже собран.")
        return matches

    while len(matches) < TARGET_MATCHES:

        if matches:
            last_match_id = min(matches)
        else:
            last_match_id = None

        batch = fetch_with_retry(last_match_id)

        if not batch:
            print("API больше не возвращает матчи.")
            break

        old_count = len(matches)

        for match in batch:

            if "match_id" not in match:
                continue

            matches[match["match_id"]] = match

        if len(matches) == old_count:
            raise RuntimeError(
                "Новые матчи не получены. "
                "Проверьте пагинацию."
            )

        save_matches(matches)

        print(
            f"Сохранено: {len(matches)} / {TARGET_MATCHES}"
        )

        time.sleep(PAUSE_BETWEEN_REQUESTS)

    return matches


def main():

    try:
        matches = collect_data()

        print("\nСбор завершён.")
        print("Всего уникальных матчей:", len(matches))

        if len(matches) < TARGET_MATCHES:
            print("Выборка меньше запланированной.")

    except Exception as error:

        print("\nСбор остановлен:", error)
        print("Ранее собранные данные сохранены.")
        print("Для продолжения просто запустите программу снова.")


if __name__ == "__main__":
    main()