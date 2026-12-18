// All geometry is in SVG user units. Numeric readouts share the same parameters.
const blue = "#496af5",
  mint = "#35c6a3",
  gold = "#ffbe4d";
const ink = "var(--ink)",
  soft = "var(--muted)";
const label = (x, y, text, size = 18, color = ink, attr = "") =>
  `<text x="${x}" y="${y}" text-anchor="middle" dominant-baseline="central"
    font-size="${size}" fill="${color}" ${attr}>${text}</text>`;
const math = (x, y, text, size = 24, color = ink) =>
  label(x, y, text, size, color, 'font-family="Georgia,Times New Roman,serif" font-style="italic"');
const line = (a, b, c, d, color = soft, width = 1.5, dashed = false) =>
  `<line x1="${a}" y1="${b}" x2="${c}" y2="${d}" stroke="${color}" stroke-width="${width}"
    stroke-linecap="round" ${dashed ? 'stroke-dasharray="5 5"' : ""}/>`;
const dot = (x, y, r, color) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${color}"/>`;
const rect = (x, y, w, h, color, r = 4) =>
  `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${color}"/>`;
const shape = (d, fill, stroke = "none", width = 2) =>
  `<path d="${d}" fill="${fill}" stroke="${stroke}" stroke-width="${width}" stroke-linejoin="round"/>`;

function ruler(x, y, length, vertical, text) {
  return `<g transform="translate(${x} ${y}) rotate(${vertical ? 90 : 0})">
    ${line(0, -4, 0, 4)}${line(length, -4, length, 4)}
    ${line(0, 0, length / 2 - 12, 0)}${line(length / 2 + 12, 0, length, 0)}
    <g transform="translate(${length / 2} 0) rotate(${vertical ? -90 : 0})">${math(0, -2, text)}</g></g>`;
}

