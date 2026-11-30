import type { Context } from "@netlify/functions";

import { PERFIL_BASE, leerPerfil, almacen, almacenIA, norm, hoyBogota, mesActual, dias, money, sq, type Perfil } from "./lib/perfil.mts";
import { avisar } from "./lib/avisos.mts";
import { LINEAS, EXCLUIR_BASE, MODALIDADES_SIN_COMPETENCIA, PERSONAS } from "./lib/lineas.mts";

// Agente de oportunidades: revisa los procesos abiertos en SECOP II, evalúa cada uno
// contra el perfil de la empresa y guarda un informe diario. Corre en segundo plano
// (hasta 15 minutos) porque descarga y analiza miles de procesos.

const SECOP = "https://www.datos.gov.co/resource/p6dx-8zbt.json";
const MODELO = "claude-haiku-4-5";
const TARIFAS: Record<string, [number, number, number, number]> = {
  "claude-haiku-4-5": [1, 0.1, 5, 1.25],
  "claude-sonnet-5": [2, 0.2, 10, 2.5],
};
const CREDITOS_POR_USD = 180;
const MAX_IA = 12; // procesos que se envían a la IA por ejecución (un solo llamado)

type Proceso = {
  id: string; ref: string; entidad: string; dpto: string; mun: string;
  objeto: string; valor: number; cierre: string; dl: number; modalidad: string;
  tipo: string; unspsc: string; dur: string; rup: boolean; url: string;
  puntos: number; razones: string[]; nuevo: boolean; veredicto?: string;
  lineas: string[]; empresas: string[]; sondeo: boolean;
};

// Busca cada palabra al inicio de una palabra del texto; con espacio final exige la palabra completa.
const cacheRe = new Map<string, RegExp>();
function patron(palabra: string): RegExp {
  let re = cacheRe.get(palabra);
  if (!re) {
    const completa = palabra.endsWith(" ");
    const n = norm(palabra).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    re = new RegExp(`(?<![a-z0-9])${n}${completa ? "(?![a-z0-9])" : ""}`);
    cacheRe.set(palabra, re);
  }
  return re;
}
const contiene = (texto: string, palabra: string) => !!palabra && patron(palabra).test(texto);

export async function traerProcesos(perfil: Perfil): Promise<any[]> {
  const hoy = hoyBogota();
  const campos = [
    "id_del_proceso", "referencia_del_proceso", "entidad", "departamento_entidad", "ciudad_entidad",
    "nombre_del_procedimiento", "descripci_n_del_procedimiento", "fecha_de_recepcion_de", "precio_base",
    "modalidad_de_contratacion", "tipo_de_contrato", "codigo_principal_de_categoria", "duracion",
    "unidad_de_duracion", "urlproceso",
  ];
  const donde = [`fecha_de_recepcion_de >= '${hoy}T00:00:00'`];
  if (perfil.departamentos.length) {
    donde.push(`departamento_entidad in(${perfil.departamentos.map(sq).join(",")})`);
  }
  const filas: any[] = [];
  for (let offset = 0; offset < 30000; offset += 5000) {
    const q = new URLSearchParams({
      $select: campos.join(","), $where: donde.join(" AND "),
      $order: ":id", $limit: "5000", $offset: String(offset),
    });
    const r = await fetch(`${SECOP}?${q}`, { headers: { Accept: "application/json" } });
    if (!r.ok) throw new Error("SECOP respondió " + r.status);
    const page = await r.json();
    filas.push(...page);
    if (page.length < 5000) break;
  }
  return filas;
}

