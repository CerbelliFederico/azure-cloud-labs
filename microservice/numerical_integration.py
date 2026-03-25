import math
import time

def numerical_integration(lower, upper, N):
    dx = (upper - lower) / N
    area = 0.0

    for i in range(N):
        x = lower + i * dx
        area += abs(math.sin(x)) * dx

    return area

if __name__ == "__main__":
    lower = 0.0
    upper = 3.14159   

    Ns = [10, 100, 1000, 10000, 100000, 1000000]

    print(f"Interval: [{lower}, {upper}]")

    for N in Ns:
        start_time = time.time()
        result = numerical_integration(lower, upper, N)
        elapsed = time.time() - start_time
        print(f"N = {N:7d} | Integral ≈ {result:.6f} | Time = {elapsed:.4f}s")