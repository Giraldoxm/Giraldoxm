"""Dibuja img/actividad.svg: un robot recorre las contribuciones del último año.
Lo ejecuta .github/workflows/actividad.yml dos veces por semana. No necesita instalar nada."""
import base64
import json
import os
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
USUARIO = os.environ.get("GITHUB_REPOSITORY_OWNER", "Giraldoxm")
CONSULTA = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
weeks{contributionDays{contributionCount weekday}}}}}}"""


def semanas():
    pedido = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": CONSULTA, "variables": {"u": USUARIO}}).encode(),
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"},
    )
    with urllib.request.urlopen(pedido, timeout=30) as r:
        datos = json.load(r)
    return datos["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]


def tono(n):
    if n == 0:
        return None
    return "#0e7ba5" if n < 3 else "#12b0ea" if n < 6 else "#7fdcff" if n < 10 else "#ffffff"


def dibujar(sem):
    ancho, alto, x0, y0, lado = 1280, 280, 44, 28, 18
    paso = (ancho - 2 * x0 - lado) / (len(sem) - 1)
    robot = base64.b64encode((RAIZ / "scripts/robot.webp").read_bytes()).decode()
    vacias, llenas = [], []
    for i, s in enumerate(sem):
        x, t, col = x0 + i * paso, 0.05 + 0.6 * i / len(sem), []
        for d in s["contributionDays"]:
            y, c = y0 + d["weekday"] * 22, tono(d["contributionCount"])
            vacias.append(f'<rect x="{x:.1f}" y="{y}" width="{lado}" height="{lado}" rx="4"/>')
            if c:
                col.append(f'<rect x="{x:.1f}" y="{y}" width="{lado}" height="{lado}" rx="4" fill="{c}"/>')
        if col:
            llenas.append(
                f'<g>{"".join(col)}<animate attributeName="opacity" dur="16s" repeatCount="indefinite" '
                f'keyTimes="0;{t:.3f};{t + 0.02:.3f};0.97;1" values=".3;.3;1;1;.3"/></g>')
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {ancho} {alto}" width="{ancho}" height="{alto}" role="img">'
        f'<title>Contribuciones de {USUARIO} en el último año</title>'
        f'<clipPath id="r"><rect width="{ancho}" height="{alto}" rx="28"/></clipPath><g clip-path="url(#r)">'
        f'<rect width="{ancho}" height="{alto}" fill="#07151c"/><g fill="#14303c">{"".join(vacias)}</g>{"".join(llenas)}'
        f'<rect y="254" width="{ancho}" height="8" fill="#ffe14a"/>'
        f'<g><animateTransform attributeName="transform" type="translate" dur="16s" repeatCount="indefinite" '
        f'keyTimes="0;0.05;0.65;0.72;1" values="-140 0;-60 0;1130 0;1300 0;1300 0"/>'
        f'<image y="191" width="130" height="77" href="data:image/webp;base64,{robot}"/></g></g></svg>')


if __name__ == "__main__":
    (RAIZ / "img/actividad.svg").write_text(dibujar(semanas()), encoding="utf-8")
