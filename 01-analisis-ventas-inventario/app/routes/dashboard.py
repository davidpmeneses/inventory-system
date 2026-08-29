from pathlib import Path

from flask import Blueprint, flash, redirect, render_template, send_file, send_from_directory

from app import mdlite
from app.analytics import analizar

bp = Blueprint("dashboard", __name__)

BASE_DIR = Path(__file__).parent.parent.parent
IMG_DIR = BASE_DIR / "img"
DATA_DIR = BASE_DIR / "data"
RESUMEN_PATH = BASE_DIR / "resumen_hallazgos.md"


@bp.route("/")
def raiz():
    return redirect("/productos")


@bp.route("/actualizar", methods=["POST"])
def actualizar():
    try:
        analizar()
        flash("Dashboard actualizado.")
    except Exception as e:
        flash(str(e), "error")
        return redirect("/ventas")
    return redirect("/dashboard")


@bp.route("/dashboard")
def ver():
    generado = RESUMEN_PATH.exists() and IMG_DIR.exists() and any(IMG_DIR.glob("*.png"))
    resumen_html = mdlite.render(RESUMEN_PATH.read_text(encoding="utf-8")) if generado else ""
    imagenes = sorted(p.name for p in IMG_DIR.glob("*.png")) if generado else []
    return render_template(
        "dashboard.html", activo="dashboard", generado=generado,
        resumen_html=resumen_html, imagenes=imagenes,
    )


@bp.route("/img/<path:filename>")
def imagen(filename):
    return send_from_directory(IMG_DIR, filename)


@bp.route("/exportar/pedidos.csv")
def exportar_pedidos():
    ruta = DATA_DIR / "pedidos.csv"
    if not ruta.exists():
        flash("Todavía no hay pedidos generados.", "error")
        return redirect("/dashboard")
    return send_file(ruta, as_attachment=True, download_name="pedidos.csv")
