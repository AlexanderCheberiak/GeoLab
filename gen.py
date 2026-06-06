import numpy as np

def generate_large_points_file(filename="data.txt", num_elements=10000):
    points = np.random.rand(num_elements, 2) * 500
    
    with open(filename, "w") as f:
        for point in points:
            f.write(f"{point[0]:.4f} {point[1]:.4f}\n")
            
    print(f"Файл '{filename}' успішно створено. Записано {num_elements} точок.")

if __name__ == "__main__":
    generate_large_points_file()