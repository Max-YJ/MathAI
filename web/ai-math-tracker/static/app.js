let STATE = {
  data: null,
  mode: 'all', // all | auto | curated
  org: 'all',
  query: '',
  activeTag: '',
};

const QUICK_TAGS = ['OpenAI', 'Anthropic', 'Lean 4', 'FrontierMath', '开放猜想', '论文预印本'];

function showToast(msg) {
  const el = document.getElementById('toast');
  el.textContent = msg;
  el.classList.add('show');
  clearTimeout(window._toastTimer);
  window._toastTimer = setTimeout(() => el.classList.remove('show'), 2800);
}

// Theme
const themeBtn = document.getElementById('btn-theme');
const savedTheme = localStorage.getItem('mathai_tracker_theme') || 'light';
document.documentElement.setAttribute('data-theme', savedTheme);
themeBtn.textContent = savedTheme === 'dark' ? '浅色' : '深色';
themeBtn.addEventListener('click', () => {
  const next = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
  document.documentElement.setAttribute('data-theme', next);
  localStorage.setItem('mathai_tracker_theme', next);
  themeBtn.textContent = next === 'dark' ? '浅色' : '深色';
  renderChart();
});

// View switching
window.switchView = function (view) {
  document.querySelectorAll('.nav-pill').forEach(b => b.classList.toggle('active', b.dataset.view === view));
  document.querySelectorAll('.view-panel').forEach(p => p.classList.toggle('active', p.id === 'view-' + view));
  if (view === 'benchmarks') renderChart();
};
document.querySelectorAll('.nav-pill').forEach(btn => {
  btn.addEventListener('click', () => window.switchView(btn.dataset.view));
});

function orgBadgeClass(org) {
  if (!org) return 'b-neutral';
  if (org.includes('OpenAI')) return 'b-openai';
  if (org.includes('Anthropic')) return 'b-anthropic';
  return 'b-neutral';
}

function statusBadgeClass(st) {
  if (st === '已独立形式化验证' || st === 'ok') return 'b-verified';
  if (st === '已验证') return 'b-openai';
  if (st === '部分验证/评审中') return 'b-warn';
  if (st === '待验证声明' || st === 'timeout' || st === 'unreachable') return 'b-danger';
  return 'b-neutral';
}

async function fetchFeed() {
  const res = await fetch('/api/data', { cache: 'no-store' });
  STATE.data = await res.json();
  renderAll();
}

async function triggerCollect() {
  const btns = [document.getElementById('btn-refresh'), document.getElementById('btn-refresh-side')];
  btns.forEach(b => { b.disabled = true; });
  document.getElementById('btn-refresh').textContent = '采集中...';
  try {
    const res = await fetch('/api/collect', { method: 'POST' });
    const json = await res.json();
    if (res.status === 409) {
      showToast(json.message || '已有采集任务运行中');
    } else {
      STATE.data = json;
      renderAll();
      showToast(`采集完成：新增 ${json.new_items_added || 0} 条，共 ${json.auto_items.length} 条自动动态`);
    }
  } catch (e) {
    showToast('采集请求失败，请检查服务状态');
  } finally {
    btns.forEach(b => { b.disabled = false; });
    document.getElementById('btn-refresh').textContent = '立即采集';
  }
}

document.getElementById('btn-refresh').addEventListener('click', triggerCollect);
document.getElementById('btn-refresh-side').addEventListener('click', triggerCollect);

// Server-side timeout-protected probe
window.probeUrl = async function (url, btnEl) {
  const orig = btnEl.textContent;
  btnEl.textContent = '探测中(5s)...';
  btnEl.disabled = true;
  try {
    const res = await fetch(`/api/probe?url=${encodeURIComponent(url)}&timeout=5`);
    const info = await res.json();
    if (info.status === 'ok') {
      showToast(`链接可达 (${info.http_code}, ${info.latency_ms}ms)，正在打开`);
      window.open(url, '_blank', 'noopener,noreferrer');
    } else {
      showToast(`页面受限或超时：${info.detail}（已中止避免卡死）`);
    }
  } catch {
    showToast('探测失败');
  } finally {
    btnEl.textContent = orig;
    btnEl.disabled = false;
  }
};

