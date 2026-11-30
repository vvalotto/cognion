/* Vista de arquitectura: identificación del estilo, anillos de Clean Architecture y recorridos. */
(function () {
  const NS = "http://www.w3.org/2000/svg";
  const D = window.BCDATA, B = D.bc[BC_ID];
  const raiz = document.getElementById("arquitectura");
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);

  const hexagonal = B.figura === "hexagono";
  const tarjetas = (B.estilo_propio ? [B.estilo_propio] : []).concat(D.estilos.map((estilo, i) => [estilo, ...B.veredictos[i]]));
  const clase = { Sí: "si", Parcial: "parcial", No: "no" };
  raiz.innerHTML = `
    <div class="estilos">${tarjetas.map(([estilo, veredicto, motivo]) =>
      `<div class="estilo ${clase[veredicto]}"><b>${esc(estilo)}</b><span>${esc(veredicto)}</span><p>${esc(motivo)}</p></div>`).join("")}</div>
    <svg id="anillos" role="img" aria-label="${hexagonal ? "Hexágono" : "Anillos de Clean Architecture"} del BC ${esc(B.nombre)}"></svg>
    <h2>Recorridos</h2>
    ${B.cadenas.map((c) => `<div class="cadena"><b>${esc(c.rotulo)}</b>${c.pasos.map((p) =>
      `<span class="paso ${p.capa}">${esc(p.t)}</span>`).join("<i>→</i>")}</div>`).join("")}`;

  const svg = raiz.querySelector("#anillos");
  const el = (tag, attrs) => {
    const e = document.createElementNS(NS, tag);
    Object.entries(attrs).forEach(([k, v]) => e.setAttribute(k, v));
    svg.appendChild(e);
    return e;
  };
  const txt = (t, attrs) => { el("text", attrs).textContent = t; };

  // Hexágono: quién llama a la izquierda, núcleo de aplicación al centro y lo que el BC usa a la derecha.
  function dibujarHexagono() {
    const W = 1400, H = 520, CY = 230;
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
    const defs = el("defs", {});
    const marca = document.createElementNS(NS, "marker");
    Object.entries({ id: "hx", viewBox: "0 0 10 10", refX: 9, refY: 5, markerUnits: "userSpaceOnUse", markerWidth: 12, markerHeight: 12, orient: "auto" })
      .forEach(([k, v]) => marca.setAttribute(k, v));
    const punta = document.createElementNS(NS, "path");
    punta.setAttribute("d", "M0,0 L10,5 L0,10 z");
    punta.setAttribute("fill", "var(--suave)");
    marca.appendChild(punta);
    defs.appendChild(marca);

    const hexagono = (rx, ry) => [[-rx, 0], [-rx / 2, -ry], [rx / 2, -ry], [rx, 0], [rx / 2, ry], [-rx / 2, ry]]
      .map(([x, y]) => `${640 + x},${CY + y}`).join(" ");
    el("polygon", { points: hexagono(330, 205), fill: "var(--b-uc)", stroke: "var(--uc)", "stroke-width": 2.5 });
    txt("Núcleo de aplicación", { x: 640, y: CY - 170, "text-anchor": "middle", class: "capa", fill: "var(--uc)" });
    txt("Dominio: sin entidades ni reglas", { x: 640, y: CY + 175, "text-anchor": "middle", class: "sub" });

    const columnas = { actores: [110, 200], uc: [575, 230], puertos: [900, 210], salida: [1125, 210], externos: [1320, 150] };
    const color = { actores: "ext", uc: "uc", puertos: "ent", salida: "fw", externos: "ext" };
    const caja = {};
    Object.entries(columnas).forEach(([col, [x, ancho]]) => {
      const nodos = B.nodos.filter((n) => n.col === col);
      // Cada adaptador y cada destino a la altura de quien lo precede, para que las líneas no se crucen.
      const antes = { salida: "puertos", externos: "salida" }[col];
      if (antes) {
        const altura = (n) => Math.min(...B.aristas.filter(([a, b]) => b === n.id && caja[a] && caja[a].col === antes).map(([a]) => caja[a].y), H);
        nodos.sort((a, b) => altura(a) - altura(b));
      }
      nodos.forEach((n, i) => { caja[n.id] = { x, y: CY + (i - (nodos.length - 1) / 2) * 90, w: ancho, col, n }; });
    });
    B.aristas.filter(([a, b]) => caja[a] && caja[b]).forEach(([a, b, tipo]) => {
      const A = caja[a], Z = caja[b];
      // Quien llama a un adaptador de salida rodea el núcleo: se dibuja por debajo.
      const rodea = A.col === "actores" && Z.col === "salida";
      // La caja de arriba sale por su costado izquierdo para no atravesar la de abajo.
      const deArriba = A.y < CY;
      const d = rodea
        ? `M${deArriba ? A.x - A.w / 2 : A.x},${deArriba ? A.y : A.y + 24} C${deArriba ? -40 : A.x},${H - 20} ${Z.x},${H - 20} ${Z.x},${Z.y + 26}`
        : `M${A.x + A.w / 2},${A.y} C${(A.x + Z.x) / 2},${A.y} ${(A.x + Z.x) / 2},${Z.y} ${Z.x - Z.w / 2},${Z.y}`;
      const atributos = { d, fill: "none", stroke: "var(--suave)", "stroke-width": 1.4, "stroke-dasharray": tipo === "implementa" ? "6 5" : "" };
      atributos[tipo === "implementa" ? "marker-start" : "marker-end"] = "url(#hx)";
      if (tipo === "implementa") marca.setAttribute("orient", "auto-start-reverse");
      el("path", atributos);
      if (rodea) txt("crean o llaman los adaptadores sin pasar por el núcleo", { x: (A.x + Z.x) / 2, y: H - 32, "text-anchor": "middle", class: "sub" });
    });
    Object.values(caja).forEach(({ x, y, w, col, n }) => {
      el("rect", { x: x - w / 2, y: y - 24, width: w, height: 48, rx: 9, fill: "var(--panel)", stroke: `var(--${color[col]})`, "stroke-width": 2 });
      const max = Math.floor(w / 7);
      const corto = (s) => (s.length > max ? `${s.slice(0, max - 1)}…` : s);
      txt(corto(n.t), { x, y: y + (n.s ? -2 : 5), "text-anchor": "middle", class: "dato" });
      if (n.s) txt(corto(n.s), { x, y: y + 15, "text-anchor": "middle", class: "sub" });
    });
    [["Quién llama", 110], ["Puertos de salida", 900], ["Adaptadores", 1125], ["Afuera", 1320]]
      .forEach(([t, x]) => txt(t, { x, y: 18, "text-anchor": "middle", class: "grupo" }));
  }
  if (hexagonal) { dibujarHexagono(); return; }

  // Resumen de una columna del modelo: cuántos módulos hay en cada grupo.
  const resumen = (col) => {
    const cuenta = new Map();
    B.nodos.filter((n) => n.col === col).forEach((n) => cuenta.set(n.grupo, (cuenta.get(n.grupo) || 0) + 1));
    const orden = B.grupos[col] || [];
    return [...cuenta].sort((a, b) => (orden.indexOf(a[0]) + 1 || 99) - (orden.indexOf(b[0]) + 1 || 99))
      .map(([g, n]) => `${g}: ${n}`);
  };

  const W = 1400, PASO_X = 180, PASO_Y = 46;
  const entrada = resumen("entrada"), salida = resumen("salida"), ia = resumen("ia"), uc = resumen("uc");
  const dominio = resumen("dominio"), puertos = resumen("puertos");
  const centro = ["Dominio", ...(B.sin_dominio ? ["sin modelo", ...dominio] : dominio.length ? dominio : ["sin entidades"]), "", "Puertos", ...puertos];
  const H = Math.max(500, 6 * PASO_Y + centro.length * 18 + 60, 130 + Math.max(entrada.length, salida.length) * 20 + 200);
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);

  const anillos = [
    { t: "frameworks", color: "fw", hay: entrada.length + salida.length },
    { t: "interface_adapters", color: "ia", hay: ia.length },
    { t: "use_cases", color: "uc", hay: uc.length },
    { t: "entities", color: "ent", hay: !B.sin_dominio },
  ];
  anillos.forEach((a, i) => {
    el("rect", {
      x: 4 + i * PASO_X, y: 4 + i * PASO_Y, width: W - 8 - 2 * i * PASO_X, height: H - 8 - 2 * i * PASO_Y, rx: 70 - i * 12,
      fill: `var(--b-${a.color})`, stroke: `var(--${a.color})`, "stroke-width": 2.5, "stroke-dasharray": a.hay ? "" : "9 7",
    });
    txt(a.t, { x: W / 2, y: 4 + i * PASO_Y + 28, "text-anchor": "middle", class: "capa", fill: `var(--${a.color})` });
  });

  const medio = H / 2;
  const bloque = (x, titulo, lineas) => {
    const y0 = medio - ((lineas.length + 1) * 20) / 2;
    if (titulo) txt(titulo, { x, y: y0, "text-anchor": "middle", class: "grupo" });
    lineas.forEach((l, i) => txt(l, { x, y: y0 + 20 * (i + 1), "text-anchor": "middle", class: "dato" }));
  };
  const lado = (i) => [4 + i * PASO_X + PASO_X / 2, W - 4 - i * PASO_X - PASO_X / 2];
  const [fwIzq, fwDer] = lado(0), [iaIzq, iaDer] = lado(1), [ucIzq, ucDer] = lado(2);
  bloque(fwIzq, "Entrada", entrada.length ? entrada : ["sin entrada propia"]);
  bloque(fwDer, "Salida", salida);
  if (ia.length) {
    bloque(iaIzq, "Entrada", ia.filter((l) => !l.startsWith("Presenters")));
    bloque(iaDer, "Salida", ia.filter((l) => l.startsWith("Presenters")));
  } else {
    bloque(iaIzq, "", ["No existe", "en este BC"]);
  }
  bloque(ucIzq, "Casos de uso", uc);
  bloque(ucDer, "", [`Total: ${B.nodos.filter((n) => n.col === "uc").length}`]);
  centro.forEach((l, i) => txt(l, {
    x: W / 2, y: medio - (centro.length * 18) / 2 + i * 18 + 24, "text-anchor": "middle",
    class: l === "Dominio" || l === "Puertos" ? "grupo" : "dato",
  }));
  txt("Las dependencias de código apuntan hacia el centro →", { x: 28, y: H - 22, class: "sub" });
  txt("← también desde la salida: frameworks implementa los puertos", { x: W - 28, y: H - 22, "text-anchor": "end", class: "sub" });
})();
