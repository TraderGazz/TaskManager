from database import get_tasks


# Определяем порядок приоритетов
priority_order = {
    "срочно": 1,
    "важно": 2,
    "школа": 3,
    "дом": 4,
    "обычно": 5
}


def sort_by_priority():
    tasks = get_tasks()
    return sorted(tasks, key=lambda x: priority_order.get(x[4], 99))


def sort_by_status():
    tasks = get_tasks()
    return sorted(tasks, key=lambda x: x[3])


def sort_by_date():
    tasks = get_tasks()
    return sorted(tasks, key=lambda x: x[0])


def sort_by_name():
    tasks = get_tasks()
    return sorted(tasks, key=lambda x: x[1].lower())
