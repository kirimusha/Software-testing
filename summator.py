#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Сумматор: приложение подсчитывает сумму чисел в текстовом файле или сумму аргументов командной строки.

Режимы:
  CLI:  python summator.py [опции] <файл | числа...>
  GUI:  python summator.py --gui
"""

import argparse
import os
import re
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

VERSION = "1.0.0"
MAX_VALUE = 10 ** 300

# Число: целое или вещественное, опционально со знаком и экспонентой.
# Разделители: пробелы, переводы строк, запятая, точка с запятой.
NUMBER_RE = re.compile(
    r"[-+]?(\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?"
)


class InputError(Exception):
    """Ошибка входных данных (код возврата 1)."""

    def __init__(self, message, position=None):
        super().__init__(message)
        self.position = position  # (строка, столбец) или номер аргумента


class ReadError(Exception):
    """Ошибка чтения файла (код возврата 2)."""


def extract_numbers(text, skip_invalid=False):
    """Извлекает числа из текста.

    Возвращает (числа, предупреждения). При skip_invalid=False некорректный
    фрагмент вызывает InputError с указанием позиции (строка, столбец).
    """
    numbers, warnings = [], []
    # Фрагменты, похожие на числа, но не прошедшие разбор: «12.5.3», «12,5,3»
    broken_re = re.compile(r"[-+]?\d[\d.,]*\.\d*\.?\d*|\d+(?:,\d+)+\.(?:\d+\.?)+")
    for match in NUMBER_RE.finditer(text):
        raw = match.group(0)
        try:
            value = float(raw.replace(",", " ") if raw.count(",") > 1 else raw)
        except ValueError:
            line = text.count("\n", 0, match.start()) + 1
            col = match.start() - (text.rfind("\n", 0, match.start()) + 1) + 1
            if not skip_invalid:
                raise InputError(
                    f"Некорректный числовой фрагмент: «{raw}»", position=(line, col)
                )
            warnings.append(f"Строка {line}, столбец {col}: пропущен фрагмент «{raw}»")
            continue
        if abs(value) > MAX_VALUE:
            raise InputError(f"Число вне допустимого диапазона: «{raw}»")
        numbers.append(value)
    return numbers, warnings


def read_file(path):
    """Читает текстовый файл с проверками (существование, права, бинарность)."""
    if not os.path.exists(path):
        raise ReadError(f"Файл не существует: {path}")
    if not os.path.isfile(path):
        raise ReadError(f"Указанный путь не является файлом: {path}")
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except PermissionError:
        raise ReadError(f"Нет прав доступа к файлу: {path}")
    except OSError as e:
        raise ReadError(f"Ошибка чтения файла: {path} ({e})")
    if b"\x00" in raw[:4096]:
        raise ReadError(f"Файл является бинарным: {path}")
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ReadError(f"Неподдерживаемая кодировка файла: {path}")


def compute(numbers):
    """Суммирует числа, контролируя переполнение диапазона."""
    total = sum(numbers)
    if abs(total) > MAX_VALUE:
        raise InputError(f"Сумма вышла за пределы диапазона: {total:g}")
    return total


def format_result(total):
    """Без лишних нулей: 3.5, а не 3.5000000; целое — без дробной части."""
    if total == int(total):
        return str(int(total))
    return f"{total:.15g}".rstrip("0").rstrip(".")


def run_core(data, skip_invalid=False):
    """Ядро: строка -> (результат, предупреждения). Пригодно для юнит-тестов."""
    numbers, warnings = extract_numbers(data, skip_invalid)
    if not numbers:
        raise InputError("Во входных данных не найдено ни одного числа")
    return compute(numbers), warnings


# ---------------------------------------------------------------- CLI

def build_parser():
    p = argparse.ArgumentParser(
        prog="summatоr", description="Вычисляет сумму чисел, содержащихся в \
        текстовом файле или в аргументах командной строки."
    )
    p.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    p.add_argument("source", nargs="*", help="числа через запятую либо путь к файлу")
    p.add_argument("--skip-invalid", action="store_true",
                   help="пропускать некорректные фрагменты вместо остановки")
    p.add_argument("--verbose", action="store_true", help="вывести статистику")
    return p


def cli_main(argv):
    parser = build_parser()
    args = parser.parse_args(argv)

    if not args.source:
        parser.print_help()
        return 0

    if len(args.source) == 1 and not re.fullmatch(NUMBER_RE.pattern, args.source[0]):
        path = args.source[0]
        try:
            data = read_file(path)
        except ReadError as e:
            print(f"Ошибка: {e}", file=sys.stderr)
            return 2
        label = f"файл: {path}"
    else:
        data = " ".join(args.source)
        label = "аргументы командной строки"

    try:
        total, warnings = run_core(data, args.skip_invalid)
    except InputError as e:
        pos = f" (строка {e.position[0]}, столбец {e.position[1]})" if e.position and isinstance(e.position, tuple) \
              else (f" (аргумент {e.position})" if e.position else "")
        print(f"Ошибка: {e}{pos}", file=sys.stderr)
        return 1

    if args.verbose:
        print(f"Источник: {label}")
        print(f"Предупреждений: {len(warnings)}")
        for w in warnings:
            print(w)
    print(format_result(total))
    return 0


# ---------------------------------------------------------------- GUI

class SummatorApp:
    def __init__(self, root):
        self.root = root
        root.title("Сумматор")
        root.minsize(520, 320)

        ttk.Label(root, text="Файл:").grid(row=0, column=0, sticky="w", padx=8, pady=4)
        self.file_var = tk.StringVar()
        ttk.Entry(root, textvariable=self.file_var).grid(row=0, column=1, sticky="ew", padx=4)
        ttk.Button(root, text="Обзор…", command=self.choose_file).grid(row=0, column=2, padx=8)

        ttk.Label(root, text="Числа (вручную):").grid(row=1, column=0, sticky="nw", padx=8)
        self.input_text = tk.Text(root, height=5, width=50)
        self.input_text.grid(row=1, column=1, columnspan=2, sticky="ew", padx=4)

        ttk.Button(root, text="Вычислить", command=self.on_compute).grid(row=2, column=1, sticky="w", pady=6)
        ttk.Button(root, text="Очистить", command=self.on_clear).grid(row=2, column=1, sticky="e")
        ttk.Button(root, text="Выход", command=root.destroy).grid(row=2, column=2, sticky="e")

        ttk.Label(root, text="Результат:").grid(row=3, column=0, sticky="w", padx=8)
        self.result_var = tk.StringVar()
        ttk.Entry(root, textvariable=self.result_var, state="readonly").grid(
            row=3, column=1, columnspan=2, sticky="ew", padx=4)

        ttk.Label(root, text="Сообщения:").grid(row=4, column=0, sticky="nw", padx=8)
        self.log_text = tk.Text(root, height=6, state="disabled")
        self.log_text.grid(row=4, column=1, columnspan=2, sticky="nsew", padx=4, pady=4)

        root.columnconfigure(1, weight=1)
        root.rowconfigure(4, weight=1)
        self.progress = ttk.Progressbar(root, mode="indeterminate")
        self.progress.grid(row=5, column=0, columnspan=3, sticky="ew")

    def log(self, message):
        self.log_text.configure(state="normal")
        self.log_text.insert("end", message + "\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def choose_file(self):
        path = filedialog.askopenfilename(filetypes=[("Текстовые файлы", "*.txt"), ("Все файлы", "*.*")])
        if path:
            self.file_var.set(path)

    def on_clear(self):
        self.file_var.set("")
        self.input_text.delete("1.0", "end")
        self.result_var.set("")
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.configure(state="disabled")

    def on_compute(self):
        path = self.file_var.get().strip()
        manual = self.input_text.get("1.0", "end").strip()

        if path and manual:
            messagebox.showwarning("Сумматор", "Заполните только один источник данных: файл или ручной ввод.")
            return
        if not path and not manual:
            messagebox.showwarning("Сумматор", "Укажите файл или введите числа.")
            return

        self.progress.start(10)
        threading.Thread(target=self._worker, args=(path, manual), daemon=True).start()

    def _worker(self, path, manual):
        try:
            data = read_file(path) if path else manual
            total, warnings = run_core(data, skip_invalid=True)
            self.root.after(0, lambda: self._done(total, warnings, None))
        except (InputError, ReadError) as e:
            self.root.after(0, lambda: self._done(None, [], str(e)))

    def _done(self, total, warnings, error):
        self.progress.stop()
        if error:
            self.result_var.set("")
            messagebox.showerror("Сумматор", error)
            self.log(error)
            return
        for w in warnings:
            self.log(w)
        self.result_var.set(format_result(total))


def gui_main():
    root = tk.Tk()
    SummatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    if "--gui" in sys.argv:
        sys.argv.remove("--gui")
        gui_main()
    else:
        sys.exit(cli_main(sys.argv[1:]))
