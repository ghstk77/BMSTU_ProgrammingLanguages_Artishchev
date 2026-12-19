import tkinter as tk
from tkinter import messagebox, ttk
from decimal import Decimal, localcontext
from fractions import Fraction
from math import fsum, isfinite, log1p, ulp


def series(x, epsilon):
    if x < 1.05 or epsilon < 1e-12:
        with localcontext() as context:
            tolerance = Decimal(epsilon)
            context.prec = max(34, 16 - tolerance.adjusted())
            argument = 1 / Decimal(x)
            multiplier = 1
            while argument > Decimal('0.8'):
                argument /= 1 + (1 - argument * argument).sqrt()
                multiplier *= 2
            return float(multiplier * taylor(argument, tolerance / multiplier))
    return taylor(1 / x, epsilon)


def taylor(argument, epsilon):
    q = argument * argument
    term = 2 * argument
    terms = [term]
    n = 1
    while True:
        term *= q * (2 * n - 1) / (2 * n + 1)
        if term <= epsilon * (1 - q):
            return sum(terms) if isinstance(argument, Decimal) else fsum(terms)
        terms.append(term)
        n += 1


def sample(start, end, step, epsilon, shift):
    if not all(map(isfinite, (start, end, step, epsilon, shift))):
        raise ValueError('Введите конечные числа.')
    if not 1 < start < end or step <= 0 or epsilon <= 0:
        raise ValueError('Нужно 1 < X нач < X кон, dx > 0 и ε > 0.')
    count = int((Fraction(end) - Fraction(start)) / Fraction(step))
    xs = [start + i * step for i in range(count + 1)]
    if count == 0 or end - xs[-1] > 4 * ulp(end):
        xs.append(end)
    else:
        xs[-1] = end
    return [(x, series(x, epsilon), log1p(2 / (x - 1)) + shift) for x in xs]


def draw(canvas, points):
    canvas.delete('all')
    if not points:
        return
    left, top = 96, 38
    right, bottom = canvas.winfo_width() - 26, canvas.winfo_height() - 46
    if right <= left or bottom <= top:
        return
    xmin, xmax = points[0][0], points[-1][0]
    ymin = min(min(y, z) for x, y, z in points)
    ymax = max(max(y, z) for x, y, z in points)
    scale = max(abs(ymin), abs(ymax), 1.0)
    low, high = ymin / scale, ymax / scale
    padding = (high - low) * 0.06 or 0.1
    low, high = low - padding, high + padding

    def px(x):
        return left + (x - xmin) / (xmax - xmin) * (right - left)

    def py(y):
        return bottom - (y / scale - low) / (high - low) * (bottom - top)

    canvas.create_text((left + right) / 2, 16, text='Графики функций. Вариант 1')
    for i in range(6):
        fraction = i / 5
        x = left + fraction * (right - left)
        y = bottom - fraction * (bottom - top)
        canvas.create_line(x, top, x, bottom + 5, fill='#cccccc')
        canvas.create_line(left - 5, y, right, y, fill='#cccccc')
        canvas.create_text(x, bottom + 17, text=f'{xmin + fraction * (xmax - xmin):.6g}')
        value = (low + fraction * (high - low)) * scale
        canvas.create_text(left - 8, y, text=f'{value:.6g}', anchor='e')
    canvas.create_line(left, top, left, bottom, right, bottom, fill='black')
    canvas.create_text(left, top - 12, text='Y')
    canvas.create_text(right, bottom + 33, text='X')
    for column, color in [(1, 'blue'), (2, 'red')]:
        coords = [p for row in points for p in (px(row[0]), py(row[column]))]
        canvas.create_line(*coords, fill=color, width=2)


def main():
    root = tk.Tk()
    root.title('Лабораторная работа № 8')
    root.geometry(f'{int(root.winfo_screenwidth() * 0.85)}x{int(root.winfo_screenheight() * 0.78)}')
    root.minsize(480, 320)
    controls = ttk.Frame(root, padding=8)
    controls.pack(fill='x')
    fields = []
    for i, (name, value) in enumerate(zip(('X нач', 'X кон', 'dx', 'ε', 'b'), ('1.2', '8', '0.02', '0.0001', '0.5'))):
        ttk.Label(controls, text=name).grid(row=0, column=i)
        entry = ttk.Entry(controls, width=9)
        entry.insert(0, value)
        entry.grid(row=1, column=i, padx=4)
        fields.append(entry)
    canvas = tk.Canvas(root, bg='white', highlightthickness=0)
    canvas.pack(fill='both', expand=True)
    points = []

    def plot():
        nonlocal points
        try:
            points = sample(*(float(entry.get().replace(',', '.')) for entry in fields))
        except ValueError as error:
            messagebox.showwarning('Ошибка ввода', str(error), parent=root)
            return
        draw(canvas, points)

    ttk.Button(controls, text='Построить', command=plot).grid(row=1, column=5, padx=8)
    ttk.Label(controls, text='y(x): ряд', foreground='blue').grid(row=2, column=0, columnspan=2)
    ttk.Label(controls, text='z(x): логарифм + b', foreground='red').grid(row=2, column=2, columnspan=4)
    canvas.bind('<Configure>', lambda event: draw(canvas, points))
    root.after_idle(plot)
    root.mainloop()


if __name__ == '__main__':
    main()

