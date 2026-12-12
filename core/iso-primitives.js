/* ==========================================================================
   AI Motion Director · 30° Isometric SVG & Connector Arc Primitives
   100% procedural vector (MIT-safe, crisp at any resolution, seek-safe)
   ========================================================================== */
(function (global) {
  "use strict";

  const SVG_NS = "http://www.w3.org/2000/svg";
  const COS30 = Math.cos(Math.PI / 6);
  const SIN30 = 0.5;

  function el(tag, attrs, parent) {
    const node = document.createElementNS(SVG_NS, tag);
    if (attrs) {
      Object.keys(attrs).forEach((k) => node.setAttribute(k, String(attrs[k])));
    }
    if (parent) parent.appendChild(node);
    return node;
  }

  function isoStage(svg, opts) {
    const cfg = Object.assign({ ox: 320, oy: 260, unit: 48, stroke: "#111111", strokeWidth: 3 }, opts);

    function pt(ix, iy, iz) {
      const z = iz || 0;
      const sx = cfg.ox + (ix - iy) * cfg.unit * COS30;
      const sy = cfg.oy + (ix + iy) * cfg.unit * SIN30 - z * cfg.unit;
      return [Number(sx.toFixed(2)), Number(sy.toFixed(2))];
    }

    function poly(points) {
      return points.map((p) => `${p[0]},${p[1]}`).join(" ");
    }

    function box(x, y, z, w, d, h, colors, parent) {
      const c = Object.assign(
        { top: "#f4f3ef", left: "#dcd9d0", right: "#c7c3b8", shadow: "rgba(17,17,17,0.16)" },
        colors
      );
      const g = el("g", { class: "iso-box" }, parent || svg);

      // Ground cast shadow
      if (z === 0) {
        const sh = [pt(x + 0.14, y + 0.14, 0), pt(x + w + 0.22, y + 0.14, 0), pt(x + w + 0.22, y + d + 0.22, 0), pt(x + 0.14, y + d + 0.22, 0)];
        el("polygon", { points: poly(sh), fill: c.shadow }, g);
      }

      const p001 = pt(x, y, z + h);
      const p101 = pt(x + w, y, z + h);
      const p111 = pt(x + w, y + d, z + h);
      const p011 = pt(x, y + d, z + h);
      const p100 = pt(x + w, y, z);
      const p110 = pt(x + w, y + d, z);
      const p010 = pt(x, y + d, z);

      // Left face
      el("polygon", {
        points: poly([p011, p111, p110, p010]),
        fill: c.left,
        stroke: cfg.stroke,
        "stroke-width": cfg.strokeWidth,
        "stroke-linejoin": "round",
      }, g);

      // Right face
      el("polygon", {
        points: poly([p101, p111, p110, p100]),
        fill: c.right,
        stroke: cfg.stroke,
        "stroke-width": cfg.strokeWidth,
        "stroke-linejoin": "round",
      }, g);

      // Top face
      el("polygon", {
        points: poly([p001, p101, p111, p011]),
        fill: c.top,
        stroke: cfg.stroke,
        "stroke-width": cfg.strokeWidth,
        "stroke-linejoin": "round",
      }, g);

      return g;
    }

    return { pt, box, el };
  }

  // Quadratic Bezier connector arc with exact apex calculation (for badges + impulse pulse)
  function connectorArc(svg, x1, y1, x2, y2, lift, opts) {
    const o = Object.assign({ stroke: "#ff4d15", strokeWidth: 4, dashed: false }, opts);
    const qx = (x1 + x2) / 2;
    const qy = Math.min(y1, y2) - (lift || 90);
    const d = `M ${x1} ${y1} Q ${qx} ${qy} ${x2} ${y2}`;
    const path = el("path", {
      d,
      fill: "none",
      stroke: o.stroke,
      "stroke-width": o.strokeWidth,
      "stroke-linecap": "round",
      ...(o.dashed ? { "stroke-dasharray": "8 8" } : {}),
    }, svg);

    // Exact midpoint at t = 0.5 on quadratic Bezier: 0.25*p1 + 0.5*q + 0.25*p2
    const apexX = 0.25 * x1 + 0.5 * qx + 0.25 * x2;
    const apexY = 0.25 * y1 + 0.5 * qy + 0.25 * y2;

    return { path, apexX, apexY };
  }

  global.IsoPrimitives = { isoStage, connectorArc };
})(window);
