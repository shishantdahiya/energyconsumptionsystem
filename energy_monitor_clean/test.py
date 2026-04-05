import numpy as np

def simpsons_rule(power, h):
    n = len(power)
    c = np.ones(n)
    c[1:-1:2] = 4
    c[2:-2:2] = 2
    return (h / 3.0) * float(np.dot(c, power)), c.tolist()

def trapezoidal_rule(power, h):
    c = [1.0] + [2.0] * (len(power) - 2) + [1.0]
    return float(np.trapezoid(power, dx=h)), c

def calculate(power_values, h, rate):
    data = np.array(power_values, dtype=float)
    data = np.maximum(data, 0)
    n = len(data)
    t = np.arange(n) * h
    if n >= 3 and n % 2 != 0:
        wh, coeffs = simpsons_rule(data, h)
        method = "Simpson's Rule"
    else:
        wh, coeffs = trapezoidal_rule(data, h)
        method = "Trapezoidal Rule"
    kwh = wh / 1000.0
    duration = float(t[-1]) if n > 1 else h
    cum = np.zeros(n)
    for i in range(1, n):
        cum[i] = float(np.trapezoid(data[:i+1], dx=h)) / 1000.0
    return {
        "wh": round(wh, 3),
        "kwh": round(kwh, 6),
        "cost": round(kwh * rate, 2),
        "method": method,
        "coeffs": coeffs,
        "peak_w": round(float(data.max()), 1),
        "peak_t": round(float(t[data.argmax()]), 2),
        "avg_w": round(float(data.mean()), 1),
        "min_w": round(float(data.min()), 1),
        "duration": round(duration, 2),
        "times": t,
        "power": data,
        "cumulative": cum,
    }

power = [450,620,810,870,840,760,680,580,450]
h = 1.0
rate = 8.0
r = calculate(power, h, rate)
print("Result:", r["kwh"], r["cost"])