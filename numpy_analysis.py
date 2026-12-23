import csv
import numpy as np


def load_data(filename):
    with open(filename, encoding="utf-8") as file:
        reader = csv.DictReader(file)
        return list(reader)


def analyze_numpy(matches):
    kills = np.array(
        [int(match["total_kills"]) for match in matches]
    )

    print("1. Массив общего количества убийств")
    print(kills)

    print("\n2. Размерность массива")
    print("Shape:", kills.shape)

    print("\n3. Среднее количество убийств")
    print("Mean:", np.mean(kills))

    print("\n4. Максимальное количество убийств")
    print("Max:", np.max(kills))

    print("\n5. Количество матчей выше среднего")
    print("Count:", np.sum(kills > np.mean(kills)))

    data = np.array([
        [
            int(match["radiant_score"]),
            int(match["dire_score"])
        ]
        for match in matches
    ])

    print("\n6. Двумерный массив убийств команд")
    print(data)

    print("\n7. Размерность двумерного массива")
    print("Shape:", data.shape)

    print("\n8. Первые три строки и два столбца")
    print(data[:3, :2])


def main():
    matches = load_data("matches.csv")
    analyze_numpy(matches)


if __name__ == "__main__":
    main()