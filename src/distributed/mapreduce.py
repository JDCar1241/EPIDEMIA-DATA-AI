"""MAP y REDUCE del proyecto.

Definición de conteo (se mantiene en todos los modos):
  - total_notificaciones = número de registros (filas). NO son pacientes únicos.
  - casos_confirmados    = registros con tipo_dx == 'C'
  - casos_probables      = registros con tipo_dx == 'P'
No se crea la categoría 'sospechoso' (no existe en el dataset).

Cada valor es la terna (total, confirmados, probables).
"""

OPERACIONES = {
    # Operación pedida por el Integrante 3 para validar contra referencia_procesamiento_distribuido.csv
    "principal": ["anio_departamento"],
    # Las cinco operaciones del curso + la principal, en una sola pasada
    "completa": ["anio_departamento", "departamento", "anio", "semana", "diagnostico", "ubigeo"],
}

NOMBRES_CLAVE = {
    "anio_departamento": ["ano", "departamento"],
    "departamento": ["departamento"],
    "anio": ["ano"],
    "semana": ["semana"],
    "diagnostico": ["diagnostic"],
    "ubigeo": ["ubigeo"],
}


def mapper(registro, familias):
    """MAP: un registro -> pares ((familia, *claves), (total, conf, prob))."""
    ano, semana, departamento, diagnostic, tipo_dx, ubigeo = registro
    valor = (1, 1 if tipo_dx == "C" else 0, 1 if tipo_dx == "P" else 0)
    for f in familias:
        if f == "anio_departamento":
            yield (f, ano, departamento), valor
        elif f == "departamento":
            yield (f, departamento), valor
        elif f == "anio":
            yield (f, ano), valor
        elif f == "semana":
            yield (f, semana), valor
        elif f == "diagnostico":
            yield (f, diagnostic), valor
        elif f == "ubigeo":
            yield (f, ubigeo), valor


def map_particion(registros, operacion="completa"):
    """Aplica MAP a una partición con combiner local (suma parcial dentro del mapper)."""
    familias = OPERACIONES[operacion]
    acc = {}
    for reg in registros:
        for clave, (t, c, p) in mapper(reg, familias):
            a = acc.get(clave)
            if a is None:
                acc[clave] = [t, c, p]
            else:
                a[0] += t
                a[1] += c
                a[2] += p
    return acc


def reduce_valores(valores):
    """REDUCE de una clave: suma elemento a elemento las ternas."""
    t = c = p = 0
    for vt, vc, vp in valores:
        t += vt
        c += vc
        p += vp
    return [t, c, p]


def reducer(parciales):
    """REDUCE global: consolida los resultados parciales de todas las particiones/workers."""
    total = {}
    for parcial in parciales:
        for clave, (t, c, p) in parcial.items():
            a = total.get(clave)
            if a is None:
                total[clave] = [t, c, p]
            else:
                a[0] += t
                a[1] += c
                a[2] += p
    return total


# --- Serialización JSON segura (para la red entre Master y Workers) ---
def serializar(parcial):
    return [[list(k), v[0], v[1], v[2]] for k, v in parcial.items()]


def deserializar(lista):
    return {tuple(k): [t, c, p] for k, t, c, p in lista}


def a_tablas(resultado):
    """Convierte el resultado consolidado en un DataFrame por familia de clave."""
    import pandas as pd
    tablas = {}
    for fam, nombres in NOMBRES_CLAVE.items():
        filas = [(*k[1:], v[0], v[1], v[2]) for k, v in resultado.items() if k[0] == fam]
        if not filas:
            continue
        df = pd.DataFrame(filas, columns=nombres + ["total_notificaciones", "casos_confirmados",
                                                   "casos_probables"])
        tablas[fam] = df.sort_values(nombres).reset_index(drop=True)
    return tablas