function squareFigure([a, b], mode, step, counts, selected) {
  const gap = mode === 0 ? 18 : 0;
  const u = (232 * a) / (a + b),
    v = 232 - u;
  const x = 122 - gap / 2,
    y = 59 - gap / 2;
  const piece = (dx, dy, w, h, name, color, edge, dim) => {
    const active = selected === name;
    return `<g class="piece" role="button" tabindex="0" data-piece="${name}" aria-pressed="${active}"
        aria-label="查看${dy ? "下" : "上"}方${dx ? "右" : "左"}侧 ${name} 面积"
        style="transform:translate(${x + dx}px, ${y + dy}px);opacity:${dim && !active ? 0.2 : 1}">
      ${rect(0, 7, w, h, edge)}${rect(0, 0, w, h, `url(#${color})`)}
      <rect width="${w}" height="${h}" rx="4" stroke="${active ? edge : "#fff"}" stroke-width="${active ? 3 : 1}" stroke-opacity=".85" fill="none"/>
      ${math(w / 2, h / 2, name, Math.max(18, Math.min(36, Math.min(w, h) * 0.43)), color === "amber" ? "#633908" : "white")}</g>`;
  };
  const cross = step === 2,
    corners = step === 1;
  return `<defs>
    <linearGradient id="blue" x2="0.6" y2="1"><stop stop-color="#6a8aff"/><stop offset="1" stop-color="#3e5cee"/></linearGradient>
    <linearGradient id="jade" x2="0.7" y2="1"><stop stop-color="#49d8bb"/><stop offset="1" stop-color="#1ab998"/></linearGradient>
    <linearGradient id="amber" x2="0.8" y2="1"><stop stop-color="#ffd06c"/><stop offset="1" stop-color="#ffb538"/></linearGradient>
    </defs>
    ${ruler(x, y - 25, u, false, "a")}${ruler(x + u + gap, y - 25, v, false, "b")}
    ${ruler(x - 26, y, u, true, "a")}${ruler(x - 26, y + u + gap, v, true, "b")}
    ${piece(0, 0, u, u, "a²", "blue", "#2947c6", cross)}
    ${piece(u + gap, 0, v, u, "ab", "jade", "#0b937d", corners)}
    ${piece(0, u + gap, u, v, "ab", "jade", "#0b937d", corners)}
    ${piece(u + gap, u + gap, v, v, "b²", "amber", "#e59024", cross)}`;
}

function oddFigure([k], mode, step) {
  const n = 2 * k + 1,
    side = 250 / n,
    start = 230 - 125;
  let svg = "";
  for (let i = 0; i < n; i++)
    for (let j = 0; j < n; j++) {
      const x = start + j * side,
        y = 34 + i * side,
        last = i === n - 1 && j === n - 1;
      const vertical = j === n - 1;
      const color = last ? gold : vertical || i === n - 1 ? mint : blue;
      if (!mode && !last && (vertical ? i : j) % 2 === 0) {
        svg += `<g opacity=".2">${rect(x + 2, y + 2, side * (vertical ? 1 : 2) - 4, side * (vertical ? 2 : 1) - 4, color, side / 2)}</g>`;
      }
      svg += dot(x + side / 2, y + side / 2, side * 0.275, color);
      if (last && step >= 2)
        svg += `<circle cx="${x + side / 2}" cy="${y + side / 2}" r="${side * 0.46}" stroke="${gold}" fill="none" stroke-width="2"/>`;
    }
  return (
    svg +
    label(230, 309, `${n} × ${n} = ${n * n}` + (!mode ? ` = ${Math.floor((n * n) / 2)} 对 + 1` : ""), 19)
  );
}

const fractions = [
  [1, 1],
  [3, 2],
  [7, 5],
  [17, 12],
  [41, 29],
  [99, 70],
];
function rootFigure([index], mode, step) {
  if (step >= 0) {
    const facts = [
      ["p / q", "互素"],
      ["p = 2k", "分子是偶数"],
      ["q² = 2k²", "分母也是偶数"],
      ["2 ∣ p,  2 ∣ q", "与互素矛盾"],
    ];
    return facts
      .map(
        ([eq, reason], i) => `<g opacity="${step < i ? 0.11 : 1}">
      ${rect(40, 18 + 78 * i, 380, 57, step === i ? "var(--tint)" : "var(--paper)", 12)}
      ${math(135, 45 + 78 * i, eq, 23)}${label(315, 45 + 78 * i, reason, 17, i === 3 ? "var(--error)" : ink)}
      ${i < 3 ? label(230, 86 + 78 * i, "↓", 18, soft) : ""}</g>`,
      )
      .join("");
  }
  const [p, q] = fractions[index],
    r = p / q,
    delta = r - Math.SQRT2;
  const scale = mode ? 115 / Math.abs(delta) : 560;
  const center = mode ? 230 : 300,
    pos = center + delta * scale;
  return (
    math(230, 38, `${p} / ${q} ≈ ${r.toFixed(7)}`, 27) +
    line(30, 160, 430, 160) +
    line(center, 95, center, 154, blue, 2) +
    dot(center, 160, 7, blue) +
    math(center, 78, "√2", 26, "var(--accent)") +
    line(pos, 165, pos, 216, "#e6921b", 2) +
    dot(pos, 160, 5, gold) +
    math(pos, 235, `${p}/${q}`) +
    label(230, 286, `p² − 2q² = ${p * p} − ${2 * q * q} = ${p * p - 2 * q * q}`, 20) +
    label(230, 315, mode ? "局部放大 · 刻度随差值变化" : "数轴示意 · 两点可能重叠", 15, soft)
  );
}

function distribute([balls, boxes], random) {
  const counts = Array(boxes).fill(0);
  for (let i = 0; i < balls; i++) counts[random ? Math.floor(Math.random() * boxes) : i % boxes]++;
  return counts;
}

function boxesFigure([balls, boxes], mode, step, counts, selected) {
  const w = 410 / boxes;
  return (
    label(230, 28, `${balls} 个球  /  ${boxes} 个盒子`, 19) +
    counts
      .map((n, i) => {
        const x = 25 + w * i;
        return (
          `<g role="button" class="box" tabindex="0" aria-label="第 ${i + 1} 盒，${n} 个球" data-box="${i}" aria-pressed="${selected === i}">` +
          shape(
            `M${x + 5} 66v184h${w - 10}V66`,
            selected === i ? "#ffbf4933" : "var(--tint)",
            selected === i ? gold : "var(--accent)",
            2.5,
          ) +
          Array.from({ length: n }, (_, j) =>
            dot(x + w / 2 + (j % 2 ? 15 : -15), 230 - Math.floor(j / 2) * 33, 14, j ? gold : blue),
          ).join("") +
          label(x + w / 2, 275, `${n}`, 21) +
          "</g>"
        );
      })
      .join("") +
    label(230, 311, `这一种放法：最多的一盒有 ${Math.max(...counts)} 个`, 16, soft)
  );
}

function triangleFigure([height], mode, step) {
  const h = height * 30,
    y = 160 + h / 2,
    top = y - h,
    r = 120;
  const alpha = Math.atan2(h, r),
    dx = 30 * Math.sin(alpha),
    dy = 30 * Math.cos(alpha);
  const wedge = (dir) =>
    shape(`M230 ${top}l${dx * dir} ${dy}A30 30 0 0 ${dir === 1 ? 1 : 0} 230 ${top + 30}Z`, gold);
  return (
    shape(`M230 ${top}L110 ${y}H230Z`, "#496af533", blue, 3) +
    `<g class="fold" style="transform:scaleX(${mode ? -1 : 1})">
      ${shape(`M230 ${top}L350 ${y}H230Z`, "#35c6a34d", mint, 3)}
      ${line(282, 168, 298, 152, mint, 3)}${step !== 0 ? wedge(1) : ""}</g>` +
    line(162, 152, 178, 168, blue, 3) +
    (step !== 0 ? wedge(-1) : "") +
    line(230, top, 230, y, ink, 1.5, true) +
    math(230, top - 22, "A") +
    math(100, y + 17, mode ? "B, C" : "B") +
    (mode ? "" : math(361, y + 17, "C")) +
    math(230, y + 20, "D") +
    label(230, 310, mode ? "折叠示意 · 重合仍需证明" : "AB = AC，AD 平分顶角", 17, soft)
  );
}

function limitFigure([x], mode, step) {
  const c = Math.cos(x),
    s = Math.sin(x),
    ratio = s / x;
  if (mode) {
    return (
      ["下界   cos x", "目标   sin x / x", "上界   1"]
        .map((name, i) => {
          const y = 38 + i * 92,
            n = [c, ratio, 1][i];
          return (
            label(116, y, name, 18) +
            label(350, y, n.toFixed(6), 18) +
            rect(45, y + 25, 370, 17, "var(--line)", 8) +
            rect(45, y + 25, 370 * n, 17, [blue, mint, gold][i], 8)
          );
        })
        .join("") + label(230, 302, "同一刻度 0 – 1 · 数值保留六位小数", 15, soft)
    );
  }
  const r = 146,
    ox = 125,
    oy = 265,
    ax = ox + r;
  const bx = ox + r * c,
    by = oy - r * s,
    ty = oy - r * Math.tan(x);
  return (
    shape(`M${ox} ${oy}H${ax}V${ty}Z`, "#ffbe4d60", "#df952a") +
    shape(`M${ox} ${oy}H${ax}A${r} ${r} 0 0 0 ${bx} ${by}Z`, "#42d2ab99", mint) +
    shape(`M${ox} ${oy}H${ax}L${bx} ${by}Z`, "#5578fb77", blue) +
    shape(`M${ox} ${oy - r}A${r} ${r} 0 0 1 ${ax} ${oy}`, "none", ink, 1.5) +
    line(bx, by, bx, oy, ink, 1, true) +
    line(ox, oy, ax, ty, ink) +
    math(ox - 12, oy + 12, "O") +
    math(ax + 10, oy + 17, "A") +
    math(bx - 14, by - 17, "B") +
    math(ax + 17, ty - 6, "T") +
    math(ox + r / 2, oy + 17, "1") +
    math(ox + 46, oy - 48 * Math.tan(x / 2) - 10, "x", 19) +
    label(
      230,
      312,
      step < 0 ? "∠AOB = x　 OA = OB = 1　 AT 为切线" : "△OAB   ⊂   扇形 OAB   ⊂   △OAT",
      18,
      soft,
    )
  );
}

const figures = {
  square: squareFigure,
  odd: oddFigure,
  root: rootFigure,
  boxes: boxesFigure,
  triangle: triangleFigure,
  limit: limitFigure,
};
