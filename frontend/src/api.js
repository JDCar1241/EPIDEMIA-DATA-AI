// Cliente de la API FastAPI (src/api/main.py). En desarrollo Vite redirige /api al puerto 8000.
import { useEffect, useState } from "react";

export async function apiGet(ruta) {
  const r = await fetch(ruta);
  if (!r.ok) throw new Error((await r.json().catch(() => ({}))).detail || `Error ${r.status} en ${ruta}`);
  return r.json();
}

export async function apiPost(ruta, cuerpo) {
  const r = await fetch(ruta, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(cuerpo) });
  const datos = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(typeof datos.detail === "string" ? datos.detail : `Error ${r.status}`);
  return datos;
}

// Hook: carga una ruta y vuelve a cargar cuando cambia.
export function useApi(ruta) {
  const [estado, setEstado] = useState({ datos: null, error: null, cargando: true });
  useEffect(() => {
    if (!ruta) return;
    let vivo = true;
    setEstado((e) => ({ ...e, cargando: true, error: null }));
    apiGet(ruta)
      .then((d) => vivo && setEstado({ datos: d, error: null, cargando: false }))
      .catch((err) => vivo && setEstado({ datos: null, error: err.message, cargando: false }));
    return () => { vivo = false; };
  }, [ruta]);
  return estado;
}
