const $ = (selector) => document.querySelector(selector);
const pad = (n) => String(n).padStart(2, "0");
const stages = ["动手探索", "拆解推理", "完整证明", "举一反三"];
const storageKey = "mathai.studio.v1";
function load() {
  try {
    return JSON.parse(localStorage.getItem(storageKey)) || {};
  } catch {
    return {};
  }
}
const saved = load();
const valid = (value, length) => (Number.isInteger(value) && value >= 0 && value < length ? value : 0);
const course = {
  index: valid(saved.index, lessons.length),
  stage: valid(saved.stage, stages.length),
  dark: saved.dark === true,
  done: lessons.map((_, i) => saved.done?.[i] === true),
  notes: lessons.map((_, i) => (typeof saved.notes?.[i] === "string" ? saved.notes[i] : "")),
  challenge: saved.challenge === true,
};
function save() {
  try {
    localStorage.setItem(storageKey, JSON.stringify(course));
    return true;
  } catch {
    return false;
  }
}

let view = "class",
  step = 0,
  timer,
  values,
  mode,
  counts,
  selected;
let lesson = lessons[course.index];
let question,
  pick = -1,
  hints = 0,
  problem = 0,
  frontier = 0;
const modal = $("#modal");
function theme() {
  document.documentElement.dataset.theme = course.dark ? "night" : "day";
  $("#theme").innerHTML = icon(course.dark ? "sun" : "moon", 20);
  $("#theme").setAttribute("aria-label", course.dark ? "浅色模式" : "深色模式");
}

function path() {
  const total = course.done.filter(Boolean).length;
  $("#path").innerHTML = `
    <button class="mobile" data-act="menu" aria-expanded="false">${icon("list")} 课程目录 · ${pad(course.index + 1)} ${lesson.name} ${icon("down")}</button>
    <div class="syllabus">
      <div class="path-head"><strong>学习路径</strong><small>${total} / ${lessons.length} 已完成</small></div>
      <div class="progress"><div style="width:${(100 * total) / lessons.length}%"></div></div>
      <div class="course-list">${lessons
        .map(
          (l, i) => `
        <button data-act="lesson" data-i="${i}" ${i === course.index && view === "class" ? 'aria-current="step"' : ""}>
          ${badge(l.id)}<span><small>${pad(i + 1)} &nbsp;${l.field}</small>${l.name}</span>
          ${course.done[i] ? `<b class="complete">${icon("check", 14)}</b>` : i === course.index && view === "class" ? icon("right", 16) : '<b class="empty"></b>'}
        </button>`,
        )
        .join("")}</div>
      <button class="challenge" data-act="practice">
        <strong>${course.challenge ? "回顾挑战" : "综合挑战"} ${icon("arrow", 16)}</strong>
        <small>连续三个整数的秘密</small>${mountain()}
      </button>
    </div>`;
}

function render() {
  stopPlay();
  $("#nav").innerHTML = [
    ["class", "book", "互动课堂"],
    ["practice", "target", "练习场"],
    ["science", "orbit", "AI 前沿"],
  ]
    .map(
      ([key, symbol, text]) =>
        `<button data-act="${key}" ${view === key ? 'aria-current="page"' : ""}>${icon(symbol, 19)}${text}</button>`,
    )
    .join("");
  path();
  if (view === "practice") practice();
  else if (view === "science") science();
  else classroom();
}

function resetBoard() {
  values = lesson.controls.map((c) => c[3]);
  selected = null;
  mode = 0;
  counts = lesson.id === "boxes" ? distribute(values, false) : [];
}

function navigate(next, index = course.index, stage = course.stage) {
  if (index !== course.index || stage !== course.stage || next !== view) {
    if (index !== course.index || stage !== course.stage) step = 0;
    selected = null;
    pick = -1;
    hints = 0;
  }
  view = next;
  course.index = index;
  course.stage = stage;
  if (lesson !== lessons[index]) {
    lesson = lessons[index];
    resetBoard();
  }
  if (stage === 1) prepareStep();
  save();
  render();
  $("#page").focus({ preventScroll: true });
  window.scrollTo(0, 0);
}

