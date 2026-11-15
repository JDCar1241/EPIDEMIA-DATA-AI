"""Punto de entrada del módulo del Integrante 4.

  python -m src.distributed.main particionamiento
  python -m src.distributed.main ejecutar --modo secuencial|paralelo|distribuido [--workers N]
  python -m src.distributed.main benchmark [--repeticiones 5]
  python -m src.distributed.main informe
"""
import argparse
import json
import sys

from .config import N_PARTICIONES, RESULTS, resolver_csv, resolver_referencia


def cmd_particionamiento(a):
    from .data_io import leer_dataframe
    from .partitioning import analizar_estrategias, graficar
    csv = resolver_csv(a.csv)
    df = leer_dataframe(csv)
    tabla, estr = analizar_estrategias(df, a.particiones, a.workers)
    out = RESULTS / "benchmarks"
    out.mkdir(parents=True, exist_ok=True)
    tabla.to_csv(out / "analisis_particionamiento.csv", index=False, encoding="utf-8")
    graficar(estr, out / "grafico_particionamiento.png")
    print(tabla.to_string(index=False))
    print(f"\nGuardado en {out}")


def cmd_ejecutar(a):
    from . import validate
    from .data_io import leer_registros
    from .mapreduce import OPERACIONES, a_tablas
    from .partitioning import particionar
    csv = resolver_csv(a.csv)
    registros, t_lec = leer_registros(csv)
    parts = particionar(registros, a.particiones)
    familias = OPERACIONES[a.operacion]
    if a.modo == "secuencial":
        from .sequential import ejecutar_secuencial
        res, tm, log = ejecutar_secuencial(parts, a.operacion)
    elif a.modo == "paralelo":
        from .parallel import MotorParalelo
        m = MotorParalelo(a.workers)
        m.iniciar()
        res, tm, log = m.ejecutar(parts, a.operacion)
        m.cerrar()
    else:
        from .distributed import MotorDistribuido
        m = MotorDistribuido(csv, n_workers=a.workers, remotos=a.remotos, token=a.token)
        info = m.iniciar()
        print("Workers:", json.dumps(info, indent=1))
        res, tm, log = m.ejecutar(a.particiones, a.operacion)
        m.cerrar()
    n = len(registros)
    prob = validate.validar_totales(res, familias) + validate.validar_log(log, n, a.particiones)
    ref = resolver_referencia()
    if ref and "anio_departamento" in familias:
        nref, dif = validate.comparar_con_referencia(res, ref)
        print(f"Referencia Integrante 3: {nref} filas, diferencias: {len(dif)}")
        prob += [f"diferencia vs referencia: {d}" for d in dif[:5]]
    print(f"Modo={a.modo} registros={n:,} lectura={t_lec:.2f}s map={tm['t_map']:.3f}s "
          f"reduce={tm['t_reduce']:.4f}s proceso={tm['t_proceso']:.3f}s")
    print("VALIDACIÓN:", "OK" if not prob else prob)
    out = RESULTS / a.modo
    out.mkdir(parents=True, exist_ok=True)
    for fam, tabla in a_tablas(res).items():
        tabla.to_csv(out / f"resultados_{fam}.csv", index=False, encoding="utf-8")
    import pandas as pd
    pd.DataFrame(log).to_csv(out / "tareas_por_worker.csv", index=False, encoding="utf-8")
    print(f"Resultados en {out}")


def cmd_benchmark(a):
    from .benchmark import correr
    correr(a.csv, a.operacion, a.particiones, a.repeticiones, tuple(a.paralelo), tuple(a.distribuido),
           a.remotos, a.token)


def cmd_informe(a):
    from .make_report import generar
    print("Informe:", generar(a.salida))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="distributed")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def comun(p):
        p.add_argument("--csv", default=None)
        p.add_argument("--particiones", type=int, default=N_PARTICIONES)
        p.add_argument("--operacion", choices=["principal", "completa"], default="completa")

    p = sub.add_parser("particionamiento"); comun(p); p.add_argument("--workers", type=int, default=4)
    p.set_defaults(f=cmd_particionamiento)
    p = sub.add_parser("ejecutar"); comun(p)
    p.add_argument("--modo", choices=["secuencial", "paralelo", "distribuido"], required=True)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--remotos", nargs="*", default=None, help="host:puerto de workers ya iniciados")
    p.add_argument("--token", default=None)
    p.set_defaults(f=cmd_ejecutar)
    p = sub.add_parser("benchmark"); comun(p)
    p.add_argument("--repeticiones", type=int, default=5)
    p.add_argument("--paralelo", type=int, nargs="*", default=[2, 4])
    p.add_argument("--distribuido", type=int, nargs="*", default=[2, 4])
    p.add_argument("--remotos", nargs="*", default=None)
    p.add_argument("--token", default=None)
    p.set_defaults(f=cmd_benchmark)
    p = sub.add_parser("informe"); p.add_argument("--salida", default=None)
    p.set_defaults(f=cmd_informe)
    a = ap.parse_args(argv)
    a.f(a)


if __name__ == "__main__":
    main()
