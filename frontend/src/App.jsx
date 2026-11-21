import { useEffect, useState } from "react";
import Panorama from "./secciones/Panorama.jsx";
import Incidencia from "./secciones/Incidencia.jsx";
import Predicciones from "./secciones/Predicciones.jsx";
import Distribuido from "./secciones/Distribuido.jsx";
import { Icono } from "./componentes/comunes.jsx";

const SECCIONES = [
  ["panorama", "Panorama", Panorama, "panorama"],
  ["incidencia", "Incidencia", Incidencia, "mapa"],
  ["predicciones", "Predicciones ML", Predicciones, "cerebro"],
  ["distribuido", "Cómputo distribuido", Distribuido, "red"],
];

function leer(clave, defecto) {
  try { return localStorage.getItem(clave) || defecto; } catch { return defecto; }
}
function guardar(clave, valor) {
  try { localStorage.setItem(clave, valor); } catch { /* almacenamiento no disponible */ }
}

export default function App() {
  const inicial = (location.hash || "").slice(1);
  const [actual, setActual] = useState(SECCIONES.some((s) => s[0] === inicial) ? inicial : "panorama");
  const [tema, setTema] = useState(() => leer("tema", ""));

  useEffect(() => { location.hash = actual; window.scrollTo({ top: 0 }); }, [actual]);
  useEffect(() => {
    if (tema) document.documentElement.dataset.theme = tema;
    else delete document.documentElement.dataset.theme;
    guardar("tema", tema);
  }, [tema]);

  const oscuro = tema ? tema === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
  const indice = SECCIONES.findIndex((s) => s[0] === actual);
  const [, etiqueta, Seccion] = SECCIONES[indice];

  return (
    <>
      <header className="cabecera">
        <div className="cabecera-in">
          <div className="marca">
            <div className="marca-logo" aria-hidden="true">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="2.6" strokeLinecap="round" strokeLinejoin="round"><path d="M3 17l6-7 4 3 8-9" /><path d="M15 4h6v6" /></svg>
            </div>
            <div>
              <h1>EPIDEMIA <span>DATA AI</span></h1>
              <p>Dengue en el Perú, 2000–2025 · CDC Perú / MINSA</p>
            </div>
          </div>
          <nav className="pestanas" role="tablist" aria-label="Secciones">
            {SECCIONES.map(([id, txt, , icono]) => (
              <button key={id} role="tab" className="pestana" aria-selected={actual === id} onClick={() => setActual(id)}>
                <Icono nombre={icono} tam={15} />{txt}
              </button>
            ))}
          </nav>
          <button className="tema" onClick={() => setTema(oscuro ? "light" : "dark")}
            aria-label={oscuro ? "Cambiar a tema claro" : "Cambiar a tema oscuro"} title={oscuro ? "Tema claro" : "Tema oscuro"}>
            <Icono nombre={oscuro ? "sol" : "luna"} tam={17} />
          </button>
        </div>
      </header>
      <main>
        <div className="vista" key={actual}>
          <div className="ceja"><i />{String(indice + 1).padStart(2, "0")} · {etiqueta}</div>
          <Seccion />
        </div>
      </main>
      <footer className="pie">
        <div className="pie-in">
          <b>EPIDEMIA DATA AI</b>
          <span>Fuente: Plataforma Nacional de Datos Abiertos (MINSA – CDC Perú) y población estimada del INEI. Cada registro es
            una notificación epidemiológica, no necesariamente un paciente único.</span>
          <span>UPAO · 2026</span>
          <span>Proyecto académico del curso Cómputo Distribuido y Paralelo. Límites departamentales: juaneladio/peru-geojson (MPL-2.0).</span>
        </div>
      </footer>
    </>
  );
}
