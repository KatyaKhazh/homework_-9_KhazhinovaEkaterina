import sys
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


def load_events_json(path: Path) -> pd.DataFrame:
    """
    Загружает JSON с событиями в DataFrame.

    Поддерживает 2 формата:
    1) {"events": [ {...}, {...} ]}
    2) [ {...}, {...} ]  или уже "плоский" JSON, который pd.read_json читает сразу как таблицу
    """
    data = pd.read_json(path)

    # Формат 1: один столбец "events", внутри список словарей
    if isinstance(data, pd.DataFrame) and "events" in data.columns:
        df = pd.DataFrame(data["events"].tolist())
        return df

    # Формат 2: уже таблица
    if isinstance(data, pd.DataFrame):
        return data

    # На всякий случай (редко): если вдруг вернулся Series/объект
    return pd.DataFrame(data)


def main() -> int:
    # Имя файла можно передать аргументом:
    # python analysis.py events1.json
    filename = sys.argv[1] if len(sys.argv) > 1 else "events1.json"

    path = Path(filename)
    if not path.exists():
        # Попробуем альтернативное имя
        alt = Path("events.json")
        if alt.exists():
            path = alt
        else:
            print(f"❌ Не найден файл данных: {filename} (и также не найден events.json)")
            print("Проверь, что файл лежит рядом с analysis.py, и что имя файла верное.")
            return 1

    # 1) Загрузка данных
    df = load_events_json(path)

    # 2) Мини-проверки
    print(f"✅ Файл: {path}")
    print(f"✅ Размер датафрейма: {df.shape[0]} строк × {df.shape[1]} столбцов")
    print("\nПервые 5 строк:")
    print(df.head())

    if "signature" not in df.columns:
        print("\n❌ В данных нет столбца 'signature'.")
        print(f"Доступные столбцы: {list(df.columns)}")
        return 2

    # 3) Анализ распределения
    counts = df["signature"].value_counts()
    print("\nРаспределение по signature (топ-20):")
    print(counts.head(20))

    # 4) Сохранение таблицы распределения в CSV (удобно для отчёта)
    out_csv = Path("signature_counts.csv")
    counts.to_csv(out_csv, header=["count"])
    print(f"\n✅ Сохранено распределение в {out_csv}")

    # 5) Визуализация и сохранение в PNG
    plt.figure(figsize=(12, 6))
    sns.countplot(data=df, x="signature", order=counts.index)

    plt.title("Распределение типов событий информационной безопасности")
    plt.xlabel("signature")
    plt.ylabel("count")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()

    out_png = Path("signature_distribution.png")
    plt.savefig(out_png, dpi=150)
    print(f"✅ График сохранён в {out_png}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
