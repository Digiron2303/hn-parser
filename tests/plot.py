import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

path = os.path.expanduser("~/storage/shared/plot.png")

plt.plot([1, 2, 3], [4, 5, 6])
plt.title("Test plot")
plt.xlabel("x")
plt.ylabel("y")
plt.savefig(path, dpi=150)
print(f"saved: {path}")
