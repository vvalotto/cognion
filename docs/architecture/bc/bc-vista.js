/* Dibuja un BC como las cuatro capas de Clean Architecture. Los datos salen de bc-datos.js (generado). */
(function () {
  const NS = "http://www.w3.org/2000/svg";
  const D = window.BCDATA, B = D.bc[BC_ID];
  const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);

  // Columnas en el orden del flujo en ejecución; las dos puntas de frameworks son la misma capa.
  const COLUMNAS = [
    { id: "actores", titulo: "Quién llama", color: "ext", x: 10, w: 160 },
    { id: "entrada", titulo: "frameworks", sub: "entrada", color: "fw", x: 200, w: 200 },
    { id: "ia", titulo: "interface_adapters", sub: "controllers y presenters", color: "ia", x: 430, w: 230 },
    { id: "uc", titulo: "use_cases", sub: "orquestación", color: "uc", x: 690, w: 230 },
    { id: "dominio", titulo: "entities", sub: "reglas de negocio", color: "ent", x: 950, w: 220 },
    { id: "puertos", titulo: "entities/ports", sub: "contratos", color: "ent", x: 1186, w: 220 },
    { id: "salida", titulo: "frameworks", sub: "implementan los puertos", color: "fw", x: 1436, w: 290 },
    { id: "externos", titulo: "Fuera del BC", color: "ext", x: 1756, w: 200 },
  ];
  const ANCHO = 1966, ALTO_NODO = 26, PASO = 32, INICIO = 78;

  document.getElementById("cab").innerHTML = `
    <div class="migas"><a href="index.html">← Todos los bounded contexts</a>${D.orden.map((id) =>
      id === BC_ID ? `<b>${esc(D.bc[id].nombre)}</b>` : `<a href="${id}.html">${esc(D.bc[id].nombre)}</a>`).join("")}
      <a href="dependencias.html">Mapa de dependencias</a><a href="contexto.html">Mapa de contexto</a><a href="https://github.com/vvalotto/cognion/blob/develop/docs/architecture/${esc(B.vista_doc)}">Vista escrita</a></div>
    <h1>BC ${esc(B.nombre)} <span class="insig">${esc(B.tipo)}</span><span class="insig">${esc(B.patron)}</span></h1>
    <p>${esc(B.resumen)}</p>
    <p><b>Arquitectura identificada:</b> ${esc(B.identificada)} · ${esc(B.adr)}</p>`;

  const svg = document.getElementById("lienzo");
  const el = (tag, attrs, padre) => {
    const e = document.createElementNS(NS, tag);
    Object.entries(attrs || {}).forEach(([k, v]) => e.setAttribute(k, v));
    (padre || svg).appendChild(e);
    return e;
  };
  const txt = (t, attrs, padre) => { const e = el("text", attrs, padre); e.textContent = t; return e; };

  // Posiciones: cada columna apila sus nodos por grupo.
  const pos = {}, rotulos = [];
  let alto = 300;
  COLUMNAS.forEach((c) => {
    const propios = B.nodos.filter((n) => n.col === c.id);
    const orden = B.grupos[c.id] || [];
    const grupos = [...new Set(propios.map((n) => n.grupo))].sort(
      (a, b) => (orden.indexOf(a) + 1 || 99) - (orden.indexOf(b) + 1 || 99) || a.localeCompare(b));
    let y = INICIO;
    grupos.forEach((g) => {
      rotulos.push({ t: g, x: c.x + 8, y: y + 10 });
      y += 18;
      propios.filter((n) => n.grupo === g).forEach((n) => {
        const h = n.s ? 38 : ALTO_NODO;
        pos[n.id] = { x: c.x + 6, y, w: c.w - 12, h, color: c.color };
        y += h + PASO - ALTO_NODO;
      });
      y += 10;
    });
    c.vacia = propios.length === 0;
    alto = Math.max(alto, y + 16);
  });
  svg.setAttribute("viewBox", `0 0 ${ANCHO} ${alto}`);

  const defs = el("defs");
  [["fl", "var(--suave)"], ["fl-on", "var(--acento)"]].forEach(([id, color]) => {
    const m = el("marker", { id, viewBox: "0 0 10 10", refX: 9, refY: 5, markerUnits: "userSpaceOnUse", markerWidth: 9, markerHeight: 9, orient: "auto-start-reverse" }, defs);
    el("path", { d: "M0,0 L10,5 L0,10 z", fill: color }, m);
  });
  COLUMNAS.forEach((c) => {
    el("rect", { class: "banda", x: c.x, y: 8, width: c.w, height: alto - 16, rx: 12, fill: `var(--b-${c.color})`, stroke: `var(--${c.color})` });
    txt(c.titulo, { class: "capa", x: c.x + c.w / 2, y: 32, "text-anchor": "middle", fill: `var(--${c.color})` });
    if (c.sub) txt(c.sub, { class: "sub", x: c.x + c.w / 2, y: 48, "text-anchor": "middle" });
    if (c.vacia) txt("No existe en este BC", { class: "sub", x: c.x + c.w / 2, y: 100, "text-anchor": "middle" });
  });
  rotulos.forEach((r) => txt(r.t, { class: "grupo", x: r.x, y: r.y }));

  const capaAristas = el("g");
  const lineas = B.aristas.map(([a, b, tipo]) => {
    const A = pos[a], Z = pos[b];
    const ya = A.y + A.h / 2, yz = Z.y + Z.h / 2;
    let d;
    if (A.x === Z.x) {
      const x = A.x + A.w;
      d = `M${x},${ya} C${x + 24},${ya} ${x + 24},${yz} ${x},${yz}`;
    } else {
      const der = A.x < Z.x, x1 = der ? A.x + A.w : A.x, x2 = der ? Z.x : Z.x + Z.w, m = (x1 + x2) / 2;
      d = `M${x1},${ya} C${m},${ya} ${m},${yz} ${x2},${yz}`;
    }
    const p = el("path", { d, class: `arista ${tipo}` }, capaAristas);
    return { a, b, tipo, p };
  });
  const flechar = (l, activa) => {
    l.p.removeAttribute("marker-end");
    l.p.removeAttribute("marker-start");
    l.p.setAttribute(l.tipo === "implementa" ? "marker-start" : "marker-end", `url(#${activa ? "fl-on" : "fl"})`);
  };
  lineas.forEach((l) => flechar(l, false));

  const porId = Object.fromEntries(B.nodos.map((n) => [n.id, n]));
  const cajas = {};
  B.nodos.forEach((n) => {
    const p = pos[n.id];
    const g = el("g", { class: `nodo${n.warn ? " warn" : ""}`, tabindex: 0 });
    el("rect", { x: p.x, y: p.y, width: p.w, height: p.h, rx: 7, stroke: `var(--${p.color})` }, g);
    const max = Math.floor(p.w / 6.3);
    const corto = (s) => (s.length > max ? s.slice(0, max - 1) + "…" : s);
    txt(corto(n.t), { x: p.x + p.w / 2, y: p.y + 17, "text-anchor": "middle" }, g);
    if (n.s) txt(corto(n.s), { class: "sub", x: p.x + p.w / 2, y: p.y + 31, "text-anchor": "middle" }, g);
    el("title", {}, g).textContent = n.t;
    g.addEventListener("click", (ev) => { ev.stopPropagation(); seleccionar(n.id); });
    g.addEventListener("keydown", (ev) => { if (ev.key === "Enter") seleccionar(n.id); });
    cajas[n.id] = g;
  });

  // Recorrido: hacia adelante y hacia atrás por separado. Dominio no se expande (lo comparten todos).
  function recorrido(id) {
    const nodos = new Set([id]), usadas = new Set();
    const andar = (desde, hasta) => {
      const vistos = new Set([id]), cola = [id];
      while (cola.length) {
        const actual = cola.shift();
        if (porId[actual].col === "dominio" && actual !== id) continue;
        if (porId[id].col === "dominio" && actual !== id) continue;
        // Lo que una implementación importa del dominio no es parte del recorrido.
        lineas.filter((l) => l[desde] === actual && !(l.tipo === "usa" && porId[l.a].col === "salida"
          && ["dominio", "puertos"].includes(porId[l.b].col) && l.a !== id && l.b !== id)).forEach((l) => {
          usadas.add(l);
          nodos.add(l[hasta]);
          if (!vistos.has(l[hasta])) { vistos.add(l[hasta]); cola.push(l[hasta]); }
        });
      }
    };
    andar("a", "b");
    andar("b", "a");
    return { nodos, usadas };
  }

  const principal = document.getElementById("principal"), panel = document.getElementById("detalle");
  const lista = (titulo, ids) => ids.length
    ? `<h3>${titulo}</h3><ul>${ids.map((i) => `<li><a data-ir="${esc(i)}">${esc(porId[i].t)}</a></li>`).join("")}</ul>` : "";

  function seleccionar(id) {
    const r = id ? recorrido(id) : null;
    Object.entries(cajas).forEach(([i, g]) => {
      g.classList.toggle("sel", i === id);
      g.classList.toggle("dim", !!r && !r.nodos.has(i));
    });
    lineas.forEach((l) => {
      const on = !!r && r.usadas.has(l);
      l.p.classList.toggle("on", on);
      l.p.classList.toggle("off", !!r && !on);
      flechar(l, on);
    });
    principal.classList.toggle("con-panel", !!id);
    if (!id) return;
    const n = porId[id];
    panel.innerHTML = `<button>×</button><h2>${esc(n.t)}</h2><div class="meta">${esc(n.grupo)}${n.file ? "<br>" + esc(n.file) : ""}</div>
      <div>${esc(n.d)}</div>
      ${n.items && n.items.length ? `<h3>Contiene</h3><ul>${n.items.map((i) => `<li>${esc(i)}</li>`).join("")}</ul>` : ""}
      ${lista("Conecta hacia", B.aristas.filter((a) => a[0] === id).map((a) => a[1]))}
      ${lista("Llega desde", B.aristas.filter((a) => a[1] === id).map((a) => a[0]))}
      ${n.warn ? `<div class="aviso">⚠ ${esc(n.warn)}</div>` : ""}`;
    panel.querySelector("button").onclick = () => seleccionar(null);
    panel.querySelectorAll("[data-ir]").forEach((a) => { a.onclick = () => seleccionar(a.dataset.ir); });
  }
  svg.addEventListener("click", () => seleccionar(null));

  document.getElementById("notas").innerHTML = "<p>Clic en una caja: resalta su recorrido. Línea punteada: el extremo de la derecha implementa el puerto, y la dependencia apunta hacia adentro.</p>" + (B.desviaciones.length
    ? `<div class="aviso">Imports hacia una capa externa:<br>${B.desviaciones.map(esc).join("<br>")}</div>`
    : "<p>Ningún módulo dibujado importa una capa externa a la suya.</p>")
    + "<p>No se dibujan <code>frameworks/dependencies.py</code> (arma las piezas), los esquemas Pydantic ni los modelos ORM como cajas propias.</p>";

  // Dos vistas: la arquitectura (por defecto) y las piezas. Un hash con el id de una caja abre las piezas.
  const botones = [...document.querySelectorAll("#vistas button")];
  function mostrar(vista) {
    document.getElementById("arquitectura").hidden = vista !== "arquitectura";
    principal.hidden = vista !== "piezas";
    document.getElementById("notas").hidden = vista !== "piezas";
    botones.forEach((b) => b.classList.toggle("on", b.dataset.vista === vista));
  }
  botones.forEach((b) => { b.onclick = () => { history.replaceState(null, "", b.dataset.vista === "piezas" ? "#piezas" : "#"); mostrar(b.dataset.vista); }; });
  const inicial = decodeURIComponent(location.hash.slice(1));
  mostrar(porId[inicial] || inicial === "piezas" ? "piezas" : "arquitectura");
  if (porId[inicial]) seleccionar(inicial);
})();
