"""Pruebas de equivalencia: secuencial == paralelo == distribuido == pandas (independiente).
Ejecutar desde la raíz del repo:  python -m pytest tests/test_equivalencia.py -v
(o sin pytest:  python tests/test_equivalencia.py)"""
import random
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd  # noqa: E402

from src.distributed import validate  # noqa: E402
from src.distributed.data_io import leer_dataframe, leer_registros  # noqa: E402
from src.distributed.distributed import MotorDistribuido  # noqa: E402
from src.distributed.mapreduce import OPERACIONES  # noqa: E402
from src.distributed.parallel import MotorParalelo  # noqa: E402
from src.distributed.partitioning import limites, particionar  # noqa: E402
from src.distributed.sequential import baseline_pandas, ejecutar_secuencial  # noqa: E402

NP = 7  # número de particiones de prueba (no divide exactamente a N)


def _csv_sintetico(n=20_001, seed=7):
    rnd = random.Random(seed)
    deps = ["PIURA", "LIMA", "LORETO", "LA LIBERTAD", "ICA"]
    filas = []
    for _ in range(n):
        filas.append({
            "departamento": rnd.choice(deps), "provincia": "X", "distrito": "Y", "localidad": "",
            "enfermedad": "DENGUE SIN SIGNOS DE ALARMA", "ano": rnd.randint(2000, 2025),
            "semana": rnd.randint(1, 53), "diagnostic": rnd.choice(["A97.0", "A97.1", "A97.2"]),
            "tipo_dx": rnd.choice(["C", "C", "C", "P"]), "diresa": "10",
            "ubigeo": rnd.choice(["010101", "000123", "200101"]), "localcod": "", "edad": 30,
            "tipo_edad": "A", "sexo": "F"})
    d = Path(tempfile.mkdtemp()) / "sintetico.csv"
    pd.DataFrame(filas).to_csv(d, index=False)
    return d


def test_particiones_sin_perdida_ni_duplicados():
    for n in (0, 1, 5, 20_001):
        regs = list(range(n))
        partes = particionar(regs, NP)
        assert sum(len(p) for p in partes) == n
        assert [x for p in partes for x in p] == regs  # mismo orden, sin duplicar ni perder
        tam = [len(p) for p in partes]
        assert max(tam) - min(tam) <= 1
    assert limites(10, 4, 3) == (8, 10)


def test_equivalencia_total():
    csv = _csv_sintetico()
    regs, _ = leer_registros(csv)
    df = leer_dataframe(csv)
    n = len(regs)
    partes = particionar(regs, NP)
    for op in ("principal", "completa"):
        base = baseline_pandas(df, op)
        seq, _, log = ejecutar_secuencial(partes, op)
        assert validate.comparar_resultados(seq, base) == [], "secuencial != pandas"
        assert validate.validar_log(log, n, NP) == []

        mp_ = MotorParalelo(2)
        mp_.iniciar()
        par, _, log = mp_.ejecutar(partes, op)
        mp_.cerrar()
        assert validate.comparar_resultados(seq, par) == [], "paralelo != secuencial"
        assert validate.validar_log(log, n, NP) == []

        md = MotorDistribuido(csv, n_workers=2, base_port=5301)
        md.iniciar()
        dis, _, log = md.ejecutar(NP, op)
        md.cerrar()
        assert validate.comparar_resultados(seq, dis) == [], "distribuido != secuencial"
        assert validate.validar_log(log, n, NP) == []
        assert {x["worker"] for x in log} <= {"127.0.0.1:5301", "127.0.0.1:5302"}
        esperado = {"total_notificaciones": n,
                    "casos_confirmados": int((df.tipo_dx == "C").sum()),
                    "casos_probables": int((df.tipo_dx == "P").sum())}
        assert validate.validar_totales(seq, OPERACIONES[op], {**esperado, "filas_anio_departamento":
                                        sum(1 for k in seq if k[0] == "anio_departamento")}) == []


def test_comparacion_con_referencia():
    csv = _csv_sintetico()
    df = leer_dataframe(csv)
    regs, _ = leer_registros(csv)
    seq, _, _ = ejecutar_secuencial(particionar(regs, NP), "principal")
    ref = df.assign(c=(df.tipo_dx == "C").astype(int), p=(df.tipo_dx == "P").astype(int)).groupby(
        ["ano", "departamento"]).agg(total_notificaciones=("c", "size"), casos_confirmados=("c", "sum"),
                                     casos_probables=("p", "sum")).reset_index()
    ruta = csv.parent / "ref.csv"
    ref.to_csv(ruta, index=False)
    nref, dif = validate.comparar_con_referencia(seq, ruta)
    assert nref == len(ref) and dif == []


def test_tolerancia_a_fallos_mapreduce():
    """Inyección de fallo: el worker 1 'se cae' en su primera partición DESPUÉS de que el worker 0
    ya vació la cola. La partición reencolada debe procesarla el worker vivo (antes quedaba huérfana
    y la ejecución abortaba con 'Faltan particiones')."""
    import time
    csv = _csv_sintetico()
    regs, _ = leer_registros(csv)
    seq, _, _ = ejecutar_secuencial(particionar(regs, NP), "completa")

    md = MotorDistribuido(csv, n_workers=2, base_port=5311)
    md.iniciar()
    victima = md.coord.conexiones[1]
    pedir_original = victima.pedir

    def pedir_que_falla(**msg):
        time.sleep(1.0)              # el otro worker termina las demás particiones mientras tanto
        victima.sock.close()          # caída del worker: se pierde la conexión
        return pedir_original(**msg)  # -> OSError, igual que un nodo caído
    victima.pedir = pedir_que_falla
    try:
        dis, _, log = md.ejecutar(NP, "completa")
        errores = md.coord.errores
    finally:
        md.cerrar()
    assert len(errores) == 1 and "127.0.0.1:5312" in errores[0]
    assert validate.comparar_resultados(seq, dis) == [], "resultado incorrecto tras el fallo"
    assert validate.validar_log(log, len(regs), NP) == []
    assert {x["worker"] for x in log} == {"127.0.0.1:5311"}  # todo lo terminó el worker vivo


if __name__ == "__main__":
    test_particiones_sin_perdida_ni_duplicados()
    test_equivalencia_total()
    test_comparacion_con_referencia()
    test_tolerancia_a_fallos_mapreduce()
    print("TODAS LAS PRUEBAS PASARON")
