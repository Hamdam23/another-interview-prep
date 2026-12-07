/* Interview Laps on your own server.
   app.js was written for the claude.ai artifact runtime, which hands out services through
   window.claude.use(name). This file provides the same services from the server, so app.js runs
   unchanged: db (the server's /api, kept live by /api/events), user, sample (grading with the
   Claude Code installed on the server), dictation (the browser's speech recognition) and downloads.
   Where window.claude already exists (on claude.ai) it does nothing. */
(() => {
  'use strict';
  if (window.claude && typeof window.claude.use === 'function') return;
  window.LAPS_HOST = Object.freeze({kind: 'server', origin: location.origin});

  const fail = (code, message, extra) => Object.assign(new Error(message || code), {code}, extra || {});
  const copy = v => (v === undefined ? undefined : JSON.parse(JSON.stringify(v)));
  const enc = encodeURIComponent;
  const idOf = p => p.slice(p.lastIndexOf('/') + 1);
  const parentOf = p => p.slice(0, p.lastIndexOf('/'));
  const natural = (a, b) => a.localeCompare(b, 'en', {numeric: true});
  const inColl = (p, coll) => p.length > coll.length + 1 && p.startsWith(coll + '/') && p.indexOf('/', coll.length + 1) < 0;

  let leaving = false;
  function signIn() {
    if (leaving) return;
    leaving = true;
    location.assign('/login?next=' + enc(location.pathname + location.search + location.hash));
  }

  async function call(method, url, body, signal) {
    let res;
    try {
      res = await fetch(url, {
        method, signal, credentials: 'same-origin', cache: 'no-store',
        headers: body === undefined ? {'X-Laps': '1'} : {'X-Laps': '1', 'Content-Type': 'application/json'},
        body: body === undefined ? undefined : JSON.stringify(body),
      });
    } catch (e) {
      if (e && e.name === 'AbortError') throw fail('cancelled');
      throw fail('unavailable', 'The server can’t be reached.');
    }
    let j = null;
    try { j = await res.json(); } catch (e) { j = null; }
    if (res.status === 401) { signIn(); throw fail('unauthenticated', 'Signed out.'); }
    if (!res.ok) {
      const er = (j && j.error) || {};
      const code = er.code || (res.status === 429 ? 'resource_exhausted' : res.status >= 500 ? 'unavailable' : 'failed');
      throw fail(code, er.message || res.statusText, er.reason ? {reason: er.reason} : null);
    }
    return j || {};
  }

  /* ---------- db: a cache of documents, refreshed by the change stream ---------- */
  const cache = new Map();  // path -> {v: version, exists, data, s: change seq the server was at when read}
  const subs = new Set();
  const dirty = new Set();
  let flushQueued = false;
  let streamFrom = null;    // where the change stream started, when it could not resume

  function touch(path) {
    const parent = parentOf(path);
    for (const s of subs) if (s.kind === 'doc' ? s.path === path : s.path === parent) dirty.add(s);
    if (!flushQueued) { flushQueued = true; queueMicrotask(flush); }
  }
  function flush() {
    flushQueued = false;
    const list = [...dirty];
    dirty.clear();
    for (const s of list) if (s.live && s.ready) emit(s);
  }
  function put(d, seq) {
    const c = cache.get(d.path);
    if (c && c.v >= d.version) return;
    cache.set(d.path, {v: d.version, exists: !!d.exists, data: d.exists ? d.data : null, s: seq});
    touch(d.path);
  }

  function docSnap(path) {
    const c = cache.get(path), exists = !!(c && c.exists);
    return {
      id: idOf(path), ref: doc(path), exists,
      data: () => (exists ? copy(c.data) : undefined),
      get: field => (exists ? copy(c.data[field]) : undefined),
      metadata: {fromCache: false, hasPendingWrites: false},
    };
  }
  function collSnap(coll, limit) {
    const ids = [];
    for (const [p, c] of cache) if (c.exists && inColl(p, coll)) ids.push(idOf(p));
    ids.sort(natural);
    const docs = ids.slice(0, limit).map(id => docSnap(coll + '/' + id));
    return {docs, size: docs.length, empty: !docs.length, forEach: f => docs.forEach(f),
      metadata: {fromCache: false, hasPendingWrites: false}};
  }
  function emit(s) {
    try { s.next(s.kind === 'doc' ? docSnap(s.path) : collSnap(s.path, s.limit)); }
    catch (e) { console.error(e); }
  }

  async function readDoc(path) {
    const r = await call('GET', '/api/doc?path=' + enc(path));
    put(r.doc, r.seq);
    return r.seq;
  }
  async function readList(coll, limit) {
    const r = await call('GET', '/api/list?coll=' + enc(coll) + '&limit=' + limit);
    const seen = new Set();
    for (const d of r.docs) { seen.add(d.path); put(d, r.seq); }
    if (r.docs.length < limit) {
      // Cached documents the listing no longer has were deleted while this page wasn't looking.
      for (const [p, c] of cache) {
        if (c.exists && !seen.has(p) && inColl(p, coll) && c.s <= r.seq) {
          cache.set(p, {v: c.v, exists: false, data: null, s: r.seq});
          touch(p);
        }
      }
    }
    return r.seq;
  }
  async function write(ops) {
    const r = await call('POST', '/api/write', {ops});
    for (const d of r.docs || []) put(d, r.seq);
    return r;
  }

  function load(s, attempt) {
    if (s.loading) return;
    s.loading = (s.kind === 'doc' ? readDoc(s.path) : readList(s.path, s.limit)).then(seq => {
      s.loading = null;
      if (!s.live) return;
      s.seq = seq;
      if (!s.ready) { s.ready = true; dirty.delete(s); emit(s); }
      if (streamFrom !== null && seq < streamFrom) load(s, 0);  // read before the stream began
    }, e => {
      s.loading = null;
      if (!s.live || e.code === 'unauthenticated') return;
      if (attempt < 5) { setTimeout(() => load(s, attempt + 1), 1000 * 2 ** attempt); return; }
      if (!s.ready && s.error) s.error(e);
    });
  }
  function subscribe(kind, path, limit, next, error) {
    const s = {kind, path, limit, next, error, live: true, ready: false, seq: -1, loading: null};
    subs.add(s);
    stream();
    load(s, 0);
    return () => { s.live = false; subs.delete(s); };
  }

  /* change stream */
  const wanted = new Map(), fetching = new Set(), tries = new Map();
  const have = path => { const c = cache.get(path); return c ? c.v : 0; };
  function cares(path) {
    const parent = parentOf(path);
    for (const s of subs) if (s.kind === 'doc' ? s.path === path : s.path === parent) return true;
    return false;
  }
  function changed(path, version) {
    if ((wanted.get(path) || 0) < version) wanted.set(path, version);
    if (have(path) >= version) { tries.delete(path); return; }
    if (fetching.has(path) || !cares(path)) return;
    fetching.add(path);
    readDoc(path).catch(() => {}).then(() => {
      fetching.delete(path);
      const want = wanted.get(path) || 0;
      if (have(path) >= want) { tries.delete(path); return; }
      const n = (tries.get(path) || 0) + 1;  // read too early, or the read failed: try again a little later
      tries.set(path, n);
      if (n < 5) setTimeout(() => changed(path, want), 1000 * n);
    });
  }

  let es = null, lastSeq = null, backoff = 0, retryTimer = 0;
  function stream() {
    if (es || retryTimer || leaving || typeof EventSource !== 'function') return;
    es = new EventSource('/api/events' + (lastSeq !== null ? '?since=' + lastSeq : ''));
    es.addEventListener('hello', ev => {
      backoff = 0;
      let j;
      try { j = JSON.parse(ev.data); } catch (e) { return; }
      lastSeq = j.from;
      if (j.resumed) return;
      streamFrom = j.from;
      for (const s of subs) if (s.ready && s.seq < j.from) load(s, 0);
    });
    es.addEventListener('change', ev => {
      let j;
      try { j = JSON.parse(ev.data); } catch (e) { return; }
      lastSeq = j.seq;
      changed(j.path, j.version);
    });
    es.onerror = () => {
      if (!es || es.readyState !== EventSource.CLOSED) return;  // the browser reconnects by itself
      es.close();
      es = null;
      retryTimer = setTimeout(async () => {
        retryTimer = 0;
        try { await call('GET', '/api/config'); } catch (e) { if (e.code === 'unauthenticated') return; }
        stream();
      }, Math.min(30000, 1000 * 2 ** backoff++));
    };
  }

  function doc(path) {
    return {
      id: idOf(path), path,
      get: async () => { await readDoc(path); return docSnap(path); },
      set: async data => { await write([{op: 'set', path, data}]); },
      update: async data => { await write([{op: 'update', path, data}]); },
      delete: async () => { await write([{op: 'delete', path}]); },
      onSnapshot: (next, error) => subscribe('doc', path, 1, next, error),
    };
  }
  function collection(path, limit) {
    const n = limit || 1000;
    return {
      id: idOf(path), path,
      doc: id => doc(path + '/' + id),
      limit: k => collection(path, k),
      get: async () => { await readList(path, n); return collSnap(path, n); },
      onSnapshot: (next, error) => subscribe('coll', path, n, next, error),
    };
  }
  const db = Object.freeze({doc, collection});

  /* ---------- the other services ---------- */
  const user = Object.freeze({canEdit: () => Promise.resolve(true)});

  let config = null;
  const getConfig = () => (config = config || call('GET', '/api/config').catch(e => { config = null; throw e; }));
  const sample = Object.freeze({
    json: async (prompt, opts) => {
      const r = await call('POST', '/api/grade', {prompt: String(prompt)}, opts && opts.signal);
      if (!r.result || typeof r.result !== 'object') throw fail('invalid_json');
      return r.result;
    },
  });

  function dictation() {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    // Browsers allow the microphone only over HTTPS (or on localhost): over plain HTTP there is no Dictate button.
    if (!SR || window.isSecureContext === false) return null;
    const on = {partial: [], final: [], state: []};
    const fire = (k, v) => on[k].forEach(f => { try { f(v); } catch (e) { console.error(e); } });
    let rec = null;
    return Object.freeze({
      onPartial: f => { on.partial.push(f); },
      onFinal: f => { on.final.push(f); },
      onState: f => { on.state.push(f); },
      start: () => new Promise((resolve, reject) => {
        if (rec) { resolve(); return; }
        const r = new SR();
        rec = r;
        r.lang = localStorage.getItem('laps.dictationLang') || 'en-US';
        r.continuous = true;
        r.interimResults = true;
        let started = false;
        r.onstart = () => { started = true; fire('state', {state: 'listening'}); resolve(); };
        r.onresult = e => {
          let partial = '';
          for (let i = e.resultIndex; i < e.results.length; i++) {
            const res = e.results[i];
            if (res.isFinal) fire('final', {text: res[0].transcript});
            else partial += res[0].transcript;
          }
          fire('partial', {text: partial});
        };
        r.onerror = e => {
          if (started) return;
          const denied = e.error === 'not-allowed' || e.error === 'service-not-allowed';
          reject(fail(denied ? 'not_granted' : e.error === 'aborted' ? 'dismissed' : 'unavailable'));
        };
        r.onend = () => {
          if (rec === r) rec = null;
          if (started) fire('state', {state: 'idle'});
          else reject(fail('unavailable'));
        };
        try { r.start(); } catch (e) { rec = null; reject(fail('unavailable')); }
      }),
      stop: () => { if (rec) rec.stop(); return Promise.resolve(); },
    });
  }

  const downloads = Object.freeze({
    save: ({filename, data, mimeType}) => new Promise((resolve, reject) => {
      try {
        const blob = data instanceof Blob ? data
          : new Blob([typeof data === 'string' ? data : JSON.stringify(data)], {type: mimeType || 'application/json'});
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = String(filename || 'download');
        document.body.appendChild(a);
        a.click();
        a.remove();
        setTimeout(() => URL.revokeObjectURL(url), 60000);
        resolve();
      } catch (e) { reject(fail('unavailable')); }
    }),
  });

  window.claude = Object.freeze({
    use(name) {
      switch (name) {
        case 'db': return Promise.resolve(db);
        case 'user': return Promise.resolve(user);
        case 'sample': return getConfig().then(c => (c.grading ? sample : null), () => null);
        case 'dictation': return Promise.resolve(dictation());
        case 'downloads': return Promise.resolve(downloads);
        default: return Promise.reject(fail('not_declared'));
      }
    },
  });
})();