function classroom() {
  const stage = course.stage;
  $("#page").innerHTML = `
    <div class="meta"><b>LESSON ${pad(course.index + 1)}</b><span>${lesson.field}</span>
      <span>${icon("clock", 15)} 约 ${lesson.time} 分钟</span>
      <button data-act="write">${icon("pen", 16)} 记笔记</button></div>
    <h1>${lesson.title}</h1>
    <div class="stages" role="group" aria-label="学习阶段">
      ${stages
        .map(
          (text, i) => `<button data-act="stage" data-i="${i}" class="${i < stage ? "past" : ""}"
        ${stage === i ? 'aria-current="step"' : ""}><b>${i < stage ? icon("check", 15) : i + 1}</b>${text}</button>`,
        )
        .join("<div></div>")}
    </div>
    <section class="workspace ${stage === 2 ? "proof-view" : ""}">
      ${stage === 2 ? proof() : `<div class="board"></div><div id="guide" class="guide"></div>`}
    </section>
    <div class="foot"><span>${icon("book", 16)} ${lesson.name}</span>
      <button data-act="lesson" data-i="${course.index - 1}" ${!course.index ? "disabled" : ""}>${icon("back", 16)} 上一课</button>
      ${
        course.index < lessons.length - 1
          ? `<button data-act="lesson" data-i="${course.index + 1}">下一课 ${icon("arrow", 16)}</button>`
          : `<button data-act="practice">综合挑战 ${icon("arrow", 16)}</button>`
      }
    </div>`;
  if (stage === 2) return;
  board();
  if (stage === 1) reasoning();
  else {
    question = stage === 0 ? lesson.explore : lesson.transfer;
    $("#guide").innerHTML = `
      ${guideTitle(stage === 0 ? "先来想一想" : "换个条件，再试一次")}
      ${stage === 0 ? `<p>${lesson.intro}</p>` : ""}
      <div id="quiz"></div>`;
    quizBody();
  }
}

function guideTitle(title) {
  return `<div class="guide-title">${tutor()}<h2>${title}</h2></div>`;
}

function board() {
  $(".board").innerHTML = `
    <div class="board-head">
      <div class="switch">${lesson.modes.map((text, i) => `<button data-act="mode" data-i="${i}">${text}</button>`).join("")}</div>
      <button class="icon" title="重置图形" aria-label="重置图形" data-act="reset">${icon("reset")}</button>
      <button class="icon" title="放大图形" aria-label="放大图形" data-act="expand">${icon("expand")}</button>
    </div>
    <div class="art"><svg viewBox="0 0 460 330" role="${["square", "boxes"].includes(lesson.id) ? "group" : "img"}" aria-label="${lesson.name}动态图解"></svg></div>
    <div class="knobs">
    ${lesson.controls
      .map(
        ([name, min, max, , increment], i) => `
      <label><span>${name}</span><input type="range" aria-label="${name}" data-i="${i}" min="${min}" max="${max}" step="${increment ?? 1}" value="${values[i]}"><output></output></label>`,
      )
      .join("")}
    </div>
    <div class="readout" aria-live="polite"></div>`;
  draw();
}

