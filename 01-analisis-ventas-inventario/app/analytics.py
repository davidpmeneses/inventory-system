from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from app.config_service import get_config
from app.extensions import db
from app.models import Ciudad, Cliente, Pedido, Producto
from app.monedas import convertir, formatear

BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
IMG_DIR = BASE_DIR / "img"


def _pedidos_dataframe():
    filas = (
        db.session.query(
            Pedido.fecha, Pedido.cantidad, Pedido.estado_entrega,
            Producto.nombre.label("producto"), Producto.precio_unitario, Producto.moneda,
            Ciudad.ciudad, Ciudad.sector,
            Cliente.id.label("cliente_id"), Cliente.nombre.label("cliente_nombre"),
        )
        .join(Producto, Pedido.producto_id == Producto.id)
        .join(Ciudad, Pedido.ciudad_id == Ciudad.id)
        .join(Cliente, Pedido.cliente_id == Cliente.id)
        .all()
    )
    return pd.DataFrame(filas, columns=[
        "fecha", "cantidad", "estado_entrega", "producto", "precio_unitario",
        "moneda", "ciudad", "sector", "cliente_id", "cliente_nombre",
    ])


def _calcular_recompra(df, ventana_dias):
    pedidos_por_cliente = df.groupby("cliente_id")["fecha"].apply(list)
    total_clientes = len(pedidos_por_cliente)

    clientes_con_recompra = 0
    gaps_dias = []
    clientes_recurrentes_activos = 0

    for fechas in pedidos_por_cliente:
        fechas_ordenadas = sorted(fechas)
        if len(fechas_ordenadas) < 2:
            continue
        clientes_con_recompra += 1
        diffs = [
            (fechas_ordenadas[i + 1] - fechas_ordenadas[i]).days
            for i in range(len(fechas_ordenadas) - 1)
        ]
        gaps_dias.extend(diffs)
        if sum(diffs) / len(diffs) <= ventana_dias:
            clientes_recurrentes_activos += 1

    return {
        "total_clientes": total_clientes,
        "clientes_con_recompra": clientes_con_recompra,
        "tasa_recompra_pct": clientes_con_recompra / total_clientes * 100 if total_clientes else 0,
        "promedio_dias_entre_compras": sum(gaps_dias) / len(gaps_dias) if gaps_dias else None,
        "tasa_recurrentes_activos_pct": (
            clientes_recurrentes_activos / total_clientes * 100 if total_clientes else 0
        ),
        "gaps_dias": gaps_dias,
    }


def _guardar(fig, nombre, dpi):
    fig.savefig(IMG_DIR / nombre, dpi=dpi)
    plt.close(fig)


