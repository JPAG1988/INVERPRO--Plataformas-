import type { Context } from "@netlify/functions";
import { almacen } from "./perfil.mts";
import { LINEAS } from "./lineas.mts";

// Avisos del agente. Los secretos (token del bot, llave del correo) viven en variables
// de entorno; los destinos (chat y correo) se guardan con el perfil.

export type Destinos = { chatId: string; correo: string; soloNuevas: boolean };

export const DESTINOS_BASE: Destinos = { chatId: "", correo: "", soloNuevas: true };

export async function leerDestinos(context: Context): Promise<Destinos> {
  try {
    const d = (await almacen(context).get("destinos", { type: "json" })) as Destinos | null;
    return d ? { ...DESTINOS_BASE, ...d } : DESTINOS_BASE;
  } catch {
    return DESTINOS_BASE;
  }
}

const money = (v: number) => {
  const a = Math.abs(v || 0);
  if (!v) return "sin valor publicado";
  if (a >= 1e9) return "$" + (v / 1e9).toLocaleString("es-CO", { maximumFractionDigits: 1 }) + " mil millones";
  if (a >= 1e6) return "$" + (v / 1e6).toLocaleString("es-CO", { maximumFractionDigits: a < 1e7 ? 1 : 0 }) + " millones";
  return "$" + Math.round(v).toLocaleString("es-CO");
};
const fechaLarga = (iso: string) =>
  new Intl.DateTimeFormat("es-CO", { day: "numeric", month: "long", timeZone: "UTC" }).format(new Date(iso + "T00:00:00Z"));
const cierra = (d: number) => (d === 0 ? "cierra hoy" : d === 1 ? "cierra mañana" : `cierra en ${d} días`);
const corta = (s: string, n: number) => (s.length > n ? s.slice(0, n).replace(/\s+\S*$/, "") + "…" : s);
const esc = (s: string) => String(s).replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c] as string));

type ProcesoMin = {
  entidad: string; mun: string; dpto?: string; objeto: string; valor: number; dl: number; nuevo: boolean; veredicto?: string;
  url: string; modalidad: string; puntos?: number; lineas?: string[]; empresas?: string[]; sondeo?: boolean;
};
export type InformeMin = {
  fecha: string; revisados: number; candidatos: number; nuevos: number; valorTotal: number;
  departamentos: string[];
  procesos: ProcesoMin[];
  porEmpresa?: { Habittat: number; INVERPRO: number };
};

// Selecciona lo que vale la pena avisar: primero lo nuevo que la IA marcó como buen encaje.
export function destacados(informe: InformeMin, soloNuevas: boolean) {
  const base = soloNuevas ? informe.procesos.filter((p) => p.nuevo) : informe.procesos;
  const buenos = base.filter((p) => (p.veredicto || "").startsWith("Sí"));
  return (buenos.length ? buenos : base).slice(0, 5);
}

export function textoTelegram(informe: InformeMin, sitio: string, soloNuevas: boolean) {
  const lista = destacados(informe, soloNuevas);
  const dptos = (informe.departamentos || []).join(", ") || "todo el país";
  const cabeza = soloNuevas
    ? `<b>Radar SECOP · ${fechaLarga(informe.fecha)}</b>\n${informe.nuevos} oportunidad${informe.nuevos === 1 ? "" : "es"} nueva${informe.nuevos === 1 ? "" : "s"} en ${esc(dptos)}.`
    : `<b>Radar SECOP · ${fechaLarga(informe.fecha)}</b>\n${informe.candidatos} oportunidades abiertas en ${esc(dptos)} por ${money(informe.valorTotal)}.`;
  const cuerpo = lista.map((p) => {
    const v = p.veredicto ? `\n<i>${esc(p.veredicto)}</i>` : "";
    const enlace = p.url ? `\n<a href="${p.url}">Ver en SECOP</a>` : "";
    return `\n\n<b>${esc(p.entidad)}</b>${p.mun ? " · " + esc(p.mun) : ""}\n${esc(p.objeto.slice(0, 170))}\n${money(p.valor)} · ${cierra(p.dl)} · ${esc(p.modalidad)}${v}${enlace}`;
  }).join("");
  return `${cabeza}${cuerpo}\n\n<a href="${sitio}/agente/">Ver el informe completo</a>`;
}