function draw() {
  const [a, b] = values;
  const focus = course.stage === 1 ? step : -1;
  const id = lesson.id;
  const [p, q] = fractions[a] || [];
  const side = { "a²": [a, a], ab: [a, b], "b²": [b, b] }[selected];
  const caption = {
    square: side
      ? `${selected === "ab" ? "每块绿色长方形" : "选中面积"}：${selected} = ${side[0]} × ${side[1]} = <b>${side[0] * side[1]}</b>`
      : `总面积：(${a} + ${b})² = <b>${(a + b) ** 2}</b>`,
    odd: `边长 2k + 1 = ${2 * a + 1}`,
    root: focus < 0 ? `比较 ${p}/${q} 与 √2` : "推理中的 p、q 是假设存在的互素整数",
    boxes:
      selected == null
        ? "点一个有球的盒子，再点另一盒移动一球"
        : `从第 ${selected + 1} 盒移出一球，放到哪一盒？`,
    triangle: `底边 BC = 8，顶点到底边的距离 = ${a}`,
    limit: `x = ${a.toFixed(2)} 弧度　sin x / x ≈ ${(Math.sin(a) / a).toFixed(6)}`,
  };
  const flow = id === "root" && focus >= 0;
  $(".knobs").hidden = flow;
  $(".switch").hidden = flow;
  $('[data-act="reset"]').hidden = flow;
  document.querySelectorAll(".switch button").forEach((el, i) => el.setAttribute("aria-pressed", i === mode));
  document.querySelectorAll(".knobs input").forEach((el, i) => {
    el.value = values[i];
    el.style.setProperty("--pct", `${(100 * (values[i] - Number(el.min))) / (el.max - el.min)}%`);
    el.nextElementSibling.textContent =
      id === "root" ? `${p}/${q}` : id === "limit" ? a.toFixed(2) : values[i];
  });
  $(".readout").innerHTML = caption[id];
  const art = $(".art svg");
  const svg = figures[id](values, mode, focus, counts, selected);
  // Keep the four SVG groups mounted so the browser can interpolate the cut.
  if (id === "square" && art.childElementCount) {
    const updated = art.cloneNode(false);
    updated.innerHTML = svg;
    Array.from(updated.children).forEach((next, i) => {
      const prev = art.children[i];
      if (next.classList.contains("piece")) {
        prev.style.cssText = next.style.cssText;
        prev.setAttribute("aria-pressed", next.getAttribute("aria-pressed"));
        prev.innerHTML = next.innerHTML;
      } else prev.replaceWith(next);
    });
  } else art.innerHTML = svg;
}

function quizBody() {
  const ok = pick === question.answer;
  const practiceMode = view === "practice";
  const final = course.stage === 3 && !practiceMode;
  const feedback =
    pick < 0
      ? ""
      : `<p class="feedback ${ok ? "good" : "retry"}"><strong>${ok ? "答对了。" : "再想一步。"}</strong>${question.reasons[pick]}</p>`;
  $("#quiz").innerHTML = `
    <h3 id="prompt">${question.prompt}</h3>
    <div class="choices" role="group" aria-labelledby="prompt">
    ${question.options
      .map(
        (
          opt,
          i,
        ) => `<button data-act="choose" data-i="${i}" aria-pressed="${pick === i}" class="${pick === i ? (ok ? "good" : "retry") : ""}">
      <b>${"ABC"[i]}</b><span>${opt}</span>${pick === i ? icon(ok ? "check" : "reset") : ""}</button>`,
      )
      .join("")}
    </div>
    <div aria-live="polite">${feedback}
    ${
      ok
        ? ""
        : question.hints
            .slice(0, hints)
            .map((hint, i) => `<p class="hint">提示 ${i + 1} · ${hint}</p>`)
            .join("")
    }
    ${ok && final ? `<p>${lesson.bridge}</p>` : ""}</div>
    <div class="actions">
      ${
        ok
          ? `<button data-act="retry">${icon("reset", 16)} 再试一次</button>`
          : `<button class="hint-btn" data-act="hint">${icon("light", 18)} ${["给我提示", "再提示一下", "收起提示"][hints]}</button>`
      }
      ${
        practiceMode
          ? `<button class="primary" data-act="next-question" ${ok ? "" : "disabled"}>${problem === 2 ? "看完整证明" : "下一题"} ${icon("arrow")}</button>`
          : final
            ? `<button class="primary" data-act="finish" ${ok ? "" : "disabled"}>${ok ? (course.index === 5 ? "综合挑战" : "下一课") : "答对后继续"} ${icon("arrow")}</button>`
            : `<button class="primary" data-act="stage" data-i="1">开始推理 ${icon("arrow")}</button>`
      }
    </div>`;
}

function prepareStep() {
  selected = null;
  const { id } = lesson;
  mode = Number(
    (id === "square" && step === 0) ||
      (id === "triangle" && step === 3) ||
      (id === "limit" && step >= 2) ||
      (id === "odd" && step === 0),
  );
  if (id === "limit") values[0] = step === 3 ? 0.08 : 0.72;
  if (id === "boxes") {
    values = step === 1 ? [4, 4] : [5, 4];
    counts = distribute(values, false);
  }
}

