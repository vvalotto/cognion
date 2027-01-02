/* Mapa de BC y dependencias: cada BC como círculos concéntricos de Clean Architecture. */
(function () {
  const NS = "http://www.w3.org/2000/svg";
  const D = window.BCDATA, M = D.mapa;
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const nombre = (id) => (id === "shared" ? "Shared Kernel" : D.bc[id].nombre);
  const CAPAS = [["frameworks", "fw"], ["interface_adapters", "ia"], ["use_cases", "uc"], ["entities", "ent"]];
  const POS = {
    identidad: { x: 800, y: 205, r: 112, arriba: true },
    actividad_evaluativa: { x: 800, y: 575, r: 140 },
    banco_preguntas: { x: 230, y: 330, r: 100, arriba: true },
    analytics: { x: 230, y: 750, r: 96, insigniaIzq: true },
    notificaciones: { x: 1370, y: 330, r: 96 },
    trabajos_practicos: { x: 455, y: 830, r: 70 },
  };
  const SK = { x: 90, y: 985, w: 1420, h: 66 };
  const PAT = {
    ACL: { n: "Anticorruption Layer", c: "#5fd38a", d: "El consumidor traduce conceptos de otro modelo para que no entren en el suyo." },
    CF: { n: "Conformist", c: "#ff9f43", d: "El consumidor depende del modelo del proveedor tal como es." },
    CS: { n: "Customer-Supplier", c: "#35c6e0", d: "El proveedor atiende lo que el consumidor necesita." },
    SK: { n: "Shared Kernel", c: "#8d9bc4", d: "Código que todos los BC comparten." },
  };
  const TIPOS = {
    pat: { n: "Patrones estratégicos (DDD)", c: "#b388ff", dash: "" },
    imp: { n: "Imports de código entre BC", c: "#ff9f43", dash: "" },
    db: { n: "Lectura de modelos ORM ajenos", c: "#35c6e0", dash: "9 5" },
    ker: { n: "Imports al Shared Kernel", c: "#6b7699", dash: "10 5" },
    doc: { n: "Comparar con la vista 20", c: "#8f98b3", dash: "8 6" },
  };

  // ---------------------------------------------------------------- aristas desde los datos
  const aristas = [];
  const par = (a, b) => D.relaciones.some((r) => r.consumidor === b && r.proveedor === a);
  D.relaciones.forEach((r) => {
    const base = { a: r.consumidor, b: r.proveedor, r, bend: par(r.consumidor, r.proveedor) ? 26 : 0 };
    const pats = { ACL: ["ACL", "CS"], Conformist: ["CF"], "Customer-Supplier": ["CS"] }[r.observado];
    aristas.push({ ...base, k: "pat", pats });
    // Cada capa de información va por su propia curva para que no se tapen al verlas juntas.
    const doble = base.bend !== 0;
    aristas.push({ ...base, k: "imp", n: r.usa.length, bend: doble ? base.bend + 26 : -24 });
    const orm = r.usa.filter((u) => u.endsWith("(modelo ORM)"));
    if (orm.length) aristas.push({ ...base, k: "db", n: orm.length, bend: base.bend + 30 });
    // Coinciden si ambos dicen Conformist o ninguno lo dice; un ACL es compatible con Customer-Supplier.
    aristas.push({ ...base, bend: doble ? base.bend + 52 : -48, k: "doc", est: (r.observado === "Conformist") === (r.declarado === "Conformist") ? "ok" : "part" });
  });
  D.orden.forEach((id) => aristas.push({ a: id, b: "shared", k: "ker", n: M.bc[id].shared }));
  D.orden.forEach((id) => aristas.push({ a: id, b: "shared", k: "pat", pats: ["SK"] }));

  // ---------------------------------------------------------------- cabecera y controles
  document.getElementById("cab").innerHTML = `
    <div class="migas"><a href="index.html">← Todos los bounded contexts</a><a href="contexto.html">Mapa de contexto</a>${D.orden.map((id) => `<a href="${id}.html">${esc(nombre(id))}</a>`).join("")}</div>
    <h1>Cognión — mapa de bounded contexts y dependencias</h1>
    <p>Los BC con Clean Architecture son círculos concéntricos (Analytics, con el centro vacío); Notificaciones, un hexágono de puertos y adaptadores. El número es la cantidad de archivos. Las flechas indican «A depende de B». Datos generados desde <code>src/</code>; clic en un BC o en una flecha para ver el detalle.</p>`;
  document.getElementById("leyenda").innerHTML = CAPAS.slice().reverse().map(([c, k]) => `<span><b class="muestra" style="background:var(--${k})"></b>${c}</span>`).join("")
    + "<span>Círculos, del centro hacia afuera · anillo punteado: la capa no existe, o el centro no tiene modelo de dominio</span>"
    + "<span>Hexágono, del centro hacia afuera: aplicación (use_cases), puertos (entities/ports), adaptadores (frameworks)</span>";

  const svg = document.getElementById("lienzo");
  svg.setAttribute("viewBox", "0 0 1600 1070");
  const el = (tag, attrs, padre) => {
    const e = document.createElementNS(NS, tag);
    Object.entries(attrs || {}).forEach(([k, v]) => e.setAttribute(k, v));
    (padre || svg).appendChild(e);
    return e;
  };
  const txt = (t, attrs, padre) => { const e = el("text", attrs, padre); e.textContent = t; return e; };
  const defs = el("defs");
  const marcador = (id, color) => {
    const m = el("marker", { id, viewBox: "0 0 10 10", refX: 8, refY: 5, markerUnits: "userSpaceOnUse", markerWidth: 15, markerHeight: 15, orient: "auto" }, defs);
    el("path", { d: "M0,0 L10,5 L0,10 z", fill: color }, m);
  };
  Object.entries(TIPOS).forEach(([k, v]) => marcador(`f-${k}`, v.c));
  Object.entries(PAT).forEach(([k, v]) => marcador(`fp-${k}`, v.c));

  // Zonas por rol estratégico
  const core = POS.actividad_evaluativa;
  el("circle", { cx: core.x, cy: core.y, r: core.r + 62, fill: "var(--b-ext)", opacity: 0.8 });
  [["CORE", core.x + core.r + 70, core.y + core.r - 10], ["SUPPORTING", 230, 140], ["SUPPORTING", 100, 625], ["GENERIC", 800, 24], ["GENERIC", 1370, 200]]
    .forEach(([t, x, y]) => txt(t, { x, y, "text-anchor": "middle", class: "zona" }));

  // Puertos y adaptadores: aplicación al centro, puertos en el borde del núcleo, adaptadores afuera.
  function dibujarHexagono(p, b, g) {
    const radios = [1, 0.68, 0.42];
    [["frameworks", "fw"], ["entities", "ent"], ["use_cases", "uc"]].forEach(([capa, color], i) => {
      const r = radios[i] * p.r;
      const puntos = [0, 1, 2, 3, 4, 5].map((k) => `${p.x + r * Math.cos((k * Math.PI) / 3)},${p.y + r * Math.sin((k * Math.PI) / 3)}`).join(" ");
      el("polygon", { points: puntos, fill: `var(--${color})`, "fill-opacity": 0.88, stroke: "var(--panel)", "stroke-width": 2.5 }, g);
      const y = i === 2 ? p.y + 5 : p.y - ((radios[i] + radios[i + 1]) / 2) * p.r * 0.866 + 4.5;
      txt(b.capas[capa], { x: p.x, y, "text-anchor": "middle", class: "cuenta" }, g);
    });
  }

  // ---------------------------------------------------------------- nodos
  const nodos = {};
  D.orden.forEach((id) => {
    const p = POS[id], b = M.bc[id];
    const g = el("g", { class: "bc-dep", tabindex: 0 });
    el("circle", { cx: p.x, cy: p.y, r: p.r + 9, class: "halo" }, g);
    const radios = [1, 0.76, 0.52, 0.3].map((f) => f * p.r);
    if (D.bc[id].figura === "hexagono") dibujarHexagono(p, b, g);
    else CAPAS.forEach(([capa, color], i) => {
      // entities sin modelo de dominio se dibuja vacío, aunque tenga archivos de puertos y errores.
      const hay = b.capas[capa] > 0 && !(capa === "entities" && D.bc[id].sin_dominio);
      el("circle", {
        cx: p.x, cy: p.y, r: radios[i], fill: hay ? `var(--${color})` : "var(--panel)", "fill-opacity": hay ? 0.88 : 1,
        stroke: hay ? "var(--panel)" : `var(--${color})`, "stroke-width": 2.5, "stroke-dasharray": hay ? "" : "6 5",
      }, g);
      const y = i === 3 ? p.y + 5 : p.y - (radios[i] + radios[i + 1]) / 2 + 4.5;
      txt(hay ? b.capas[capa] : "—", { x: p.x, y, "text-anchor": "middle", class: hay ? "cuenta" : "cuenta vacia" }, g);
    });
    const bx = p.x + p.r * 0.86 * (p.insigniaIzq ? -1 : 1), by = p.y - p.r * 0.86;
    el("rect", { x: bx - 24, y: by - 12, width: 48, height: 24, rx: 8, class: `insignia ${b.persistencia === "Event Sourcing" ? "es" : ""}` }, g);
    txt(b.sigla, { x: bx, y: by + 4, "text-anchor": "middle", class: "insignia-t" }, g);
    const y0 = p.arriba ? p.y - p.r - 52 : p.y + p.r + 34;
    txt(nombre(id), { x: p.x, y: y0, "text-anchor": "middle", class: "rotulo-bc" }, g);
    txt(`${D.bc[id].tipo} · ${b.persistencia}`, { x: p.x, y: y0 + 18, "text-anchor": "middle", class: "sub-bc" }, g);
    txt(`shared: ${b.shared} imports`, { x: p.x, y: y0 + 34, "text-anchor": "middle", class: "sub-bc" }, g);
    nodos[id] = g;
  });
  const kernel = el("g", { class: "bc-dep", tabindex: 0 });
  el("rect", { x: SK.x, y: SK.y, width: SK.w, height: SK.h, rx: 14, class: "kernel" }, kernel);
  txt("Shared Kernel · shared/", { x: SK.x + SK.w / 2, y: SK.y + 27, "text-anchor": "middle", class: "rotulo-bc" }, kernel);
  txt(CAPAS.slice().reverse().map(([c]) => `${c} ${M.shared[c]}`).join(" · "), { x: SK.x + SK.w / 2, y: SK.y + 49, "text-anchor": "middle", class: "sub-bc" }, kernel);
  nodos.shared = kernel;

  // ---------------------------------------------------------------- flechas
  function trayecto(e) {
    const A = POS[e.a];
    if (e.b === "shared") {
      // Bajan por un costado para no cruzar los BC que tienen debajo.
      const x = { identidad: 560, banco_preguntas: 120, analytics: 230, actividad_evaluativa: 800, notificaciones: 1370, trabajos_practicos: 345 }[e.a];
      const y0 = e.a === "identidad" ? A.y + A.r * 0.6 : ["banco_preguntas", "trabajos_practicos"].includes(e.a) ? A.y : A.y + A.r + 80;
      const x0 = e.a === "identidad" ? A.x - A.r * 0.85 : ["banco_preguntas", "trabajos_practicos"].includes(e.a) ? A.x - A.r - 12 : A.x;
      const d = x === x0 ? `M${x0},${y0} L${x},${SK.y - 4}` : `M${x0},${y0} C${x},${y0} ${x},${y0 + 90} ${x},${SK.y - 4}`;
      return { d, mx: x, my: 925 };
    }
    const B = POS[e.b];
    let dx = B.x - A.x, dy = B.y - A.y;
    const L = Math.hypot(dx, dy); dx /= L; dy /= L;
    const nx = -dy, ny = dx, bend = e.bend || 0;
    // Las puntas salen corridas hacia el lado de la curva, para separar las dos direcciones de un par.
    const corre = Math.sign(bend) * Math.min(Math.abs(bend), 34);
    const sx = A.x + dx * (A.r + 12) + nx * corre, sy = A.y + dy * (A.r + 12) + ny * corre;
    const ex = B.x - dx * (B.r + 16) + nx * corre, ey = B.y - dy * (B.r + 16) + ny * corre;
    const cx = (sx + ex) / 2 + nx * bend * 1.6, cy = (sy + ey) / 2 + ny * bend * 1.6;
    return { d: `M${sx},${sy} Q${cx},${cy} ${ex},${ey}`, mx: (sx + 2 * cx + ex) / 4, my: (sy + 2 * cy + ey) / 4 };
  }
  const chapa = (g, x, y, t, relleno, borde, color) => {
    const w = 16 + String(t).length * 7.4;
    el("rect", { x: x - w / 2, y: y - 11, width: w, height: 22, rx: 11, fill: relleno, stroke: borde, "stroke-width": 2 }, g);
    txt(t, { x, y: y + 4.5, "text-anchor": "middle", class: "chapa-t", style: `fill:${color}` }, g);
  };
  const capa = el("g");
  aristas.forEach((e, i) => {
    const t = trayecto(e), g = el("g", { class: "arista-dep", tabindex: 0 }, capa);
    const tipo = TIPOS[e.k];
    if (e.k === "pat") {
      const p = PAT[e.pats[0]], sk = e.pats[0] === "SK";
      el("path", { d: t.d, fill: "none", stroke: p.c, "stroke-width": sk ? 2.2 : 3.6, "stroke-dasharray": sk ? "10 5" : "", opacity: sk ? 0.6 : 0.92, "marker-end": `url(#fp-${e.pats[0]})` }, g);
      chapa(g, t.mx, t.my, e.pats[0] + (e.pats.length > 1 ? ` +${e.pats.length - 1}` : ""), p.c, "var(--panel)", "#10162b");
    } else {
      const ancho = e.k === "doc" ? 2 : Math.min(2 + Math.sqrt(e.n || 1) * 1.1, 7);
      el("path", { d: t.d, fill: "none", stroke: tipo.c, "stroke-width": ancho, "stroke-dasharray": tipo.dash, opacity: e.k === "ker" ? 0.5 : 0.9, "marker-end": `url(#f-${e.k})` }, g);
      if (e.k === "doc") chapa(g, t.mx, t.my, e.est === "ok" ? "✓" : "≈", "var(--panel)", e.est === "ok" ? "var(--uc)" : "var(--ent)", e.est === "ok" ? "var(--uc)" : "var(--ent)");
      else chapa(g, t.mx, t.my, e.n, "var(--panel)", tipo.c, "var(--texto)");
    }
    el("path", { d: t.d, class: "golpe" }, g);
    g.addEventListener("click", (ev) => { ev.stopPropagation(); seleccionar({ arista: i }); });
    e.g = g;
  });
  D.orden.concat("shared").forEach((id) => {
    nodos[id].addEventListener("click", (ev) => { ev.stopPropagation(); seleccionar({ bc: id }); });
    nodos[id].addEventListener("keydown", (ev) => { if (ev.key === "Enter") seleccionar({ bc: id }); });
  });

  // ---------------------------------------------------------------- filtros
  const visible = {}, cajas = {}, patOn = Object.fromEntries(Object.keys(PAT).map((k) => [k, true]));
  const PRESETS = { "Patrones DDD": ["pat"], "Dependencias técnicas": ["imp", "db"], "Contraste con la vista 20": ["doc"], Todo: Object.keys(TIPOS) };
  const barra = document.getElementById("barra");
  Object.entries(TIPOS).forEach(([k, v]) => {
    const l = document.createElement("label");
    l.innerHTML = `<input type="checkbox"><i style="border-color:${v.c};border-top-style:${v.dash ? "dashed" : "solid"}"></i>${v.n}`;
    cajas[k] = l.querySelector("input");
    cajas[k].onchange = () => { visible[k] = cajas[k].checked; marcarPreset(""); aplicar(); };
    barra.appendChild(l);
  });
  const patrones = document.getElementById("patrones");
  Object.entries(PAT).forEach(([k, v]) => {
    const l = document.createElement("label");
    l.title = v.d;
    l.innerHTML = `<input type="checkbox" checked><b class="chip" style="background:${v.c}">${k}</b>${v.n}`;
    l.querySelector("input").onchange = (ev) => { patOn[k] = ev.target.checked; aplicar(); };
    patrones.appendChild(l);
  });
  const presets = document.getElementById("presets");
  presets.innerHTML = "<span>Vista:</span>";
  const marcarPreset = (n) => presets.querySelectorAll("button").forEach((b) => b.classList.toggle("on", b.textContent === n));
  const preset = (n) => {
    Object.keys(TIPOS).forEach((k) => { visible[k] = PRESETS[n].includes(k); cajas[k].checked = visible[k]; });
    marcarPreset(n);
    aplicar();
  };
  Object.keys(PRESETS).forEach((n) => {
    const b = document.createElement("button");
    b.textContent = n;
    b.onclick = () => preset(n);
    presets.appendChild(b);
  });

  // ---------------------------------------------------------------- selección y detalle
  const principal = document.getElementById("principal"), panel = document.getElementById("detalle");
  let sel = null;
  const seVe = (e) => visible[e.k] && (e.k !== "pat" || e.pats.some((p) => patOn[p]));
  function aplicar() {
    patrones.classList.toggle("off", !visible.pat);
    aristas.forEach((e, i) => {
      e.g.style.display = seVe(e) ? "" : "none";
      const fuera = sel && (sel.bc ? e.a !== sel.bc && e.b !== sel.bc : i !== sel.arista);
      e.g.classList.toggle("dim", !!fuera);
    });
    Object.entries(nodos).forEach(([id, g]) => {
      let fuera = false;
      if (sel && sel.bc) fuera = id !== sel.bc && !aristas.some((e) => seVe(e) && ((e.a === sel.bc && e.b === id) || (e.b === sel.bc && e.a === id)));
      if (sel && sel.arista !== undefined) fuera = id !== aristas[sel.arista].a && id !== aristas[sel.arista].b;
      g.classList.toggle("dim", fuera);
    });
  }
  const lista = (titulo, items) => (items.length ? `<h3>${titulo}</h3><ul>${items.map((i) => `<li>${esc(i)}</li>`).join("")}</ul>` : "");
  function detalle() {
    if (sel.arista !== undefined) {
      const e = aristas[sel.arista];
      const titulo = `<h2>${esc(nombre(e.a))} → ${esc(nombre(e.b))}</h2><div class="meta">${TIPOS[e.k].n}</div>`;
      if (e.b === "shared") return titulo + `<div>${M.bc[e.a].shared} imports a shared/.</div>` + lista("Usa", M.bc[e.a].shared_usa);
      const r = e.r;
      const patron = e.pats ? lista("Patrones", e.pats.map((p, i) => `${p} · ${PAT[p].n}${i === 0 ? " (principal)" : ""}`)) : "";
      return titulo + `<div class="meta">Declarado en la vista 20: ${esc(r.declarado)}<br>En el código: ${esc(r.observado)}</div><div>${esc(r.nota)}</div>`
        + patron + lista("Puertos del consumidor", r.puertos) + lista("Importa del proveedor", r.usa) + lista("Dónde", r.adaptadores);
    }
    const id = sel.bc;
    if (id === "shared") {
      return `<h2>Shared Kernel</h2><div class="meta">No importa de ningún BC (contrato de import-linter).</div>`
        + lista("Usado por", D.orden.map((b) => `${nombre(b)} (${M.bc[b].shared} imports)`));
    }
    const b = M.bc[id];
    return `<h2>${esc(nombre(id))}</h2><div class="meta">${esc(D.bc[id].tipo)} · ${esc(b.persistencia)}</div>
      <div>${esc(D.bc[id].identificada)}</div><p><a href="${id}.html">Ver la arquitectura interna del BC →</a></p>`
      + lista("Archivos por capa", CAPAS.map(([c]) => `${c}: ${b.capas[c] || "no existe"}${c === "entities" && D.bc[id].sin_dominio ? " (puertos y errores, sin modelo de dominio)" : ""}`))
      + lista("Depende de", D.relaciones.filter((r) => r.consumidor === id).map((r) => `${nombre(r.proveedor)} (${r.usa.length})`))
      + lista("Dependen de él", D.relaciones.filter((r) => r.proveedor === id).map((r) => `${nombre(r.consumidor)} (${r.usa.length})`));
  }
  function seleccionar(s) {
    sel = s;
    aplicar();
    principal.classList.toggle("con-panel", !!s);
    if (!s) return;
    panel.innerHTML = "<button>×</button>" + detalle();
    panel.querySelector("button").onclick = () => seleccionar(null);
  }
  svg.addEventListener("click", () => seleccionar(null));

  // ---------------------------------------------------------------- notas
  const cuenta = (p) => aristas.filter((e) => e.k === "pat" && e.pats.includes(p)).length;
  const total = D.relaciones.reduce((a, r) => a + r.usa.length, 0);
  const orm = aristas.filter((e) => e.k === "db");
  const parciales = aristas.filter((e) => e.k === "doc" && e.est === "part").length;
  const usados = D.orden.map((id) => [id, D.relaciones.filter((r) => r.proveedor === id).length]).sort((a, b) => b[1] - a[1]);
  const mayor = D.relaciones.slice().sort((a, b) => b.usa.length - a.usa.length)[0];
  document.getElementById("notas-mapa").innerHTML = `
    <div class="nota ancha"><b>Patrones estratégicos (relaciones donde aparece cada uno)</b>${Object.entries(PAT).map(([k, v]) => `<span><b class="chip" style="background:${v.c}">${k}</b> ${v.n}: ${cuenta(k)}</span>`).join(" · ")}
      <p>Todos los cruces usan puerto del consumidor y adaptador: es el mecanismo común y no define el patrón. ACL solo donde se traducen conceptos de otro modelo. No se identifican Open Host Service ni Published Language: ningún BC publica una interfaz, y el JWT se verifica en shared/ (ADR-019). No hay Partnership declarada.</p></div>
    <div class="nota"><b>Dependencias reales entre BC</b>${D.relaciones.length} relaciones y ${total} símbolos importados de otro BC, todos desde frameworks/adapters/. ${orm.length} relaciones leen modelos ORM ajenos (excepción de ADR-026). Sin callbacks, eventos ni mensajería entre BC.</div>
    <div class="nota"><b>Contraste con la vista 20</b>De ${D.relaciones.length} relaciones, en ${D.relaciones.length - parciales} el patrón declarado es compatible con lo observado en el código y en ${parciales} no.</div>
    <div class="nota"><b>Lo más acoplado</b>${esc(nombre(usados[0][0]))} es el BC más usado: ${usados[0][1]} BC dependen de él. La relación más cargada es ${esc(nombre(mayor.consumidor))} → ${esc(nombre(mayor.proveedor))}, con ${mayor.usa.length} símbolos importados.</div>`;

  preset("Patrones DDD");
})();
