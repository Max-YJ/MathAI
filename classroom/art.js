const strokes = {
  book: "M12 6C9 4 5 4 2 5v14q5-2 10 1 5-3 10-1V5q-6-1-10 1v14",
  target: "M20 11a8 8 0 1 1-7-7M16 12a4 4 0 1 1-4-4M12 12l6-6m0 0V3l3-2v3h3l-3 3Z",
  orbit: "M20 12a8 8 0 1 1-16 0 8 8 0 1 1 16 0ZM5 11Q-4 21 8 17T22 7q0-2-4-1",
  notes: "M6 3h12q2 0 2 2v14q0 2-2 2H6q-2 0-2-2V5q0-2 2-2M8 3v18m3-13h6m-6 4h4",
  moon: "M21 13A9 9 0 1 1 11 3a7 7 0 0 0 10 10Z",
  sun: "M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0ZM12 1v2m0 18v2M1 12h2m18 0h2M4 4l1 1m14 14 1 1M4 20l1-1M19 5l1-1",
  reset: "M3 11a9 9 0 1 1 2 7M3 4v7h7",
  arrow: "M3 12h17m-7-7 7 7-7 7",
  back: "M20 12H3m7-7-7 7 7 7",
  right: "m9 5 7 7-7 7",
  down: "m5 9 7 7 7-7",
  check: "m4 12 5 5L20 6",
  close: "M5 5l14 14M19 5 5 19",
  light: "M9 17h6c0-4 4-4 4-9a7 7 0 0 0-14 0c0 5 4 5 4 9Zm1 4h4",
  expand: "M4 9V4h5m6 0h5v5m0 6v5h-5m-6 0H4v-5",
  clock: "M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0ZM12 7v5l3 2",
  split: "M12 2 2 7l10 5 10-5ZM2 12l10 5 10-5M2 17l10 5 10-5",
  play: "M6 3v18l14-9Z",
  pause: "M8 4v16m8-16v16",
  flag: "M5 22V3c5-4 9 4 15 0v10c-6 4-10-4-15 0",
  pen: "M4 16 16 4a3 3 0 0 1 4 4L8 20l-5 1ZM14 6l4 4",
  list: "M3 6h1m4 0h13M3 12h1m4 0h13M3 18h1m4 0h13",
  shuffle: "M3 6h3c5 0 6 12 11 12h4m-3-3 3 3-3 3M3 18h3q2 0 4-3m4-6q1-3 4-3h3m-3-3 3 3-3 3",
  link: "M5 6v14h14v-7M11 3h10v10M21 3 9 15",
};
function icon(name, size = 18) {
  return `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${strokes[name]}"/></svg>`;
}

function badge(id) {
  const pictograms = {
    square:
      rect(4, 4, 16, 16, blue, 2) +
      rect(22, 4, 10, 16, "#87a5ff", 2) +
      rect(4, 22, 16, 10, "#87a5ff", 2) +
      rect(22, 22, 10, 10, blue, 2),
    odd: Array.from({ length: 9 }, (_, i) =>
      dot(7 + (i % 3) * 11, 7 + Math.floor(i / 3) * 11, 4.3, i === 8 ? "#67e2c1" : "#10ae8b"),
    ).join(""),
    root:
      shape("M9 4h18l7 14-7 14H9L2 18Z", "#9466ef") + label(18, 18, "√2", 16, "white", 'font-weight="700"'),
    boxes: ["M3 10l15-8 15 8-15 8Z", "M3 12l14 8v14L3 26Z", "M33 12l-14 8v14l14-8Z"]
      .map((d, i) => shape(d, ["#ffcb65", "#ffa72e", "#e88b1b"][i]))
      .join(""),
    triangle:
      shape("M18 3 34 31H2Z", "#fc8294") +
      shape("M18 3 34 31H18Z", "#ee4f70") +
      line(18, 5, 18, 31, "white", 1.6, true),
    limit:
      line(3, 26, 33, 26, "#72bbe7") +
      line(8, 3, 8, 32, "#72bbe7") +
      shape("M3 31Q8 30 14 16T33 6", "none", "#249fe4", 3) +
      dot(17, 10, 3, "#249fe4"),
  };
  return `<svg class="badge ${id}" viewBox="0 0 36 36" aria-hidden="true">${pictograms[id]}</svg>`;
}

function tutor() {
  return `<svg viewBox="0 0 46 42" width="40" height="38" aria-hidden="true">
    <path d="M21 13 17 6" stroke="#405fff" stroke-width="2.5"/>
    ${dot(16, 5, 3.1, blue)}${rect(1, 22, 44, 10, "#8ba7ff", 5)}
    ${rect(5, 10, 36, 29, blue, 13)}${rect(9, 15, 28, 18, "white", 9)}
    <g class="eyes">${rect(16, 20, 4, 8, "#1e3282", 2)}${rect(26, 20, 4, 8, "#1e3282", 2)}</g>
    ${shape("M40 1q0 6 6 6-6 0-6 6 0-6-6-6 6 0 6-6", "#ffb12a")}</svg>`;
}

function mountain() {
  return `<svg viewBox="0 0 244 92" aria-hidden="true" class="mountain">
    ${dot(163, 45, 21, "#ffcd69")}
    ${shape("M0 74 35 56 53 65 121 24 180 65 206 47 244 65V92H0Z", "#ccddff")}
    ${shape("M0 82 75 63 104 70 179 35 244 76V92H0Z", "#a5bfff")}
    ${shape("M66 92 162 53 184 63 200 56 244 75V92Z", "#7293ff")}
    ${shape("M122 70 179 35 199 48 185 46 180 53 170 49Z", "#eff7ff")}
    ${line(179, 35, 179, 6, "#2544c2", 2)}${shape("M180 6 202 11 180 18Z", blue)}
    <path d="M14 92Q92 77 68 59T100 40Q153 36 179 35" fill="none" stroke="#5272df" stroke-width="1.6" stroke-dasharray="4 4"/>
    ${dot(68, 59, 3.5, blue)}${dot(102, 40, 3.5, blue)}</svg>`;
}
