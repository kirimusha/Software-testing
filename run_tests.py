import tkinter as tk
from summator import SummatorApp
from test_summator import test_cases, start_test, check_result
from time import monotonic

# подключаем tkinter для работы с окном
# класс SummatorApp создает интерфейс сумматора
# из test_summator берем случаи и функции запуска и проверки
# monotonic нужен чтобы ограничить время ожидания результата

# /opt/homebrew/bin/python3.14 run_tests.py


GREEN = "\033[32m"
RED = "\033[31m"
RESET = "\033[0m"

# сохраняем команды для зеленого и красного цвета
# RESET возвращает обычный цвет после вывода статуса


def print_result(name, passed):
    if passed:
        print(f"{GREEN}PASSED{RESET} {name}")
    else:
        print(f"{RED}FAILED{RESET} {name}")


def main():
    root = tk.Tk()
    app = SummatorApp(root)

    # мы создаем окно
    # потом добавляем в него поля и кнопки
    # через переменную app наш тест позже
    # будет управлять полями и кнопками

    cases = iter(test_cases)

    # создаем итератор чтобы брать случаи из списка по одному
    # он запоминает на каком месте списка мы остановились

    def wait_result(case, deadline):
        passed = check_result(app, case)

        if passed is not None:
            print_result(case["name"], passed)
            root.after(500, run_case)
        elif monotonic() >= deadline:
            print_result(case["name"], False)
        else:
            root.after(100, wait_result, case, deadline)

    # получаем результат проверки текущего случая
    # None означает что поле результата пока пустое
    # True означает правильную сумму а False неправильный ответ
    # если ответ уже есть выводим статус
    # и через 500 миллисекунд запускаем следующий случай
    # если время ожидания вышло выводим FAILED
    # иначе через 100 миллисекунд снова вызываем wait_result
    # передаем ей тот же случай и тот же срок окончания ожидания

    def run_case():
        case = next(cases, None)

        if case is None:
            return

        deadline = monotonic() + 5 # monotonic() возвращает текущее показание часов в секундах
        start_test(app, case)
        wait_result(case, deadline)

    # берем следующий случай из итератора
    # если случаи закончились получаем None
    # тогда return завершает этот вызов функции
    # иначе запоминаем срок окончания ожидания через пять секунд
    # запускаем случай и начинаем ждать результат

    root.after(1000, run_case)

    root.mainloop()
    # сначала создаются окно, список случаев и функция
    # а затем планируется запуск теста и включается обработка событий



if __name__ == "__main__":
    main()


# запускаем main только при запуске этого файла
# при импорте из другого файла main автоматически не вызывается
