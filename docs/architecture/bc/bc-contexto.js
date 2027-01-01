/* Mapa de contexto: relaciones entre BC y patrones de integración. Datos de bc-datos.js. */
(function () {
  const NS = "http://www.w3.org/2000/svg";
  const D = window.BCDATA;
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const nombre = (id) => D.bc[id].nombre;
  const corto = { "Customer-Supplier": "C/S", Conformist: "CF", ACL: "ACL" };

  document.getElementById("cab").innerHTML = `
    <div class="migas"><a href="index.html">← Todos los bounded contexts</a>${D.orden.map((id) => `<a href="${id}.html">${esc(nombre(id))}</a>`).join("")}
      <a href="dependencias.html">Mapa de dependencias</a><a href="https://github.com/vvalotto/cognion/blob/develop/docs/architecture/20-context-map-integrations.md">Vista escrita</a></div>
    <h1>Mapa de contexto</h1>
    <p>La flecha va del consumidor al proveedor, en el sentido de la dependencia. <b>U</b>: proveedor (upstream). <b>D</b>: consumidor (downstream).
    La etiqueta es el patrón observado en el código; lo declarado en la vista 20 está en la tabla. Línea roja punteada: lee los modelos ORM del proveedor.</p>
    <p>Todas las integraciones son llamadas síncronas dentro del mismo proceso, sobre una sola base de datos. No hay eventos ni mensajería entre BC.</p>
    <p>Mecanismo común a todos los cruces: puerto del consumidor y adaptador (inversión de dependencia). No es un patrón de relación; ACL se marca solo donde además se traducen conceptos de otro modelo.</p>
    <p>Clic en una flecha o en un BC para ver puertos, adaptadores y qué se importa.</p>`;

  const svg = document.getElementById("mapa");
  const W = 1200, H = 760;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  const el = (tag, attrs, padre) => {
    const e = document.createElementNS(NS, tag);
    Object.entries(attrs).forEach(([k, v]) => e.setAttribute(k, v));
    (padre || svg).appendChild(e);
    return e;
  };
  const txt = (t, attrs, padre) => { const e = el("text", attrs, padre); e.textContent = t; return e; };

  // Disposición sin cruces: triángulo Banco / Identidad / Actividad, Analytics adentro, Notificaciones abajo, Trabajos Prácticos a la izquierda.
  const POS = {
    banco_preguntas: [600, 70], analytics: [600, 270], identidad: [170, 470],
    actividad_evaluativa: [1030, 470], notificaciones: [600, 680], trabajos_practicos: [170, 170],
  };
  const AN = 230, AL = 70;
  const defs = el("defs", {});
  [["fl", "var(--suave)"], ["fl-orm", "var(--warn)"], ["fl-on", "var(--acento)"]].forEach(([id, color]) => {
    const m = el("marker", { id, viewBox: "0 0 10 10", refX: 9, refY: 5, markerUnits: "userSpaceOnUse", markerWidth: 13, markerHeight: 13, orient: "auto" }, defs);
    el("path", { d: "M0,0 L10,5 L0,10 z", fill: color }, m);
  });

  // Punto del borde de la caja en dirección a otro punto.
  const borde = ([x, y], [hx, hy]) => {
    const dx = hx - x, dy = hy - y;
    const k = Math.min((AN / 2) / Math.abs(dx || 1e-6), (AL / 2) / Math.abs(dy || 1e-6));
    return [x + dx * k, y + dy * k];
  };

  const lineas = D.relaciones.map((r, i) => {
    const a = POS[r.consumidor], b = POS[r.proveedor];
    const doble = D.relaciones.some((o) => o.consumidor === r.proveedor && o.proveedor === r.consumidor);
    const largo = Math.hypot(b[0] - a[0], b[1] - a[1]);
    // El desvío es perpendicular al sentido de la flecha: las dos de un par quedan a lados opuestos.
    const desvio = doble ? 30 : 0;
    const nx = (-(b[1] - a[1]) / largo) * desvio, ny = ((b[0] - a[0]) / largo) * desvio;
    const medio = [(a[0] + b[0]) / 2 + nx * 2, (a[1] + b[1]) / 2 + ny * 2];
    const p0 = borde(a, medio), p1 = borde(b, medio);
    const g = el("g", { class: `relacion-g${r.datos ? " orm" : ""}`, tabindex: 0 });
    const d = `M${p0} Q${medio} ${p1}`;
    el("path", { d, class: "toque" }, g);
    const camino = el("path", { d, class: "linea", "marker-end": `url(#${r.datos ? "fl-orm" : "fl"})` }, g);
    const en = (t) => [0, 1].map((k) => (1 - t) ** 2 * p0[k] + 2 * t * (1 - t) * medio[k] + t ** 2 * p1[k]);
    const [mx, my] = en(0.5);
    const etiqueta = corto[r.observado];
    el("rect", { x: mx - etiqueta.length * 3.9 - 6, y: my - 11, width: etiqueta.length * 7.8 + 12, height: 21, rx: 6, class: "chapa" }, g);
    txt(etiqueta, { x: mx, y: my + 4, "text-anchor": "middle", class: "rotulo" }, g);
    [["D", 0.12], ["U", 0.84]].forEach(([letra, t]) => {
      const [x, y] = en(t);
      el("circle", { cx: x, cy: y, r: 9, class: "chapa" }, g);
      txt(letra, { x, y: y + 4, "text-anchor": "middle", class: "rotulo" }, g);
    });
    g.addEventListener("click", (ev) => { ev.stopPropagation(); mostrar([i], `${nombre(r.consumidor)} → ${nombre(r.proveedor)}`); });
    g.addEventListener("keydown", (ev) => { if (ev.key === "Enter") mostrar([i], `${nombre(r.consumidor)} → ${nombre(r.proveedor)}`); });
    return { r, g, camino };
  });

  const cajas = D.orden.map((id) => {
    const [x, y] = POS[id];
    const g = el("g", { class: "bc-g", tabindex: 0 });
    el("rect", { x: x - AN / 2, y: y - AL / 2, width: AN, height: AL, rx: 12 }, g);
    txt(nombre(id), { x, y: y - 6, "text-anchor": "middle", class: "bc-t" }, g);
    txt(D.bc[id].tipo, { x, y: y + 14, "text-anchor": "middle", class: "sub" }, g);
    const abrir = () => mostrar(D.relaciones.map((r, i) => (r.consumidor === id || r.proveedor === id ? i : -1)).filter((i) => i >= 0), nombre(id));
    g.addEventListener("click", (ev) => { ev.stopPropagation(); abrir(); });
    g.addEventListener("keydown", (ev) => { if (ev.key === "Enter") abrir(); });
    return g;
  });

  el("rect", { x: 20, y: 650, width: 330, height: 90, rx: 12, class: "kernel" });
  txt("Shared Kernel: shared/", { x: 185, y: 676, "text-anchor": "middle", class: "bc-t" });
  txt("JWT y roles · base de datos · errores · reloj · SMTP", { x: 185, y: 698, "text-anchor": "middle", class: "sub" });
  txt("Lo usan los BC; no importa de ninguno.", { x: 185, y: 718, "text-anchor": "middle", class: "sub" });

  const principal = document.getElementById("principal"), panel = document.getElementById("detalle");
  const lista = (titulo, items) => `<h3>${titulo}</h3><ul>${items.map((i) => `<li>${esc(i)}</li>`).join("")}</ul>`;
  function marcar(indices) {
    lineas.forEach((l, i) => {
      const on = indices && indices.includes(i);
      l.g.classList.toggle("on", !!on);
      l.g.classList.toggle("dim", !!indices && !on);
      l.camino.setAttribute("marker-end", `url(#${on ? "fl-on" : l.r.datos ? "fl-orm" : "fl"})`);
    });
    principal.classList.toggle("con-panel", !!indices);
  }
  function mostrar(indices, titulo) {
    marcar(indices);
    panel.innerHTML = `<button>×</button><h2>${esc(titulo)}</h2>${indices.map((i) => {
      const r = D.relaciones[i];
      return `<hr><b>${esc(nombre(r.consumidor))} → ${esc(nombre(r.proveedor))}</b>
        <div class="meta">Declarado: ${esc(r.declarado)}<br>En el código: ${esc(r.observado)}</div>
        <div>${esc(r.nota)}</div>${lista("Puertos del consumidor", r.puertos)}${lista("Importa del proveedor", r.usa)}${lista("Adaptadores", r.adaptadores)}`;
    }).join("")}`;
    panel.querySelector("button").onclick = () => marcar(null);
  }
  svg.addEventListener("click", () => marcar(null));

  const pares = D.relaciones.filter((r) => r.consumidor < r.proveedor
    && D.relaciones.some((o) => o.consumidor === r.proveedor && o.proveedor === r.consumidor));
  document.getElementById("relaciones").innerHTML = `
    <h2>Relaciones (${D.relaciones.length})</h2>
    <table class="estilos-bc"><tr><th>Consumidor (D)</th><th>Proveedor (U)</th><th>Declarado en la vista 20</th><th>Observado en el adaptador</th><th>Detalle</th></tr>
    ${D.relaciones.map((r) => `<tr><td>${esc(nombre(r.consumidor))}</td><td>${esc(nombre(r.proveedor))}</td><td>${esc(r.declarado)}</td><td>${esc(r.observado)}</td><td>${esc(r.nota)}</td></tr>`).join("")}</table>
    <h2>Qué muestra el mapa</h2>
    <ul>
      <li><b>Dependencias en los dos sentidos:</b> ${pares.map((r) => `${esc(nombre(r.consumidor))} ↔ ${esc(nombre(r.proveedor))}`).join(" · ")}. Vistos como bloques, esos BC dependen uno del otro.</li>
      <li><b>No hay Open Host Service ni Published Language:</b> ningún BC publica una interfaz; los adaptadores usan sus repositorios, casos de uso o modelos (hallazgo AC-01, abierto).</li>
      <li><b>Un solo ACL</b> (que además es Customer-Supplier): Actividad Evaluativa → Banco de Preguntas.</li>
      <li><b>Diferencias con la vista 20:</b> ${D.relaciones.filter((r) => (r.observado === "Conformist") !== (r.declarado === "Conformist")).map((r) => `${esc(nombre(r.consumidor))} → ${esc(nombre(r.proveedor))} (declarado ${esc(r.declarado)}, observado ${esc(r.observado)})`).join(" · ") || "ninguna"}.</li>
    </ul>`;
})();
