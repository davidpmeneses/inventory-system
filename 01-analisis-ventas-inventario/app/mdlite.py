import re


def render(texto: str) -> str:
    lineas = texto.splitlines()
    html = []
    en_lista = False
    for linea in lineas:
        linea = linea.rstrip()
        if not linea:
            if en_lista:
                html.append("</ul>")
                en_lista = False
            continue
        if linea.startswith("## "):
            if en_lista:
                html.append("</ul>")
                en_lista = False
            html.append(f"<h3>{linea[3:]}</h3>")
        elif linea.startswith("# "):
            if en_lista:
                html.append("</ul>")
                en_lista = False
            html.append(f"<h2>{linea[2:]}</h2>")
        elif linea.startswith("- "):
            if not en_lista:
                html.append("<ul>")
                en_lista = True
            html.append(f"<li>{linea[2:]}</li>")
        else:
            if en_lista:
                html.append("</ul>")
                en_lista = False
            html.append(f"<p>{linea}</p>")
    if en_lista:
        html.append("</ul>")
    salida = "\n".join(html)
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", salida)
