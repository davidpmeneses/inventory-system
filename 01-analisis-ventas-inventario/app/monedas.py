def convertir(valor: float, moneda_origen: str, moneda_destino: str, tasas_cambio: dict) -> float:
    if moneda_origen not in tasas_cambio:
        raise ValueError(f"Moneda de origen desconocida: {moneda_origen}")
    if moneda_destino not in tasas_cambio:
        raise ValueError(f"Moneda de destino desconocida: {moneda_destino}")

    valor_en_base = valor * tasas_cambio[moneda_origen]
    return valor_en_base / tasas_cambio[moneda_destino]


def formatear(valor: float, moneda: str) -> str:
    simbolos = {"COP": "$", "USD": "US$", "EUR": "€"}
    simbolo = simbolos.get(moneda, moneda + " ")
    return f"{simbolo}{valor:,.0f}" if moneda != "EUR" else f"{simbolo}{valor:,.2f}"
