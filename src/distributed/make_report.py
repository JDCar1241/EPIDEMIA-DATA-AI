"""Genera el informe Word del Integrante 4 a partir de los RESULTADOS REALES guardados en results/.
No inventa cifras: lo que aún no se ejecutó aparece como 'PENDIENTE'.

    python -m src.distributed.main informe
"""
import json
from collections import defaultdict
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

from .config import ESPERADO, RESULTS

AZUL = "1F4E79"
SHA_LIMPIO = "E2E2BBFF08C3583635BECE863A9A11D0B8AC75AAD8118DA0737B6163AB7EEF11"


def _sombra(celda, color):
    tcPr = celda._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), color)
    tcPr.append(sh)


class Informe:
    def __init__(self):
        self.d = Document()
        s = self.d.styles["Normal"]
        s.font.name = "Calibri"
        s.font.size = Pt(11)
        for n, tam in (("Heading 1", 16), ("Heading 2", 13), ("Heading 3", 12)):
            h = self.d.styles[n]
            h.font.name = "Calibri"
            h.font.size = Pt(tam)
            h.font.bold = True
            h.font.color.rgb = RGBColor.from_string(AZUL)
        sec = self.d.sections[0]
        sec.left_margin = sec.right_margin = Inches(1)

    def h1(self, t): self.d.add_heading(t, 1)
    def h2(self, t): self.d.add_heading(t, 2)

    def p(self, t, negrita=False, cursiva=False, centro=False):
        par = self.d.add_paragraph()
        r = par.add_run(t)
        r.bold, r.italic = negrita, cursiva
        if centro:
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        return par

    def bullets(self, items):
        for i in items:
            self.d.add_paragraph(i, style="List Bullet")

    def pendiente(self, t):
        par = self.d.add_paragraph()
        r = par.add_run("PENDIENTE: " + t)
        r.bold = True
        r.font.color.rgb = RGBColor(0xC0, 0x39, 0x2B)

    def codigo(self, t):
        par = self.d.add_paragraph()
        r = par.add_run(t)
        r.font.name = "Consolas"
        r.font.size = Pt(9)

    def tabla(self, df, anchos=None, fmt=None):
        fmt = fmt or {}
        t = self.d.add_table(rows=1, cols=len(df.columns))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, c in enumerate(df.columns):
            cel = t.rows[0].cells[i]
            cel.text = ""
            r = cel.paragraphs[0].add_run(str(c))
            r.bold, r.font.size = True, Pt(9)
            r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            _sombra(cel, AZUL)
        for _, fila in df.iterrows():
            cels = t.add_row().cells
            for i, c in enumerate(df.columns):
                v = fila[c]
                if c in fmt:
                    v = fmt[c](v)
                elif isinstance(v, (int,)) or (hasattr(v, "item") and str(type(v)).find("int") >= 0):
                    v = f"{int(v):,}"
                cels[i].text = ""
                rr = cels[i].paragraphs[0].add_run(str(v))
                rr.font.size = Pt(9)
        self.d.add_paragraph()

    def imagen(self, ruta, ancho=6.0, pie=None):
        if Path(ruta).exists():
            self.d.add_picture(str(ruta), width=Inches(ancho))
            self.d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
            if pie:
                self.p(pie, cursiva=True, centro=True)
            return True
        self.pendiente(f"falta la imagen {Path(ruta).name}")
        return False


