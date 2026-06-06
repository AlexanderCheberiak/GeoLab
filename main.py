import numpy as np
from scipy.optimize import minimize
import matplotlib.pyplot as plt
import os

# Побудова опуклої оболонки
def convex_hull(points):
    points = sorted(points)
    if len(points) <= 2:
        return points

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for p in points:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)

    upper = []
    for p in reversed(points):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)

    return lower[:-1] + upper[:-1]

# Нерівності оболонки
def get_hull_inequalities(hull_points):
    A, B, C = [], [], []
    n = len(hull_points)
    for i in range(n):
        p1 = hull_points[i]
        p2 = hull_points[(i + 1) % n]
        
        # Рівняння прямої
        a = p1[1] - p2[1]
        b = p2[0] - p1[0]
        c = p1[0]*p2[1] - p2[0]*p1[1]
        
        A.append(a)
        B.append(b)
        C.append(c)
        
    return np.array(A), np.array(B), np.array(C)

# Пошук прямокутника
def find_largest_inscribed_rectangle(hull_points):
    A, B, C = get_hull_inequalities(hull_points)
    
    def objective(v):
        x, y, w, h = v
        return -(w * h) # Мінімізуємо мінус площу = максимізуємо площу

    def constraints(v):
        x, y, w, h = v
        corners = [
            (x, y),
            (x + w, y),
            (x, y + h),
            (x + w, y + h)
        ]
        
        ineq_vals = []
        for cx, cy in corners:
            vals = (A * cx + B * cy + C)
            ineq_vals.extend(vals)
        return ineq_vals

    hull_arr = np.array(hull_points)
    x_min, x_max = np.min(hull_arr[:, 0]), np.max(hull_arr[:, 0])
    y_min, y_max = np.min(hull_arr[:, 1]), np.max(hull_arr[:, 1])
    
    x0 = np.mean(hull_arr[:, 0])
    y0 = np.mean(hull_arr[:, 1])
    init_guess = [x0, y0, (x_max-x_min)*0.1, (y_max-y_min)*0.1]
    
    bounds = [(None, None), (None, None), (0.1, None), (0.1, None)]
    
    cons = {'type': 'ineq', 'fun': constraints}
    result = minimize(objective, init_guess, method='SLSQP', bounds=bounds, constraints=cons, options={'maxiter': 1000})
    
    if result.success:
        return result.x
    else:
        print("Причина помилки:", result.message)
        return None

# Зчитування з файлу
def read_points_from_file(filename):
    points = []
    with open(filename, 'r') as f:
        for line in f:
            parts = line.strip().split()
            if not parts:
                continue
            try:
                coords = [float(val) for val in parts]
                if len(coords) == 2:
                    points.append((coords[0], coords[1]))
                elif len(coords) == 4:
                    # Відрізок: X1 Y1 X2 Y2 (додаємо обидва кінці)
                    points.append((coords[0], coords[1]))
                    points.append((coords[2], coords[3]))
            except ValueError:
                pass
    return points

# Введення мишею
def manual_input():
    print("Клікайте лівою кнопкою миші на графіку для додавання точок.")
    print("Натисніть Enter або на колесо миші для завершення введення.")
    plt.figure(figsize=(8, 6))
    plt.title("Введення точок (Enter - завершити)")
    plt.xlim(0, 100)
    plt.ylim(0, 100)
    plt.grid(True)
    
    # ginput збирає кліки. n=100 - ліміт точок.
    points = plt.ginput(n=100, timeout=0, show_clicks=True)
    plt.close()
    return points

# Візуалізація результату
def plot_results(points, hull, rect):
    plt.figure(figsize=(8, 6))
    plt.scatter([p[0] for p in points], [p[1] for p in points], color='gray', label='Задані точки')
    
    hull_plot = hull + [hull[0]]
    plt.plot([p[0] for p in hull_plot], [p[1] for p in hull_plot], color='blue', lw=2, label='Опукла оболонка')
    
    if rect is not None:
        x, y, w, h = rect
        rect_x = [x, x+w, x+w, x, x]
        rect_y = [y, y, y+h, y+h, y]
        plt.plot(rect_x, rect_y, color='red', lw=2, label=f'Вписаний прямокутник\nПлоща: {w*h:.2f}')
        plt.fill(rect_x, rect_y, color='red', alpha=0.3)
    else:
        print("Не вдалося побудувати прямокутник.")

    plt.legend()
    plt.title("Опукла оболонка та найбільший вписаний прямокутник")
    plt.grid(True)
    //plt.gca().set_aspect('equal', adjustable='box')
    plt.show()

if __name__ == "__main__":
    print("Оберіть режим роботи:")
    print("1 - Зчитати точки/відрізки з файлу")
    print("2 - Ввести точки мишею (до 100)")
    
    choice = input("Ваш вибір (1 або 2): ")
    points = []

    if choice == '1':
        filename = input("Введіть ім'я файлу(наприклад, data.txt): ")
        if os.path.exists(filename):
            points = read_points_from_file(filename)
            print(f"Успішно зчитано {len(points)} точок.")
        else:
            print("Вказаний файл не знайдено.")
    elif choice == '2':
        points = manual_input()
    else:
        print("Некоректний вибір режиму.")

    if len(points) >= 3:
        hull = convex_hull(points)
        rect = find_largest_inscribed_rectangle(hull)
        plot_results(points, hull, rect)
    elif len(points) > 0:
        print("Для побудови опуклої оболонки потрібно мінімум 3 точки.")