function reasoning() {
  const [title, explanation, equation] = lesson.steps[step];
  const last = step === lesson.steps.length - 1;
  $("#guide").innerHTML = `
    <div class="player">${lesson.steps.map((_, i) => `<button data-act="step" data-i="${i}" aria-label="跳到推理第 ${i + 1} 步" class="${i <= step ? "played" : ""}"></button>`).join("")}
      <button data-act="play">${icon(timer ? "pause" : "play", 15)} ${timer ? "暂停" : "自动播放"}</button></div>
    <article aria-live="polite"><small>第 ${step + 1} 步 / ${lesson.steps.length}</small>
    <h2>${title}</h2><p>${explanation}</p>
    <div class="formula">${equation}</div></article>
    <details><summary>这一步，再讲细一点</summary><p>${lesson.why[step]}</p></details>
    <div class="actions"><button data-act="step" data-i="${step - 1}" ${step === 0 ? "disabled" : ""}>${icon("back")} 上一步</button>
    <button class="primary" data-act="${last ? "stage" : "step"}" data-i="${last ? 2 : step + 1}">${last ? "串起证明" : "下一步"} ${icon("arrow")}</button></div>`;
}

function stopPlay() {
  clearInterval(timer);
  timer = undefined;
  const play = $('[data-act="play"]');
  if (play) play.innerHTML = `${icon("play", 15)} 自动播放`;
}
function goStep(i) {
  step = i;
  if (step === lesson.steps.length - 1) stopPlay();
  prepareStep();
  draw();
  reasoning();
}
function proof() {
  return `<article>${guideTitle("把推理连成一条线")}
    ${lesson.proof.map((p, i) => `<div class="argument"><b>${pad(i + 1)}</b><div>${p}<div class="equation">${lesson.lines[i]}</div></div></div>`).join("")}
    </article><div class="guide"><h3>${icon("light")} 别跳过这个条件</h3><p>${lesson.boundary}</p>
      <h3>${icon("orbit")} 如果让 AI 来证</h3><p>${lesson.ai}</p>
      <div class="actions"><button data-act="stage" data-i="1">回看推理</button><button data-act="stage" data-i="3" class="primary">试一道题 ${icon("arrow")}</button></div></div>`;
}

function practice() {
  const end = problem === challenge.questions.length;
  const start = $("#start")?.value ?? 7;
  $("#page").innerHTML = `<div class="meta"><b>CHALLENGE</b><span>综合挑战</span></div>
    <h1>${challenge.title}</h1>
    <section class="workspace extra">
      <div class="example">${badge("odd")}<h2>找出 2 和 3 的倍数</h2>
        <div class="numbers"><div></div>×<div></div>×<div></div></div>
        <label>改变起点 n <input id="start" type="range" min="-10" max="18" value="${start}"></label>
        <p>${challenge.intro}</p></div>
      <div class="guide">
        ${
          end
            ? `${guideTitle("挑战完成")}<p>任取整数 n。连续三个整数中至少有一个偶数，所以乘积能被 2 整除。</p>
          <p>将 n 除以 3，若余 0、1、2，则依次是 n、n + 2、n + 1 能被 3 整除。因此乘积也能被 3 整除。</p>
          <p>因为 2 和 3 互素，所以 6 ∣ n(n + 1)(n + 2)。这也包括负整数和 0。</p>
          <div class="actions"><button data-act="again">再挑战</button><button class="primary" data-act="class">回到课堂 ${icon("arrow")}</button></div>`
            : `${guideTitle(`第 ${problem + 1} 题 / 3`)}<div id="quiz"></div>`
        }
      </div></section>`;
  if (!end) {
    question = challenge.questions[problem];
    quizBody();
  }
  sampleNumbers();
}
function sampleNumbers() {
  const n = Number($("#start").value);
  document.querySelectorAll(".numbers div").forEach((el, i) => {
    const k = n + i;
    el.innerHTML = `${k}<small>${k % 2 === 0 ? "2 的倍数<br>" : ""}${k % 3 === 0 ? "3 的倍数" : ""}</small>`;
  });
}