// Puntaje por reglas: líneas de negocio de Habittat e INVERPRO, clasificador, valor y urgencia.
export function evaluar(fila: any, perfil: Perfil, vistos: Set<string>): Proceso | null {
  const nom = String(fila.nombre_del_procedimiento || "").trim();
  const des = String(fila.descripci_n_del_procedimiento || "").trim();
  const objeto = (des.length > nom.length ? des : nom || des).slice(0, 400);
  // Se evalúa con los dos campos: SECOP reparte el contenido entre el nombre y la descripción.
  // El nombre de la entidad no entra: "Corporación ... ambiental" haría coincidir cualquier compra.
  const texto = norm([nom, des].join(" "));
  const valor = Number(fila.precio_base) || 0;
  const cierre = String(fila.fecha_de_recepcion_de || "").slice(0, 10);
  const dl = cierre ? dias(hoyBogota(), cierre) : -1;
  const mod = String(fila.modalidad_de_contratacion || "");
  const unspsc = String(fila.codigo_principal_de_categoria || "").replace(/^V\d+\./, "");
  const sondeo = /solicitud de informaci[oó]n/i.test(mod);

  // Solo procesos donde una empresa puede competir.
  if (MODALIDADES_SIN_COMPETENCIA.includes(mod)) return null;
  if (PERSONAS.test(norm(nom)) || PERSONAS.test(norm(des))) return null;
  if ([...EXCLUIR_BASE, ...perfil.excluir].some((x) => contiene(texto, x))) return null;
  if (dl < perfil.diasMin) return null;
  if (perfil.valorMin && valor && valor < perfil.valorMin) return null;
  if (perfil.valorMax && valor > perfil.valorMax) return null;
  if (perfil.modalidades.length && !perfil.modalidades.includes(mod)) return null;
  const rup = !sondeo && !/m[ií]nima cuant[ií]a|directa|r[eé]gimen especial/i.test(mod);
  if (perfil.soloSinRup && rup) return null;

  const razones: string[] = [];
  let puntos = 0;
  const lineas: string[] = [];
  const empresas = new Set<string>();
  const palabrasVistas: string[] = [];

  // La línea más fuerte da el puntaje; cada línea adicional suma poco, para que un objeto
  // largo (por ejemplo una interventoría que enumera todo) no quede arriba solo por extensión.
  const puntajes: number[] = [];
  for (const l of LINEAS) {
    const kws = l.palabras.filter((k) => contiene(texto, k));
    const porCodigo = !!unspsc && l.unspsc.some((c) => c.slice(0, 6) === unspsc.slice(0, 6));
    if (!kws.length && !porCodigo) continue;
    lineas.push(l.id);
    empresas.add(l.empresa);
    palabrasVistas.push(...kws);
    puntajes.push((kws.length ? 20 + Math.min(kws.length - 1, 2) * 6 : 8) + (kws.length && porCodigo ? 6 : 0));
  }
  if (puntajes.length) {
    puntajes.sort((a, b) => b - a);
    puntos += puntajes[0] + (puntajes.length - 1) * 3;
  }
  const extra = perfil.palabras.filter((x) => contiene(texto, x));
  if (extra.length) { puntos += 8; palabrasVistas.push(...extra); }
  if (!lineas.length && !extra.length) return null;
  // Solo por clasificador, sin ninguna palabra: demasiado débil para avisar.
  if (!palabrasVistas.length && !perfil.unspsc.some((c) => unspsc && c.slice(0, 6) === unspsc.slice(0, 6))) return null;

  if (palabrasVistas.length) razones.push(`coincide con ${[...new Set(palabrasVistas)].slice(0, 3).join(", ")}`);
  if (unspsc && perfil.unspsc.some((c) => c.slice(0, 6) === unspsc.slice(0, 6))) {
    puntos += 15;
    razones.push(`clasificador ${unspsc} está en tu RUP`);
  }
  if (valor >= 50e6 && valor <= 3000e6) { puntos += 8; razones.push("valor dentro de tu rango habitual"); }
  if (!rup && !sondeo) { puntos += 6; razones.push("no exige RUP"); }
  if (sondeo) razones.push("sondeo de mercado: la entidad está cotizando antes de abrir el proceso");
  if (dl >= 0 && dl <= 7) { puntos += 5; razones.push(`cierra en ${dl} día${dl === 1 ? "" : "s"}`); }

  const id = String(fila.id_del_proceso || "");
  const url = fila.urlproceso && typeof fila.urlproceso === "object" ? fila.urlproceso.url : String(fila.urlproceso || "");

  return {
    id, ref: String(fila.referencia_del_proceso || ""), entidad: String(fila.entidad || "").replace(/[\s.]*\d*$/, "").trim(),
    dpto: String(fila.departamento_entidad || ""), mun: String(fila.ciudad_entidad || ""),
    objeto, valor, cierre, dl, modalidad: mod, tipo: String(fila.tipo_de_contrato || ""),
    unspsc, dur: fila.duracion ? `${fila.duracion} ${fila.unidad_de_duracion || ""}`.trim() : "",
    rup, url, puntos, razones, nuevo: !vistos.has(id),
    lineas, empresas: [...empresas], sondeo,
  };
}

async function creditosDelMes(context: Context) {
  try {
    return ((await almacenIA(context).get(`creditos/${mesActual()}`, { type: "json" })) as any)?.c || 0;
  } catch { return 0; }
}

