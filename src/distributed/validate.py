"""Validación de corrección: totales, no pérdida/duplicación de registros, equivalencia entre modos
y comparación contra la referencia del Integrante 3."""
import pandas as pd
from .config import ESPERADO


def totales(resultado, familia="departamento"):
    filas = [v for k, v in resultado.items() if k[0] == familia]
    return {"total_notificaciones": sum(v[0] for v in filas),
            "casos_confirmados": sum(v[1] for v in filas),
            "casos_probables": sum(v[2] for v in filas)}


def validar_totales(resultado, familias, esperado=None):
    """Cada familia de claves debe sumar exactamente los totales esperados."""
    esperado = esperado or ESPERADO
    problemas = []
    for fam in familias:
        t = totales(resultado, fam)
        for k, v in t.items():
            if v != esperado[k]:
                problemas.append(f"[{fam}] {k}: obtenido {v:,} != esperado {esperado[k]:,}")
    if "anio_departamento" in familias:
        n = sum(1 for k in resultado if k[0] == "anio_departamento")
        if n != esperado["filas_anio_departamento"]:
            problemas.append(f"[anio_departamento] filas {n} != {esperado['filas_anio_departamento']}")
    return problemas


def comparar_resultados(a, b):
    """Igualdad exacta clave por clave. Devuelve lista de diferencias (vacía si son idénticos)."""
    dif = []
    for k in a.keys() | b.keys():
        if a.get(k) != b.get(k):
            dif.append((k, a.get(k), b.get(k)))
    return dif


def validar_log(log, n_registros, n_particiones):
    """No se pierden ni duplican particiones/registros durante la distribución."""
    problemas = []
    ids = sorted(x["particion"] for x in log)
    if ids != list(range(n_particiones)):
        problemas.append(f"Particiones procesadas {ids} != 0..{n_particiones - 1}")
    if sum(x["registros"] for x in log) != n_registros:
        problemas.append("La suma de registros por partición no coincide con el total")
    return problemas


def comparar_con_referencia(resultado, ruta_ref):
    """Compara la agregación año x departamento con referencia_procesamiento_distribuido.csv."""
    ref = pd.read_csv(ruta_ref, dtype={"departamento": str})
    cols = {c.lower(): c for c in ref.columns}
    c_ano = next(cols[c] for c in cols if c in ("ano", "año", "anio", "year"))
    c_dep = cols["departamento"]
    c_t, c_c, c_p = cols["total_notificaciones"], cols["casos_confirmados"], cols["casos_probables"]
    ref_d = {("anio_departamento", int(r[c_ano]), str(r[c_dep])): [int(r[c_t]), int(r[c_c]), int(r[c_p])]
             for _, r in ref.iterrows()}
    mio = {k: v for k, v in resultado.items() if k[0] == "anio_departamento"}
    return len(ref_d), comparar_resultados(mio, ref_d)
