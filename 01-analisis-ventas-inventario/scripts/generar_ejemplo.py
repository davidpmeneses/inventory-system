from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun"]
VENTAS = [12, 15, 14, 22, 19, 25]

fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(MESES, VENTAS, marker="o", color="#2563eb")
ax.set_title("Ventas por mes (ejemplo)")
ax.set_ylabel("Ventas")

out = Path(__file__).parent.parent / "app" / "static" / "ejemplo.png"
fig.savefig(out, dpi=140)
print(f"Guardado en {out}")