// Un solo llamado al modelo para los mejores candidatos: devuelve un veredicto por proceso.
async function veredictos(procesos: Proceso[], perfil: Perfil, context: Context) {
  const clave = Netlify.env.get("ANTHROPIC_API_KEY");
  if (!clave || !procesos.length) return { usados: 0, nota: clave ? "sin candidatos" : "IA no configurada" };
  const propia = clave.startsWith("sk-ant-");
  const gastados = await almacenIA(context).get(`agente/creditos/${mesActual()}`, { type: "json" }).then((x: any) => x?.c || 0).catch(() => 0);
  if (!propia && gastados >= perfil.creditosMes) return { usados: 0, nota: "presupuesto mensual del agente agotado" };

  const nombreLinea = (id: string) => LINEAS.find((l) => l.id === id)?.nombre || id;
  const lista = procesos.map((p, i) => `[${i + 1}] Entidad: ${p.entidad} (${p.mun}, ${p.dpto})
Objeto: ${p.objeto}
Valor: ${p.valor ? money(p.valor) : "no publicado"} | Modalidad: ${p.modalidad} | Cierra en ${p.dl} días | Plazo: ${p.dur || "no publicado"}
Líneas detectadas por reglas: ${p.lineas.map(nombreLinea).join("; ") || "ninguna"}`).join("\n\n");

  const sistema = `Eres el analista de oportunidades de dos empresas hermanas con sede en Yopal (Casanare) que trabajan en la Orinoquia.

HABITTAT BIC SAS (ambiental): cumplimiento de obligaciones ambientales ante la ANLA y las CAR (permisos de aguas y vertimientos, planes y medidas de manejo, ICA, inversión del 1 %, compensaciones, vedas, desmantelamiento y abandono); siembra y reforestación (Ley 2173, viveros, especies nativas); restauración ecológica con soluciones basadas en la naturaleza (rondas hídricas, morichales, humedales, bosques de galería, corredores, bioingeniería, manejo del fuego, pago por servicios ambientales, conservación); ganadería regenerativa y sistemas silvopastoriles; economía circular y residuos; cambio climático y carbono (huella de carbono, REDD+, adaptación, descarbonización); monitoreo satelital; sostenibilidad y reportes ESG/GRI; educación ambiental; monitoreo de fauna y biodiversidad (aves, mamíferos, anfibios, reptiles, fototrampeo).

INVERPRO COL SAS (ingeniería y tecnología): IA, software y aplicaciones a la medida (plataformas, tableros, sistemas de información geográfica, monitoreo satelital, automatización de procesos); obras civiles e industriales (vías terciarias, placa huella, movimiento de tierras, edificaciones, cimentaciones, plataformas, interventoría, topografía y estudios de suelos, alquiler de maquinaria); agua (pozos profundos, prospección geoeléctrica, acueductos, PTAP, PTAR, alcantarillado, reservorios, riego); suministros industriales (bombas, químicos para tratamiento de agua, mangueras, EPP); consultoría socioambiental (hidrología, oil & gas, gestión del riesgo, consulta previa, atención de contingencias).

Para cada proceso, decide si vale la pena que alguna de las dos empresas se presente y cuál.

Responde SOLO con un JSON válido, sin texto adicional ni bloques de código, con esta forma:
{"veredictos":[{"n":1,"encaja":"si|quizas|no","empresa":"Habittat|INVERPRO|ambas|ninguna","razon":"una frase de máximo 20 palabras"}]}

Reglas: "si" solo cuando el objeto está claramente dentro de esas líneas; "quizas" cuando es afín pero exige capacidad, experiencia o equipos que no se ven; "no" cuando es de otro sector o es una compra de bienes que ninguna produce ni comercializa. La razón debe ser concreta y mencionar el punto decisivo. No inventes datos que no estén en el texto.`;

  const base = (propia ? "https://api.anthropic.com" : (Netlify.env.get("ANTHROPIC_BASE_URL") || "https://api.anthropic.com")).replace(/\/+$/, "");
  const r = await fetch(`${base}/v1/messages`, {
    method: "POST",
    headers: { "x-api-key": clave, "anthropic-version": "2023-06-01", "content-type": "application/json" },
    body: JSON.stringify({
      model: Netlify.env.get("ASISTENTE_MODELO") || MODELO,
      max_tokens: 1600,
      system: [{ type: "text", text: sistema, cache_control: { type: "ephemeral" } }],
      messages: [{ role: "user", content: lista }, { role: "assistant", content: "{" }],
    }),
  });
  if (!r.ok) {
    console.error("modelo", r.status, (await r.text()).slice(0, 200));
    return { usados: 0, nota: "el modelo no respondió" };
  }
  const data: any = await r.json();

  const u = data?.usage || {};
  const t = TARIFAS[MODELO];
  const usd = ((u.input_tokens || 0) * t[0] + (u.cache_read_input_tokens || 0) * t[1] + (u.output_tokens || 0) * t[2] + (u.cache_creation_input_tokens || 0) * t[3]) / 1e6;
  const creditos = usd * CREDITOS_POR_USD;
  if (!propia && creditos > 0) {
    try {
      const s = almacenIA(context);
      await s.setJSON(`agente/creditos/${mesActual()}`, { c: gastados + creditos });
      const tot = ((await s.get(`creditos/${mesActual()}`, { type: "json" })) as any)?.c || 0;
      await s.setJSON(`creditos/${mesActual()}`, { c: tot + creditos });
    } catch (e) { console.error("créditos", e); }
  }

  try {
    const txt = "{" + (data?.content || []).filter((b: any) => b.type === "text").map((b: any) => b.text).join("");
    const fin = txt.lastIndexOf("}");
    const j = JSON.parse(fin > 0 ? txt.slice(0, fin + 1) : txt);
    for (const v of j.veredictos || []) {
      const p = procesos[(+v.n || 0) - 1];
      const quien = ["Habittat", "INVERPRO", "ambas"].includes(v.empresa) ? ` (${v.empresa === "ambas" ? "Habittat e INVERPRO" : v.empresa})` : "";
      if (p) p.veredicto = `${v.encaja === "si" ? "Sí encaja" : v.encaja === "no" ? "No encaja" : "Puede encajar"}${v.encaja === "no" ? "" : quien}: ${String(v.razon || "").slice(0, 160)}`;
    }
    return { usados: Math.round(creditos * 10) / 10, nota: "" };
  } catch (e) {
    console.error("respuesta no interpretable", e);
    return { usados: Math.round(creditos * 10) / 10, nota: "la respuesta del modelo no se pudo leer" };
  }
}

