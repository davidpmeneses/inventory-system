from flask import Blueprint, flash, redirect, render_template, request

from app.config_service import get_config, set_config

bp = Blueprint("configuracion", __name__, url_prefix="/configuracion")


@bp.route("/")
def ver():
    return render_template("configuracion.html", config=get_config(), activo="configuracion")


@bp.route("/guardar", methods=["POST"])
def guardar():
    f = request.form
    try:
        set_config("negocio_nombre", f["negocio_nombre"].strip())
        set_config("moneda_base", f["moneda_base"].strip().upper())
        set_config("monedas_mostrar", [m.strip().upper() for m in f["monedas_mostrar"].split(",") if m.strip()])
        set_config("ventana_recompra_dias", int(f["ventana_recompra_dias"]))
        set_config("top_n_productos", int(f["top_n_productos"]))
        set_config("top_n_clientes", int(f["top_n_clientes"]))

        cfg = get_config()
        tasas = dict(cfg["tasas_cambio"])
        for moneda in tasas:
            campo = f"tasa_{moneda}"
            if campo in f and f[campo]:
                tasas[moneda] = float(f[campo])
        set_config("tasas_cambio", tasas)

        flash("Configuración guardada.")
    except Exception as e:
        flash(f"No se pudo guardar la configuración: {e}", "error")
    return redirect("/configuracion")
