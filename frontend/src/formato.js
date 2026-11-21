const formatos = {};
const nf = (d) => (formatos[d] ??= new Intl.NumberFormat("es-PE", { maximumFractionDigits: d, minimumFractionDigits: d }));

export const num = (v, d = 0) => (v == null || Number.isNaN(Number(v)) ? "–" : nf(d).format(v));
export const pct = (v, d = 1) => `${num(v, d)} %`;
export const seg = (v) => (v == null ? "–" : v < 1 ? `${num(v, 3)} s` : `${num(v, 2)} s`);
export const compacto = (v) =>
  v >= 1e6 ? `${num(v / 1e6, 1)} M` : v >= 1e3 ? `${num(v / 1e3, v >= 1e4 ? 0 : 1)} mil` : num(v);

// "SAN MARTIN" -> "San Martín"
const ACENTOS = { ANCASH: "Áncash", APURIMAC: "Apurímac", HUANUCO: "Huánuco", JUNIN: "Junín", "SAN MARTIN": "San Martín" };
export const nombre = (s) =>
  !s ? "" : ACENTOS[s] || s.toLowerCase().replace(/(^|[\s-])(\p{L})/gu, (m, a, b) => a + b.toUpperCase()).replace(/\bDe\b/g, "de").replace(/\bDel\b/g, "del");