const nombreLinea = (id: string) => LINEAS.find((l) => l.id === id)?.nombre || id;
const listaDptos = (d: string[]) => (d.length > 1 ? d.slice(0, -1).join(", ") + " y " + d[d.length - 1] : d[0] || "todo el país");
const porPuntos = (a: ProcesoMin, b: ProcesoMin) =>
  ((b.veredicto || "").startsWith("Sí") ? 1 : 0) - ((a.veredicto || "").startsWith("Sí") ? 1 : 0) ||
  ((a.veredicto || "").startsWith("No") ? 1 : 0) - ((b.veredicto || "").startsWith("No") ? 1 : 0) ||
  (b.puntos || 0) - (a.puntos || 0) || a.dl - b.dl;

function tarjeta(p: ProcesoMin) {
  const etiquetas = (p.lineas || []).map((id) => `<span style="display:inline-block;background:#EAF2EC;color:#1E6B53;border-radius:4px;padding:2px 6px;margin:0 4px 4px 0;font:600 11px Arial,sans-serif">${esc(nombreLinea(id))}</span>`).join("");
  const sondeo = p.sondeo ? `<span style="display:inline-block;background:#FFF4DB;color:#8A5A00;border-radius:4px;padding:2px 6px;margin:0 4px 4px 0;font:600 11px Arial,sans-serif">Sondeo de mercado</span>` : "";
  return `
    <tr><td style="padding:14px 0;border-bottom:1px solid #D9DED6">
      <div>${sondeo}${etiquetas}</div>
      <div style="font:600 15px/1.4 Arial,sans-serif;color:#15223B">${esc(p.entidad)}${p.mun ? ` · ${esc(p.mun)}` : ""}${p.dpto ? ` (${esc(p.dpto)})` : ""}</div>
      <div style="font:400 14px/1.5 Arial,sans-serif;color:#48546B;margin:4px 0">${esc(corta(p.objeto, 260))}</div>
      <div style="font:700 14px/1.4 Arial,sans-serif;color:#15223B">${money(p.valor)} · ${cierra(p.dl)}</div>
      <div style="font:400 13px/1.4 Arial,sans-serif;color:#737E92">${esc(p.modalidad)}</div>
      ${p.veredicto ? `<div style="font:400 13px/1.5 Arial,sans-serif;color:${p.veredicto.startsWith("No") ? "#8A3B2E" : "#1E6B53"};margin-top:5px">${esc(p.veredicto)}</div>` : ""}
      ${p.url ? `<div style="margin-top:6px"><a href="${p.url}" style="font:600 13px Arial,sans-serif;color:#1E6B53">Ver en SECOP</a></div>` : ""}
    </td></tr>`;
}

function bloque(titulo: string, nota: string, lista: ProcesoMin[]) {
  if (!lista.length) return "";
  return `
      <div style="font:700 16px/1.3 Arial,sans-serif;color:#15223B;margin:22px 0 2px">${esc(titulo)} <span style="font-weight:400;color:#737E92">(${lista.length})</span></div>
      ${nota ? `<div style="font:400 13px/1.5 Arial,sans-serif;color:#737E92">${esc(nota)}</div>` : ""}
      <table style="width:100%;border-collapse:collapse">${lista.map(tarjeta).join("")}</table>`;
}

const MAX_POR_GRUPO = 15;

// Correo diario: lo nuevo, agrupado por empresa, y lo que está por cerrar.
export function correoDelInforme(informe: InformeMin, sitio: string) {
  const procesos = informe.procesos || [];
  const nuevos = procesos.filter((p) => p.nuevo).sort(porPuntos);
  const tiene = (p: ProcesoMin, e: string) => (p.empresas || []).includes(e);
  const ambas = nuevos.filter((p) => tiene(p, "Habittat") && tiene(p, "INVERPRO"));
  const habittat = nuevos.filter((p) => tiene(p, "Habittat") && !tiene(p, "INVERPRO"));
  const inverpro = nuevos.filter((p) => tiene(p, "INVERPRO") && !tiene(p, "Habittat"));
  const otros = nuevos.filter((p) => !(p.empresas || []).length);
  const pronto = procesos.filter((p) => !p.nuevo && p.dl >= 0 && p.dl <= 3 && !(p.veredicto || "").startsWith("No")).sort((a, b) => a.dl - b.dl || porPuntos(a, b)).slice(0, 10);
  const recorte = (l: ProcesoMin[]) => l.slice(0, MAX_POR_GRUPO);
  const fuera = [habittat, inverpro, ambas, otros].reduce((s, l) => s + Math.max(l.length - MAX_POR_GRUPO, 0), 0);
  const hay = nuevos.length > 0 || pronto.length > 0;
  const pe = informe.porEmpresa;

  const asunto = nuevos.length
    ? `Radar SECOP · ${nuevos.length} proceso${nuevos.length === 1 ? "" : "s"} nuevo${nuevos.length === 1 ? "" : "s"} en la Orinoquia · ${fechaLarga(informe.fecha)}`
    : `Radar SECOP · ${pronto.length} proceso${pronto.length === 1 ? "" : "s"} por cerrar · ${fechaLarga(informe.fecha)}`;

  const html = `<!doctype html><html><body style="margin:0;background:#F2F4F0;padding:18px">
    <div style="max-width:640px;margin:0 auto;background:#fff;border:1px solid #D9DED6;border-radius:10px;padding:20px">
      <div style="font:700 20px/1.2 Arial,sans-serif;color:#15223B">Radar SECOP · Habittat e INVERPRO</div>
      <div style="font:400 14px/1.5 Arial,sans-serif;color:#48546B;margin:6px 0 4px">
        ${fechaLarga(informe.fecha)} · Revisé ${informe.revisados} procesos abiertos en ${esc(listaDptos(informe.departamentos || []))}.
        <b>${informe.candidatos} encajan</b> con las líneas de las dos empresas${pe ? ` (Habittat ${pe.Habittat}, INVERPRO ${pe.INVERPRO})` : ""} y <b>${nuevos.length} son nuevos</b> desde el último informe.
      </div>
      ${bloque("Habittat", "Ambiental: cumplimiento, restauración, siembra, clima, fauna, circularidad y sostenibilidad.", recorte(habittat))}
      ${bloque("INVERPRO", "Obras civiles, agua, suministros, consultoría socioambiental e IA.", recorte(inverpro))}
      ${bloque("Para las dos empresas", "Procesos que tocan líneas de Habittat y de INVERPRO.", recorte(ambas))}
      ${bloque("Otras coincidencias", "Por palabras o clasificadores agregados en el perfil.", recorte(otros))}
      ${fuera ? `<div style="font:400 13px/1.5 Arial,sans-serif;color:#737E92;margin-top:10px">Y ${fuera} más en el informe completo.</div>` : ""}
      ${bloque("Cierran en los próximos 3 días", "Ya avisados antes; siguen abiertos.", pronto)}
      ${!hay ? `<div style="font:400 14px/1.5 Arial,sans-serif;color:#48546B;margin-top:14px">Hoy no hay procesos nuevos que encajen.</div>` : ""}
      <div style="margin-top:20px">
        <a href="${sitio}/agente/" style="display:inline-block;background:#15223B;color:#fff;text-decoration:none;font:600 14px Arial,sans-serif;padding:11px 18px;border-radius:8px">Ver el informe completo</a>
      </div>
      <div style="font:400 12px/1.5 Arial,sans-serif;color:#737E92;margin-top:18px;border-top:1px solid #D9DED6;padding-top:12px">
        Agente de oportunidades de INVERPRO. Datos de SECOP II publicados por Colombia Compra Eficiente en datos.gov.co.
        Se excluyen contratos directos y de prestación de servicios con personas naturales. Los veredictos son automáticos:
        verifica siempre en SECOP antes de decidir.
      </div>
    </div></body></html>`;

  return { hay, asunto, html, nuevos: nuevos.length, pronto: pronto.length };
}


// Versión compacta del correo (estilos en la cabecera, máximo 10 por grupo): es la que envía
// la tarea diaria por Gmail, que debe copiar el HTML completo en cada envío.
const CSS = `body{margin:0;background:#F2F4F0;padding:14px;font-family:Arial,sans-serif;color:#15223B}
.c{max-width:640px;margin:0 auto;background:#fff;border:1px solid #D9DED6;border-radius:10px;padding:18px}
h1{font-size:19px;margin:0 0 6px}h2{font-size:16px;margin:20px 0 2px}h2 span,.n{font-weight:400;color:#737E92}
.r{font-size:14px;line-height:1.5;color:#48546B}.n{font-size:13px;line-height:1.5}
.p{padding:12px 0;border-bottom:1px solid #D9DED6}.t{display:inline-block;background:#EAF2EC;color:#1E6B53;border-radius:4px;padding:2px 6px;margin:0 4px 4px 0;font-size:11px;font-weight:600}
.s{background:#FFF4DB;color:#8A5A00}.e{font-size:15px;font-weight:600;line-height:1.4}.o{font-size:14px;line-height:1.5;color:#48546B;margin:3px 0}
.v{font-size:14px;font-weight:700}.m{font-size:13px;color:#737E92}.vs{font-size:13px;line-height:1.5;color:#1E6B53;margin-top:4px}.vn{color:#8A3B2E}
a{color:#1E6B53;font-weight:600;font-size:13px}.b{display:inline-block;background:#15223B;color:#fff!important;text-decoration:none;font-size:14px;padding:10px 16px;border-radius:8px;margin-top:16px}
.f{font-size:12px;line-height:1.5;color:#737E92;margin-top:16px;border-top:1px solid #D9DED6;padding-top:10px}`;

function tarjetaC(p: ProcesoMin) {
  const et = (p.sondeo ? `<span class="t s">Sondeo de mercado</span>` : "") + (p.lineas || []).map((id) => `<span class="t">${esc(nombreLinea(id))}</span>`).join("");
  return `<div class="p"><div>${et}</div><div class="e">${esc(p.entidad)}${p.mun ? ` · ${esc(p.mun)}` : ""}${p.dpto ? ` (${esc(p.dpto)})` : ""}</div>`
    + `<div class="o">${esc(corta(p.objeto, 220))}</div><div class="v">${money(p.valor)} · ${cierra(p.dl)}</div><div class="m">${esc(p.modalidad)}</div>`
    + (p.veredicto ? `<div class="vs${p.veredicto.startsWith("No") ? " vn" : ""}">${esc(p.veredicto)}</div>` : "")
    + (p.url ? `<div><a href="${p.url}">Ver en SECOP</a></div>` : "") + `</div>`;
}

export function correoCompacto(informe: InformeMin, sitio: string, max = 10) {
  const base = correoDelInforme(informe, sitio);
  const procesos = informe.procesos || [];
  const nuevos = procesos.filter((p) => p.nuevo).sort(porPuntos);
  const tiene = (p: ProcesoMin, e: string) => (p.empresas || []).includes(e);
  const grupos: Array<[string, string, ProcesoMin[]]> = [
    ["Habittat", "Ambiental: cumplimiento, restauración, siembra, clima, fauna, circularidad y sostenibilidad.", nuevos.filter((p) => tiene(p, "Habittat") && !tiene(p, "INVERPRO"))],
    ["INVERPRO", "Obras civiles, agua, suministros, consultoría socioambiental e IA.", nuevos.filter((p) => tiene(p, "INVERPRO") && !tiene(p, "Habittat"))],
    ["Para las dos empresas", "Tocan líneas de Habittat y de INVERPRO.", nuevos.filter((p) => tiene(p, "Habittat") && tiene(p, "INVERPRO"))],
    ["Otras coincidencias", "Por palabras o clasificadores del perfil.", nuevos.filter((p) => !(p.empresas || []).length)],
  ];
  const pronto = procesos.filter((p) => !p.nuevo && p.dl >= 0 && p.dl <= 3 && !(p.veredicto || "").startsWith("No")).sort((a, b) => a.dl - b.dl || porPuntos(a, b)).slice(0, 8);
  const fuera = grupos.reduce((s, g) => s + Math.max(g[2].length - max, 0), 0);
  const bloqueC = (t: string, n: string, l: ProcesoMin[]) => (l.length ? `<h2>${esc(t)} <span>(${l.length})</span></h2><div class="n">${esc(n)}</div>${l.slice(0, max).map(tarjetaC).join("")}` : "");
  const pe = informe.porEmpresa;
  const html = `<!doctype html><html><head><meta charset="utf-8"><style>${CSS}</style></head><body><div class="c">`
    + `<h1>Radar SECOP · Habittat e INVERPRO</h1><div class="r">${fechaLarga(informe.fecha)} · Revisé ${informe.revisados} procesos abiertos en ${esc(listaDptos(informe.departamentos || []))}. <b>${informe.candidatos} encajan</b>${pe ? ` (Habittat ${pe.Habittat}, INVERPRO ${pe.INVERPRO})` : ""} y <b>${nuevos.length} son nuevos</b>.</div>`
    + grupos.map((g) => bloqueC(g[0], g[1], g[2])).join("")
    + (fuera ? `<div class="n" style="margin-top:8px">Y ${fuera} más en el informe completo.</div>` : "")
    + bloqueC("Cierran en los próximos 3 días", "Ya avisados antes; siguen abiertos.", pronto)
    + (!base.hay ? `<div class="r" style="margin-top:12px">Hoy no hay procesos nuevos que encajen.</div>` : "")
    + `<a class="b" href="${sitio}/agente/">Ver el informe completo</a>`
    + `<div class="f">Agente de oportunidades de INVERPRO. Datos de SECOP II (Colombia Compra Eficiente, datos.gov.co). Se excluyen contratos directos y de prestación de servicios con personas naturales. Los veredictos son automáticos: verifica siempre en SECOP antes de decidir.</div>`
    + `</div></body></html>`;
  return { ...base, html };
}

export function htmlCorreo(informe: InformeMin, sitio: string, _soloNuevas: boolean) {
  return correoDelInforme(informe, sitio).html;
}

export async function enviarTelegram(texto: string, chatId: string) {
  const token = Netlify.env.get("TELEGRAM_BOT_TOKEN");
  if (!token) return { ok: false, error: "Falta el token del bot de Telegram" };
  if (!chatId) return { ok: false, error: "Falta el chat de destino" };
  try {
    const r = await fetch(`https://api.telegram.org/bot${token}/sendMessage`, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ chat_id: chatId, text: texto, parse_mode: "HTML", disable_web_page_preview: true }),
    });
    const j: any = await r.json();
    return j?.ok ? { ok: true } : { ok: false, error: String(j?.description || "Telegram rechazó el mensaje") };
  } catch (e: any) {
    return { ok: false, error: String(e?.message || e) };
  }
}

// Busca el chat de quien ya le escribió al bot, para no tener que pedir el identificador a mano.
export async function chatsDelBot() {
  const token = Netlify.env.get("TELEGRAM_BOT_TOKEN");
  if (!token) return { ok: false, error: "Falta el token del bot de Telegram", chats: [] };
  try {
    const r = await fetch(`https://api.telegram.org/bot${token}/getUpdates?limit=30`);
    const j: any = await r.json();
    if (!j?.ok) return { ok: false, error: String(j?.description || "Telegram no respondió"), chats: [] };
    const vistos = new Map<string, string>();
    for (const u of j.result || []) {
      const c = u?.message?.chat || u?.channel_post?.chat;
      if (!c?.id) continue;
      vistos.set(String(c.id), [c.first_name, c.last_name, c.title, c.username ? "@" + c.username : ""].filter(Boolean).join(" ") || String(c.id));
    }
    return { ok: true, chats: [...vistos.entries()].map(([id, nombre]) => ({ id, nombre })) };
  } catch (e: any) {
    return { ok: false, error: String(e?.message || e), chats: [] };
  }
}

export async function enviarCorreo(asunto: string, html: string, destino: string) {
  const clave = Netlify.env.get("RESEND_API_KEY");
  if (!clave) return { ok: false, error: "Falta la llave del servicio de correo" };
  if (!destino) return { ok: false, error: "Falta el correo de destino" };
  const remitente = Netlify.env.get("CORREO_REMITENTE") || "Radar SECOP <onboarding@resend.dev>";
  try {
    const r = await fetch("https://api.resend.com/emails", {
      method: "POST",
      headers: { Authorization: `Bearer ${clave}`, "content-type": "application/json" },
      body: JSON.stringify({ from: remitente, to: [destino], subject: asunto, html }),
    });
    if (r.ok) return { ok: true };
    const t = await r.text();
    return { ok: false, error: `El servicio de correo respondió ${r.status}: ${t.slice(0, 160)}` };
  } catch (e: any) {
    return { ok: false, error: String(e?.message || e) };
  }
}

export async function avisar(informe: InformeMin, context: Context) {
  const destinos = await leerDestinos(context);
  const sitio = (Netlify.env.get("URL") || "https://radar-secop.netlify.app").replace(/\/+$/, "");
  const hay = destinos.soloNuevas ? informe.nuevos > 0 : informe.candidatos > 0;
  if (!hay) return { enviados: [], nota: "sin novedades que avisar" };

  const resultados: Array<{ canal: string; ok: boolean; error?: string }> = [];
  if (destinos.chatId) {
    const r = await enviarTelegram(textoTelegram(informe, sitio, destinos.soloNuevas), destinos.chatId);
    resultados.push({ canal: "telegram", ...r });
  }
  if (destinos.correo) {
    const c = correoDelInforme(informe, sitio);
    const r = await enviarCorreo(c.asunto, c.html, destinos.correo);
    resultados.push({ canal: "correo", ...r });
  }
  return { enviados: resultados, nota: resultados.length ? "" : "sin canales configurados" };
}
