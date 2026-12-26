import csv
import os
import requests
import numpy as np
import matplotlib.pyplot as plt

CSV_FILE = "life_expectancy_ua_pl.csv"
URL = "https://api.worldbank.org/v2/country/UA;PL/indicator/SP.DYN.LE00.IN?date=1991:2019&format=json&per_page=100"


def prepare_csv(filename):
    if os.path.exists(filename):
        return
    try:
        response = requests.get(URL, timeout=15)
        if response.status_code != 200:
            print(f"Помилка запиту: {response.status_code}")
            return
        json_data = response.json()
        rows = []
        for item in json_data[1]:
            rows.append({
                "Country": item["country"]["value"],
                "Year": int(item["date"]),
                "Value": item["value"]
            })
        rows.sort(key=lambda r: (r["Country"], r["Year"]))
        with open(filename, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["Country", "Year", "Value"], delimiter=";")
            writer.writeheader()
            writer.writerows(rows)
        print(f"Файл {filename} створено з API Світового банку.")
    except (requests.RequestException, OSError, KeyError, IndexError) as e:
        print(f"Не вдалося створити {filename}: {e}")


def load_data_from_csv(filename):
    data = {}
    try:
        with open(filename, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f, delimiter=";")
            for row in reader:
                if row["Value"] in ("", None, "None"):
                    continue
                country = row["Country"]
                year = int(row["Year"])
                value = float(row["Value"])
                data.setdefault(country, {})[year] = value
        return data
    except FileNotFoundError:
        print(f"Помилка: файл {filename} не знайдено!")
        return None
    except (OSError, ValueError, KeyError) as e:
        print(f"Помилка читання файлу {filename}: {e}")
        return None


def plot_line_chart(years, ua_vals, pl_vals):
    plt.figure(figsize=(9, 5))
    plt.plot(years, ua_vals, label="Ukraine", marker="o", markersize=4)
    plt.plot(years, pl_vals, label="Poland", marker="s", markersize=4)
    plt.title("Life expectancy at birth, total (years): Ukraine vs Poland", fontsize=13)
    plt.xlabel("Year", fontsize=11)
    plt.ylabel("Life expectancy (years)", fontsize=11)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()


def plot_bar_chart(country, years, values):
    plt.figure(figsize=(10, 5))
    plt.bar(years, values, width=0.7)
    plt.title(f"Life expectancy at birth, total (years): {country}", fontsize=13)
    plt.xlabel("Year", fontsize=11)
    plt.ylabel("Life expectancy (years)", fontsize=11)
    plt.xticks(years, rotation=45)
    plt.grid(axis="y", linestyle="--", alpha=0.7)
    plt.tight_layout()
    plt.show()


def plot_pie_chart(year, ua_val, pl_val):
    values = np.array([ua_val, pl_val])
    labels = ["Ukraine", "Poland"]

    def fmt(pct, allvals):
        absolute = np.round(pct / 100 * np.sum(allvals), 2)
        return f"{pct:.1f}%\n({absolute} yrs)"

    plt.figure(figsize=(6, 6))
    wedges, texts, autotexts = plt.pie(
        values,
        labels=labels,
        autopct=lambda pct: fmt(pct, values),
        startangle=90
    )
    plt.title(f"Life expectancy comparison: Ukraine vs Poland ({year})", fontsize=13)
    plt.setp(autotexts, size=10, weight="bold")
    plt.tight_layout()
    plt.show()


def main():
    prepare_csv(CSV_FILE)
    data = load_data_from_csv(CSV_FILE)
    if not data or "Ukraine" not in data or "Poland" not in data:
        print("Недостатньо даних для побудови графіків.")
        return

    years = np.array(sorted(set(data["Ukraine"]).intersection(data["Poland"])))
    ua_vals = np.array([data["Ukraine"][y] for y in years])
    pl_vals = np.array([data["Poland"][y] for y in years])

    plot_line_chart(years, ua_vals, pl_vals)

    available_countries = {c.lower(): c for c in data.keys()}
    while True:
        user_country = input(f"Введіть країну для стовпчастої діаграми ({', '.join(data.keys())}): ").strip()
        if user_country.lower() in available_countries:
            selected = available_countries[user_country.lower()]
            break
        print("Такої країни немає в даних. Спробуйте ще раз.")

    sel_vals = np.array([data[selected][y] for y in years])
    plot_bar_chart(selected, years, sel_vals)

    while True:
        raw_year = input(f"Введіть рік для кругової діаграми ({years[0]}–{years[-1]}): ").strip()
        try:
            selected_year = int(raw_year)
            if selected_year in data["Ukraine"] and selected_year in data["Poland"]:
                break
            print("Дані за цей рік відсутні.")
        except ValueError:
            print("Введіть коректне ціле число (рік).")

    plot_pie_chart(selected_year, data["Ukraine"][selected_year], data["Poland"][selected_year])


if __name__ == "__main__":
    main()