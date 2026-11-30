import type { Context } from "@netlify/functions";
import { getStore } from "@netlify/blobs";
import { DEPARTAMENTOS_ORINOQUIA } from "./lineas.mts";

// Perfil de búsqueda del agente: qué territorios, actividades y filtros le interesan a la empresa.

export type Perfil = {
  departamentos: string[];
  palabras: string[];
  excluir: string[];
  unspsc: string[];
  valorMin: number;
  valorMax: number;
  diasMin: number;
  soloSinRup: boolean;
  modalidades: string[];
  creditosMes: number;
};

// Las líneas de negocio de Habittat e INVERPRO viven en lineas.mts y se aplican siempre.
// "palabras" y "unspsc" del perfil son extras que se pueden sumar desde la página del agente.
export const PERFIL_BASE: Perfil = {
  departamentos: [...DEPARTAMENTOS_ORINOQUIA],
  palabras: [],
  excluir: [],
  unspsc: ["72141100", "72141000", "81101500", "77101700", "70141600", "72102900"],
  valorMin: 10000000,
  valorMax: 0,
  diasMin: 1,
  soloSinRup: false,
  modalidades: [],
  creditosMes: 60,
};

// Nombres de departamento tal como los escribe SECOP II.
const DPTOS_SECOP = [
  "Amazonas", "Antioquia", "Arauca", "Atlántico", "Bolívar", "Boyacá", "Caldas", "Caquetá", "Casanare",
  "Cauca", "Cesar", "Chocó", "Córdoba", "Cundinamarca", "Distrito Capital de Bogotá", "Guainía", "Guaviare",
  "Huila", "La Guajira", "Magdalena", "Meta", "Nariño", "Norte De Santander", "Putumayo", "Quindío",
  "Risaralda", "San Andrés, Providencia y Santa Catalina", "Santander", "Sucre", "Tolima",
  "Valle del Cauca", "Vaupés", "Vichada",
];

// Acepta "Casanare y meta", "casanare, META" o "Orinoquia" y devuelve los nombres exactos de SECOP.
export function normalizarDepartamentos(lista: string[]): string[] {
  const salida = new Set<string>();
  for (const item of lista || []) {
    for (const parte of String(item).split(/,|;|\n|\s+y\s+/i)) {
      const n = norm(parte);
      if (!n) continue;
      if (n === "orinoquia" || n === "llanos" || n === "llanos orientales") {
        DEPARTAMENTOS_ORINOQUIA.forEach((d) => salida.add(d));
        continue;
      }
      const d = DPTOS_SECOP.find((x) => norm(x) === n) || (n === "bogota" ? "Distrito Capital de Bogotá" : "");
      if (d) salida.add(d);
    }
  }
  return [...salida];
}

export const norm = (s: unknown) =>
  String(s ?? "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/\s+/g, " ").trim();

export const hoyBogota = () =>
  new Intl.DateTimeFormat("en-CA", { timeZone: "America/Bogota", year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date());

export const mesActual = () => hoyBogota().slice(0, 7).replace("-", "");
export const dias = (a: string, b: string) => Math.round((+new Date(b + "T00:00:00Z") - +new Date(a + "T00:00:00Z")) / 86400000);
export const money = (v: number) => "$" + Math.round(v).toLocaleString("es-CO");
export const sq = (s: string) => "'" + String(s).replace(/'/g, "''") + "'";


export const almacen = (context: Context) => getStore(context.deploy?.context === "production" ? "agente" : "agente-pruebas");
export const almacenIA = (context: Context) => getStore(context.deploy?.context === "production" ? "asistente-limites" : "asistente-limites-pruebas");

export async function leerPerfil(context: Context): Promise<Perfil> {
  try {
    const p = (await almacen(context).get("perfil", { type: "json" })) as Perfil | null;
    if (!p) return PERFIL_BASE;
    const perfil = { ...PERFIL_BASE, ...p };
    // Un departamento mal escrito dejaba al agente sin procesos que revisar: se corrige al leer.
    const dptos = normalizarDepartamentos(perfil.departamentos);
    perfil.departamentos = dptos.length ? dptos : [...DEPARTAMENTOS_ORINOQUIA];
    return perfil;
  } catch {
    return PERFIL_BASE;
  }
}
