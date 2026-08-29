import json

from app.extensions import db
from app.models import ConfigEntry

DEFAULTS = {
    "negocio_nombre": "Mi Negocio",
    "moneda_base": "COP",
    "monedas_mostrar": ["COP", "USD", "EUR"],
    "tasas_cambio": {"COP": 1, "USD": 4000, "EUR": 4300},
    "ventana_recompra_dias": 90,
    "top_n_productos": 5,
    "top_n_clientes": 10,
    "paleta": ["#2563eb", "#16a34a", "#7c3aed", "#ea580c", "#0891b2", "#dc2626"],
    "dpi": 140,
}


def seed_defaults():
    existentes = {e.clave for e in ConfigEntry.query.all()}
    for clave, valor in DEFAULTS.items():
        if clave not in existentes:
            db.session.add(ConfigEntry(clave=clave, valor=json.dumps(valor)))
    db.session.commit()


def get_config() -> dict:
    resultado = dict(DEFAULTS)
    for entry in ConfigEntry.query.all():
        try:
            resultado[entry.clave] = json.loads(entry.valor)
        except (json.JSONDecodeError, TypeError):
            resultado[entry.clave] = entry.valor
    return resultado


def set_config(clave: str, valor):
    valor_str = json.dumps(valor)
    entry = ConfigEntry.query.get(clave)
    if entry:
        entry.valor = valor_str
    else:
        entry = ConfigEntry(clave=clave, valor=valor_str)
        db.session.add(entry)
    db.session.commit()
