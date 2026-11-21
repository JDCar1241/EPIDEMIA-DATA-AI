import { useEffect, useState } from "react";
import Panorama from "./secciones/Panorama.jsx";
import Incidencia from "./secciones/Incidencia.jsx";
import Predicciones from "./secciones/Predicciones.jsx";
import Distribuido from "./secciones/Distribuido.jsx";

const SECCIONES = [
  ["panorama", "Panorama", Panorama],
  ["incidencia", "Incidencia", Incidencia],
  ["predicciones", "Predicciones ML", Predicciones],
  ["distribuido", "Cómputo distribuido", Distribuido],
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

  useEffect(() => { location.hash = actual; }, [actual]);
  useEffect(() => {
    if (tema) document.documentElement.dataset.theme = tema;
    else delete document.documentElement.dataset.theme;
    guardar("tema", tema);
  }, [tema]);

  const oscuro = tema ? tema === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
  const Seccion = SECCIONES.find((s) => s[0] === actual)[2];

  return (
    <>
      <header className="cabecera">
        <div className="cabecera-in">
          <div className="marca">
            <div className="marca-logo" aria-hidden="true">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="2.6" strokeLinecap="round" strokeLinejoin="round"><path d="M3 17l6-7 4 3 8-9" /></svg>
            </div>
            <div>
              <h1>EPIDEMIA DATA AI</h1>
              <p>Dengue en el Perú, 2000–2025 · CDC Perú / MINSA</p>
            </div>
          </div>
          <nav className="pestanas" role="tablist" aria-label="Secciones">
            {SECCIONES.map(([id, txt]) => (
              <button key={id} role="tab" className="pestana" aria-selected={actual === id} onClick={() => setActual(id)}>{txt}</button>
            ))}
          </nav>
          <button className="tema" onClick={() => setTema(oscuro ? "light" : "dark")} aria-label="Cambiar tema">
            {oscuro ? "☀ Claro" : "☾ Oscuro"}
          </button>
        </div>
      </header>
      <main><Seccion /></main>
      <footer className="pie">
        Fuente: Plataforma Nacional de Datos Abiertos (MINSA – CDC Perú), población INEI. Cada registro es una notificación
        epidemiológica, no necesariamente un paciente único. Proyecto académico UPAO – Cómputo Distribuido y Paralelo 2026.
        Límites departamentales: juaneladio/peru-geojson (MPL-2.0).
      </footer>
    </>
  );
}
