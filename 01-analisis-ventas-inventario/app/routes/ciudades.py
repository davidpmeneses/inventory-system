from flask import Blueprint, current_app, flash, redirect, render_template, request

from app.extensions import db
from app.models import Ciudad

bp = Blueprint("ciudades", __name__, url_prefix="/ciudades")


@bp.route("/")
def listar():
    page = request.args.get("page", 1, type=int)
    per_page = current_app.config["ITEMS_POR_PAGINA"]
    paginacion = Ciudad.query.order_by(Ciudad.ciudad, Ciudad.sector).paginate(
        page=page, per_page=per_page, error_out=False
    )
    return render_template("ciudades.html", paginacion=paginacion, activo="ciudades")


@bp.route("/agregar", methods=["POST"])
def agregar():
    f = request.form
    try:
        db.session.add(Ciudad(
            ciudad=f["ciudad"].strip(),
            sector=f["sector"].strip(),
            peso_participacion=float(f["peso_participacion"]),
            prob_entrega_tarde=float(f["prob_entrega_tarde"]) / 100,
        ))
        db.session.commit()
        flash(f"Agregaste {f['ciudad']} - {f['sector']}.")
    except Exception as e:
        db.session.rollback()
        flash(f"No se pudo agregar la ciudad: {e}", "error")
    return redirect("/ciudades")


@bp.route("/eliminar/<int:id>", methods=["POST"])
def eliminar(id):
    ciudad = Ciudad.query.get_or_404(id)
    nombre = f"{ciudad.ciudad} - {ciudad.sector}"
    if ciudad.clientes:
        flash(f"No puedes eliminar {nombre}: hay clientes registrados ahí.", "error")
        return redirect("/ciudades")
    if ciudad.pedidos:
        flash(f"No puedes eliminar {nombre}: tiene ventas registradas.", "error")
        return redirect("/ciudades")
    db.session.delete(ciudad)
    db.session.commit()
    flash(f"Eliminaste {nombre}.")
    return redirect("/ciudades")
