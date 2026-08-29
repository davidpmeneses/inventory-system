from datetime import date

from flask import Blueprint, current_app, flash, redirect, render_template, request

from app.extensions import db
from app.models import Cliente, Pedido, Producto

bp = Blueprint("ventas", __name__, url_prefix="/ventas")


@bp.route("/")
def listar():
    page = request.args.get("page", 1, type=int)
    per_page = current_app.config["ITEMS_POR_PAGINA"]
    paginacion = Pedido.query.order_by(Pedido.id.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    return render_template(
        "ventas.html",
        activo="ventas",
        paginacion=paginacion,
        clientes=Cliente.query.order_by(Cliente.nombre).all(),
        productos=Producto.query.order_by(Producto.nombre).all(),
    )


@bp.route("/registrar", methods=["POST"])
def registrar():
    f = request.form
    try:
        cliente = Cliente.query.get(int(f["cliente_id"]))
        producto = Producto.query.get(f["producto_id"])
        cantidad = int(f["cantidad"])

        if not cliente or not producto:
            raise ValueError("Selecciona un cliente y un producto válidos.")
        if cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor a cero.")
        if producto.stock < cantidad:
            raise ValueError(
                f"No hay suficiente stock de {producto.nombre} (disponible: {producto.stock})."
            )

        db.session.add(Pedido(
            fecha=date.today(),
            cantidad=cantidad,
            estado_entrega=f.get("estado_entrega", "A tiempo"),
            cliente_id=cliente.id,
            producto_id=producto.id,
            ciudad_id=cliente.ciudad_id,
        ))
        producto.stock -= cantidad
        db.session.commit()
        flash(f"Vendiste {cantidad} de {producto.nombre} a {cliente.nombre}. Stock restante: {producto.stock}.")
    except Exception as e:
        db.session.rollback()
        flash(str(e), "error")
    return redirect("/ventas")


@bp.route("/eliminar/<int:id>", methods=["POST"])
def eliminar(id):
    pedido = Pedido.query.get_or_404(id)
    producto = pedido.producto
    cantidad = pedido.cantidad
    producto.stock += cantidad
    db.session.delete(pedido)
    db.session.commit()
    flash(f"Venta eliminada. Se devolvieron {cantidad} unidades a {producto.nombre}.")
    return redirect("/ventas")
