import csv
from database import get_tasks


def export_to_csv(filename="tasks_export.csv"):
    tasks = get_tasks()
    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["ID", "Задача", "Создано", "Выполнено", "Приоритет"])

        for t in tasks:
            writer.writerow(t)

    return filename