function renderAll() {
  const d = STATE.data;
  if (!d) return;

  // Hero stats (clean 3 metrics)
  const okSrc = (d.source_logs || []).filter(s => s.status === 'ok').length;
  document.getElementById('hero-stats').innerHTML = `
    <div class="stat-item"><span class="stat-num">${(d.auto_items || []).length}</span><span class="stat-lbl">自动采集动态</span></div>
    <div class="stat-item"><span class="stat-num">${(d.curated_milestones || []).length}</span><span class="stat-lbl">核心里程碑</span></div>
    <div class="stat-item"><span class="stat-num">${okSrc}/${(d.source_logs || []).length}</span><span class="stat-lbl">健康采集源</span></div>
  `;

  // Scheduler sidebar
  const sch = d.scheduler || {};
  document.getElementById('sched-details').innerHTML = `
    <div class="kv-row"><span class="kv-k">调度策略</span><span class="kv-v">${sch.schedule_desc || '每日 08:00'}</span></div>
    <div class="kv-row"><span class="kv-k">最近同步</span><span class="kv-v">${d.updated_at_cst || '-'}</span></div>
    <div class="kv-row"><span class="kv-k">下次运行</span><span class="kv-v">${sch.next_run_cst || '-'}</span></div>
    <div class="kv-row"><span class="kv-k">单源超时</span><span class="kv-v">${d.timeout_sec || 6} 秒保护</span></div>
  `;

  // Side mini bars
  document.getElementById('side-bars').innerHTML = `
    <div class="mini-bar">
      <div class="mini-bar-head"><span>FrontierMath T1–3 · Fable 5.2</span><strong>95.1%</strong></div>
      <div class="track"><div class="fill" style="width:95.1%;background:var(--anthropic);"></div></div>
    </div>
    <div class="mini-bar">
      <div class="mini-bar-head"><span>FrontierMath T1–3 · GPT-6.1 Sol</span><strong>93.7%</strong></div>
      <div class="track"><div class="fill" style="width:93.7%;background:var(--openai);"></div></div>
    </div>
    <div class="mini-bar">
      <div class="mini-bar-head"><span>FM Erdős 开放题 · GPT-6.2 Sol</span><strong>11.8%</strong></div>
      <div class="track"><div class="fill" style="width:78%;background:var(--openai);"></div></div>
    </div>
    <div class="mini-bar" style="margin-bottom:0;">
      <div class="mini-bar-head"><span>FM Erdős 开放题 · Fable 5.2</span><strong>2.9%</strong></div>
      <div class="track"><div class="fill" style="width:20%;background:var(--anthropic);"></div></div>
    </div>
  `;

  // Tag cloud
  document.getElementById('tag-cloud').innerHTML = QUICK_TAGS.map(t => `
    <button class="tag-chip ${STATE.activeTag === t ? 'active' : ''}" onclick="toggleTag('${t}')">${t}</button>
  `).join('');

  renderFeed();
  renderCompareAndConjectures();
  renderBenchmarksTable();
  renderSourceLogs();
}

window.toggleTag = function (tag) {
  STATE.activeTag = STATE.activeTag === tag ? '' : tag;
  document.getElementById('search-input').value = STATE.activeTag;
  STATE.query = STATE.activeTag.toLowerCase();
  renderAll();
};

