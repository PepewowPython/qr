/* Cuadra — interfaz del generador. Arma el contenido, dibuja el código y lo exporta. */
(() => {
  'use strict';
  const $ = (s) => document.querySelector(s);
  const state = { kind: 'link', shape: 'square', fg: '#0d1330', bg: '#ffffff', ecl: 'M', caption: '', logo: null, payload: '', qr: null };
  const DISPLAY_FONT = '"Bricolage Grotesque", system-ui, sans-serif';

  // ---------- Contenido ----------
  const wifiEscape = (s) => s.replace(/([\\;,:"])/g, '\\$1');
  function buildPayload() {
    const note = $('#linkNote');
    note.textContent = '';
    switch (state.kind) {
      case 'link': {
        let v = $('#link').value.trim();
        if (!v) return '';
        if (!/^[a-z][a-z0-9+.-]*:/i.test(v)) {
          v = 'https://' + v;
          note.textContent = `Se usará ${v}`;
        }
        return v;
      }
      case 'wa': {
        const digits = $('#waPhone').value.replace(/\D/g, '');
        if (!digits) return '';
        const msg = $('#waMsg').value.trim();
        return `https://wa.me/${digits}${msg ? `?text=${encodeURIComponent(msg)}` : ''}`;
      }
      case 'wifi': {
        const ssid = $('#wifiSsid').value;
        if (!ssid) return '';
        const sec = $('#wifiSec').value;
        const pass = $('#wifiPass').value;
        const hidden = $('#wifiHidden').checked;
        return `WIFI:T:${sec === 'nopass' ? 'nopass' : sec};S:${wifiEscape(ssid)};${sec !== 'nopass' ? `P:${wifiEscape(pass)};` : ''}${hidden ? 'H:true;' : ''};`;
      }
      default:
        return $('#text').value;
    }
  }

  // ---------- Color ----------
  const lum = (hex) => {
    const c = hex.replace('#', '').match(/.{2}/g).map((x) => parseInt(x, 16) / 255).map((v) => (v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4));
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
  };
  function colorWarning() {
    const a = lum(state.fg), b = lum(state.bg);
    const ratio = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
    if (a > b) return 'Los puntos son más claros que el fondo. Muchos lectores no leen códigos invertidos: usa puntos oscuros sobre fondo claro.';
    if (ratio < 4) return 'Hay poco contraste entre los puntos y el fondo; algunos teléfonos no lo leerán. Oscurece los puntos o aclara el fondo.';
    return '';
  }

  // ---------- Dibujo: una lista de figuras que se pinta en SVG o en canvas ----------
  const MARGIN = 4;
  function layout(qr) {
    const n = qr.size, total = n + MARGIN * 2;
    const capH = state.caption ? Math.round(total * 0.17) : 0;
    const shapes = [{ t: 'rect', x: 0, y: 0, w: total, h: total + capH, r: 0, fill: state.bg }];
    const inFinder = (x, y) => (x < 7 && y < 7) || (x >= n - 7 && y < 7) || (x < 7 && y >= n - 7);

    let hole = null;
    if (state.logo) {
      const s = Math.round(n * 0.2) | 1; // impar para centrar
      const o = (n - s) / 2;
      hole = { x0: o, y0: o, x1: o + s, y1: o + s };
    }
    const inHole = (x, y) => hole && x >= hole.x0 - 0.5 && x < hole.x1 + 0.5 && y >= hole.y0 - 0.5 && y < hole.y1 + 0.5;

    const fancy = state.shape !== 'square';
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
      if (!qr.modules[y][x] || inHole(x, y)) continue;
      if (fancy && inFinder(x, y)) continue;
      const X = x + MARGIN, Y = y + MARGIN;
      if (state.shape === 'dots') shapes.push({ t: 'circle', cx: X + 0.5, cy: Y + 0.5, r: 0.49, fill: state.fg });
      else if (state.shape === 'rounded') shapes.push({ t: 'rect', x: X + 0.04, y: Y + 0.04, w: 0.92, h: 0.92, r: 0.32, fill: state.fg });
      else shapes.push({ t: 'rect', x: X, y: Y, w: 1.02, h: 1.02, r: 0, fill: state.fg });
    }
    if (fancy) {
      for (const [fx, fy] of [[0, 0], [n - 7, 0], [0, n - 7]]) {
        const X = fx + MARGIN, Y = fy + MARGIN;
        shapes.push({ t: 'rect', x: X, y: Y, w: 7, h: 7, r: 0.6, fill: state.fg });
        shapes.push({ t: 'rect', x: X + 1, y: Y + 1, w: 5, h: 5, r: 0.35, fill: state.bg });
        shapes.push({ t: 'rect', x: X + 2, y: Y + 2, w: 3, h: 3, r: 0.35, fill: state.fg });
      }
    }
    if (hole) {
      const pad = 0.4;
      shapes.push({ t: 'rect', x: hole.x0 + MARGIN - pad, y: hole.y0 + MARGIN - pad, w: hole.x1 - hole.x0 + pad * 2, h: hole.y1 - hole.y0 + pad * 2, r: 1.2, fill: state.bg });
      shapes.push({ t: 'image', x: hole.x0 + MARGIN + 0.3, y: hole.y0 + MARGIN + 0.3, w: hole.x1 - hole.x0 - 0.6, h: hole.y1 - hole.y0 - 0.6, img: state.logo });
    }
    if (capH) shapes.push({ t: 'text', x: total / 2, y: total + capH * 0.42, size: capH * 0.62, text: state.caption, fill: state.fg });
    return { shapes, w: total, h: total + capH };
  }

  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const num = (v) => +v.toFixed(3);
  function toSVG({ shapes, w, h }) {
    const parts = shapes.map((s) => {
      if (s.t === 'rect') return s.r ? `<rect x="${num(s.x)}" y="${num(s.y)}" width="${num(s.w)}" height="${num(s.h)}" rx="${s.r}" fill="${s.fill}"/>` : `<rect x="${num(s.x)}" y="${num(s.y)}" width="${num(s.w)}" height="${num(s.h)}" fill="${s.fill}"/>`;
      if (s.t === 'circle') return `<circle cx="${num(s.cx)}" cy="${num(s.cy)}" r="${s.r}" fill="${s.fill}"/>`;
      if (s.t === 'image') return `<image x="${num(s.x)}" y="${num(s.y)}" width="${num(s.w)}" height="${num(s.h)}" href="${s.img.url}" preserveAspectRatio="xMidYMid meet"/>`;
      if (s.t === 'text') return `<text x="${num(s.x)}" y="${num(s.y)}" font-size="${num(s.size)}" font-family='${DISPLAY_FONT.replace(/"/g, '')}' font-weight="700" text-anchor="middle" dominant-baseline="middle" fill="${s.fill}">${esc(s.text)}</text>`;
      return '';
    });
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" shape-rendering="${state.shape === 'square' ? 'crispEdges' : 'geometricPrecision'}">${parts.join('')}</svg>`;
  }
  function toCanvas({ shapes, w, h }, px) {
    const k = px / w;
    const c = document.createElement('canvas');
    c.width = Math.round(w * k); c.height = Math.round(h * k);
    const ctx = c.getContext('2d');
    for (const s of shapes) {
      ctx.fillStyle = s.fill;
      if (s.t === 'rect') {
        ctx.beginPath();
        if (s.r) ctx.roundRect(s.x * k, s.y * k, s.w * k, s.h * k, s.r * k); else ctx.rect(Math.floor(s.x * k), Math.floor(s.y * k), Math.ceil(s.w * k), Math.ceil(s.h * k));
        ctx.fill();
      } else if (s.t === 'circle') {
        ctx.beginPath(); ctx.arc(s.cx * k, s.cy * k, s.r * k, 0, Math.PI * 2); ctx.fill();
      } else if (s.t === 'image') {
        const im = s.img.el, bw = s.w * k, bh = s.h * k;
        const f = Math.min(bw / im.naturalWidth, bh / im.naturalHeight);
        const dw = im.naturalWidth * f, dh = im.naturalHeight * f;
        ctx.drawImage(im, s.x * k + (bw - dw) / 2, s.y * k + (bh - dh) / 2, dw, dh);
      } else if (s.t === 'text') {
        ctx.font = `700 ${s.size * k}px ${DISPLAY_FONT}`;
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillText(s.text, s.x * k, s.y * k);
      }
    }
    return c;
  }

  // ---------- Render ----------
  const PLACEHOLDER = 'https://pepewowpython.github.io/qr/';
  let lastPayload = null;
  function render() {
    state.payload = buildPayload();
    const empty = !state.payload;
    const eclUsed = state.logo ? 'H' : state.ecl;
    const art = $('#art');
    try {
      state.qr = QR.encode(empty ? PLACEHOLDER : state.payload, eclUsed);
    } catch (e) {
      state.qr = null;
      art.innerHTML = '';
      $('#meta').textContent = 'El contenido es demasiado largo para un código QR. Acórtalo o usa un acortador de enlaces.';
      setButtons(false);
      return;
    }
    art.classList.toggle('is-empty', empty);
    art.classList.toggle('has-caption', !!state.caption);
    art.innerHTML = toSVG(layout(state.qr));
    art.setAttribute('aria-label', empty ? 'Código QR de ejemplo' : `Código QR de: ${state.payload}`);

    const n = state.qr.size;
    $('#meta').textContent = empty
      ? 'Escribe un enlace para crear tu código'
      : `${n} × ${n} puntos${n > 49 ? ': contenido largo, imprímelo grande' : ''}`;
    const warns = [colorWarning()];
    if (state.logo && state.ecl !== 'H') warns.push('Con logo se usa resistencia máxima para que el código se siga leyendo.');
    $('#warn').textContent = warns.filter(Boolean).join(' ');
    setButtons(!empty);

    if (!empty && state.payload !== lastPayload) {
      const st = $('#sticker');
      st.classList.remove('is-new'); void st.offsetWidth; st.classList.add('is-new');
    }
    lastPayload = state.payload;
  }
  const setButtons = (on) => ['#dlPng', '#dlSvg', '#copy'].forEach((s) => { $(s).disabled = !on; });

  // ---------- Exportar ----------
  const fileBase = () => {
    let base = 'codigo-qr';
    if (state.kind === 'link') { try { base = 'qr-' + new URL(state.payload).hostname.replace(/^www\./, ''); } catch {} }
    if (state.kind === 'wa') base = 'qr-whatsapp';
    if (state.kind === 'wifi') base = 'qr-wifi';
    return base.replace(/[^a-z0-9.-]+/gi, '-');
  };
  function save(blob, name) {
    const url = URL.createObjectURL(blob);
    const a = Object.assign(document.createElement('a'), { href: url, download: name });
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 4000);
  }
  async function pngBlob(px) {
    await document.fonts.ready;
    const c = toCanvas(layout(state.qr), px);
    return new Promise((r) => c.toBlob(r, 'image/png'));
  }
  let toastT;
  function toast(msg) {
    const t = $('#toast'); t.textContent = msg; t.classList.add('is-on');
    clearTimeout(toastT); toastT = setTimeout(() => t.classList.remove('is-on'), 2800);
  }

  // ---------- Eventos ----------
  let deb;
  const schedule = () => { clearTimeout(deb); deb = setTimeout(render, 90); };

  function selectTab(btn) {
    document.querySelectorAll('.tabs [role=tab]').forEach((b) => {
      const on = b === btn;
      b.setAttribute('aria-selected', on); b.tabIndex = on ? 0 : -1;
      $('#' + b.getAttribute('aria-controls')).hidden = !on;
    });
    state.kind = btn.dataset.kind;
    render();
  }

  function init() {
    const tabs = [...document.querySelectorAll('.tabs [role=tab]')];
    tabs.forEach((b, i) => {
      b.addEventListener('click', () => selectTab(b));
      b.addEventListener('keydown', (e) => {
        const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
        if (d) { const nb = tabs[(i + d + tabs.length) % tabs.length]; nb.focus(); selectTab(nb); }
      });
    });
    ['#link', '#waPhone', '#waMsg', '#wifiSsid', '#wifiPass', '#text'].forEach((s) => $(s).addEventListener('input', schedule));
    ['#wifiSec', '#wifiHidden'].forEach((s) => $(s).addEventListener('change', render));
    document.querySelectorAll('input[name=shape]').forEach((r) => r.addEventListener('change', () => { state.shape = r.value; render(); }));
    $('#fg').addEventListener('input', (e) => { state.fg = e.target.value; schedule(); });
    $('#bg').addEventListener('input', (e) => { state.bg = e.target.value; schedule(); });
    $('#swap').addEventListener('click', () => {
      [state.fg, state.bg] = [state.bg, state.fg];
      $('#fg').value = state.fg; $('#bg').value = state.bg; render();
    });
    $('#caption').addEventListener('input', (e) => { state.caption = e.target.value.trim(); schedule(); });
    $('#ecl').addEventListener('change', (e) => { state.ecl = e.target.value; render(); });

    $('#logo').addEventListener('change', (e) => {
      const f = e.target.files[0]; if (!f) return;
      const reader = new FileReader();
      reader.onload = () => {
        const el = new Image();
        el.onload = () => { state.logo = { url: reader.result, el }; $('#logoClear').hidden = false; render(); };
        el.onerror = () => toast('No se pudo abrir esa imagen.');
        el.src = reader.result;
      };
      reader.readAsDataURL(f);
      e.target.value = '';
    });
    $('#logoClear').addEventListener('click', () => { state.logo = null; $('#logoClear').hidden = true; render(); });

    $('#dlPng').addEventListener('click', async () => {
      const px = +$('#pngSize').value;
      save(await pngBlob(px), `${fileBase()}.png`);
      toast('PNG descargado.');
    });
    $('#dlSvg').addEventListener('click', () => {
      save(new Blob([toSVG(layout(state.qr))], { type: 'image/svg+xml' }), `${fileBase()}.svg`);
      toast('SVG descargado.');
    });
    $('#copy').addEventListener('click', async () => {
      try {
        await navigator.clipboard.write([new ClipboardItem({ 'image/png': pngBlob(1024) })]);
        toast('Imagen copiada. Pégala donde quieras.');
      } catch {
        toast('Tu navegador no permite copiar imágenes. Usa Descargar PNG.');
      }
    });

    // Las páginas de casos de uso preseleccionan pestaña, ejemplo y texto con atributos en <body>.
    const d = document.body.dataset;
    if (d.placeholder) $('#link').placeholder = d.placeholder;
    if (d.caption) { $('#caption').value = d.caption; state.caption = d.caption; }
    const preset = new URLSearchParams(location.search).get('url');
    if (preset) $('#link').value = preset;
    const tab = d.kind && document.querySelector(`.tabs [data-kind="${d.kind}"]`);
    if (tab) selectTab(tab); else render();
    document.fonts?.ready.then(() => { if (state.caption) render(); });
  }

  init();
  // Para pruebas automáticas: exporta el PNG actual.
  window.__cuadra = { pngBlob, state };
})();
