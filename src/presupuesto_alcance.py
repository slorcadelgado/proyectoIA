FACTOR_NOVEDAD = 1.5
HORAS_DISPONIBLES = 20
RESERVA_PRUEBAS_DOCS = 0.30
MARGEN_IMPREVISTOS = 0.20
CAPAS_OBLIGATORIAS = {"api", "rag", "contenedor"}

funcionalidades = [
    {"id": "RF-01", "horas": 2, "capa": "api", "tipo": "imprescindible", "novedad": True, "sistema_real": False,
     "nombre": "Endpoint de consulta con decisión en JSON"},
    {"id": "RF-02", "horas": 1, "capa": "rag", "tipo": "imprescindible", "novedad": False, "sistema_real": False,
     "nombre": "Respuesta con política citada desde el índice"},
    {"id": "RF-03", "horas": 1, "capa": "otra", "tipo": "imprescindible", "novedad": False, "sistema_real": False,
     "nombre": "Reglas de plazo y estado del pedido en código"},
    {"id": "RF-04", "horas": 1, "capa": "otra", "tipo": "deseable", "novedad": False, "sistema_real": False,
     "nombre": "Estado de envío con datos de la base de datos"},
    {"id": "RF-05", "horas": 1, "capa": "otra", "tipo": "deseable", "novedad": False, "sistema_real": False,
     "nombre": "Aprobación humana antes de un reembolso"},
    {"id": "RF-06", "horas": 10, "capa": "otra", "tipo": "deseable", "novedad": True, "sistema_real": True,
     "nombre": "Consulta del sistema de pedidos real de la empresa"},
    {"id": "RF-07", "horas": 2, "capa": "contenedor", "tipo": "imprescindible", "novedad": True, "sistema_real": False,
     "nombre": "Contenedor Docker que levanta el servicio con un comando"},
]


def horas_reales(f):
    return f["horas"] * (FACTOR_NOVEDAD if f["novedad"] else 1)


def presupuesto():
    neto = 1 - RESERVA_PRUEBAS_DOCS - MARGEN_IMPREVISTOS
    return round(HORAS_DISPONIBLES * neto, 2)


def recortar(lista):
    limite = presupuesto()
    dentro, fuera = [], []
    usado = 0.0
    orden = sorted(lista, key=lambda f: (f["tipo"] != "imprescindible", horas_reales(f)))
    for f in orden:
        h = horas_reales(f)
        if f["sistema_real"]:
            fuera.append((f, "requiere datos o sistemas reales"))
        elif usado + h <= limite:
            dentro.append(f)
            usado += h
        else:
            fuera.append((f, "no cabe en el presupuesto"))
    return dentro, fuera, usado


def informe(lista):
    pedido = sum(horas_reales(f) for f in lista)
    dentro, fuera, usado = recortar(lista)
    print(f"Pedido: {pedido:.1f} h | Presupuesto: {presupuesto():.1f} h "
          f"({pedido / presupuesto():.1f} veces lo disponible)")
    print(f"\nDENTRO DEL MVP ({usado:.1f} h):")
    for f in dentro:
        print(f"  {f['id']} {f['nombre']} [{f['capa']}, {horas_reales(f):.1f} h]")
    print("\nFUERA DE ALCANCE:")
    for f, motivo in fuera:
        print(f"  {f['id']} {f['nombre']} -> {motivo}")
    faltantes = CAPAS_OBLIGATORIAS - {f["capa"] for f in dentro}
    if faltantes:
        print("\nATENCION: capas obligatorias sin cubrir:", ", ".join(sorted(faltantes)))
    else:
        print("\nLas tres capas obligatorias están cubiertas.")


if __name__ == "__main__":
    informe(funcionalidades)