function science() {
  const l = lessons[frontier];
  $("#page").innerHTML = `<div class="meta"><b>FIELD NOTES</b><span>专题阅读</span></div>
    <h1>AI 写出了答案，<em>该信几分</em>？</h1>
    <section class="reading">
      <h2>从课堂到研究</h2><p>换一个领域，看看怎样检查模型给出的证明。</p>
      <div class="fields">${lessons.map((item, i) => `<button data-act="field" aria-pressed="${i === frontier}" data-i="${i}">${item.field}</button>`).join("")}</div>
      <div class="formula"><h3>${l.name} · 追问 AI</h3><p>${l.ai}</p>
      <button data-act="lesson" data-i="${frontier}">回到第 ${frontier + 1} 课 ${icon("arrow")}</button></div>
      <h2>三种证据，分别说明了什么？</h2>
      <p>选读公开论文与项目，不是实时榜单。读到“解出”时，先问：原题是什么？谁检查了答案？</p>
      ${[
        [
          "2023",
          "把每一步单独检查",
          "过程监督研究比较了按步骤和按最终答案训练的奖励模型。评分有助于筛选解答，但高分不等于逻辑证明。",
          "https://arxiv.org/abs/2305.20050",
        ],
        [
          "2024",
          "从竞赛题看系统分工",
          "AlphaProof 与 AlphaGeometry 2 合计解出当年 IMO 六题中的四题，达到银牌分数线。这是特定题集上的表现，不代表解决了研究级猜想。",
          "https://deepmind.google/discover/blog/ai-solves-imo-problems-at-silver-medal-level/",
        ],
        [
          "Lean",
          "形式化证明的边界",
          "内核检查的是给定前提能否推出形式化结论。还要核对原题的量词、定义域和假设，防止模型把问题改弱。",
          "https://lean-lang.org/theorem_proving_in_lean4/dependent_type_theory.html",
        ],
      ]
        .map(
          ([year, title, text, url]) =>
            `<div class="argument"><b>${year}</b><div><h3>${title}</h3><p>${text}</p><a href="${url}" target="_blank" rel="noopener">阅读来源 ${icon("link", 14)}</a></div></div>`,
        )
        .join("")}
    </section>`;
}

function notes(write) {
  stopPlay();
  if (view === "class" && course.stage === 1) reasoning();
  modal.innerHTML = `<div class="dialog-head"><h2>${write ? "课堂笔记" : "我的笔记"}</h2><button class="icon" aria-label="关闭" data-act="close">${icon("close")}</button></div>
    ${
      write
        ? `<h3>${lesson.name}</h3><textarea aria-label="笔记内容" maxlength="4000" placeholder="哪一步让你恍然大悟？试着用自己的话记下来。"></textarea>
      <div class="actions"><span id="note-status">仅保存在此浏览器</span><button class="primary" data-act="save">保存笔记</button></div>`
        : lessons
            .map(
              (l, i) =>
                `<button data-act="edit" data-i="${i}" class="note-row">${badge(l.id)}<span>${l.name}<small></small></span>${icon("pen")}</button>`,
            )
            .join("")
    }`;
  if (write) $("textarea").value = course.notes[course.index];
  else
    document
      .querySelectorAll(".note-row small")
      .forEach((el, i) => (el.textContent = course.notes[i] || "点击添加笔记"));
  if (!modal.open) modal.showModal();
}

document.addEventListener("input", (e) => {
  if (e.target.id === "start") return sampleNumbers();
  if (!e.target.matches(".knobs input")) return;
  stopPlay();
  values[Number(e.target.dataset.i)] = Number(e.target.value);
  if (lesson.id === "boxes") {
    selected = null;
    if (mode === -1) mode = 0;
    counts = distribute(values, mode);
  }
  draw();
});

