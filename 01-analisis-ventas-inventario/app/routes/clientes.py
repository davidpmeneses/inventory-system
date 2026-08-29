from datetime import date

from flask import Blueprint, current_app, flash, redirect, render_template, request

from app.extensions import db
from app.models import Ciudad, Cliente

bp = Blueprint("clientes", __name__, url_prefix="/clientes")


@bp.route("/")
def listar():
    page = request.args.get("page", 1, type=int)
    per_page = current_app.config["ITEMS_POR_PAGINA"]
    paginacion = Cliente.query.order_by(Cliente.nombre).paginate(
        page=page, per_page=per_page, error_out=False
    )
    ciudades = Ciudad.query.order_by(Ciudad.ciudad, Ciudad.sector).all()
    return render_template("clientes.html", paginacion=paginacion, ciudades=ciudades, activo="clientes")


@bp.route("/agregar", methods=["POST"])
def agregar():
    f = request.form
    try:
        db.session.add(Cliente(
            nombre=f["nombre"].strip(),
            direccion=f.get("direccion", "").strip(),
            ciudad_id=int(f["ciudad_id"]),
            fecha_registro=date.today(),
            peso_compra=float(f.get("peso_compra") or 1.0),
        ))
        db.session.commit()
        flash(f"Agregaste a {f['nombre']}.")
    except Exception as e:
        db.session.rollback()
        flash(f"No se pudo agregar el cliente: {e}", "error")
    return redirect("/clientes")


@bp.route("/eliminar/<int:id>", methods=["POST"])
def eliminar(id):
    cliente = Cliente.query.get_or_404(id)
    if cliente.pedidos:
        flash(f"No puedes eliminar a {cliente.nombre}: tiene ventas registradas.", "error")
        return redirect("/clientes")
    nombre = cliente.nombre
    db.session.delete(cliente)
    db.session.commit()
    flash(f"Eliminaste a {nombre}.")
    return redirect("/clientes")