def analizar():
    cfg = get_config()
    moneda_base = cfg["moneda_base"]
    paleta = cfg["paleta"]

    df = _pedidos_dataframe()
    if df.empty:
        raise ValueError("Todavía no has registrado ventas.")

    df["fecha"] = pd.to_datetime(df["fecha"])
    df["valor_unitario_base"] = [
        convertir(precio, moneda, moneda_base, cfg["tasas_cambio"])
        for precio, moneda in zip(df["precio_unitario"], df["moneda"])
    ]
    df["valor_total"] = df["cantidad"] * df["valor_unitario_base"]

    IMG_DIR.mkdir(exist_ok=True)
    DATA_DIR.mkdir(exist_ok=True)
    df.to_csv(DATA_DIR / "pedidos.csv", index=False)

    ventas_mes = df.groupby(df["fecha"].dt.to_period("M"))["valor_total"].sum()
    fig, ax = plt.subplots(figsize=(8, 4))
    ventas_mes.plot(kind="line", marker="o", ax=ax, color=paleta[0])
    ax.set_title(f"Ventas totales por mes — {cfg['negocio_nombre']}")
    ax.set_ylabel(f"Ventas ({moneda_base})")
    _guardar(fig, "01_ventas_mensuales.png", cfg["dpi"])

    top_productos = df.groupby("producto")["valor_total"].sum().sort_values(ascending=False).head(
        cfg["top_n_productos"]
    )
    fig, ax = plt.subplots(figsize=(8, 4))
    top_productos.sort_values().plot(kind="barh", ax=ax, color=paleta[1 % len(paleta)])
    ax.set_title(f"Top {cfg['top_n_productos']} productos por ingresos")
    ax.set_xlabel(f"Ventas ({moneda_base})")
    _guardar(fig, "02_top_productos.png", cfg["dpi"])

    ventas_ciudad = df.groupby("ciudad")["valor_total"].sum().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(8, 4))
    ventas_ciudad.plot(kind="bar", ax=ax, color=paleta[2 % len(paleta)])
    ax.set_title("Ventas totales por ciudad")
    ax.set_ylabel(f"Ventas ({moneda_base})")
    plt.xticks(rotation=30, ha="right")
    _guardar(fig, "03_ventas_por_ciudad.png", cfg["dpi"])

    df["ciudad_sector"] = df["ciudad"] + " - " + df["sector"]
    ventas_sector = df.groupby("ciudad_sector")["valor_total"].sum().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(8, 4))
    ventas_sector.head(8).sort_values().plot(kind="barh", ax=ax, color=paleta[3 % len(paleta)])
    ax.set_title("Top sectores/zonas por ventas")
    ax.set_xlabel(f"Ventas ({moneda_base})")
    _guardar(fig, "04_ventas_por_sector.png", cfg["dpi"])

    cumplimiento = (
        df.groupby("ciudad")["estado_entrega"]
        .apply(lambda s: (s == "A tiempo").mean() * 100)
        .sort_values()
    )
    fig, ax = plt.subplots(figsize=(8, 4))
    cumplimiento.plot(kind="barh", ax=ax, color=paleta[4 % len(paleta)])
    ax.set_title("% de pedidos entregados a tiempo, por ciudad")
    ax.set_xlabel("% a tiempo")
    _guardar(fig, "05_cumplimiento_entregas.png", cfg["dpi"])

    top_clientes = df.groupby("cliente_nombre")["valor_total"].sum().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(8, 4))
    top_clientes.head(cfg["top_n_clientes"]).plot(kind="bar", ax=ax, color=paleta[5 % len(paleta)])
    ax.set_title(f"Top {cfg['top_n_clientes']} clientes por valor comprado")
    ax.set_ylabel(f"Valor comprado ({moneda_base})")
    plt.xticks(rotation=45, ha="right")
    _guardar(fig, "06_top_clientes.png", cfg["dpi"])

    recompra = _calcular_recompra(df, cfg["ventana_recompra_dias"])
    if recompra["gaps_dias"]:
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.hist(recompra["gaps_dias"], bins=20, color=paleta[0])
        ax.axvline(cfg["ventana_recompra_dias"], color="red", linestyle="--",
                    label=f"Ventana de recompra ({cfg['ventana_recompra_dias']} días)")
        ax.set_title("Distribución de días entre compras consecutivas")
        ax.set_xlabel("Días")
        ax.legend()
        _guardar(fig, "07_distribucion_recompra.png", cfg["dpi"])

    total_base = df["valor_total"].sum()
    ticket_promedio_base = df["valor_total"].mean()
    total_str = formatear(total_base, moneda_base)
    ticket_str = formatear(ticket_promedio_base, moneda_base)
    otras_monedas = [m for m in cfg["monedas_mostrar"] if m != moneda_base]
    equivalencias = ", ".join(
        formatear(convertir(total_base, moneda_base, m, cfg["tasas_cambio"]), m) for m in otras_monedas
    )

    pct_top10 = top_clientes.head(max(1, round(len(top_clientes) * 0.1))).sum() / top_clientes.sum() * 100
    pct_a_tiempo = (df["estado_entrega"] == "A tiempo").mean() * 100
    de_cada_10 = round(recompra["tasa_recompra_pct"] / 10)
    if recompra["promedio_dias_entre_compras"] is not None:
        frase_recompra = (
            f"De cada 10 clientes, {de_cada_10} volvieron a comprar. En promedio se tardan "
            f"{recompra['promedio_dias_entre_compras']:.0f} días entre una compra y otra. "
            f"El 10% de los clientes representa el {pct_top10:.0f}% de las ventas."
        )
    else:
        frase_recompra = "Todavía ningún cliente ha vuelto a comprar más de una vez."

    if pct_a_tiempo >= 100:
        frase_entregas = "Todos los pedidos llegaron a tiempo."
    else:
        frase_entregas = (
            f"{pct_a_tiempo:.0f}% de los pedidos llegaron a tiempo. "
            f"{cumplimiento.index[0]} es donde más se atrasan las entregas."
        )

    resumen = f"""# {cfg['negocio_nombre']}

Vendiste {total_str} en total{f" (unos {equivalencias})" if equivalencias else ""}. El pedido promedio fue de {ticket_str}.

{ventas_mes.idxmax()} fue el mes más fuerte. {ventas_sector.index[0]} es la zona que más compra.

{frase_recompra}

{frase_entregas}
"""
    (BASE_DIR / "resumen_hallazgos.md").write_text(resumen, encoding="utf-8")
    return resumen