export default async (req: Request, context: Context) => {
  const inicio = Date.now();
  const store = almacen(context);
  const hoy = hoyBogota();
  try {
    const perfil = await leerPerfil(context);
    const vistosPrev = (await store.get("vistos", { type: "json" }).catch(() => null)) as { ids?: string[] } | null;
    const vistos = new Set(vistosPrev?.ids || []);

    const filas = await traerProcesos(perfil);
    // SECOP devuelve varias filas por proceso (una por lote o por versión): se deja una sola.
    const candidatos: Proceso[] = [];
    const yaVisto = new Set<string>();
    for (const f of filas) {
      const p = evaluar(f, perfil, vistos);
      if (!p) continue;
      // Los lotes de un mismo proceso llegan como filas separadas con valores distintos: se deja uno.
      const clave = norm(p.entidad + "|" + p.objeto.slice(0, 120) + "|" + p.cierre);
      if (yaVisto.has(clave)) continue;
      yaVisto.add(clave);
      candidatos.push(p);
    }
    candidatos.sort((a, b) => (b.nuevo ? 1 : 0) - (a.nuevo ? 1 : 0) || b.puntos - a.puntos || a.dl - b.dl);

    // La IA reparte su revisión entre las dos empresas, para que Habittat no quede sin veredictos
    // cuando las obras de INVERPRO dominan el puntaje.
    const fuente = candidatos.some((p) => p.nuevo) ? candidatos.filter((p) => p.nuevo) : candidatos;
    const deH = fuente.filter((p) => p.empresas.includes("Habittat"));
    const deI = fuente.filter((p) => !p.empresas.includes("Habittat"));
    const mitad = Math.ceil(MAX_IA / 2);
    const paraIA = [...deH.slice(0, mitad), ...deI.slice(0, MAX_IA - Math.min(deH.length, mitad))].slice(0, MAX_IA);
    const ia = await veredictos(paraIA, perfil, context);

    const informe = {
      fecha: hoy,
      generado: new Date().toISOString(),
      revisados: filas.length,
      candidatos: candidatos.length,
      nuevos: candidatos.filter((p) => p.nuevo).length,
      valorTotal: candidatos.reduce((s, p) => s + p.valor, 0),
      creditosIA: ia.usados,
      notaIA: ia.nota,
      duracionMs: Date.now() - inicio,
      procesos: candidatos.slice(0, 150),
      departamentos: perfil.departamentos,
      porEmpresa: {
        Habittat: candidatos.filter((p) => p.empresas.includes("Habittat")).length,
        INVERPRO: candidatos.filter((p) => p.empresas.includes("INVERPRO")).length,
      },
      lineas: LINEAS.map((l) => ({ id: l.id, empresa: l.empresa, nombre: l.nombre, n: candidatos.filter((p) => p.lineas.includes(l.id)).length })),
    };
    const aviso = await avisar(informe as any, context);
    (informe as any).aviso = aviso;
    await store.setJSON("informe", informe);
    await store.setJSON(`historial/${hoy}`, informe);
    const idsHoy = filas.map((f: any) => String(f.id_del_proceso || "")).filter(Boolean);
    await store.setJSON("vistos", { ids: [...new Set([...idsHoy, ...[...vistos].slice(0, 20000)])].slice(0, 40000), fecha: hoy });
    console.log(`Agente: ${filas.length} revisados, ${candidatos.length} candidatos, ${informe.nuevos} nuevos, ${ia.usados} créditos`);
  } catch (e: any) {
    console.error("Agente falló", e);
    await store.setJSON("error", { fecha: hoy, mensaje: String(e?.message || e), cuando: new Date().toISOString() }).catch(() => {});
  }
};
