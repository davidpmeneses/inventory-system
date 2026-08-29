from flask import Blueprint, current_app, flash, redirect, render_template, request

from app.extensions import db
from app.models import Producto

bp = Blueprint("productos", __name__, url_prefix="/productos")


@bp.route("/")
def listar():
    page = request.args.get("page", 1, type=int)
    per_page = current_app.config["ITEMS_POR_PAGINA"]
    paginacion = Producto.query.order_by(Producto.nombre).paginate(
        page=page, per_page=per_page, error_out=False
    )
    return render_template("productos.html", paginacion=paginacion, activo="productos")


@bp.route("/agregar", methods=["POST"])
def agregar():
    f = request.form
    try:
        db.session.add(Producto(
            id=f["id"].strip(),
            nombre=f["nombre"].strip(),
            categoria=f["categoria"].strip(),
            precio_unitario=float(f["precio_unitario"]),
            moneda=f["moneda"].strip(),
            demanda=f["demanda"].strip(),
            stock=int(f.get("stock") or 0),
        ))
        db.session.commit()
        flash(f"Agregaste {f['nombre']}.")
    except Exception as e:
        db.session.rollback()
        flash(f"No se pudo agregar el producto: {e}", "error")
    return redirect("/productos")


@bp.route("/eliminar/<id>", methods=["POST"])
def eliminar(id):
    producto = Producto.query.get_or_404(id)
    if producto.pedidos:
        flash(f"No puedes eliminar {producto.nombre}: tiene ventas registradas.", "error")
        return redirect("/productos")
    nombre = producto.nombre
    db.session.delete(producto)
    db.session.commit()
    flash(f"Eliminaste {nombre}.")
    return redirect("/productos")


@bp.route("/<id>/ajustar_stock", methods=["POST"])
def ajustar_stock(id):
    producto = Producto.query.get_or_404(id)
    f = request.form
    try:
        cantidad = int(f["cantidad"])
        delta = cantidad if f["tipo"] == "entrada" else -cantidad
        if producto.stock + delta < 0:
            raise ValueError(f"No puedes quitar más stock del que hay (disponible: {producto.stock}).")
        producto.stock += delta
        db.session.commit()
        flash(f"Stock de {producto.nombre} actualizado a {producto.stock}.")
    except Exception as e:
        db.session.rollback()
        flash(str(e), "error")
    return redirect("/productos")
