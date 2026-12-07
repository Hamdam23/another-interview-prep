/* Interview Laps: the review page for the Chamkin Java question bank.
   The bank is static (bank/, built by scripts/build_bank.py). Answers live in a document database:
   meta/state, meta/imports, laps/{lap}/attempts/{qid}, srs/{qid}. Claude writes the attempts from chat;
   this page shows them, runs review sessions and keeps the review schedule.
   It runs as a claude.ai artifact, where window.claude is the artifact runtime, or on your own server,
   where runtime.js provides window.claude and sets window.LAPS_HOST. */
{
'use strict';

const HOST = window.LAPS_HOST || null;
const APP_URL = HOST ? HOST.origin + '/' : 'https://claude.ai/artifact/SReDCN2ChL25UA3LxxcobG';
const GH = 'https://github.com/Hamdam23/java-interview-questions-chamkin/blob/main/';
const LEVELS = [
  {cls: 'l0', name: 'not there yet', min: 0, range: '0–2'},
  {cls: 'l1', name: 'Junior', min: 3, range: '3–4'},
  {cls: 'l2', name: 'Junior+', min: 5, range: '5–6'},
  {cls: 'l3', name: 'Middle', min: 7, range: '7'},
  {cls: 'l4', name: 'Middle+', min: 8, range: '8'},
  {cls: 'l5', name: 'Senior', min: 9, range: '9–10'},
];
const WEAK = 4;
const RATINGS = [
  {key: 'again', label: 'Again', hint: 'didn’t know it'},
  {key: 'hard', label: 'Hard', hint: 'with gaps'},
  {key: 'good', label: 'Good', hint: 'knew it'},
  {key: 'easy', label: 'Easy', hint: 'knew it cold'},
];
const OFF = ['not_granted', 'sampling_disabled', 'not_declared', 'capability_disabled', 'capability_removed'];
const QID = /^\d{1,2}\.\d{1,3}$/;
const ATT_PATH = /^laps\/\d{1,3}\/attempts\/\d{1,2}\.\d{1,3}$/;
const RESTORE_PATH = /^(meta\/(state|imports)|srs\/\d{1,2}\.\d{1,3}|laps\/\d{1,3}\/attempts\/\d{1,2}\.\d{1,3})$/;
const MIC = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/></svg>';

const S = {
  chapters: [], qmap: new Map(), order: [],
  db: null, sample: null, dict: null, dl: null, user: null, canWrite: null,
  state: null, imports: null, srs: new Map(), laps: new Map(),
  lapSubs: new Map(), lapReady: new Set(), pending: new Set(['state', 'imports', 'srs']), slowTimer: 0, bannerKind: '',
  mapView: 'latest', qf: {filter: 'all', search: ''},
  setup: {deck: 'lap', lap: 0, ch: 'all', order: 'file', size: 'all'},
  rv: null, refOpen: new Set(), refBody: new Map(), refLoad: new Map(),
  importing: null, restore: null, sampleOff: false, dictOff: false, listening: false, dictCard: -1, route: null,
};

/* ---------- small helpers ---------- */
const $ = s => document.querySelector(s);
const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'})[c]);
const str = v => typeof v === 'string' ? v : '';
const num = v => typeof v === 'number' && Number.isFinite(v) ? v : null;
const arr = v => Array.isArray(v) ? v.filter(x => typeof x === 'string' && x.trim()) : [];
const obj = v => v && typeof v === 'object' && !Array.isArray(v) ? v : {};
const pad = n => String(n).padStart(2, '0');
const isoOf = d => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
const today = () => isoOf(new Date());
const addDays = (iso, n) => { const [y, m, d] = iso.split('-').map(Number); return isoOf(new Date(y, m - 1, d + n)); };
const dateOf = iso => { const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(str(iso)); return m ? new Date(+m[1], +m[2] - 1, +m[3]) : null; };
const fmtDate = iso => { const d = dateOf(iso); return d ? d.toLocaleDateString('en-GB', {day: 'numeric', month: 'short', year: 'numeric'}) : str(iso); };
const fmtShort = iso => { const d = dateOf(iso); return d ? d.toLocaleDateString('en-GB', {day: 'numeric', month: 'short'}) : str(iso); };
const fmtScore = s => Number.isInteger(s) ? String(s) : s.toFixed(1);
const levelOf = s => { let r = LEVELS[0]; for (const l of LEVELS) if (s >= l.min) r = l; return r; };
const hashOf = id => 'q-' + id.replace('.', '-');
const plural = (n, one, many) => `${n} ${n === 1 ? one : (many || one + 's')}`;
const mean = xs => xs.length ? xs.reduce((a, b) => a + b, 0) / xs.length : null;
const round1 = x => Math.round(x * 10) / 10;
const pause = ms => new Promise(r => setTimeout(r, ms));
const progress = (sel, text) => { const el = $(sel); if (el) el.textContent = text; };
const endStop = t => /[.?!]$/.test(t) ? t : t + '.';
const ivlLabel = d => d === 1 ? 'tomorrow' : d < 45 ? `${d} days` : `${Math.round(d / 30)} months`;

function chip(s, cls = '', pre = '') {
  s = num(s);
  if (s == null) return pre ? `<span class="sc${cls ? ' ' + cls : ''}" title="No score">${esc(pre)}&nbsp;–</span>` : '';
  const lv = levelOf(s);
  return `<span class="sc ${lv.cls}${cls ? ' ' + cls : ''}" title="${esc(fmtScore(s) + '/10 · ' + lv.name)}">${pre ? esc(pre) + '&nbsp;' : ''}${fmtScore(s)}</span>`;
}

/* ---------- markdown (everything escaped; only https links survive) ---------- */
const RE_FENCE = /^\s{0,3}(`{3,}|~{3,})(.*)$/;
const RE_LI = /^(\s*)([-*+]|\d{1,3}[.)])\s+(.*)$/;
const RE_H = /^\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$/;
const RE_HR = /^\s{0,3}([-*_])(\s*\1){2,}\s*$/;
const RE_TSEP = /^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$/;

function linkHref(url, ctx) {
  if (/^https:\/\//i.test(url)) return url;
  if (/^[a-z][a-z0-9+.-]*:/i.test(url) || url.startsWith('//')) return null;
  const file = ctx && ctx.file ? ctx.file : '';
  if (url.startsWith('#')) return file ? GH + file + url : null;
  const parts = file.split('/').slice(0, -1);
  for (const p of url.split('/')) { if (p === '..') parts.pop(); else if (p && p !== '.') parts.push(p); }
  return GH + parts.join('/');
}

function inline(text, ctx) {
  const keep = [];
  const hold = html => { keep.push(html); return '' + (keep.length - 1) + ''; };
  let t = str(text).replace(/(`+)([\s\S]*?[^`])\1(?!`)/g, (m0, ticks, code) => hold(`<code>${esc(/^ [\s\S]* $/.test(code) ? code.slice(1, -1) : code)}</code>`));
  t = t.replace(/\\([\\`*_{}[\]()#+\-.!<>|~])/g, (m0, c) => hold(esc(c)));
  let h = esc(t);
  h = h.replace(/\[([^\]\n]+)\]\(([^)\s]+)\)/g, (m0, label, url) => {
    const href = linkHref(url.replace(/&amp;/g, '&'), ctx);
    return href ? `<a href="${esc(href)}" target="_blank" rel="noopener noreferrer">${label}</a>` : label;
  });
  h = h.replace(/\*\*(?=\S)([\s\S]*?\S)\*\*/g, '<strong>$1</strong>');
  h = h.replace(/(^|[^*\w])\*(?=[^\s*])([^*\n]*?[^\s*])\*(?![*\w])/g, '$1<em>$2</em>');
  h = h.replace(/\n/g, '<br>');
  return h.replace(/(\d+)/g, (m0, k) => keep[+k]);
}

function cells(line) {
  const s = line.trim().replace(/^\|/, '').replace(/\|$/, '');
  const out = []; let cur = '', code = false;
  for (let k = 0; k < s.length; k++) {
    const ch = s[k];
    if (ch === '\\' && s[k + 1] === '|') { cur += '|'; k++; continue; }
    if (ch === '`') code = !code;
    if (ch === '|' && !code) { out.push(cur.trim()); cur = ''; continue; }
    cur += ch;
  }
  out.push(cur.trim());
  return out;
}

function isBlockStart(lines, i) {
  const l = lines[i];
  return RE_FENCE.test(l) || RE_H.test(l) || /^\s*>/.test(l) || /^:::details/.test(l) || RE_HR.test(l) || RE_LI.test(l) ||
    (/^\s*\|/.test(l) && RE_TSEP.test(lines[i + 1] || ''));
}

function mdList(lines, ctx) {
  const items = [];
  for (const l of lines) {
    const m = RE_LI.exec(l);
    if (m) items.push({ind: m[1].replace(/\t/g, '    ').length, ord: /\d/.test(m[2]), n: parseInt(m[2], 10) || 1, text: [m[3]], kids: []});
    else if (items.length) items[items.length - 1].text.push(l.trim());
  }
  const root = {kids: []}, stack = [{ind: -1, node: root}];
  for (const it of items) {
    while (stack.length > 1 && it.ind <= stack[stack.length - 1].ind) stack.pop();
    stack[stack.length - 1].node.kids.push(it);
    stack.push({ind: it.ind, node: it});
  }
  const emit = nodes => {
    let h = '';
    for (let k = 0; k < nodes.length;) {
      const ord = nodes[k].ord; let j = k;
      while (j < nodes.length && nodes[j].ord === ord) j++;
      const tag = ord ? 'ol' : 'ul', st = ord && nodes[k].n !== 1 ? ` start="${nodes[k].n}"` : '';
      h += `<${tag}${st}>` + nodes.slice(k, j).map(n => `<li>${inline(n.text.join('\n').replace(/\n{2,}/g, '\n').trim(), ctx)}${n.kids.length ? emit(n.kids) : ''}</li>`).join('') + `</${tag}>`;
      k = j;
    }
    return h;
  };
  return emit(root.kids);
}

function md(src, ctx) {
  const lines = str(src).replace(/\r\n?/g, '\n').split('\n');
  const out = [];
  let i = 0, m;
  while (i < lines.length) {
    const l = lines[i];
    if (!l.trim()) { i++; continue; }
    if ((m = RE_FENCE.exec(l))) {
      const mark = m[1][0], len = m[1].length, buf = [];
      i++;
      while (i < lines.length) {
        const c = /^\s{0,3}(`{3,}|~{3,})\s*$/.exec(lines[i]);
        if (c && c[1][0] === mark && c[1].length >= len) break;
        buf.push(lines[i]); i++;
      }
      i++;
      out.push(`<pre><code>${esc(buf.join('\n'))}</code></pre>`);
      continue;
    }
    if ((m = /^:::details\s*(.*)$/.exec(l))) {
      const buf = []; let depth = 1, fence = false;
      i++;
      while (i < lines.length) {
        const c = lines[i];
        if (RE_FENCE.test(c)) fence = !fence;
        if (!fence) {
          if (/^:::details/.test(c)) depth++;
          else if (/^:::\s*$/.test(c) && --depth === 0) break;
        }
        buf.push(c); i++;
      }
      i++;
      out.push(`<details class="spoil"><summary>${inline(m[1] || 'Details', ctx)}</summary>${md(buf.join('\n'), ctx)}</details>`);
      continue;
    }
    if ((m = RE_H.exec(l))) { const n = Math.min(6, m[1].length + 2); out.push(`<h${n}>${inline(m[2], ctx)}</h${n}>`); i++; continue; }
    if (RE_HR.test(l)) { out.push('<hr>'); i++; continue; }
    if (/^\s*>/.test(l)) {
      const buf = [];
      while (i < lines.length && /^\s*>/.test(lines[i])) { buf.push(lines[i].replace(/^\s*> ?/, '')); i++; }
      out.push(`<blockquote>${md(buf.join('\n'), ctx)}</blockquote>`);
      continue;
    }
    if (/^\s*\|/.test(l) && RE_TSEP.test(lines[i + 1] || '')) {
      const head = cells(l), rows = [];
      i += 2;
      while (i < lines.length && /^\s*\|/.test(lines[i])) { rows.push(cells(lines[i])); i++; }
      out.push(`<div class="scroll"><table><thead><tr>${head.map(c => `<th>${inline(c, ctx)}</th>`).join('')}</tr></thead><tbody>${rows.map(r => `<tr>${r.map(c => `<td>${inline(c, ctx)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`);
      continue;
    }
    if (RE_LI.test(l)) {
      const buf = [];
      while (i < lines.length) {
        const c = lines[i];
        if (!c.trim()) {
          let j = i + 1;
          while (j < lines.length && !lines[j].trim()) j++;
          if (j < lines.length && (RE_LI.test(lines[j]) || /^\s{2,}\S/.test(lines[j]))) { buf.push(''); i = j; continue; }
          break;
        }
        if (buf.length && !RE_LI.test(c) && !/^\s/.test(c) && isBlockStart(lines, i)) break;
        buf.push(c); i++;
      }
      out.push(mdList(buf, ctx));
      continue;
    }
    const buf = [l];
    i++;
    while (i < lines.length && lines[i].trim() && !isBlockStart(lines, i)) { buf.push(lines[i]); i++; }
    out.push(`<p>${inline(buf.join('\n'), ctx)}</p>`);
  }
  return out.join('');
}

function listHtml(title, items, cls = '', ctx) {
  items = arr(items);
  if (!items.length) return '';
  return `<h3>${esc(title)}</h3><ul${cls ? ` class="${cls}"` : ''}>${items.map(t => `<li>${md(t, ctx)}</li>`).join('')}</ul>`;
}

/* ---------- data model ---------- */
const curLap = () => { const l = num(obj(S.state).lap); return l && l >= 1 ? Math.floor(l) : 1; };
const curCh = () => { const c = num(obj(S.state).chapter); return c && S.chapters[c - 1] ? c : 1; };
const lapChapters = lap => obj(obj(obj(obj(S.state).laps)[lap]).chapters);
const chInfo = (lap, ch) => obj(lapChapters(lap)[ch]);
const validNext = v => QID.test(str(v)) && S.qmap.has(v) ? v : null;

function lapList() {
  const s = new Set(S.laps.keys());
  s.add(curLap());
  for (const k of Object.keys(obj(obj(S.state).laps))) if (/^\d{1,3}$/.test(k) && +k >= 1) s.add(+k);
  return [...s].sort((a, b) => a - b);
}
const att = (lap, id) => (S.laps.get(lap) && S.laps.get(lap).get(id)) || null;
const attemptsOf = id => lapList().map(lap => ({lap, a: att(lap, id)})).filter(x => x.a);
const latestOf = id => { const xs = attemptsOf(id); return xs[xs.length - 1] || null; };
const reviewsOf = a => Object.entries(obj(a && a.reviews)).filter(([, r]) => r && typeof r === 'object').sort(([x], [y]) => (x < y ? -1 : x > y ? 1 : 0));
const followUps = a => Object.entries(obj(a && a.followUps)).filter(([, f]) => f && typeof f === 'object' && str(f.text).trim())
  .sort(([x], [y]) => (parseInt(x.replace(/\D/g, ''), 10) || 0) - (parseInt(y.replace(/\D/g, ''), 10) || 0) || (x < y ? -1 : 1));
const openFU = a => followUps(a).filter(([, f]) => !f.done).length;
const srsOf = id => S.srs.get(id) || null;
const isDue = (id, t) => { const s = srsOf(id); return !!(s && typeof s.due === 'string' && s.due <= t); };
const answeredIds = () => S.order.filter(id => latestOf(id));

/* The score that says where you are now: the lap score, or a later re-ask score from that attempt's reviews. */
function known(id, lap) {
  const x = lap === 'latest' ? latestOf(id) : (att(lap, id) ? {lap, a: att(lap, id)} : null);
  if (!x) return null;
  let last = num(x.a.score), when = str(x.a.date), re = false;
  for (const [, r] of reviewsOf(x.a)) if (num(r.score) != null) { last = num(r.score); when = str(r.date); re = true; }
  return {lap: x.lap, a: x.a, score: num(x.a.score), last, when, re};
}
const isWeak = id => { const k = known(id, 'latest'); return !!k && k.last != null && k.last <= WEAK; };

function nextUp() {
  const lap = curLap(), ch = curCh(), info = chInfo(lap, ch), c = S.chapters[ch - 1];
  const status = str(info.status);
  let next = validNext(info.next);
  if (!next && status !== 'review' && status !== 'done') next = (c.questions.find(q => !att(lap, q.id)) || {}).id || null;
  return {lap, ch, c, status, next, note: str(info.note)};
}

function chatPrompt(lap, ch, status, next) {
  const c = S.chapters[ch - 1], where = APP_URL ? ` (Interview Laps: ${APP_URL})` : '';
  if (next) return `Continue my Java interview prep${where}: lap ${lap}, chapter ${ch} (${c.titleEn}), next question ${next}.`;
  if (status === 'review') return `Continue the end-of-chapter review${where}: lap ${lap}, chapter ${ch} (${c.titleEn}).`;
  const nc = S.chapters[ch];
  return nc ? `Start chapter ${nc.n} (${nc.titleEn}) on lap ${lap}${where}.` : `Start lap ${lap + 1}${where}.`;
}

function deckIds(st) {
  const t = today(), lap = st.lap || curLap();
  let ids;
  if (st.deck === 'lap') ids = S.order.filter(id => att(lap, id));
  else if (st.deck === 'weak') ids = S.order.filter(isWeak);
  else if (st.deck === 'fu') ids = S.order.filter(id => openFU((latestOf(id) || {}).a) > 0);
  else ids = S.order.filter(id => isDue(id, t) && latestOf(id));
  if (st.ch !== 'all') ids = ids.filter(id => S.qmap.get(id).ch === +st.ch);
  if (st.order === 'weak') { const sc = id => { const k = known(id, 'latest'); return k && k.last != null ? k.last : 99; }; ids.sort((a, b) => sc(a) - sc(b)); }
  else if (st.order === 'shuffle') for (let k = ids.length - 1; k > 0; k--) { const j = Math.floor(Math.random() * (k + 1)); [ids[k], ids[j]] = [ids[j], ids[k]]; }
  if (st.size !== 'all') ids = ids.slice(0, +st.size);
  return ids;
}
const deckLabel = st => ({lap: `Lap ${st.lap || curLap()} review`, weak: 'Weak answers', fu: 'Open follow-ups', due: 'Due today'})[st.deck] +
  (st.ch !== 'all' ? ` · chapter ${st.ch}` : '');

function schedule(p, r) {
  p = obj(p);
  let ease = num(p.ease) || 2.5, ivl = num(p.ivl) || 0, reps = num(p.reps) || 0, lapses = num(p.lapses) || 0;
  if (r === 'again') { ivl = 1; reps = 0; lapses += 1; ease = Math.max(1.3, ease - 0.2); }
  else if (r === 'hard') { ivl = Math.max(1, Math.round(ivl * 1.2)); ease = Math.max(1.3, ease - 0.15); reps += 1; }
  else if (r === 'good') { ivl = reps === 0 ? 2 : reps === 1 ? 5 : Math.max(ivl + 1, Math.round(ivl * ease)); reps += 1; }
  else { ivl = reps === 0 ? 4 : Math.max(ivl + 1, Math.round(ivl * ease * 1.3)); ease += 0.15; reps += 1; }
  ivl = Math.min(180, ivl);
  return {ease: Math.round(ease * 100) / 100, ivl, reps, lapses, due: addDays(today(), ivl)};
}

/* ---------- db ---------- */
const queues = new Map();
function write(path, fn) {
  const run = (queues.get(path) || Promise.resolve()).catch(() => {}).then(() => fn(S.db.doc(path)));
  queues.set(path, run);
  return run;
}
async function withRetry(fn) {
  try { return await fn(); }
  catch (e) {
    if (e && (e.code === 'resource_exhausted' || e.code === 'unavailable')) { await pause(2000 + Math.random() * 1000); return fn(); }
    throw e;
  }
}
function writeErr(e) {
  const c = e && e.code;
  if (c === 'invalid_argument' && !HOST) { if (S.canWrite !== true) S.canWrite = false; return 'This view can’t save changes. Only the page owner or an editor can.'; }
  if (c === 'quota_exceeded') return 'The database is full: ' + str(e.message);
  if (c === 'resource_exhausted') return 'Too many saves at once. Wait a moment and try again.';
  if (OFF.includes(c) || c === 'revoked') return 'Saving isn’t available in this view.';
  return 'Couldn’t save. Check the connection and try again.';
}
function dbErr(e) {
  const c = e && e.code;
  if (OFF.includes(c) || c === 'revoked') return 'Your saved answers aren’t available in this view.';
  if (c === 'resource_exhausted') return 'Too many requests to the database. Reopen the page in a minute.';
  return 'The connection to your saved answers stopped. Reopen the page to reconnect.';
}
function setBanner(msg, kind = 'slow') {
  const b = $('#banner');
  if (!msg) { if (S.bannerKind !== 'error') { b.hidden = true; b.textContent = ''; S.bannerKind = ''; } return; }
  if (S.bannerKind === 'error' && kind === 'slow') return;
  b.textContent = msg; b.hidden = false; S.bannerKind = kind;
}
function settle(key, snap) {
  if (snap.metadata && snap.metadata.fromCache) return;
  if (!S.pending.delete(key)) return;
  if (!S.pending.size) { clearTimeout(S.slowTimer); setBanner(''); }
}
const failed = key => e => { S.pending.delete(key); if (!S.pending.size) clearTimeout(S.slowTimer); setBanner(dbErr(e), 'error'); later(true); };

function noDb() {
  setBanner('Your saved answers aren’t available in this view. Open the page on claude.ai while signed in; the question bank still works here.', 'error');
  later(true);
}

async function connect(C) {
  let db = null;
  try { db = await C.use('db'); } catch (e) { db = null; }
  if (!db) return noDb();
  S.db = db;
  S.slowTimer = setTimeout(() => { if (S.pending.size) setBanner('Your saved answers can’t be reached yet. They’ll appear here when the connection comes back.'); }, 10000);
  db.doc('meta/state').onSnapshot(s => { S.state = s.exists ? s.data() : null; settle('state', s); subLaps(); later(); }, failed('state'));
  db.doc('meta/imports').onSnapshot(s => { S.imports = s.exists ? s.data() : null; settle('imports', s); later(); }, failed('imports'));
  db.collection('srs').limit(1000).onSnapshot(s => {
    const m = new Map();
    for (const d of s.docs) if (QID.test(d.id)) m.set(d.id, d.data());
    S.srs = m; settle('srs', s); later();
  }, failed('srs'));
  subLaps();
  later(true);
}

function subLaps() {
  if (!S.db) return;
  const want = new Set([1, curLap()]);
  for (const k of Object.keys(obj(obj(S.state).laps))) if (/^\d{1,3}$/.test(k) && +k >= 1) want.add(+k);
  for (const lap of want) {
    if (S.lapSubs.has(lap)) continue;
    const key = 'lap' + lap;
    S.pending.add(key);
    S.lapSubs.set(lap, S.db.collection(`laps/${lap}/attempts`).limit(1000).onSnapshot(s => {
      const m = new Map();
      for (const d of s.docs) if (QID.test(d.id)) m.set(d.id, d.data());
      S.laps.set(lap, m);
      if (!s.metadata.fromCache) S.lapReady.add(lap);
      settle(key, s); later();
    }, failed(key)));
  }
}

/* ---------- rendering ---------- */
let raf = 0, rafForce = false;
function later(force) {
  if (force) rafForce = true;
  if (!raf) raf = requestAnimationFrame(() => { raf = 0; const f = rafForce; rafForce = false; render(f ? 'caps' : 'data'); });
}

function route() {
  const h = location.hash.replace(/^#/, '');
  let m;
  if (h === 'questions') return {name: 'questions', ch: curCh(), key: 'questions'};
  if ((m = /^ch-(\d{1,2})$/.exec(h)) && S.chapters[+m[1] - 1]) return {name: 'questions', ch: +m[1], key: h};
  if ((m = /^q-(\d{1,2})-(\d{1,3})$/.exec(h)) && S.qmap.has(`${m[1]}.${m[2]}`)) return {name: 'q', qid: `${m[1]}.${m[2]}`, key: h};
  if (h === 'review' || h === 'data') return {name: h, key: h};
  return {name: 'today', key: 'today'};
}

function render(why = 'user') {
  if (!S.chapters.length) return;
  const r = route();
  const changed = !S.route || S.route.key !== r.key || why === 'route' || why === 'init' || why === 'reset';
  if (why === 'data' && !changed && r.name === 'review' && S.rv) return;
  if (why === 'data' && !changed && r.name === 'data' && (S.importing || (S.restore && S.restore.running))) return;
  const ae = document.activeElement, fid = ae && ae.id;
  let sel = null;
  try { if (fid && typeof ae.selectionStart === 'number') sel = [ae.selectionStart, ae.selectionEnd]; } catch (e) { sel = null; }
  let html;
  if (r.name === 'questions') html = vQuestions(r.ch);
  else if (r.name === 'q') html = vQuestion(r.qid);
  else if (r.name === 'review') html = !S.rv ? vSetup() : S.rv.i >= S.rv.ids.length ? vDone() : vCard();
  else if (r.name === 'data') html = vData();
  else html = vToday();
  $('#main').innerHTML = html;
  const sec = r.name === 'q' ? 'questions' : r.name;
  for (const a of document.querySelectorAll('[data-nav]')) { if (a.dataset.nav === sec) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); }
  $('#tip').hidden = true;
  if (changed) {
    S.route = r;
    window.scrollTo(0, 0);
    const h1 = $('#main h1');
    if (h1 && why === 'route') { h1.tabIndex = -1; h1.focus({preventScroll: true}); }
  } else if (fid) {
    const el = document.getElementById(fid);
    if (el) { el.focus({preventScroll: true}); if (sel && el.setSelectionRange) try { el.setSelectionRange(sel[0], sel[1]); } catch (e) { /* not a text field */ } }
  }
}

const promptBox = text => `<div class="prompt"><code>${esc(text)}</code><button class="btn ghost" type="button" data-act="copy" data-text="${esc(text)}">Copy</button></div>`;
const statusCls = s => ({done: 'done', review: 'review', paused: 'paused'})[s] || '';

/* Today */
function vToday() {
  const lap = curLap(), t = today(), m = S.laps.get(lap) || new Map();
  const got = S.order.filter(id => m.has(id));
  const scores = got.map(id => num(m.get(id).score)).filter(x => x != null);
  const avg = mean(scores);
  const answered = answeredIds();
  const weak = answered.filter(isWeak).length;
  const fu = answered.reduce((n, id) => n + openFU(latestOf(id).a), 0);
  const due = answered.filter(id => isDue(id, t)).length;
  const fresh = answered.filter(id => !srsOf(id)).length;
  const nx = nextUp();
  const loading = S.db && !S.lapReady.has(lap) && !m.size;
  const lede = [];
  if (nx.status === 'review') lede.push(`Chapter ${nx.ch} (${esc(nx.c.titleEn)}) is in its end-of-chapter review.`);
  else if (nx.next) lede.push(`Next in chat: <a href="#${hashOf(nx.next)}">${esc(nx.next)}</a>, ${esc(endStop(S.qmap.get(nx.next).en))}`);
  for (const [k, v] of Object.entries(lapChapters(lap))) {
    const info = obj(v), nxt = validNext(info.next);
    if (+k !== nx.ch && str(info.status) === 'paused' && S.chapters[+k - 1]) lede.push(`Chapter ${+k} is paused${nxt ? ` at <a href="#${hashOf(nxt)}">${esc(nxt)}</a>` : ''}.`);
  }
  if (!S.db) lede.push('Browse the bank here; your answers show up when the page runs in Claude.');
  return `<section class="band hero">
  <h1>${loading ? 'Loading your answers…' : `Lap ${lap}: ${got.length} of ${S.order.length} questions answered`}</h1>
  <p class="lede">${lede.join(' ') || (HOST ? 'Answer questions in Claude Code on your server; each answer lands here with its score and feedback.' : 'Answer questions in chat with Claude; each answer lands here with its score and feedback.')}</p>
  <div class="figs">
    <div class="fig"><b>${avg != null ? fmtScore(round1(avg)) : '–'}</b><span>average first score${avg != null ? ' · ' + esc(levelOf(avg).name) : ''}</span></div>
    <div class="fig"><b>${weak}</b><span>weak answers, scored ${WEAK} or lower</span></div>
    <div class="fig"><b>${fu}</b><span>open follow-ups</span></div>
    <div class="fig"><b>${due}</b><span>due for review today${fresh ? ` · ${fresh} never reviewed` : ''}</span></div>
  </div>
  <div class="hero-grid">
    <div>
      <div class="maphead"><h2>Every question, coloured by your latest score</h2>${mapSeg()}</div>
      <div class="map">${mapRows(nx)}</div>
      <p class="legend">${LEVELS.map(l => `<span><i class="${l.cls}"></i>${esc(l.name)} ${l.range}</span>`).join('')}<span><i></i>not asked</span><span><i class="ring"></i>next in chat</span></p>
    </div>
    <aside class="side">${importCard()}${chatCard(nx)}${reviewCard(lap)}${levelsCard(lap, scores)}</aside>
  </div>
</section>
<section class="band"><h2>Chapters, lap ${lap}</h2><div class="scroll">${ledger(lap)}</div></section>`;
}

function mapSeg() {
  const laps = lapList();
  if (laps.length < 2) return '';
  const opts = [['latest', 'Latest'], ...laps.map(l => [String(l), 'Lap ' + l])];
  return `<div class="seg" role="group" aria-label="Map shows">${opts.map(([v, l]) => `<button type="button" data-act="mapview" data-v="${v}" aria-pressed="${S.mapView === v}">${l}</button>`).join('')}</div>`;
}

function tipText(q, k) {
  let s = `${q.id} · ${q.en}`;
  if (!k) return s + ' · not asked yet';
  s += k.score != null ? ` · lap ${k.lap}: ${fmtScore(k.score)}/10` : ` · lap ${k.lap}: no score`;
  if (k.re) s += `, re-ask ${fmtShort(k.when)}: ${fmtScore(k.last)}/10`;
  return s + (k.last != null ? ` (${levelOf(k.last).name})` : '');
}

function mapRows(nx) {
  const view = S.mapView === 'latest' ? 'latest' : +S.mapView;
  return S.chapters.map(c => {
    let n = 0;
    const cellsHtml = c.questions.map(q => {
      const k = known(q.id, view);
      if (k) n++;
      const cls = k ? (k.last != null ? levelOf(k.last).cls : 'na') : '';
      const tip = tipText(q, k);
      return `<a class="cell ${cls}${nx.next === q.id ? ' cur' : ''}" href="#${hashOf(q.id)}" data-tip aria-label="${esc(tip)}"></a>`;
    }).join('');
    return `<div class="mrow"><a class="mlab" href="#ch-${c.n}"><b>${c.n}</b>${esc(c.titleEn)}<span>${n}/${c.count}</span></a><div class="cells">${cellsHtml}</div></div>`;
  }).join('');
}

function importBtn() {
  if (S.importing) return `<p class="muted" id="impprog">Importing… ${S.importing.done} of ${S.importing.total}</p>`;
  if (S.canWrite === false) return '<p class="small muted">Only the page owner can import.</p>';
  return `<button class="btn" type="button" data-act="import"${S.lapReady.has(1) ? '' : ' disabled'}>Import Notion history</button>`;
}

function importCard() {
  if (!S.db || !S.lapReady.has(1) || obj(S.imports).notion) return '';
  return `<div class="card"><h3>Bring in your Notion history</h3><p>Your lap 1 answers from Notion, with their follow-ups and reviews, ship with this page. Import them once; nothing already here is overwritten.</p>${importBtn()}</div>`;
}

function chatCard(nx) {
  const paused = [];
  for (const [k, v] of Object.entries(lapChapters(nx.lap))) {
    const ch = +k, info = obj(v);
    if (ch !== nx.ch && str(info.status) === 'paused' && S.chapters[ch - 1]) paused.push({ch, next: validNext(info.next)});
  }
  const what = nx.next ? `Next: <a href="#${hashOf(nx.next)}">${esc(nx.next)} ${esc(S.qmap.get(nx.next).en)}</a>`
    : nx.status === 'review' ? `Chapter ${nx.ch}: end-of-chapter review` : `Chapter ${nx.ch} is done`;
  return `<div class="card"><h3>Continue in chat</h3>
    <p class="nq">${what}</p>
    <p class="small muted">Lap ${nx.lap} · chapter ${nx.ch}, ${esc(nx.c.titleEn)}${nx.status ? ' · ' + esc(nx.status) : ''}</p>
    ${promptBox(chatPrompt(nx.lap, nx.ch, nx.status, nx.next))}
    ${paused.map(p => `<p class="small">Chapter ${p.ch} is paused${p.next ? ` at <a href="#${hashOf(p.next)}">${esc(p.next)}</a>` : ''}.</p>${promptBox(chatPrompt(nx.lap, p.ch, 'paused', p.next))}`).join('')}
    <p class="small muted">${HOST ? 'Paste it into Claude Code on your server, started in the repository folder.' : 'Paste it into a chat with Claude.'} Claude asks, grades your answer and saves it here.</p></div>`;
}

function reviewCard(lap) {
  const decks = [['lap', `Lap ${lap} review`], ['weak', 'Weak answers'], ['fu', 'Open follow-ups'], ['due', 'Due today']];
  return `<div class="card"><h3>Review</h3><div class="deckbtns">${decks.map(([k, l]) => {
    const n = deckIds({deck: k, lap, ch: 'all', order: 'file', size: 'all'}).length;
    return `<button class="btn ghost" type="button" data-act="deck" data-deck="${k}"${n ? '' : ' disabled'}><span>${l}</span><b>${n}</b></button>`;
  }).join('')}</div></div>`;
}

function levelsCard(lap, scores) {
  if (!scores.length) return '';
  const counts = LEVELS.map(l => scores.filter(s => levelOf(s) === l).length), max = Math.max(...counts);
  return `<div class="card"><h3>First answers by level, lap ${lap}</h3><div class="bars">${LEVELS.map((l, i) =>
    `<div class="barrow"><span>${esc(l.name)}</span><span class="track"><i class="${l.cls}" style="width:${max ? Math.round(counts[i] / max * 100) : 0}%"></i></span><b>${counts[i]}</b></div>`).join('')}</div></div>`;
}

function ledger(lap) {
  const rows = S.chapters.map(c => {
    const got = c.questions.filter(q => att(lap, q.id));
    const avg = mean(got.map(q => num(att(lap, q.id).score)).filter(x => x != null));
    const weak = got.filter(q => { const k = known(q.id, lap); return k.last != null && k.last <= WEAK; }).length;
    const fu = got.reduce((n, q) => n + openFU(att(lap, q.id)), 0);
    const info = chInfo(lap, c.n);
    let status = str(info.status);
    if (!status && got.length) status = got.length === c.count ? 'done' : 'in progress';
    const next = validNext(info.next);
    return `<tr><td class="num" data-l="Chapter">${c.n}</td><td data-l="Title"><a href="#ch-${c.n}">${esc(c.titleEn)}</a></td>` +
      `<td data-l="Status">${status ? `<span class="status ${statusCls(status)}">${esc(status)}</span>` : '<span class="muted">not started</span>'}</td>` +
      `<td class="num" data-l="Answered">${got.length} / ${c.count}</td><td class="num" data-l="Average">${avg != null ? chip(round1(avg)) : ''}</td>` +
      `<td class="num" data-l="Weak">${weak || ''}</td><td class="num" data-l="Follow-ups">${fu || ''}</td>` +
      `<td data-l="Next">${next ? `<a href="#${hashOf(next)}">${esc(next)}</a>` : ''}</td></tr>`;
  }).join('');
  return `<table class="stack"><thead><tr><th class="num">#</th><th>Chapter</th><th>Status</th><th class="num">Answered</th><th class="num">Average</th><th class="num">Weak</th><th class="num">Open follow-ups</th><th>Next</th></tr></thead><tbody>${rows}</tbody></table>`;
}

/* Questions */
const FILTERS = [
  ['all', 'All', () => true],
  ['new', 'Not asked', id => !latestOf(id)],
  ['done', 'Answered', id => !!latestOf(id)],
  ['weak', 'Weak', isWeak],
  ['fu', 'Open follow-ups', id => openFU((latestOf(id) || {}).a) > 0],
  ['rev', 'Reviewed', id => !!srsOf(id) || reviewsOf((latestOf(id) || {}).a).length > 0],
];

function pool(chN) {
  const term = S.qf.search.trim().toLowerCase();
  if (!term) return S.chapters[chN - 1].questions.map(q => q.id);
  return S.order.filter(id => { const q = S.qmap.get(id); return id.startsWith(term) || q.en.toLowerCase().includes(term) || q.ru.toLowerCase().includes(term); });
}

function filterButtons(chN) {
  const ids = pool(chN);
  return FILTERS.map(([k, l, f]) => `<button type="button" data-act="filter" data-f="${k}" aria-pressed="${S.qf.filter === k}">${l} ${ids.filter(f).length}</button>`).join('');
}

function qrow(id) {
  const q = S.qmap.get(id), xs = attemptsOf(id), L = xs[xs.length - 1];
  const k = L ? known(id, L.lap) : null, fu = openFU(L && L.a), s = srsOf(id);
  const meta = xs.map(x => chip(x.a.score, '', 'L' + x.lap)).join('') +
    (k && k.re ? `<span class="tag" title="Latest re-ask score">re-ask ${esc(fmtScore(k.last))}</span>` : '') +
    (fu ? `<span class="tag">${plural(fu, 'follow-up')}</span>` : '') +
    (s && typeof s.due === 'string' ? `<span class="tag">${s.due <= today() ? 'review due' : 'next ' + esc(fmtShort(s.due))}</span>` : '');
  return `<a class="qrow" href="#${hashOf(id)}"><span class="qid">${esc(id)}</span><span><span class="qt">${esc(q.en)}</span><br><span class="ru">${esc(q.ru)}</span></span><span class="qmeta">${meta || 'not asked'}</span></a>`;
}

function qlist(chN) {
  const term = S.qf.search.trim();
  const f = (FILTERS.find(x => x[0] === S.qf.filter) || FILTERS[0])[2];
  const ids = pool(chN).filter(f);
  if (!ids.length) return `<p class="empty">${term ? 'No questions match.' : 'No questions in this filter.'}</p>`;
  let html = term ? `<p class="small muted">${plural(ids.length, 'question')} across all chapters</p>` : '', group = null;
  for (const id of ids) {
    const q = S.qmap.get(id), c = S.chapters[q.ch - 1];
    const g = term ? `${c.n}. ${c.titleEn}` : ((c.sections[q.s] || {}).en || '');
    if (g !== group) { html += `<h2 class="qsec">${esc(g)}</h2>`; group = g; }
    html += qrow(id);
  }
  return html;
}

function vQuestions(chN) {
  const c = S.chapters[chN - 1], lap = curLap();
  const got = c.questions.filter(q => att(lap, q.id)).length;
  const avg = mean(c.questions.map(q => num((att(lap, q.id) || {}).score)).filter(x => x != null));
  return `<section class="band qv">
  <nav class="chlist" aria-label="Chapters">${S.chapters.map(x => `<a href="#ch-${x.n}"${x.n === chN ? ' aria-current="true"' : ''}><span>${x.n}</span><span>${esc(x.titleEn)}</span><span>${x.questions.filter(q => latestOf(q.id)).length}/${x.count}</span></a>`).join('')}</nav>
  <div>
    <div class="chsel"><label class="lbl" for="chsel">Chapter</label><select id="chsel">${S.chapters.map(x => `<option value="${x.n}"${x.n === chN ? ' selected' : ''}>${x.n}. ${esc(x.titleEn)}</option>`).join('')}</select></div>
    <h1>${c.n}. ${esc(c.titleEn)}</h1>
    <p class="ru">${esc(c.titleRu)} · <a href="${esc(GH + c.file)}" target="_blank" rel="noopener noreferrer">${esc(c.file)}</a></p>
    <p class="muted">Lap ${lap}: ${got} of ${c.count} answered${avg != null ? `, average ${fmtScore(round1(avg))} (${esc(levelOf(avg).name)})` : ''}.</p>
    <div class="filters">
      <input type="search" id="qsearch" placeholder="Search all ${S.order.length} questions: English, Russian or number" value="${esc(S.qf.search)}" aria-label="Search questions" autocomplete="off">
      <div class="seg" role="group" aria-label="Filter" id="qfilters">${filterButtons(chN)}</div>
    </div>
    <div id="qlist">${qlist(chN)}</div>
  </div>
</section>`;
}

/* One question */
function refInner(id) {
  const body = S.refBody.get(id);
  if (!body) return '<p class="muted">Loading…</p>';
  const c = S.chapters[S.qmap.get(id).ch - 1];
  const src = str(body.source);
  return md(body.bodyRu, {file: c.file}) + (/^https:\/\//.test(src) ? `<p class="small"><a href="${esc(src)}" target="_blank" rel="noopener noreferrer">Open on GitHub</a></p>` : '');
}
const refDetails = id => `<details class="ref" data-ref="${esc(id)}"${S.refOpen.has(id) ? ' open' : ''}><summary>Reference answer from the bank (Russian)</summary><div class="refbody">${refInner(id)}</div></details>`;

/* Question bodies come one chapter file at a time (bank/chNN.json) and stay cached. */
function loadRef(id) {
  if (S.refBody.has(id)) return Promise.resolve(S.refBody.get(id));
  const ch = S.qmap.get(id).ch;
  if (!S.refLoad.has(ch)) {
    S.refLoad.set(ch, fetch(`bank/ch${pad(ch)}.json`).then(r => { if (!r.ok) throw new Error(String(r.status)); return r.json(); })
      .then(doc => { for (const [k, b] of Object.entries(obj(doc.questions))) if (S.qmap.has(k)) S.refBody.set(k, b); return doc; },
        e => { S.refLoad.delete(ch); throw e; }));
  }
  return S.refLoad.get(ch).then(() => { if (!S.refBody.has(id)) throw new Error('missing'); return S.refBody.get(id); });
}

function reviewLi(r) {
  const rt = RATINGS.find(x => x.key === r.rating);
  const more = str(r.answer).trim() || arr(r.wrong).length || arr(r.missing).length || str(r.better).trim();
  return `<li><span class="date">${esc(fmtDate(r.date))}</span>${chip(r.score)}${rt ? ` <span class="tag">${rt.label}</span>` : ''} ${inline(r.text)}` +
    (more ? `<details><summary>Details</summary>${str(r.answer).trim() ? `<h3>Answer</h3><blockquote class="ans">${md(r.answer)}</blockquote>` : ''}${listHtml('Wrong', r.wrong, 'wrong')}${listHtml('Missing', r.missing, 'missing')}${str(r.better).trim() ? `<h3>A stronger answer</h3>${md(r.better)}` : ''}</details>` : '') + '</li>';
}

function attemptHtml(x, id) {
  const a = x.a, s = num(a.score), lv = s != null ? levelOf(s).name : str(a.level);
  const path = `laps/${x.lap}/attempts/${id}`, fus = followUps(a), revs = reviewsOf(a);
  const can = S.db && S.canWrite !== false;
  const src = str(a.source);
  return `<article class="att">
  <header><h2>Lap ${x.lap}</h2>${chip(s, 'big')}<span class="date">${esc(fmtDate(a.date))}${lv ? ' · ' + esc(lv) : ''}${src && src !== 'chat' ? ' · from ' + esc(src) : ''}</span></header>
  ${a.summary ? `<p class="sum">${inline(a.summary)}</p>` : ''}
  ${str(a.answer).trim() ? `<h3>My answer</h3><blockquote class="ans">${md(a.answer)}</blockquote>` : ''}
  ${a.answerNote ? `<p class="note">${inline(a.answerNote)}</p>` : ''}
  ${listHtml('What was wrong', a.wrong, 'wrong')}${listHtml('What was missing', a.missing, 'missing')}${listHtml('Repo answer', a.repo)}${listHtml('Senior extra', a.senior)}
  ${str(a.compare).trim() ? `<h3>Compared with earlier laps</h3>${md(a.compare)}` : ''}
  ${fus.length ? `<h3>Follow-ups</h3><div class="fus">${fus.map(([k, f]) => `<label class="fu${f.done ? ' done' : ''}"><input type="checkbox" data-fu="${esc(k)}" data-path="${esc(path)}"${f.done ? ' checked' : ''}${can ? '' : ' disabled'}><span>${inline(f.text)}${f.done && f.doneAt ? ` <span class="small muted">· done ${esc(fmtShort(f.doneAt))}</span>` : ''}</span></label>`).join('')}</div>` : ''}
  ${revs.length ? `<h3>Reviews</h3><ul class="revs">${revs.map(([, r]) => reviewLi(r)).join('')}</ul>` : ''}
</article>`;
}

function srsLine(s, t) {
  const r = RATINGS.find(x => x.key === s.lastRating);
  return (typeof s.due === 'string' ? (s.due <= t ? 'Review due' : 'Next review ' + fmtShort(s.due)) : 'Reviewed') + (r ? ` · last rated ${r.label}` : '');
}

function vQuestion(id) {
  const q = S.qmap.get(id), c = S.chapters[q.ch - 1], sec = c.sections[q.s];
  const xs = attemptsOf(id), L = xs[xs.length - 1], lap = curLap(), s = srsOf(id);
  const prev = c.questions[q.i - 1], next = c.questions[q.i + 1];
  const where = APP_URL ? ` (Interview Laps: ${APP_URL})` : '';
  const prompt = L ? `Re-ask question ${id} (${q.en}) as a review on lap ${lap} and save it with my answer${where}.`
    : `Ask me question ${id} (${q.en}) now, on lap ${lap}${where}.`;
  return `<section class="band">
  <p class="crumbs"><a href="#ch-${c.n}">${c.n}. ${esc(c.titleEn)}</a>${sec ? ' · ' + esc(sec.en) : ''}</p>
  <h1><span class="qid">${esc(id)}</span>${esc(q.en)}</h1>
  <p class="ru">${esc(q.ru)}</p>
  <div class="scoreline">${xs.map(x => `<span class="lap">Lap ${x.lap} ${chip(x.a.score, 'big') || '<span class="sc big">–</span>'}</span>`).join('')}${s ? `<span class="tag">${esc(srsLine(s, today()))}</span>` : ''}</div>
  <div class="btns">${L ? `<button class="btn" type="button" data-act="practice" data-q="${esc(id)}">Practice now</button>` : ''}<button class="btn ghost" type="button" data-act="copy" data-text="${esc(prompt)}">${L ? 'Copy re-ask prompt' : 'Copy ask prompt'}</button></div>
  ${L && str(L.a.question).trim() ? `<div class="qtext">${md(L.a.question)}</div>` : L ? '' : '<p class="muted">Not asked yet. Claude asks it in chat when the lap gets here, or now if you paste the prompt above.</p>'}
  ${xs.slice().reverse().map(x => attemptHtml(x, id)).join('')}
  ${refDetails(id)}
  <nav class="pn" aria-label="Neighbouring questions">${prev ? `<a class="btn ghost" href="#${hashOf(prev.id)}">← ${esc(prev.id)}</a>` : '<span></span>'}${next ? `<a class="btn ghost" href="#${hashOf(next.id)}">${esc(next.id)} →</a>` : '<span></span>'}</nav>
</section>`;
}

/* Review */
function vSetup() {
  const st = S.setup;
  if (!st.lap) st.lap = curLap();
  const laps = lapList(), base = {...st, order: 'file', size: 'all'};
  const n = deckIds(base).length, shown = st.size === 'all' ? n : Math.min(n, +st.size);
  const decks = [['lap', `Lap ${st.lap}`, 'every answer this lap'], ['weak', 'Weak', `latest score ${WEAK} or lower`], ['fu', 'Follow-ups', 'open follow-up questions'], ['due', 'Due', 'scheduled for today or earlier']];
  const chs = S.chapters.filter(c => c.questions.some(q => latestOf(q.id)));
  const sel = (id, label, opts, cur) => `<div><label class="lbl" for="${id}">${label}</label><select id="${id}">${opts.map(([v, l]) => `<option value="${v}"${String(cur) === String(v) ? ' selected' : ''}>${esc(l)}</option>`).join('')}</select></div>`;
  return `<section class="band">
  <h1>Review session</h1>
  <p class="lede">Answer each question again, out loud or typed. Then show the saved answer, or let Claude grade yours, and rate how well you knew it. The rating decides when it comes back.</p>
  <div class="setup" role="group" aria-label="Deck">${decks.map(([k, t, d]) => `<button type="button" class="deck" data-act="setdeck" data-deck="${k}" aria-pressed="${st.deck === k}"><b>${deckIds({...base, deck: k}).length}</b><span><strong>${esc(t)}</strong> · ${esc(d)}</span></button>`).join('')}</div>
  <div class="opts">
    ${laps.length > 1 ? sel('rv-lap', 'Lap', laps.map(l => [l, 'Lap ' + l]), st.lap) : ''}
    ${sel('rv-ch', 'Chapter', [['all', 'All chapters'], ...chs.map(c => [c.n, `${c.n}. ${c.titleEn}`])], st.ch)}
    ${sel('rv-order', 'Order', [['file', 'File order'], ['weak', 'Weakest first'], ['shuffle', 'Shuffled']], st.order)}
    ${sel('rv-size', 'Questions', [['all', 'All'], ['10', '10'], ['20', '20'], ['30', '30']], st.size)}
  </div>
  <div class="btns"><button class="btn" type="button" data-act="start"${shown ? '' : ' disabled'}>Start · ${plural(shown, 'question')}</button></div>
  ${S.db ? '' : '<p class="muted">Sessions need your saved answers, which aren’t available in this view.</p>'}
  <h2>How the rating works</h2>
  <ul class="how"><li><b>Again</b>: back tomorrow, and once more at the end of this session.</li><li><b>Hard</b>: back a little later than last time.</li><li><b>Good</b>: in 2 days, then 5, then the gap keeps growing.</li><li><b>Easy</b>: in 4 days, then much later.</li></ul>
  <p class="small muted">${S.sample && !S.sampleOff ? (HOST ? 'Grading runs the Claude Code on your server and counts toward its Claude usage. ' : 'Grading with Claude uses your own Claude usage; the first time, Claude asks you to allow it. ') : ''}Typed answers, grades and ratings are saved with the question’s latest lap answer, so Claude sees them in chat too.</p>
</section>`;
}

function revealHtml(id, L, c) {
  const rv = S.rv, g = rv.grade, prev = srsOf(id);
  const a = L ? L.a : {}, fus = followUps(a).filter(([, f]) => !f.done);
  return `<div class="reveal">
  ${g ? `<div class="grade"><div class="scoreline">${chip(g.score, 'big')}<b>${esc(g.level)}</b><span class="small muted">Claude’s grade of this answer</span></div>${g.verdict ? `<p>${inline(g.verdict)}</p>` : ''}${listHtml('Wrong', g.wrong, 'wrong')}${listHtml('Missing', g.missing, 'missing')}${g.better ? `<h3>A stronger answer</h3>${md(g.better)}` : ''}</div>` : ''}
  ${L ? `<h2>Lap ${L.lap} answer, ${esc(fmtDate(a.date))} ${chip(a.score)}</h2>${a.summary ? `<p>${inline(a.summary)}</p>` : ''}` : '<p class="muted">No saved answer for this question yet.</p>'}
  ${listHtml('Repo answer', a.repo)}${listHtml('What you missed', a.missing, 'missing')}${listHtml('What was wrong', a.wrong, 'wrong')}${listHtml('Senior extra', a.senior)}
  ${fus.length ? `<h3>Open follow-ups</h3><ul>${fus.map(([, f]) => `<li>${inline(f.text)}</li>`).join('')}</ul>` : ''}
  <h3>How well did you know it?</h3>
  <div class="rate">${RATINGS.map((r, i) => `<button type="button" class="btn ${r.key}" data-act="rate" data-r="${r.key}"${rv.saving ? ' disabled' : ''}><span>${r.label} <kbd>${i + 1}</kbd></span><small>${r.hint} · ${ivlLabel(schedule(prev, r.key).ivl)}</small></button>`).join('')}</div>
  ${L && str(a.answer).trim() ? `<details><summary>Your lap ${L.lap} answer</summary><blockquote class="ans">${md(a.answer)}</blockquote></details>` : ''}
  ${refDetails(id, c)}
</div>`;
}

function vCard() {
  const rv = S.rv, id = rv.ids[rv.i], q = S.qmap.get(id), c = S.chapters[q.ch - 1];
  const L = latestOf(id), a = L ? L.a : {};
  const canGrade = S.sample && !S.sampleOff, canDict = S.dict && !S.dictOff;
  const pct = Math.round(rv.i / rv.ids.length * 100);
  return `<section class="band rcard">
  <div class="rvbar"><span>${rv.i + 1} of ${rv.ids.length}</span><span class="bar"><i style="width:${pct}%"></i></span><button class="btn ghost" type="button" data-act="end">End session</button></div>
  <p class="crumbs">${esc(rv.label)} · <a href="#ch-${c.n}">${c.n}. ${esc(c.titleEn)}</a></p>
  <h1><span class="qid">${esc(id)}</span>${esc(q.en)}</h1>
  <p class="ru">${esc(q.ru)}</p>
  ${str(a.question).trim() ? `<div class="qtext">${md(a.question)}</div>` : ''}
  <label class="lbl" for="ans">Your answer (optional)</label>
  <textarea id="ans" placeholder="${canDict ? 'Type it, or press Dictate and say it' : 'Type it'}"${rv.grading ? ' readonly' : ''}>${esc(rv.answer)}</textarea>
  <p id="partial" class="partial" aria-live="polite"></p>
  <div class="btns">
    ${canDict ? `<button class="btn ghost" type="button" id="dict" data-act="dict" aria-pressed="${S.listening}">${MIC}<span id="dictlbl">${S.listening ? 'Stop dictation' : 'Dictate'}</span></button>` : ''}
    ${canGrade ? (rv.grading ? '<button class="btn ghost" type="button" data-act="stopgrade">Stop grading</button>' : `<button class="btn ghost" type="button" data-act="grade"${rv.saving ? ' disabled' : ''}>Grade with Claude</button>`) : ''}
    ${rv.revealed ? '' : '<button class="btn" type="button" data-act="reveal">Show answer <kbd>Space</kbd></button>'}
  </div>
  ${rv.grading ? '<p class="muted" role="status">Claude is checking your answer against the reference. This can take up to a minute.</p>' : ''}
  ${rv.gradeErr ? `<p class="note" role="alert">${esc(rv.gradeErr)}</p>` : ''}
  ${rv.revealed ? revealHtml(id, L, c) : ''}
</section>`;
}

function vDone() {
  const rv = S.rv, res = rv.results;
  const by = Object.fromEntries(RATINGS.map(r => [r.key, res.filter(x => x.r === r.key).length]));
  const graded = res.filter(x => x.score != null);
  const again = [...new Set(res.filter(x => x.r === 'again').map(x => x.qid))];
  return `<section class="band">
  <h1>${res.length ? `Session done: ${plural(res.length, 'answer')} reviewed` : 'Session ended'}</h1>
  ${graded.length ? `<p class="lede">Claude graded ${graded.length}, average ${fmtScore(round1(mean(graded.map(x => x.score))))}.</p>` : ''}
  <div class="done-sum">${RATINGS.map(r => `<div class="fig"><b>${by[r.key]}</b><span>${r.label}</span></div>`).join('')}</div>
  <div class="btns">${again.length ? `<button class="btn" type="button" data-act="again">Go over the ${plural(again.length, 'Again card')} once more</button>` : ''}<button class="btn ghost" type="button" data-act="newsession">New session</button><a class="btn ghost" href="#today">Back to Today</a></div>
  ${res.length ? `<div class="scroll"><table class="stack"><thead><tr><th>Question</th><th>Rating</th><th class="num">Claude</th><th>Next review</th></tr></thead><tbody>${res.map(x =>
    `<tr><td data-l="Question"><a href="#${hashOf(x.qid)}"><span class="qid">${esc(x.qid)}</span>${esc(S.qmap.get(x.qid).en)}</a></td><td data-l="Rating">${RATINGS.find(r => r.key === x.r).label}</td><td class="num" data-l="Claude">${chip(x.score)}</td><td data-l="Next review">${esc(fmtDate(x.due))}</td></tr>`).join('')}</tbody></table></div>` : ''}
</section>`;
}

/* Data */
function protocolText() {
  if (HOST) return serverProtocol();
  const lines = ['Interview Laps: Java interview prep on Sergey Chamkin’s question bank.'];
  if (APP_URL) lines.push(`Page: ${APP_URL}`);
  lines.push(
    'Keep all progress in that page’s database with the artifact db tools (db_get, db_list, db_query, db_write).',
    '',
    '1. Read meta/state: lap, chapter, and laps[lap].chapters[chapter]: status, and next, the next question id (like "1.39"). Status "review" means step 6.',
    '2. Ask that question in English, one at a time, and wait for my answer.',
    '3. Grade it 0-10 against the bank answer (page file bank/ch<NN>.json, questions[<id>].bodyRu, in Russian): 0-2 not there yet, 3-4 Junior, 5-6 Junior+, 7 Middle, 8 Middle+, 9-10 Senior. Say what was wrong and what was missing.',
    '4. Write laps/<lap>/attempts/<id>: qid, chapter, lap, date (YYYY-MM-DD), title, question, answer (my words, verbatim), score, level, summary, wrong[], missing[], repo[], senior[], followUps {f1: {text, done: false}}, reviews {}, source "chat". From lap 2 on, add compare: what changed since the earlier laps.',
    '5. Set meta/state.laps[lap].chapters[chapter].next to the next id in file order (bank/index.json), and updatedAt.',
    '6. After the chapter’s last question, set its status to "review", next to null and reviewStartedAt to today. The review re-asks, in file order, the answers with mistakes (wrong[] not empty) or open follow-ups, skipping any re-asked since reviewStartedAt. Then put a short chapter summary in note, set status "done", and ask me which chapter is next: a paused one or the next in order.',
    'Answers to follow-ups and re-asks go into that attempt’s reviews as r<YYYYMMDD>n<NN>: {date, text, score?, source "chat"}; a follow-up I answered gets done: true and doneAt. A write to an existing document needs ifVersion from a fresh read.');
  return lines.join('\n');
}

function serverProtocol() {
  return [
    'Interview Laps: Java interview prep on Sergey Chamkin’s question bank.',
    `Page: ${APP_URL}`,
    'Run Claude Code in the repository folder on the server. Keep all progress in the page’s database with ./laps (./laps help lists the commands).',
    '',
    '1. ./laps status shows the lap, the chapter, and each chapter’s status and next question id (like "1.39"). Status "review" means step 6.',
    '2. Ask that question in English, one at a time, and wait for my answer.',
    '3. Grade it 0-10 against the bank answer (./laps bank <id>: bodyRu, in Russian): 0-2 not there yet, 3-4 Junior, 5-6 Junior+, 7 Middle, 8 Middle+, 9-10 Senior. Say what was wrong and what was missing.',
    '4. Write laps/<lap>/attempts/<id> with ./laps write: qid, chapter, lap, date (./laps today), title, question, answer (my words, verbatim), score, level, summary, wrong[], missing[], repo[], senior[], followUps {f1: {text, done: false}}, reviews {}, source "chat". From lap 2 on, add compare: what changed since the earlier laps.',
    '5. In the same write, update meta/state with ifVersion from ./laps get meta/state: set laps[lap].chapters[chapter].next to the bank entry’s nextId, and updatedAt (./laps now).',
    '6. After the chapter’s last question, set its status to "review", next to null and reviewStartedAt to today. ./laps chapter <n> lists, in file order, the answers with mistakes (wrong) or open follow-ups to re-ask, and which were already re-asked since reviewStartedAt. Then put a short chapter summary in note, set status "done", and ask me which chapter is next: a paused one or the next in order.',
    'Answers to follow-ups and re-asks go into that attempt’s reviews as r<YYYYMMDD>n<NN>: {date, text, answer, score?, level?, source "chat"}; a follow-up I answered gets done: true and doneAt. ./laps write refuses an op on an existing document without ifVersion from a fresh read.',
  ].join('\n');
}

function restoreHtml() {
  if (!S.db) return '<p class="muted">Needs the database.</p>';
  const r = S.restore;
  if (!r) return `<p>Load a backup made on this page. Records that already exist are kept unless you choose to overwrite them.</p><label class="lbl" for="restorefile">Backup file</label><input type="file" id="restorefile" accept=".json,application/json">`;
  return `<p>${esc(r.name)}: ${plural(r.docs.length, 'record')}${r.bad ? `, ${r.bad} ignored` : ''}.</p>
    <label class="fu"><input type="checkbox" id="restore-ow"${r.overwrite ? ' checked' : ''}${r.running ? ' disabled' : ''}><span>Overwrite records that already exist</span></label>
    <div class="btns"><button class="btn" type="button" data-act="restore"${r.running || !r.docs.length ? ' disabled' : ''}>Restore</button>${r.running ? '' : '<button class="btn ghost" type="button" data-act="restore-cancel">Cancel</button>'}</div>
    ${r.running ? `<p class="muted" id="resprog">${r.done} of ${r.docs.length}</p>` : ''}`;
}

function vData() {
  const laps = lapList().map(l => [l, (S.laps.get(l) || new Map()).size]);
  const total = (S.state ? 1 : 0) + (S.imports ? 1 : 0) + S.srs.size + laps.reduce((n, [, c]) => n + c, 0);
  const imp = obj(obj(S.imports).notion);
  return `<section class="band">
  <h1>Your data</h1>
  <p class="lede">${S.db ? `${plural(total, 'record')} in ${HOST ? 'your server’s database' : 'this page’s private database'}. Claude writes your answers here from chat; this page adds review results.` : 'The database isn’t available in this view.'}</p>
  <div class="cards3">
    <div class="card"><h3>Notion history</h3>${str(imp.at) ? `<p>Imported ${esc(fmtDate(imp.at))}: ${plural(num(imp.attempts) || 0, 'answer')} written${num(imp.skipped) ? `, ${imp.skipped} already here` : ''}.</p>` : '<p>Your lap 1 answers from Notion ship with this page. Importing adds the ones that aren’t here yet and never overwrites.</p>'}
      ${S.db ? (S.importing ? importBtn() : str(imp.at) ? `<button class="btn ghost" type="button" data-act="import"${S.lapReady.has(1) && S.canWrite !== false ? '' : ' disabled'}>Import again (adds missing only)</button>` : importBtn()) : ''}</div>
    <div class="card"><h3>Backup</h3><p>Every answer, review and schedule entry as one JSON file.</p>${S.dl ? '<button class="btn" type="button" data-act="backup">Download backup</button>' : ''}<button class="btn ghost" type="button" data-act="copyjson"${S.db ? '' : ' disabled'}>Copy as JSON</button></div>
    <div class="card"><h3>Restore</h3>${restoreHtml()}</div>
  </div>
  <h2>Records</h2>
  <table><tbody>${laps.map(([l, n]) => `<tr><td>Lap ${l} answers</td><td class="num">${n}</td></tr>`).join('')}<tr><td>Review schedule entries</td><td class="num">${S.srs.size}</td></tr><tr><td>Progress pointer (meta/state)</td><td class="num">${S.state ? 'set' : 'not set'}</td></tr></tbody></table>
  <h2>How the chat connection works</h2>
  <ol class="how">
    <li>${HOST ? 'In Claude Code on your server, in the repository folder, ask to continue the interview.' : 'In a chat with Claude, ask to continue the interview.'} Claude reads the progress pointer here, asks the next question and grades your answer.</li>
    <li>Claude saves the answer as one record per lap: your exact words, the score, what was wrong or missing, the repo answer, senior extras and follow-ups.</li>
    <li>On lap 2 the same question gets a second record beside the first, with a note on what changed, so every answer you ever gave stays.</li>
    <li>After a lap, run a review session here. What you type, Claude’s grade and your rating are added to that question’s latest record.</li>
  </ol>
  <h3>Instructions for a new chat</h3>
  <p>${HOST ? 'Claude Code reads these from CLAUDE.md when it runs in the repository folder on your server. For a session started anywhere else, paste them in first.' : 'Claude Code sessions in the another-interview-prep repository read these from CLAUDE.md. For any other chat, paste them in first.'}</p>
  <pre class="proto"><code>${esc(protocolText())}</code></pre>
  <div class="btns"><button class="btn ghost" type="button" data-act="copy" data-text="${esc(protocolText())}">Copy instructions</button></div>
  ${HOST ? '<h2>This browser</h2><form class="btns" method="post" action="/logout"><button class="btn ghost" type="submit">Sign out</button></form>' : ''}
</section>`;
}

/* ---------- actions ---------- */
let toastT = 0;
function toast(msg) {
  const el = $('#toast');
  el.textContent = msg;
  el.classList.add('show');
  clearTimeout(toastT);
  toastT = setTimeout(() => el.classList.remove('show'), 3600);
}

function copyText(text) {
  const fallback = () => {
    const ta = document.createElement('textarea');
    ta.value = text; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.top = '0'; ta.style.opacity = '0';
    document.body.appendChild(ta); ta.select();
    let ok = false;
    try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
    ta.remove();
    toast(ok ? 'Copied.' : 'Copying isn’t allowed here; select the text instead.');
  };
  try { navigator.clipboard.writeText(text).then(() => toast('Copied.'), fallback); } catch (e) { fallback(); }
}

const go = h => { if (location.hash === '#' + h) render('route'); else location.hash = h; };

function startSession(ids, label) {
  ids = ids.filter(id => S.qmap.has(id));
  if (!ids.length) { toast('No questions in this deck.'); return; }
  dictStop();
  S.rv = {ids, label, i: 0, revealed: false, answer: '', grade: null, grading: null, gradeErr: '', saving: false, results: [], requeued: new Set(), keys: new Set()};
  go('review');
}

function reveal() {
  const rv = S.rv;
  if (!rv || rv.revealed || rv.i >= rv.ids.length) return;
  rv.revealed = true;
  render();
  showReveal();
}
function showReveal() { const el = $('.reveal'); if (el) el.scrollIntoView({block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'}); }

function endSession() {
  const rv = S.rv;
  if (!rv) return;
  if (rv.grading) rv.grading.abort();
  dictStop();
  if (!rv.results.length) S.rv = null;
  else rv.ids = rv.ids.slice(0, rv.i);
  render('reset');
}

function reviewKey(a, t) {
  const d = t.replace(/-/g, '');
  let n = 0;
  for (const k of Object.keys(obj(a.reviews))) { const m = /^r(\d{8})n(\d+)$/.exec(k); if (m && m[1] === d) n = Math.max(n, +m[2]); }
  return `r${d}n${pad(n + 1)}`;
}
const bumpKey = k => k.replace(/n(\d+)$/, (m0, n) => 'n' + pad(+n + 1));

function reviewText(r, g, typed) {
  const rl = RATINGS.find(x => x.key === r).label;
  if (g) return `App review: Claude graded ${g.score}/10 (${g.level}). ${g.verdict} Self-rating: ${rl}.`.replace(/\s+/g, ' ').trim();
  return `App review: ${typed ? 'typed an answer' : 'answered'}, self-rated ${rl}.`;
}

async function rate(r) {
  const rv = S.rv;
  if (!rv || rv.saving || !rv.revealed || rv.i >= rv.ids.length || !RATINGS.some(x => x.key === r)) return;
  const id = rv.ids[rv.i], t = today(), prev = srsOf(id), sch = schedule(prev, r);
  rv.saving = true;
  render();
  try {
    if (S.db) {
      const hist = (Array.isArray(obj(prev).history) ? prev.history : []).slice(-29);
      const h = {d: t, r};
      if (rv.grade) h.s = rv.grade.score;
      const doc = {qid: id, ...sch, last: t, lastRating: r, history: [...hist, h], updatedAt: new Date().toISOString()};
      await withRetry(() => write('srs/' + id, ref => ref.set(doc)));
      const typed = rv.answer.trim(), L = latestOf(id);
      if (L && (typed || rv.grade)) {
        let key = reviewKey(L.a, t);
        while (rv.keys.has(key) || obj(L.a.reviews)[key]) key = bumpKey(key);
        rv.keys.add(key);
        const e = {date: t, source: 'app', rating: r, text: reviewText(r, rv.grade, typed)};
        if (typed) e.answer = typed.slice(0, 20000);
        if (rv.grade) {
          e.score = rv.grade.score; e.level = rv.grade.level;
          if (rv.grade.wrong.length) e.wrong = rv.grade.wrong;
          if (rv.grade.missing.length) e.missing = rv.grade.missing;
          if (rv.grade.better) e.better = rv.grade.better;
        }
        await withRetry(() => write(`laps/${L.lap}/attempts/${id}`, ref => ref.update({reviews: {[key]: e}})));
      }
    }
    rv.results.push({qid: id, r, score: rv.grade ? rv.grade.score : null, due: sch.due});
    if (r === 'again' && !rv.requeued.has(id)) { rv.requeued.add(id); rv.ids.push(id); }
    rv.i++; rv.revealed = false; rv.answer = ''; rv.grade = null; rv.gradeErr = '';
    dictStop();
  } catch (e) {
    toast(writeErr(e));
  }
  rv.saving = false;
  render('reset');
}

function cleanGrade(res) {
  const r = obj(res);
  let s = Number(r.score);
  if (!Number.isFinite(s)) throw {code: 'invalid_json'};
  s = Math.max(0, Math.min(10, Math.round(s)));
  return {score: s, level: levelOf(s).name, verdict: str(r.verdict).slice(0, 800), wrong: arr(r.wrong).slice(0, 8).map(x => x.slice(0, 500)),
    missing: arr(r.missing).slice(0, 8).map(x => x.slice(0, 500)), better: str(r.better).slice(0, 4000)};
}

async function gradePrompt(id, typed) {
  const q = S.qmap.get(id), L = latestOf(id), a = L ? L.a : {};
  let ref = '';
  try { ref = str((await loadRef(id)).bodyRu); } catch (e) { ref = ''; }
  if (ref.length > 9000) ref = ref.slice(0, 9000) + '\n[…cut]';
  const p = [
    'You are a senior Java interviewer grading one answer from a developer preparing for Java backend interviews.',
    'The answer was often spoken and voice-typed: ignore grammar and transcription slips, grade the content. Be strict and specific.',
    'Rubric (score → level): 0–2 not there yet; 3–4 Junior; 5–6 Junior+; 7 Middle; 8 Middle+; 9–10 Senior.',
    '',
    `Question ${id}: ${str(a.question).trim() || q.en}`,
    `Bank title (Russian): ${q.ru}`,
  ];
  if (arr(a.repo).length) p.push('', 'Key points a strong answer covers:', ...arr(a.repo).map(x => '- ' + x));
  if (ref) p.push('', 'Reference answer from the question bank (Russian; treat it as the source of truth):', ref);
  if (num(a.score) != null) p.push('', `The earlier answer on lap ${L.lap} scored ${a.score}/10.`);
  p.push('', 'The answer to grade:', '"""', typed.slice(0, 12000), '"""', '',
    'Reply with only this JSON object, in English:',
    '{"score": <integer 0-10>, "verdict": "<one or two sentences>", "wrong": ["<each factual mistake>"], "missing": ["<each important point left out>"], "better": "<a strong answer in 3 to 6 sentences>"}');
  return p.join('\n');
}

async function grade() {
  const rv = S.rv;
  if (!rv || !S.sample || S.sampleOff || rv.grading || rv.i >= rv.ids.length) return;
  const id = rv.ids[rv.i], typed = rv.answer.trim();
  if (typed.length < 3) { toast('Type or dictate an answer first.'); return; }
  dictStop();
  const ctl = new AbortController();
  rv.grading = ctl; rv.gradeErr = '';
  render();
  try {
    const prompt = await gradePrompt(id, typed);
    const res = await S.sample.json(prompt, {signal: ctl.signal, modelTier: 'default'});
    if (S.rv === rv && rv.ids[rv.i] === id) { rv.grade = cleanGrade(res); rv.revealed = true; rv.justGraded = true; }
  } catch (e) {
    const c = e && e.code;
    if (c === 'cancelled') { /* stopped by the viewer */ }
    else if (OFF.includes(c)) { S.sampleOff = true; toast('Grading with Claude isn’t available here. Rate yourself instead.'); }
    else if (c === 'rate_limited') rv.gradeErr = e.reason === 'usage_limit' ? 'You’ve reached your Claude usage limit. Rate yourself for now.' : 'Claude is busy. Try again in a minute, or rate yourself.';
    else if (c === 'invalid_json') rv.gradeErr = 'Claude’s reply couldn’t be read as a grade. Try again.';
    else if (c === 'session_expired') rv.gradeErr = HOST ? 'Claude Code on the server isn’t signed in. Run claude there to sign in, or rate yourself.' : 'Sign in to Claude again to grade.';
    else if (c === 'prompt_too_large') rv.gradeErr = 'That answer is too long to grade here.';
    else rv.gradeErr = 'Grading didn’t finish. Try again, or rate yourself.';
  }
  if (rv.grading === ctl) rv.grading = null;
  render();
  if (rv.justGraded) { rv.justGraded = false; showReveal(); }
}

function setupDict(d) {
  try {
    d.onPartial(({text}) => progress('#partial', str(text)));
    d.onFinal(({text}) => {
      progress('#partial', '');
      const t = str(text).trim(), rv = S.rv;
      if (!t || !rv || rv.i !== S.dictCard) return;
      rv.answer += (rv.answer && !/\s$/.test(rv.answer) ? ' ' : '') + t;
      const ta = $('#ans');
      if (ta) { ta.value = rv.answer; ta.scrollTop = ta.scrollHeight; }
    });
    d.onState(({state}) => {
      S.listening = state === 'listening';
      const b = $('#dict');
      if (b) { b.setAttribute('aria-pressed', String(S.listening)); progress('#dictlbl', S.listening ? 'Stop dictation' : 'Dictate'); }
      if (!S.listening) progress('#partial', '');
    });
    S.dict = d;
  } catch (e) { S.dict = null; }
}

function toggleDict() {
  const d = S.dict;
  if (!d) return;
  if (S.listening) { Promise.resolve(d.stop()).catch(() => {}); return; }
  S.dictCard = S.rv ? S.rv.i : -1;
  let p;
  try { p = d.start(); } catch (e) { p = Promise.reject(e); }
  Promise.resolve(p).catch(e => {
    const c = e && e.code;
    if (c === 'not_granted') { S.dictOff = true; render(); toast('Dictation is off for this page; typing still works.'); }
    else if (c !== 'dismissed') toast('Dictation couldn’t start.');
  });
}
function dictStop() { if (S.dict && S.listening) Promise.resolve(S.dict.stop()).catch(() => {}); }

async function toggleFU(t) {
  const path = t.dataset.path, key = t.dataset.fu, done = t.checked;
  if (!S.db || !ATT_PATH.test(path) || !key) return;
  t.disabled = true;
  try { await write(path, ref => ref.update({followUps: {[key]: {done, doneAt: done ? today() : null}}})); }
  catch (e) { t.checked = !done; toast(writeErr(e)); }
  t.disabled = false;
}

async function importNotion() {
  if (S.importing || !S.db) return;
  if (!S.lapReady.has(1)) { toast('Still loading your answers. Try again in a moment.'); return; }
  S.importing = {done: 0, total: 0, written: 0, skipped: 0};
  render();
  const imp = S.importing;
  try {
    const res = await fetch('seed/notion-lap1.json');
    if (!res.ok) throw new Error('seed');
    const seed = await res.json();
    if (!seed || seed.format !== 'interview-laps/1' || !Array.isArray(seed.attempts)) throw new Error('seed');
    const todo = seed.attempts.filter(a => a && QID.test(str(a.qid)) && S.qmap.has(a.qid) && num(a.lap) >= 1);
    imp.total = todo.length;
    for (const a of todo) {
      const lap = Math.floor(a.lap), path = `laps/${lap}/attempts/${a.qid}`;
      const exists = S.lapReady.has(lap) ? !!att(lap, a.qid) : (await S.db.doc(path).get()).exists;
      if (exists) imp.skipped++;
      else { await withRetry(() => write(path, ref => ref.set(a))); imp.written++; await pause(80); }
      imp.done++;
      progress('#impprog', `Importing… ${imp.done} of ${imp.total}`);
    }
    const mark = {at: new Date().toISOString(), source: str(seed.source), attempts: imp.written, skipped: imp.skipped, chapterNotes: obj(seed.chapters)};
    await withRetry(() => write('meta/imports', ref => ref.set({...obj(S.imports), notion: mark})));
    toast(imp.written ? `Imported ${plural(imp.written, 'answer')}.` : 'Everything was already here.');
  } catch (e) {
    toast(e && e.code ? writeErr(e) : 'The Notion history couldn’t be read. Reload and try again.');
  }
  S.importing = null;
  render();
}

function buildBackup() {
  const docs = {};
  if (S.state) docs['meta/state'] = S.state;
  if (S.imports) docs['meta/imports'] = S.imports;
  for (const [lap, m] of [...S.laps].sort((x, y) => x[0] - y[0])) for (const [id, d] of m) docs[`laps/${lap}/attempts/${id}`] = d;
  for (const [id, d] of S.srs) docs['srs/' + id] = d;
  return {format: 'interview-laps-backup/1', exportedAt: new Date().toISOString(), docs};
}

function backup() {
  if (!S.dl) return;
  const data = JSON.stringify(buildBackup(), null, 1);
  S.dl.save({filename: `interview-laps-backup-${today()}.json`, data}).then(() => toast('Backup saved.'), e => {
    const c = e && e.code;
    if (c === 'declined') return;
    toast(c === 'rate_limited' ? 'A save is already waiting for your answer.' : 'This view can’t save files. Use Copy as JSON instead.');
  });
}

function readRestore(file) {
  file.text().then(text => {
    let j;
    try { j = JSON.parse(text); } catch (e) { throw new Error('That file isn’t JSON.'); }
    if (!j || j.format !== 'interview-laps-backup/1' || !j.docs || typeof j.docs !== 'object') throw new Error('That isn’t an Interview Laps backup.');
    const all = Object.entries(j.docs);
    const docs = all.filter(([p, d]) => RESTORE_PATH.test(p) && d && typeof d === 'object' && !Array.isArray(d));
    S.restore = {name: file.name, docs, bad: all.length - docs.length, overwrite: false, running: false, done: 0};
    render();
  }).catch(e => toast(e && e.message ? e.message : 'That file couldn’t be read.'));
}

function localHas(path) {
  let m;
  if (path === 'meta/state') return !!S.state;
  if (path === 'meta/imports') return !!S.imports;
  if ((m = /^srs\/(.+)$/.exec(path))) return S.srs.has(m[1]);
  if ((m = /^laps\/(\d+)\/attempts\/(.+)$/.exec(path))) return S.lapReady.has(+m[1]) ? !!att(+m[1], m[2]) : null;
  return null;
}

async function runRestore() {
  const r = S.restore;
  if (!r || r.running || !S.db) return;
  r.running = true; r.done = 0;
  let written = 0, kept = 0;
  render();
  try {
    for (const [path, data] of r.docs) {
      let exists = false;
      if (!r.overwrite) { exists = localHas(path); if (exists === null) exists = (await S.db.doc(path).get()).exists; }
      if (exists) kept++;
      else { await withRetry(() => write(path, ref => ref.set(data))); written++; await pause(80); }
      r.done++;
      progress('#resprog', `${r.done} of ${r.docs.length}`);
    }
    toast(`Restored ${plural(written, 'record')}${kept ? `; kept ${kept} that were already here` : ''}.`);
    S.restore = null;
  } catch (e) {
    toast(e && e.code ? writeErr(e) : 'Restore stopped.');
    r.running = false;
  }
  render();
}

/* ---------- events ---------- */
function onClick(e) {
  const t = e.target.closest('[data-act]');
  if (!t || t.disabled) return;
  const act = t.dataset.act, rv = S.rv;
  if (act === 'copy') copyText(t.dataset.text || '');
  else if (act === 'mapview') { S.mapView = t.dataset.v; render(); }
  else if (act === 'deck') { S.setup.deck = t.dataset.deck; S.setup.ch = 'all'; S.setup.lap = curLap(); S.rv = null; go('review'); }
  else if (act === 'setdeck') { S.setup.deck = t.dataset.deck; render(); }
  else if (act === 'filter') {
    S.qf.filter = t.dataset.f;
    const r = route();
    if (r.name === 'questions') { $('#qlist').innerHTML = qlist(r.ch); $('#qfilters').innerHTML = filterButtons(r.ch); const b = $(`#qfilters [data-f="${S.qf.filter}"]`); if (b) b.focus(); }
  }
  else if (act === 'start') startSession(deckIds(S.setup), deckLabel(S.setup));
  else if (act === 'practice') startSession([t.dataset.q], 'Practice ' + t.dataset.q);
  else if (act === 'reveal') reveal();
  else if (act === 'grade') grade();
  else if (act === 'stopgrade') { if (rv && rv.grading) rv.grading.abort(); }
  else if (act === 'rate') rate(t.dataset.r);
  else if (act === 'dict') toggleDict();
  else if (act === 'end') endSession();
  else if (act === 'again' && rv) startSession([...new Set(rv.results.filter(x => x.r === 'again').map(x => x.qid))], 'Again cards');
  else if (act === 'newsession') { S.rv = null; render('reset'); }
  else if (act === 'import') importNotion();
  else if (act === 'backup') backup();
  else if (act === 'copyjson') copyText(JSON.stringify(buildBackup()));
  else if (act === 'restore') runRestore();
  else if (act === 'restore-cancel') { S.restore = null; render(); }
}

function onChange(e) {
  const t = e.target;
  if (t.dataset && t.dataset.fu) { toggleFU(t); return; }
  if (t.id === 'chsel') go('ch-' + t.value);
  else if (t.id === 'rv-lap') { S.setup.lap = +t.value; render(); }
  else if (t.id === 'rv-ch') { S.setup.ch = t.value; render(); }
  else if (t.id === 'rv-order') { S.setup.order = t.value; render(); }
  else if (t.id === 'rv-size') { S.setup.size = t.value; render(); }
  else if (t.id === 'restorefile') { if (t.files && t.files[0]) readRestore(t.files[0]); }
  else if (t.id === 'restore-ow') { if (S.restore) S.restore.overwrite = t.checked; }
}

function onInput(e) {
  const t = e.target;
  if (t.id === 'qsearch') {
    S.qf.search = t.value;
    const r = route();
    if (r.name === 'questions') { $('#qlist').innerHTML = qlist(r.ch); $('#qfilters').innerHTML = filterButtons(r.ch); }
  } else if (t.id === 'ans' && S.rv) S.rv.answer = t.value;
}

function onKey(e) {
  const rv = S.rv;
  if (!rv || rv.i >= rv.ids.length || route().name !== 'review') return;
  const tag = e.target.tagName;
  if (tag === 'TEXTAREA' || tag === 'INPUT' || tag === 'SELECT' || e.target.isContentEditable) {
    if (e.key === 'Enter' && (e.ctrlKey || e.metaKey) && e.target.id === 'ans' && !rv.revealed) { e.preventDefault(); reveal(); }
    return;
  }
  if (e.altKey || e.ctrlKey || e.metaKey) return;
  if (e.key === ' ' && !rv.revealed && !['BUTTON', 'A', 'SUMMARY'].includes(tag)) { e.preventDefault(); reveal(); }
  else if (rv.revealed && !rv.saving && /^[1-4]$/.test(e.key)) { e.preventDefault(); rate(RATINGS[+e.key - 1].key); }
}

function onToggle(e) {
  const d = e.target;
  if (!d || d.tagName !== 'DETAILS' || !d.dataset.ref) return;
  const id = d.dataset.ref;
  if (!d.open) { S.refOpen.delete(id); return; }
  S.refOpen.add(id);
  if (S.refBody.has(id)) return;
  const fill = html => { for (const el of document.querySelectorAll('details[data-ref] .refbody')) if (el.parentElement.dataset.ref === id) el.innerHTML = html; };
  loadRef(id).then(() => fill(refInner(id)), () => fill('<p class="muted">The reference didn’t load. Close and open it again to retry.</p>'));
}

function tips() {
  const tip = $('#tip');
  const show = el => {
    tip.textContent = el.dataset.tip || el.getAttribute('aria-label') || '';
    tip.hidden = false;
    const r = el.getBoundingClientRect(), w = tip.offsetWidth, h = tip.offsetHeight;
    const x = Math.max(8, Math.min(r.left + r.width / 2 - w / 2, window.innerWidth - w - 8));
    let y = r.top - h - 8;
    if (y < 8) y = r.bottom + 8;
    tip.style.left = x + 'px';
    tip.style.top = y + 'px';
  };
  const pick = e => { const el = e.target && e.target.closest ? e.target.closest('[data-tip]') : null; if (el) show(el); else tip.hidden = true; };
  document.addEventListener('mouseover', pick);
  document.addEventListener('focusin', pick);
  document.addEventListener('focusout', () => { tip.hidden = true; });
  window.addEventListener('scroll', () => { tip.hidden = true; }, {passive: true});
}

async function init() {
  document.addEventListener('click', onClick);
  document.addEventListener('change', onChange);
  document.addEventListener('input', onInput);
  document.addEventListener('keydown', onKey);
  document.addEventListener('toggle', onToggle, true);
  window.addEventListener('hashchange', () => render('route'));
  tips();
  try {
    const res = await fetch('bank/index.json');
    if (!res.ok) throw new Error(String(res.status));
    const ix = await res.json();
    S.chapters = ix.chapters;
    for (const c of S.chapters) c.questions.forEach((q, i) => { S.qmap.set(q.id, {...q, ch: c.n, i}); S.order.push(q.id); });
  } catch (e) {
    $('#main').innerHTML = '<section class="band"><h1>The question bank didn’t load</h1><p class="muted">Reload the page to try again.</p></section>';
    return;
  }
  render('init');
  const C = window.claude;
  if (!C || typeof C.use !== 'function') { noDb(); return; }
  connect(C);
  C.use('user').then(async u => {
    S.user = u || null;
    if (u) { try { const v = await u.canEdit(); S.canWrite = v === true ? true : v === false ? false : null; } catch (e) { S.canWrite = null; } }
    later(true);
  }, () => {});
  C.use('sample').then(f => { S.sample = f || null; later(true); }, () => {});
  C.use('dictation').then(d => { if (d) setupDict(d); later(true); }, () => {});
  C.use('downloads').then(d => { S.dl = d || null; later(true); }, () => {});
}

init();
}
