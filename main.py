import numpy as np
from scipy.optimize import minimize
import matplotlib.pyplot as plt

#  Побудова опуклої оболонки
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

#  Нерівності оболонки
def get_hull_inequalities(hull_points):
    A, B, C = [], [], []
    n = len(hull_points)
    for i in range(n):
        p1 = hull_points[i]
        p2 = hull_points[(i + 1) % n]
        
        # Рівняння прямої: (y1 - y2)x + (x2 - x1)y + (x1y2 - x2y1) = 0
        a = p1[1] - p2[1]
        b = p2[0] - p1[0]
        c = p1[0]*p2[1] - p2[0]*p1[1]
        
        A.append(a)
        B.append(b)
        C.append(c)
        
    return np.array(A), np.array(B), np.array(C)

#  Пошук прямокутника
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

    # Початкове наближення
    hull_arr = np.array(hull_points)
    x_min, x_max = np.min(hull_arr[:, 0]), np.max(hull_arr[:, 0])
    y_min, y_max = np.min(hull_arr[:, 1]), np.max(hull_arr[:, 1])
    
    # Стартуємо з центру і даємо 10% від загальної ширини/висоти
    x0 = np.mean(hull_arr[:, 0])
    y0 = np.mean(hull_arr[:, 1])
    init_guess = [x0, y0, (x_max-x_min)*0.1, (y_max-y_min)*0.1]
    
    bounds = [(None, None), (None, None), (0.1, None), (0.1, None)]
    
    cons = {'type': 'ineq', 'fun': constraints}
    result = minimize(objective, init_guess, method='SLSQP', bounds=bounds, constraints=cons, options={'maxiter': 1000})
    
    if result.success:
        return result.x
    else:
        print("Причина помилки оптимізатора:", result.message)
        return None

#  Візуалізація
if __name__ == "__main__":
    np.random.seed(42)
    raw_points = np.random.rand(30, 2) * 100
    points = [tuple(p) for p in raw_points]

    hull = convex_hull(points)
    rect = find_largest_inscribed_rectangle(hull)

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
    plt.show()