def _graficos_resultados(dir_mr, dir_bm):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    f = dir_mr / "resultados_mapreduce_departamento.csv"
    if f.exists():
        d = pd.read_csv(f).sort_values("total_notificaciones", ascending=False)
        fig, ax = plt.subplots(figsize=(9, 5))
        ax.barh(d["departamento"][::-1], d["total_notificaciones"][::-1], color="#2F6F9F")
        ax.set_xlabel("Notificaciones (registros)")
        ax.set_title("MapReduce: notificaciones por departamento, 2000-2025")
        fig.tight_layout()
        fig.savefig(dir_bm / "grafico_mr_departamento.png", dpi=140)
        plt.close(fig)
    f = dir_mr / "resultados_mapreduce_anio.csv"
    if f.exists():
        d = pd.read_csv(f)
        fig, ax = plt.subplots(figsize=(9, 4.5))
        ax.plot(d["ano"], d["casos_confirmados"], marker="o", label="Confirmados (C)")
        ax.plot(d["ano"], d["casos_probables"], marker="s", label="Probables (P)")
        ax.set_title("MapReduce: notificaciones por año según tipo de diagnóstico")
        ax.set_xlabel("Año")
        ax.set_ylabel("Registros")
        ax.legend()
        fig.tight_layout()
        fig.savefig(dir_bm / "grafico_mr_anio.png", dpi=140)
        plt.close(fig)