document.addEventListener("keydown", (e) => {
  if (e.target.matches("[data-piece],[data-box]") && ["Enter", " "].includes(e.key)) {
    e.preventDefault();
    e.target.dispatchEvent(new MouseEvent("click", { bubbles: true }));
  }
});
document.addEventListener("click", (e) => {
  const box = e.target.closest("[data-box]");
  if (box) {
    stopPlay();
    const target = Number(box.dataset.box);
    if (selected == null) {
      if (!counts[target]) return;
      selected = target;
    } else {
      if (target !== selected) {
        counts[selected]--;
        counts[target]++;
        mode = -1;
      }
      selected = null;
    }
    draw();
    $(`[data-box="${target}"]`).focus({ preventScroll: true });
    return;
  }
  const piece = e.target.closest("[data-piece]");
  if (piece) {
    stopPlay();
    selected = selected === piece.dataset.piece ? null : piece.dataset.piece;
    draw();
    return;
  }
  if (e.target.closest("summary")) stopPlay();
  const button = e.target.closest("button[data-act]");
  if (!button || button.disabled) return;
  const { act, i } = button.dataset,
    n = Number(i);
  switch (act) {
    case "class":
    case "science":
    case "practice":
      navigate(act);
      break;
    case "lesson":
      navigate("class", n, 0);
      break;
    case "stage":
      if (n !== course.stage) navigate("class", course.index, n);
      break;
    case "menu":
      button.setAttribute("aria-expanded", button.getAttribute("aria-expanded") !== "true");
      break;
    case "reset":
      stopPlay();
      resetBoard();
      draw();
      break;
    case "mode":
      stopPlay();
      selected = null;
      mode = n;
      if (lesson.id === "boxes") counts = distribute(values, mode);
      draw();
      break;
    case "choose":
    case "hint":
    case "retry":
      if (act === "choose") pick = n;
      if (act === "hint") hints = (hints + 1) % (question.hints.length + 1);
      if (act === "retry") {
        pick = -1;
        hints = 0;
      }
      if (view === "class" && course.stage === 3 && pick === question.answer) {
        course.done[course.index] = true;
        save();
        path();
      }
      quizBody();
      $("#quiz .actions").scrollIntoView({ block: "nearest" });
      if (act === "choose") $(`[data-act="choose"][data-i="${n}"]`).focus({ preventScroll: true });
      else $("#quiz .actions button").focus({ preventScroll: true });
      break;
    case "finish":
      if (course.index === 5) navigate("practice");
      else navigate("class", course.index + 1, 0);
      break;
    case "step":
      stopPlay();
      goStep(n);
      break;
    case "play":
      if (timer) stopPlay();
      else {
        if (step === lesson.steps.length - 1) goStep(0);
        timer = setInterval(() => goStep(step + 1), 7500);
      }
      reasoning();
      break;
    case "expand":
      stopPlay();
      if (course.stage === 1) reasoning();
      modal.className = "zoom";
      modal.innerHTML = `<div class="dialog-head"><h2>${lesson.name}</h2><button class="icon" data-act="close" aria-label="关闭">${icon("close")}</button></div>`;
      modal.append($(".board"));
      button.hidden = true;
      modal.showModal();
      break;
    case "next-question":
    case "again":
      problem = act === "again" ? 0 : problem + 1;
      pick = -1;
      hints = 0;
      if (problem === 3) {
        course.challenge = true;
        save();
        path();
      }
      practice();
      break;
    case "field":
      frontier = n;
      science();
      break;
    case "theme":
      course.dark = !course.dark;
      theme();
      save();
      break;
    case "notes":
      notes(false);
      break;
    case "edit":
      navigate("class", n, n === course.index ? course.stage : 0);
      notes(true);
      break;
    case "write":
      notes(true);
      break;
    case "save":
      course.notes[course.index] = $("textarea").value.trim();
      if (save()) modal.close();
      else $("#note-status").textContent = "仅本次打开有效，请复制留存";
      break;
    case "close":
      modal.close();
      break;
  }
});
modal.addEventListener("close", () => {
  if (modal.classList.contains("zoom")) {
    $(".workspace").prepend($(".board"));
    $('[data-act="expand"]').hidden = false;
  }
  modal.className = "";
  modal.innerHTML = "";
});
document.addEventListener("visibilitychange", () => {
  if (timer && document.hidden) stopPlay();
});
$('[data-icon="notes"]').innerHTML = icon("notes", 19);
theme();
resetBoard();
if (course.stage === 1) prepareStep();
render();
