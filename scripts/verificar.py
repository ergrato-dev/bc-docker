#!/usr/bin/env python3
"""Comprueba enlaces, tablas de semanas, formato y reglas de stack. Solo biblioteca estándar."""

import re
import sys
from datetime import date, timedelta
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

RAIZ = Path(__file__).resolve().parent.parent
MARCAS = ("❌", "<!-- antipatron -->", "# antipatron")

# En todo el repositorio: peligrosos aunque la semana aún no esté adaptada.
CRITICOS = {
    "acción por rama": r"uses:\s*\S+@(master|main)\b",
    "script remoto a un shell": r"curl [^|\n]*\|\s*(sudo\s+)?(ba)?sh\b",
    "imagen :latest": r"[\w./}-]+:latest\b",
    "carpeta solution/": r"\bsolution/",
    "Redis en lugar de Valkey": r"(?i)redis(?!tri)",
    "trivy comprometido": r"trivy[^\n]*0\.69\.4",
}
# Solo en semanas publicadas y en docs/.
ESTILO = {
    "npm en lugar de pnpm": r"(?<![\w-])(npm (i|install|ci|run|start)|npx)\b",
    "pip en lugar de uv": r"(?<!uv )\bpip3? install\b|requirements\.txt",
    "MySQL en lugar de PostgreSQL": r"(?i)\b(mysql|mariadb)\b",
    "docker-compose v1": r"\bdocker-compose(?!\.(yml|yaml)|-plugin|-v2)\b",
    "voseo": r"(?i)\b(tenés|podés|querés|sabés|hacé|mirá|fijate|probá|usá|vos)\b",
    "runner sin versión": r"ubuntu-latest",
    "limpieza global": r"docker (system|volume) prune -a?f|docker rm -f \$\(docker ps",
}
README = ["🎯 Objetivos de la Semana", "📋 Prerrequisitos", "🗂️ Estructura de la Semana", "📝 Contenidos",
          "⏱️ Distribución del Tiempo (10 horas)", "🎩 Trucos y atajos", "📌 Entregables", "✅ Verificación",
          "🔗 Navegación"]
TEORIA = ["🎯 Objetivos", "✅ Checklist de Verificación"]
PRACTICA = ["🎯 Qué vas a conseguir", "📋 Antes de empezar", "✅ Resultado", "🧯 Si algo sale mal", "🧹 Limpieza"]
PROYECTO = ["🎯 Objetivo", "📦 Qué construyes", "✅ Requisitos verificables", "🎨 Criterios de calidad",
            "💡 Adaptación a tu dominio", "🚦 Cómo entregarlo", "🧯 Errores comunes", "🔗 Navegación"]
RUBRICA = ["📊 Distribución de Evidencias", "🧠 Conocimiento (30%)", "💪 Desempeño (40%)", "📦 Producto (30%)"]
FILA = re.compile(r"^\| (?:\[)?(\d\d)(?:\]\([^)]*\))? \| .+ \| (✅|⬜) \|$", re.M)


def sin_codigo(texto):
    return re.sub(r"`[^`\n]*`", "", re.sub(r"^( *)(`{3,}).*?^\1\2`*\s*$", "", texto, flags=re.M | re.S))


def titulos(texto):
    return re.findall(r"^#{1,6} (.+?)\s*$", sin_codigo_bloques(texto), re.M)


def sin_codigo_bloques(texto):
    return re.sub(r"^( *)(`{3,}).*?^\1\2`*\s*$", "", texto, flags=re.M | re.S)


def ancla(titulo):
    return re.sub(r"[^\w\- ]", "", titulo.lower()).replace(" ", "-")


def faltan(archivo, texto, secciones, errores):
    vistas = titulos(texto)
    posicion = -1
    for seccion in secciones:
        if seccion not in vistas:
            errores.append(f"{archivo}: falta la sección «{seccion}»")
        elif vistas.index(seccion) < posicion:
            errores.append(f"{archivo}: «{seccion}» fuera de orden")
        else:
            posicion = vistas.index(seccion)


def reglas(archivo, texto, patrones, errores):
    for n, linea in enumerate(texto.splitlines(), 1):
        if any(m in linea for m in MARCAS):
            continue
        errores += [f"{archivo}:{n}: {que}: {linea.strip()[:80]}" for que, p in patrones.items() if re.search(p, linea)]


def enlaces(ruta, texto, errores):
    for destino in re.findall(r"\]\(([^)\s]+)(?: \"[^\"]*\")?\)|(?:src|href)=\"([^\"]+)\"", sin_codigo(texto)):
        destino = destino[0] or destino[1]
        if re.match(r"[a-z]+:", destino) or destino == "#":
            continue
        camino, _, fragmento = destino.partition("#")
        objetivo = (ruta.parent / unquote(camino)) if camino else ruta
        if not objetivo.exists():
            errores.append(f"{ruta.relative_to(RAIZ)}: enlace roto {destino}")
        elif fragmento and objetivo.suffix == ".md":
            if unquote(fragmento) not in {ancla(t) for t in titulos(objetivo.read_text())}:
                errores.append(f"{ruta.relative_to(RAIZ)}: ancla inexistente {destino}")