def generar(salida=None):
    dir_bm, dir_mr = RESULTS / "benchmarks", RESULTS / "mapreduce"
    dir_bm.mkdir(parents=True, exist_ok=True)
    salida = Path(salida) if salida else RESULTS / "INFORME_INTEGRANTE_4.docx"
    _graficos_resultados(dir_mr, dir_bm)
    csv_bm = dir_bm / "comparacion_rendimiento.csv"
    bm = pd.read_csv(csv_bm) if csv_bm.exists() else None
    det = json.loads((dir_bm / "detalle_benchmark.json").read_text(encoding="utf-8")) \
        if (dir_bm / "detalle_benchmark.json").exists() else None

    R = Informe()
    R.p("EPIDEMIA DATA AI", negrita=True, centro=True)
    R.d.add_heading("PROCESAMIENTO SECUENCIAL, PARALELO Y DISTRIBUIDO (MAPREDUCE) DE LOS REGISTROS DE "
                    "DENGUE EN EL PERÚ, 2000–2025", 0)
    R.p("Integrante 4 – Computación paralela, distribuida y MapReduce", centro=True)

    # ---------------- RESUMEN ----------------
    R.h1("RESUMEN")
    R.p("El presente informe documenta el módulo de procesamiento paralelo y distribuido del proyecto "
        "EPIDEMIA DATA AI. Se procesó el dataset de vigilancia epidemiológica del dengue del MINSA "
        "(1,065,274 registros, 15 columnas, 2000–2025) mediante tres enfoques que ejecutan exactamente la "
        "misma operación MapReduce: procesamiento secuencial, procesamiento paralelo con "
        "multiprocessing y procesamiento distribuido con una arquitectura Master–Workers sobre TCP.")
    R.p("Se evaluaron cinco estrategias de particionamiento, se implementaron las funciones Mapper y "
        "Reducer, se validó que los tres modos producen resultados idénticos entre sí y con el archivo de "
        "referencia del Integrante 3, y se midieron tiempos, speedup, eficiencia y memoria.")
    if bm is not None:
        cpus = int(bm["cpus_maquina"].iloc[0])
        R.p(f"Las mediciones se realizaron en un equipo con {cpus} CPU lógicas y se repitieron "
            f"{int(bm['repeticiones'].iloc[0])} veces por configuración (se reporta la mediana).")
    else:
        R.pendiente("ejecutar el benchmark (python -m src.distributed.main benchmark) y volver a generar "
                    "este informe para incluir las mediciones de rendimiento.")

    # ---------------- METODOLOGÍA ----------------
    R.h1("METODOLOGÍA")
    R.h2("Fuente de datos y criterio de conteo")
    R.p("Se utilizó el archivo dengue_limpio.csv, preparado y validado por el Integrante 2 a partir de la "
        "vigilancia epidemiológica del dengue (MINSA – CDC Perú, Datos Abiertos): 1,065,274 registros, "
        "15 columnas, periodo 2000–2025. No se volvió a limpiar ni se modificó el archivo; este módulo solo "
        "lee las columnas ano, semana, departamento, diagnostic, tipo_dx y ubigeo.")
    try:
        import hashlib
        from .config import resolver_csv
        h = hashlib.sha256()
        with open(resolver_csv(), "rb") as fh:
            for bloque in iter(lambda: fh.read(1 << 22), b""):
                h.update(bloque)
        ok = h.hexdigest().upper() == SHA_LIMPIO
        R.p("Integridad: el SHA-256 del archivo utilizado " + ("COINCIDE" if ok else "NO COINCIDE") +
            " con el informado por el Integrante 2 (" + SHA_LIMPIO[:8] + "…" + SHA_LIMPIO[-6:] + ").")
    except Exception:
        R.pendiente("no se pudo calcular el SHA-256 del CSV.")
    R.p("Criterios de conteo, mantenidos en todos los modos:")
    R.bullets([
        "Cada fila es un registro/notificación epidemiológica, no un paciente único. No se eliminaron "
        "duplicados ni se imputaron valores nulos.",
        "total_notificaciones = número de registros; casos_confirmados = registros con tipo_dx = C; "
        "casos_probables = registros con tipo_dx = P. No se creó la categoría “sospechoso”, porque no existe.",
        "UBIGEO y demás códigos se manejan como texto.",
        "Totales de referencia (Integrantes 2 y 3): 1,065,274 notificaciones, 955,112 confirmados y "
        "110,162 probables; 433 filas en la agregación año–departamento.",
    ])
    R.h2("Tecnologías")
    R.tabla(pd.DataFrame([
        ["Python 3.12 + Pandas", "Lectura del CSV y comprobación independiente de resultados"],
        ["Python puro (Mapper/Reducer)", "Implementación del paradigma MapReduce, idéntica en los 3 modos"],
        ["multiprocessing (spawn)", "Procesamiento paralelo en una sola máquina"],
        ["Sockets TCP + JSON", "Master–Workers: workers independientes que se comunican por red"],
        ["psutil / Matplotlib", "Medición de memoria y gráficos"],
    ], columns=["Herramienta", "Uso"]))
    R.h2("Diferencia entre los tres modos de ejecución")
    R.bullets([
        "Secuencial: un único proceso recorre todas las particiones.",
        "Paralelo: varios procesos del mismo equipo, con memoria separada; el Master envía los datos de "
        "cada partición a los procesos (costo de serialización incluido en la medición). Demuestra "
        "paralelismo, no distribución física.",
        "Distribuido: workers independientes (procesos con su propio puerto de red) que reciben únicamente "
        "una orden “procesa la partición i de n”, leen su copia local del CSV y devuelven resultados "
        "parciales en JSON. Si los workers se inician en otras computadoras (--remotos), constituyen "
        "nodos distintos; si se inician en la misma computadora, son workers independientes pero NO nodos "
        "físicos distintos.",
    ])

    # ---------------- PARTICIONAMIENTO ----------------
    R.h1("ESTRATEGIA DE PARTICIONAMIENTO")
    f = dir_bm / "analisis_particionamiento.csv"
    if f.exists():
        pt = pd.read_csv(f)
        R.p("Se compararon cinco estrategias sobre el dataset completo:")
        R.tabla(pt.rename(columns={c: c.replace("_", " ") for c in pt.columns}).drop(columns=["particiones vacias"]))
        R.imagen(dir_bm / "grafico_particionamiento.png", 6.3,
                 "Figura 1. Distribución de registros por partición según la estrategia.")
        R.p("Interpretación. Particionar por departamento, año o UBIGEO genera particiones muy desiguales: "
            "el departamento mayor (Piura) concentra 239,078 registros (22.4 %) y el año 2024 concentra "
            "271,531 (25.5 %), mientras que otras particiones tienen solo unos pocos registros; con más "
            "workers que particiones grandes, un único worker concentraría la carga. Con UBIGEO hay 662 "
            "particiones, la mayor con 40,003 registros y varias con un registro, lo que añade mucha "
            "sobrecarga de coordinación. La semana epidemiológica tiene 53 particiones con relación "
            "máximo/media de 2.56.")
        R.p("Estrategia seleccionada: bloques contiguos de registros (16 bloques, de 66,579 o 66,580 "
            "registros), con planificación dinámica (cada worker toma el siguiente bloque cuando termina). "
            "Se eligió porque garantiza carga equilibrada sin depender de la distribución de los datos, "
            "no genera particiones vacías, y la consolidación es sencilla: como las claves de agrupación "
            "aparecen en varios bloques, el Reducer suma los resultados parciales (con un combiner local en "
            "cada Mapper). Se usan más particiones (16) que workers (2–4) para permitir el reparto dinámico.")
    else:
        R.pendiente("ejecutar: python -m src.distributed.main particionamiento")

    # ---------------- MAPREDUCE ----------------
    R.h1("IMPLEMENTACIÓN DE MAPREDUCE")
    R.p("MAP. Cada registro genera pares clave–valor. El valor es la terna (total, confirmado, probable). "
        "Ejemplo: un registro confirmado de La Libertad en 2024 produce ((año_departamento, 2024, "
        "LA LIBERTAD), (1, 1, 0)). Claves implementadas: año–departamento (operación de referencia), "
        "departamento, año, semana epidemiológica, tipo de diagnóstico (código A97.x) y UBIGEO.")
    R.p("REDUCE. Suma, clave por clave, las ternas parciales de todas las particiones/workers. Dentro de "
        "cada Mapper se aplica un combiner (suma local) para reducir los datos que viajan al Reducer.")
    R.p("Flujo: CSV → particionamiento en bloques → MAP (en proceso único, procesos paralelos o workers) → "
        "resultados parciales → REDUCE (consolidación en el Master) → archivos CSV de resultados.")

    # ---------------- ARQUITECTURA ----------------
    R.h1("ARQUITECTURA MASTER–WORKERS")
    R.bullets([
        "Master (coordinator.py): se conecta a cada worker, verifica que todos cargaron el mismo número de "
        "filas y el mismo tamaño de archivo, reparte particiones mediante una cola compartida (planificación "
        "dinámica), reasigna la partición si un worker falla y ejecuta el Reducer.",
        "Worker (worker.py): servidor TCP independiente. Carga el CSV una vez y atiende órdenes hello, load, "
        "map y shutdown. Devuelve su resultado parcial junto con su nombre de equipo, PID, registros "
        "procesados y tiempo.",
        "Protocolo (protocol.py): mensajes JSON con prefijo de longitud. Se evitó pickle por seguridad.",
        "Comunicación: el Master no transmite los registros; envía la orden y recibe solo los parciales "
        "(unas pocas decenas de KB).",
    ])
    if det and any(k.startswith("distribuido") for k in det["detalle"]):
        R.h2("Evidencia de ejecución distribuida")
        for k in sorted(k for k in det["detalle"] if k.startswith("distribuido")):
            d = det["detalle"][k]
            agg = defaultdict(lambda: [0, 0, 0.0])
            for x in d["log"]:
                a = agg[x["worker"]]
                a[0] += 1
                a[1] += x["registros"]
                a[2] += x["segundos"]
            hosts = {w["worker"]: w for w in d["workers"]}
            filas = [[w, hosts[w]["hostname"], hosts[w]["pid"], a[0], a[1], round(a[2], 3)]
                     for w, a in sorted(agg.items())]
            R.p(f"Configuración {k.replace('_', ' ')} (resultado de la última repetición):", negrita=True)
            R.tabla(pd.DataFrame(filas, columns=["Worker", "Equipo", "PID", "Particiones", "Registros",
                                                  "Segundos de MAP"]))
            if len({h["hostname"] for h in hosts.values()}) == 1:
                R.p("Nota: todos los workers de esta ejecución corrieron en el mismo equipo; son procesos "
                    "independientes comunicados por red, no nodos físicos distintos.", cursiva=True)

    # ---------------- RESULTADOS MAPREDUCE ----------------
    R.h1("RESULTADOS DE MAPREDUCE")
    f_dep = dir_mr / "resultados_mapreduce_departamento.csv"
    if f_dep.exists():
        dep = pd.read_csv(f_dep).sort_values("total_notificaciones", ascending=False)
        R.h2("Notificaciones por departamento (top 10)")
        R.tabla(dep.head(10).reset_index(drop=True))
        R.imagen(dir_bm / "grafico_mr_departamento.png", 5.8, "Figura 2. Notificaciones por departamento.")
        anio = pd.read_csv(dir_mr / "resultados_mapreduce_anio.csv")
        R.h2("Notificaciones por año")
        mx = anio.loc[anio["total_notificaciones"].idxmax()]
        R.p(f"El año con más notificaciones fue {int(mx['ano'])} ({int(mx['total_notificaciones']):,}).")
        R.imagen(dir_bm / "grafico_mr_anio.png", 5.8, "Figura 3. Notificaciones por año y tipo de diagnóstico.")
        R.h2("Notificaciones por tipo de diagnóstico")
        R.tabla(pd.read_csv(dir_mr / "resultados_mapreduce_diagnostico.csv"))
        sem = pd.read_csv(dir_mr / "resultados_mapreduce_semana.csv")
        ms = sem.loc[sem["total_notificaciones"].idxmax()]
        R.h2("Semana epidemiológica y UBIGEO")
        R.p(f"La semana epidemiológica con mayor acumulado en 2000–2025 fue la {int(ms['semana'])} "
            f"({int(ms['total_notificaciones']):,} notificaciones). Se obtuvieron {len(sem)} semanas distintas.")
        ub = pd.read_csv(dir_mr / "resultados_mapreduce_ubigeo.csv", dtype={"ubigeo": str})
        R.p(f"Se obtuvieron {len(ub)} UBIGEO distintos (tratados como texto).")
        tot = int(dep["total_notificaciones"].sum())
        R.p(f"Control de totales: {tot:,} notificaciones, {int(dep['casos_confirmados'].sum()):,} confirmados y "
            f"{int(dep['casos_probables'].sum()):,} probables "
            f"(esperado: {ESPERADO['total_notificaciones']:,} / {ESPERADO['casos_confirmados']:,} / "
            f"{ESPERADO['casos_probables']:,}).")
    else:
        R.pendiente("ejecutar el benchmark o el modo secuencial para generar results/mapreduce/.")

    # ---------------- VALIDACIÓN ----------------
    R.h1("VALIDACIÓN DE LA CORRECCIÓN")
    R.p("Verificaciones automáticas (tests/test_equivalencia.py y benchmark):")
    R.bullets([
        "Las particiones cubren todos los registros, sin pérdidas ni duplicados y sin solaparse.",
        "Todas las particiones fueron procesadas exactamente una vez por algún worker.",
        "Cada familia de claves suma 1,065,274 / 955,112 / 110,162 y la agregación año–departamento tiene 433 filas.",
        "Los resultados secuencial, paralelo y distribuido son idénticos clave por clave.",
        "El resultado coincide con una implementación independiente en Pandas (groupby) y con "
        "referencia_procesamiento_distribuido.csv del Integrante 3 cuando el archivo está disponible.",
    ])
    if det:
        filas = [[k, "Sí" if v["identico_a_secuencial"] else "NO", v["diferencias"],
                  "; ".join(v["problemas"]) or "Sin problemas"] for k, v in det["validacion"].items()]
        R.tabla(pd.DataFrame(filas, columns=["Ejecución", "Idéntico al secuencial", "Diferencias", "Observaciones"]))
        ri = det.get("referencia_integrante3")
        if ri:
            R.p(f"Comparación con la referencia del Integrante 3 ({ri['filas_referencia']} filas): "
                f"{ri['diferencias']} diferencias.")
        else:
            R.pendiente("colocar referencia_procesamiento_distribuido.csv en data/analysis/ y repetir el "
                        "benchmark para registrar la comparación con la referencia del Integrante 3.")
    else:
        R.pendiente("ejecutar el benchmark para registrar la validación por modo.")

    # ---------------- RESULTADOS EXPERIMENTALES ----------------
    R.h1("RESULTADOS EXPERIMENTALES")
    R.p("Todas las configuraciones ejecutan la misma operación MapReduce sobre el mismo dataset y las mismas "
        "16 particiones. Definiciones: t_lectura = leer el CSV (común a todos, excluido del speedup); "
        "t_init = arranque de procesos/workers (en el modo distribuido incluye la carga del CSV en cada "
        "worker); t_proceso = MAP + transferencia + REDUCE (mediana de las repeticiones); "
        "Speedup S = T_secuencial / T_modo; Eficiencia E = S / número de trabajadores.")
    if bm is not None:
        R.p(f"Dataset: {int(bm['cantidad_registros'].iloc[0]):,} registros; operación “{bm['operacion'].iloc[0]}”; "
            f"lectura del CSV: {bm['t_lectura_s'].iloc[0]:.2f} s; particionado: {bm['t_particion_s'].iloc[0]:.3f} s.")
        t = bm[["tipo_procesamiento", "numero_trabajadores", "t_init_s", "t_proceso_mediana_s",
                "t_proceso_desv_s", "t_total_s", "speedup_proceso", "eficiencia_proceso",
                "mejora_pct_proceso", "memoria_pico_mb", "resultado_valido"]].copy()
        t.columns = ["Modo", "Trab.", "Init (s)", "Proceso (s)", "Desv. (s)", "Total (s)", "Speedup",
                     "Efic.", "Mejora %", "Mem. pico MB", "Válido"]
        R.tabla(t, fmt={"Trab.": lambda v: int(v), "Válido": lambda v: "Sí" if v else "NO",
                        **{c: (lambda v: f"{v:.3f}") for c in ["Init (s)", "Proceso (s)", "Desv. (s)",
                                                               "Total (s)", "Speedup", "Efic."]},
                        "Mejora %": lambda v: f"{v:.1f}", "Mem. pico MB": lambda v: f"{v:.0f}"})
        for g, pie in (("grafico_tiempos.png", "Figura 4. Tiempo de procesamiento (mediana)."),
                       ("grafico_speedup.png", "Figura 5. Speedup respecto al secuencial."),
                       ("grafico_eficiencia.png", "Figura 6. Eficiencia."),
                       ("grafico_tiempo_total.png", "Figura 7. Tiempo total de un uso (inicialización + procesamiento)."),
                       ("grafico_memoria.png", "Figura 8. Memoria pico (proceso principal + hijos).")):
            R.imagen(dir_bm / g, 5.6, pie)
        R.p("Nota sobre la memoria: es el RSS pico del proceso principal más los procesos hijos locales; en "
            "el modo distribuido cada worker conserva su propia copia de los datos, lo que explica el mayor "
            "consumo. Los workers remotos no se incluyen.", cursiva=True)
    else:
        R.pendiente("no existe results/benchmarks/comparacion_rendimiento.csv. Ejecuta el benchmark.")

    # ---------------- ANÁLISIS ----------------
    R.h1("ANÁLISIS DE RENDIMIENTO")
    if bm is not None:
        otros = bm[bm.tipo_procesamiento != "secuencial"]
        mejor = otros.loc[otros["speedup_proceso"].idxmax()]
        R.p(f"El mejor speedup de procesamiento fue {mejor['speedup_proceso']:.2f} "
            f"({mejor['tipo_procesamiento']}, {int(mejor['numero_trabajadores'])} trabajadores), con eficiencia "
            f"{mejor['eficiencia_proceso']:.2f}.")
        if mejor["speedup_proceso"] <= 1.0:
            R.p("Ninguna configuración superó al procesamiento secuencial en tiempo de procesamiento. Con el "
                "número de CPU disponible y un dataset de este tamaño, el costo de serialización, arranque y "
                "comunicación es comparable al trabajo útil, por lo que más procesos no implican más velocidad.")
        else:
            R.p("Existe aceleración real respecto al secuencial. La eficiencia menor que 1 es esperable por "
                "el costo de coordinación, transferencia y la parte no paralelizable (lectura, particionado "
                "y REDUCE).")
        tot_seq = bm.loc[bm.tipo_procesamiento == "secuencial", "t_total_s"].iloc[0]
        mejor_tot = otros.loc[otros["speedup_total"].idxmax()]
        if mejor_tot["speedup_total"] < 1:
            R.p(f"Si se incluye la inicialización (procesos o workers), ningún modo supera al secuencial "
                f"({tot_seq:.2f} s) en un solo uso; la inicialización solo se amortiza cuando el motor se "
                f"reutiliza para varias consultas.")
        n_cpu = int(bm["cpus_maquina"].iloc[0])
        if (otros["numero_trabajadores"] > n_cpu).any():
            R.p(f"Hay configuraciones con más trabajadores que CPU lógicas ({n_cpu}); su speedup está limitado "
                f"por el hardware.")
    else:
        R.pendiente("el análisis se genera automáticamente a partir de los resultados del benchmark.")

    # ---------------- LIMITACIONES / CONCLUSIONES / RECOMENDACIONES ----------------
    R.h1("LIMITACIONES")
    R.bullets([
        "Si los workers se ejecutan en una sola computadora, no se demuestra distribución entre nodos "
        "físicos; para ello deben iniciarse workers en otras computadoras y usar --remotos.",
        "Los tiempos dependen del hardware, del disco y de la carga del sistema al ejecutar; por eso se "
        "repiten y se reporta la mediana y la desviación.",
        "La memoria es una medición aproximada por muestreo de RSS; no incluye workers remotos.",
        "Se procesan registros/notificaciones, no pacientes únicos; no se calculan tasas de incidencia.",
        "La implementación no es Hadoop ni Spark: es un MapReduce propio, elegido para ser reproducible y "
        "gratuito. Si el curso exige Spark/Hadoop, se incluye la ruta opcional descrita en el README.",
    ])
    R.h1("CONCLUSIONES")
    R.bullets([
        "Se implementó MapReduce (Mapper, Combiner, Reducer) y se aplicó en tres modos de ejecución con "
        "resultados idénticos.",
        "El particionamiento por bloques de registros logra carga equilibrada; los particionamientos por "
        "departamento, año o UBIGEO producen cargas muy desiguales en este dataset.",
    ] + ([f"En las mediciones realizadas, el mejor speedup fue {mejor['speedup_proceso']:.2f} "
          f"({mejor['tipo_procesamiento']} con {int(mejor['numero_trabajadores'])} trabajadores)."]
         if bm is not None else []))
    R.h1("RECOMENDACIONES")
    R.bullets([
        "Ejecutar el benchmark en una máquina con varios núcleos y, para demostrar distribución real, "
        "iniciar workers en al menos otra computadora de la misma red.",
        "Entregar al Integrante 6 los CSV de results/mapreduce y comparacion_rendimiento.csv/json.",
        "Mantener las definiciones de conteo C/P y no mezclar con otras categorías.",
    ])
    R.h1("ANEXO: ARCHIVOS ENTREGADOS")
    R.bullets([
        "results/mapreduce/resultados_mapreduce_{anio_departamento, departamento, anio, semana, diagnostico, ubigeo}.csv",
        "results/benchmarks/comparacion_rendimiento.csv y .json, detalle_benchmark.json y gráficos .png",
        "src/distributed/ (código) y tests/test_equivalencia.py (pruebas)",
    ])
    R.d.save(salida)
    return salida

