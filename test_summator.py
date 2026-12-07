from math import isclose


# список случаев
test_cases = [
    {
        "name": "Одно положительное целое",
        "text": "5\n",
        "expected_sum": 5,
    },
    {
        "name": "Одно отрицательное дробное",
        "text": "-2.5\n",
        "expected_sum": -2.5,
    },
    {
        "name": "Одно нулевое значение",
        "text": "0\n",
        "expected_sum": 0,
    },
    {
        "name": "Несколько положительных целых",
        "text": "1 2 3\n",
        "expected_sum": 6,
    },
    {
        "name": "Несколько отрицательных целых",
        "text": "-1 -2 -3\n",
        "expected_sum": -6,
    },
    {
        "name": "Несколько нулей",
        "text": "0 0 0\n",
        "expected_sum": 0,
    },
    {
        "name": "Несколько положительных дробных",
        "text": "1.5 2.5\n",
        "expected_sum": 4,
    },
    {
        "name": "Несколько отрицательных дробных",
        "text": "-1.5 -2.25\n",
        "expected_sum": -3.75,
    },
    {
        "name": "Смешанные числа, положительная сумма",
        "text": "-1.5 2 0\n",
        "expected_sum": 0.5,
    },
    {
        "name": "Смешанные числа, отрицательная сумма",
        "text": "1.5 -2 0\n",
        "expected_sum": -0.5,
    },
    {
        "name": "Смешанные числа, нулевая сумма",
        "text": "-1.5 1.5 0\n",
        "expected_sum": 0,
    },
    {
        "name": "Дробная арифметика",
        "text": "0.1 0.2\n",
        "expected_sum": 0.3,
    },
    {
        "name": "Большое количество чисел",
        "text": "1 " * 10_000,
        "expected_sum": 10_000,
    },
]


# в поле input_text мы вставляем текст этого случая
# "1.0" это позиция вставки, это первая строка, перед первым символом
def start_test(app, case):
    app.on_clear()
    app.input_text.insert("1.0", case["text"])
    app.on_compute() # вызываем обработчик кнопки вычислить
    # app.input_text это поле ввода чисел
    # insert вставляет в него текст
    # "1.0" это в самое начало поля,
    # а case["text"] это текст выбранного тестового случая


def check_result(app, case):
    result_text = app.result_var.get()

    if result_text == "":
        return None

    try:
        actual_sum = float(result_text)
    except ValueError:
        return False

    return isclose(
        actual_sum,
        case["expected_sum"],
        rel_tol=1e-12,
        abs_tol=1e-12,
    )


# читаем текст из поля результата
# если поле пустое возвращаем None чтобы продолжить ожидание
# пробуем превратить текст в число
# если это невозможно возвращаем False
# сравниваем полученное число с ожидаемой суммой
# rel_tol задает погрешность относительно величины чисел
# abs_tol задает абсолютную погрешность в том числе около нуля
# возвращаем True если числа совпали в пределах допуска
# иначе возвращаем False