def horas(texto):
    bloque = texto.split("⏱️ Distribución del Tiempo", 1)[-1].split("\n## ", 1)[0]
    filas = re.findall(r"^\| (?!\*\*)[^|]+\| *(\d+(?:[.,]\d+)?)(?: h)? *\|$", bloque, re.M)
    return sum(float(f.replace(",", ".")) for f in filas)


def videos(carpeta, errores):
    ruta = carpeta / "4-recursos/videografia/README.md"
    for n, linea in enumerate(ruta.read_text().splitlines() if ruta.exists() else [], 1):
        if not re.search(r"youtube\.com/watch|youtu\.be/|vimeo\.com/\d", linea):
            continue
        fecha = re.search(r"\b20\d\d-\d\d-\d\d\b", linea)
        if not fecha:
            errores.append(f"{ruta.relative_to(RAIZ)}:{n}: video sin fecha de publicación")
        elif date.fromisoformat(fecha[0]) < date.today() - timedelta(days=365):
            errores.append(f"{ruta.relative_to(RAIZ)}:{n}: video de hace más de un año ({fecha[0]})")


def semana(carpeta, errores):
    def leer(relativa):
        ruta = carpeta / relativa
        if not ruta.exists():
            errores.append(f"{carpeta.name}: falta {relativa}")
            return ""
        return ruta.read_text()

    readme = leer("README.md")
    faltan(f"{carpeta.name}/README.md", readme, README, errores)
    if readme and horas(readme) != 10:
        errores.append(f"{carpeta.name}/README.md: la tabla de tiempos suma {horas(readme):g}, no 10")
    faltan(f"{carpeta.name}/3-proyecto", leer("3-proyecto/README.md"), PROYECTO, errores)
    faltan(f"{carpeta.name}/rubrica", leer("rubrica-evaluacion.md"), RUBRICA, errores)
    for r in ("ebooks-free", "videografia", "webgrafia"):
        leer(f"4-recursos/{r}/README.md")
    leer("5-glosario/README.md")
    practicas = [*carpeta.glob("2-practicas/*.md"), *carpeta.glob("2-practicas/*/README.md")]
    for grupo, secciones in ((carpeta.glob("1-teoria/*.md"), TEORIA), (practicas, PRACTICA)):
        for f in grupo:
            faltan(f.relative_to(RAIZ), f.read_text(), secciones, errores)
    todo = "".join(f.read_text() for f in carpeta.rglob("*.md"))
    for svg in carpeta.glob("0-assets/*.svg"):
        if svg.name not in todo:
            errores.append(f"{svg.relative_to(RAIZ)}: SVG sin enlazar")
    for f in carpeta.rglob("*.md"):
        if "← Anterior" not in f.read_text() and "starter" not in f.parts:
            errores.append(f"{f.relative_to(RAIZ)}: sin tabla de navegación")


def main():
    errores = []
    tablas = {f: FILA.findall((RAIZ / f).read_text())
              for f in ("bootcamp/README.md", "README.md", "README_EN.md", "CLAUDE.md")}
    estado = tablas["bootcamp/README.md"]
    if [n for n, _ in estado] != [f"{i:02d}" for i in range(1, 17)]:
        errores.append("bootcamp/README.md: la tabla no tiene las 16 semanas en orden")
    errores += [f"{f}: la tabla de semanas no coincide con el índice" for f, t in tablas.items() if t != estado]
    publicadas = set()
    for numero, marca in estado:
        carpetas = list(RAIZ.glob(f"bootcamp/week-{numero}-*"))
        if marca == "✅":
            publicadas.update(carpetas)
            if len(carpetas) != 1:
                errores.append(f"semana {numero}: publicada sin una carpeta única")
    for carpeta in sorted(publicadas):
        semana(carpeta, errores)
        videos(carpeta, errores)

    for ruta in sorted(RAIZ.rglob("*")):
        relativa = ruta.relative_to(RAIZ)
        if not ruta.is_file() or relativa.parts[0] == ".git" or relativa.parts[0] == "scripts":
            continue
        if ruta.suffix == ".svg":
            try:
                ET.parse(ruta)
            except ET.ParseError as e:
                errores.append(f"{relativa}: SVG inválido: {e}")
        try:
            texto = ruta.read_text()
        except UnicodeDecodeError:
            continue
        if ruta.suffix == ".md":
            enlaces(ruta, texto, errores)
        # La guía y la auditoría nombran lo prohibido para explicarlo.
        if relativa.name in ("CLAUDE.md", "AUDIT.md", "CHANGELOG.md", ".gitignore"):
            continue
        reglas(relativa, texto, CRITICOS, errores)
        if any(p in ruta.parents for p in publicadas) or relativa.parts[0] == "docs":
            reglas(relativa, texto, ESTILO, errores)

    print("\n".join(errores))
    print(f"{len(publicadas)} semanas publicadas, {len(errores)} errores")
    return bool(errores)


if __name__ == "__main__":
    sys.exit(main())
