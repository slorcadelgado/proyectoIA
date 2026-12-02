import os
import re
import sys
import unicodedata

RUTA = "docs/ficha_diseno_funcional.md"
SECCIONES = {1: "problema", 2: "requerimientos", 3: "arquitectura", 4: "criterios", 5: "plan"}
MAX_IMPRESCINDIBLES = 5
PALABRAS_SOLUCION = ["chatbot", "rag", "modelo", "inteligencia artificial", "ia", "llm"]
CAJONES = ["Imprescindible", "Deseable", "Fuera de alcance"]


def normalizar(texto):
    sin_tildes = unicodedata.normalize("NFD", texto)
    sin_tildes = "".join(c for c in sin_tildes if unicodedata.category(c) != "Mn")
    return sin_tildes.lower()


def leer_secciones(texto):
    """Devuelve {número de sección: cuerpo}. Los subtítulos ### quedan dentro del cuerpo."""
    secciones = {}
    for bloque in re.split(r"(?m)^## ", texto)[1:]:
        encabezado, _, cuerpo = bloque.partition("\n")
        m = re.match(r"(\d)\.", encabezado.strip())
        if m:
            secciones[int(m.group(1))] = cuerpo
    return secciones


def verificar(texto):
    errores, avisos = [], []
    secciones = leer_secciones(texto)

    for numero, clave in SECCIONES.items():
        if numero not in secciones:
            errores.append(f"Falta la sección {numero} ({clave})")

    for numero in (1, 2, 3):
        if numero in secciones and "[COMPLETAR" in secciones[numero]:
            errores.append(f"La sección {numero} todavía tiene marcas [COMPLETAR]")
    if errores:
        return errores, avisos

    problema = normalizar(secciones[1])
    for palabra in PALABRAS_SOLUCION:
        if re.search(rf"\b{palabra}\b", problema):
            avisos.append(f"El problema menciona la solución ('{palabra}')")

    req = secciones[2]
    rf = dict(re.findall(r"^- (RF-\d{2}): (.+)$", req, re.M))
    rnf = dict(re.findall(r"^- (RNF-\d{2}): (.+)$", req, re.M))
    if len(rf) < 3:
        errores.append(f"Hay {len(rf)} RF y se piden al menos 3")
    if len(rnf) < 2:
        errores.append(f"Hay {len(rnf)} RNF y se piden al menos 2")
    for rid, texto_rnf in rnf.items():
        if not re.search(r"\d", texto_rnf):
            errores.append(f"{rid}: no tiene ningún número: no se puede comprobar")

    cajones = {}
    for nombre in CAJONES:
        m = re.search(rf"^{nombre}:(.*)$", req, re.M)
        if not m:
            errores.append(f"Falta la línea '{nombre}:' en el alcance")
            cajones[nombre] = []
        else:
            cajones[nombre] = re.findall(r"RF-\d{2}", m.group(1))

    if not cajones["Imprescindible"]:
        errores.append("El MVP no tiene ningún RF imprescindible")
    n_imp = len(cajones["Imprescindible"])
    if n_imp > MAX_IMPRESCINDIBLES:
        errores.append(
            f"El MVP tiene {n_imp} imprescindibles (máximo orientativo: {MAX_IMPRESCINDIBLES})"
        )

    clasificados = [rid for lista in cajones.values() for rid in lista]
    for rid in sorted(set(clasificados) - set(rf)):
        errores.append(f"{rid} aparece en el alcance pero no está definido")
    for rid in rf:
        veces = clasificados.count(rid)
        if veces != 1:
            errores.append(f"{rid} debe estar en exactamente un cajón (está en {veces})")

    arquitectura = secciones[3]
    imagenes = re.findall(r"docs/[\w\-./]+\.(?:png|jpg|jpeg)", arquitectura)
    if not imagenes:
        errores.append("La sección 3 no referencia ningún diagrama en docs/")
    for ruta in imagenes:
        if not os.path.exists(ruta):
            errores.append(f"el diagrama {ruta} no existe en el repositorio")

    return errores, avisos


def main():
    if not os.path.exists(RUTA):
        print(f"No existe {RUTA}. Ejecuta el script desde la raíz del repositorio.")
        sys.exit(1)
    with open(RUTA, encoding="utf-8") as archivo:
        errores, avisos = verificar(archivo.read())
    for aviso in avisos:
        print("AVISO:", aviso)
    for error in errores:
        print("ERROR:", error)
    if errores:
        print(f"\n{len(errores)} problema(s) por resolver")
        sys.exit(1)
    print("Ficha verificada: secciones 1 a 3 completas")


if __name__ == "__main__":
    main()