function renderFeed() {
  const d = STATE.data;
  if (!d) return;

  const autoNormalized = (d.auto_items || []).map(x => ({
    kind: 'auto',
    id: x.id,
    date: x.date || '',
    org: x.org || '社区',
    title: x.title,
    summary: x.summary,
    extra: `来源：${x.source_name} · 分类：${x.category}`,
    status: x.category || '自动采集',
    url: x.url,
    tags: x.tags || [],
  }));

  const curatedNormalized = (d.curated_milestones || []).map(m => ({
    kind: 'curated',
    id: m.id,
    date: m.date,
    org: m.org,
    title: m.title,
    summary: m.summary,
    extra: `<strong>模型：</strong>${m.model}<br/><strong>量化指标：</strong>${m.metrics}<br/><strong>评议与局限：</strong>${m.caveats}`,
    status: m.status,
    url: '',
    tags: [m.org, m.lean.startsWith('是') ? 'Lean 4' : ''].filter(Boolean),
  }));

  let list = [];
  if (STATE.mode === 'auto') list = autoNormalized;
  else if (STATE.mode === 'curated') list = curatedNormalized;
  else list = [...autoNormalized, ...curatedNormalized];

  list = list.filter(item => {
    if (STATE.org === 'OpenAI' && !item.org.includes('OpenAI')) return false;
    if (STATE.org === 'Anthropic' && !item.org.includes('Anthropic')) return false;
    if (STATE.org === 'Other' && (item.org.includes('OpenAI') || item.org.includes('Anthropic'))) return false;
    if (STATE.query) {
      const hay = `${item.title} ${item.summary} ${item.extra} ${item.org} ${(item.tags || []).join(' ')}`.toLowerCase();
      if (!hay.includes(STATE.query)) return false;
    }
    return true;
  });

  list.sort((a, b) => (b.date || '').localeCompare(a.date || ''));

  const container = document.getElementById('feed-list');
  if (!list.length) {
    container.innerHTML = '<div class="feed-card" style="color:var(--text-muted);">未找到匹配的动态，请尝试清空搜索词或切换筛选条件。</div>';
    return;
  }

  container.innerHTML = list.map((item, idx) => `
    <article class="feed-card">
      <div class="card-meta">
        <div class="meta-left">
          <span class="badge ${orgBadgeClass(item.org)}">${item.org}</span>
          <span class="badge ${statusBadgeClass(item.status)}">${item.status}</span>
          ${item.kind === 'auto' ? '<span class="badge b-neutral">自动采集</span>' : ''}
        </div>
        <span class="date-text">${item.date}</span>
      </div>
      <div class="card-title">${item.title}</div>
      <div class="card-desc">${item.summary}</div>
      <div class="card-expand" id="exp-${idx}">${item.extra}</div>
      <div class="card-footer">
        <span>${(item.tags || []).slice(0, 3).map(t => '#' + t).join('  ')}</span>
        <div class="card-actions">
          <button class="link-btn" onclick="document.getElementById('exp-${idx}').classList.toggle('open')">展开详情</button>
          ${item.url ? `<button class="btn" style="padding:4px 10px;font-size:0.78rem;" onclick="probeUrl('${item.url.replace(/'/g, "\\'")}', this)">超时保护访问 ↗</button>` : ''}
        </div>
      </div>
    </article>
  `).join('');
}

// Filter listeners
document.querySelectorAll('#feed-mode-tabs .seg-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('#feed-mode-tabs .seg-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    STATE.mode = btn.dataset.mode;
    renderFeed();
  });
});
document.getElementById('search-input').addEventListener('input', e => {
  STATE.query = e.target.value.trim().toLowerCase();
  STATE.activeTag = '';
  renderFeed();
});
document.getElementById('org-select').addEventListener('change', e => {
  STATE.org = e.target.value;
  renderFeed();
});

function renderCompareAndConjectures() {
  const d = STATE.data;
  document.getElementById('compare-tbody').innerHTML = (d.comparison_matrix || []).map(r => `
    <tr>
      <td><strong>${r.dimension}</strong></td>
      <td>${r.openai}</td>
      <td>${r.anthropic}</td>
      <td style="color:var(--text-secondary);">${r.takeaway}</td>
    </tr>
  `).join('');

  document.getElementById('conjecture-tbody').innerHTML = (d.conjectures || []).map(c => `
    <tr>
      <td><strong>${c.problem}</strong><div style="font-size:0.78rem;color:var(--text-muted);">${c.age}</div></td>
      <td>${c.org}</td>
      <td style="white-space:nowrap;">${c.date}</td>
      <td><span class="badge ${statusBadgeClass(c.status)}">${c.status}</span></td>
      <td style="color:var(--text-secondary);">${c.notes}</td>
    </tr>
  `).join('');
}

function renderBenchmarksTable() {
  const d = STATE.data;
  document.getElementById('lb-tbody').innerHTML = (d.leaderboard_top || []).map(r => `
    <tr>
      <td><strong>${r.model}</strong></td>
      <td><span class="badge ${orgBadgeClass(r.org)}">${r.org}</span></td>
      <td><strong>${r.fm_t13 != null ? r.fm_t13.toFixed(1) + '%' : '-'}</strong></td>
      <td>${r.fm_t4 != null ? r.fm_t4.toFixed(1) + '%' : '-'}</td>
      <td><strong>${r.fm_erdos != null ? r.fm_erdos.toFixed(1) + '%' : '-'}</strong></td>
      <td>${r.date}</td>
    </tr>
  `).join('');
}

function renderChart() {
  const d = STATE.data;
  if (!d) return;
  const wrap = document.getElementById('chart-svg-wrap');
  const W = 900, H = 310, padL = 48, padR = 24, padT = 20, padB = 38;
  const toNum = ym => { const [y, m] = ym.split('-').map(Number); return y + (m - 1) / 12; };
  const minX = toNum('2024-06'), maxX = toNum('2026-12');
  const xs = dt => padL + ((toNum(dt) - minX) / (maxX - minX)) * (W - padL - padR);
  const ys = v => H - padB - (v / 100) * (H - padT - padB);

  const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
  const grid = isDark ? '#263043' : '#e7e5e4';
  const txt = isDark ? '#94a3b8' : '#78716c';
  const cO = isDark ? '#38bdf8' : '#0284c7';
  const cA = isDark ? '#fb923c' : '#c2410c';

  const pts = (d.fm_progression || []).filter(p => p.org === 'OpenAI' || p.org === 'Anthropic').sort((a, b) => a.date.localeCompare(b.date));
  const oPts = pts.filter(p => p.org === 'OpenAI');
  const aPts = pts.filter(p => p.org === 'Anthropic');
  const pathOf = arr => arr.map((p, i) => `${i ? 'L' : 'M'}${xs(p.date).toFixed(1)},${ys(p.score).toFixed(1)}`).join(' ');

  let svg = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;min-width:600px;height:auto;">`;
  [0, 25, 50, 75, 100].forEach(t => {
    const y = ys(t);
    svg += `<line x1="${padL}" y1="${y}" x2="${W - padR}" y2="${y}" stroke="${grid}" stroke-dasharray="3,3" />`;
    svg += `<text x="${padL - 8}" y="${y + 4}" text-anchor="end" font-size="11" fill="${txt}">${t}%</text>`;
  });
  ['2024-06', '2025-01', '2025-07', '2026-01', '2026-06', '2026-12'].forEach(t => {
    const x = xs(t);
    svg += `<text x="${x}" y="${H - padB + 18}" text-anchor="middle" font-size="11" fill="${txt}">${t}</text>`;
  });
  const xCut = xs('2026-06');
  svg += `<line x1="${xCut}" y1="${padT}" x2="${xCut}" y2="${H - padB}" stroke="#8b5cf6" stroke-dasharray="4,4" />`;
  svg += `<path d="${pathOf(oPts)}" fill="none" stroke="${cO}" stroke-width="2.5" />`;
  svg += `<path d="${pathOf(aPts)}" fill="none" stroke="${cA}" stroke-width="2.5" />`;
  pts.forEach(p => {
    const col = p.org === 'OpenAI' ? cO : cA;
    svg += `<circle cx="${xs(p.date)}" cy="${ys(p.score)}" r="4.5" fill="${col}" stroke="${isDark ? '#131824' : '#fff'}" stroke-width="1.5"><title>${p.model} (${p.date}): ${p.score}% [${p.ver}]</title></circle>`;
  });
  svg += `</svg>`;
  wrap.innerHTML = svg;
}

function renderSourceLogs() {
  const d = STATE.data;
  document.getElementById('source-log-tbody').innerHTML = (d.source_logs || []).map(s => `
    <tr>
      <td><strong>${s.source}</strong></td>
      <td><span class="badge ${statusBadgeClass(s.status)}">${s.status}</span></td>
      <td>${s.latency_ms} ms</td>
      <td>${s.count}</td>
      <td style="color:var(--text-secondary);">${s.detail}</td>
      <td><button class="btn" style="padding:4px 10px;font-size:0.78rem;" onclick="probeUrl('${s.url}', this)">探测 ↗</button></td>
    </tr>
  `).join('');
}

fetchFeed();
