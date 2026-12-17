'use strict';
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const plural = (n, one, many = one + 's') => `${n} ${n === 1 ? one : many}`;

/* ---- The two forms ---- */
$('#f-name').addEventListener('input', e => {
  const first = e.target.value.trim().split(/\s+/)[0];
  $('#say-en').textContent = first ? `That works. ${first}’s form is on its way.` : 'Fill it in, save it, email it back.';
});
const stuck = btn => {
  btn.classList.remove('no'); void btn.offsetWidth; btn.classList.add('no');
  $('#say-es').textContent = 'Nothing happens. This family has to print the form, fill it in by hand and scan it.';
};
$$('.flat').forEach(b => {
  b.addEventListener('click', () => stuck(b));
  b.addEventListener('keydown', e => { if (e.key.length === 1 && !e.ctrlKey && !e.metaKey && e.key !== ' ') stuck(b); });
});

/* ---- Hear one line with each language label ---- */
(() => {
  const line = $('#line'), status = $('#say-status'), synth = window.speechSynthesis;
  const text = line.textContent;
  let at = 0;
  line.innerHTML = text.split(' ').map(w => {
    const h = `<span data-at="${at}">${esc(w)}</span>`; at += w.length + 1; return h;
  }).join(' ');
  const clear = () => $$('.now', line).forEach(s => s.classList.remove('now'));
  const voice = lang => {
    const v = synth.getVoices().filter(x => x.lang.toLowerCase().replace('_', '-').startsWith(lang));
    const want = lang === 'es' ? ['es-us', 'es-mx'] : ['en-us'];
    return v.find(x => want.includes(x.lang.toLowerCase().replace('_', '-'))) || v[0];
  };
  if (synth) synth.getVoices();
  $$('[data-say]').forEach(btn => btn.addEventListener('click', () => {
    const lang = btn.dataset.say;
    if (!synth) { status.textContent = 'This browser can’t read text aloud. Try Chrome, Edge or Safari.'; return; }
    const v = voice(lang);
    if (!v && synth.getVoices().length) {
      status.textContent = `This device has no ${lang === 'es' ? 'Spanish' : 'English'} voice installed, so we can’t play this one. Try Chrome or Edge on a computer.`;
      return;
    }
    synth.cancel(); clear();
    const u = new SpeechSynthesisUtterance(text);
    u.lang = lang === 'es' ? 'es-US' : 'en-US';
    if (v) { u.voice = v; u.lang = v.lang; }
    u.rate = .88;
    u.onboundary = e => {
      clear();
      const w = $$('span', line).filter(s => +s.dataset.at <= e.charIndex).pop();
      if (w) w.classList.add('now');
    };
    u.onend = clear;
    u.onerror = e => { clear(); if (!['canceled', 'interrupted'].includes(e.error)) status.textContent = 'The sound could not play on this device.'; };
    status.textContent = lang === 'es'
      ? 'Right label: a Spanish voice reads Spanish.'
      : 'Wrong label: an English voice tries to read Spanish.';
    synth.speak(u);
  }));
})();

/* ---- Exact counts ---- */
$('#exact').addEventListener('click', e => {
  const b = e.currentTarget, on = $('#checks').classList.toggle('exact');
  b.setAttribute('aria-pressed', on);
  b.firstElementChild.textContent = on ? 'Hide exact counts' : 'Show exact counts';
});

/* ---- Real packets: page by page. Topics are the categories matched on each page in
        data/embedded_english_pages_summary.csv ---- */
const PACKETS = {
  ar: { open: 5, pages: {
    5: 'It asks parents to consent to the release of health information for Medicaid billing.',
    7: 'It did not match any of the form types we track.',
    10: 'It covers photo or directory permission and asks for a signature.',
    11: 'It asks for a signature.' } },
  ca: { open: 10, pages: {
    6: 'It asks for a signature.',
    8: 'It covers the home language survey and asks for a signature.',
    10: 'It is the McKinney-Vento housing questionnaire, which decides whether a child in temporary housing gets federal help to stay in the same school and get a ride there.',
    12: 'It covers health and photo or directory permission, and asks for a signature.',
    13: 'It covers health or vaccines.',
    14: 'It covers health or vaccines and asks for a signature.',
    16: 'It did not match any of the form types we track.' } }
};
$$('.pages').forEach(ol => {
  const { total, set, still } = ol.dataset;
  for (let n = 1; n <= +total; n++) {
    const li = document.createElement('li'), info = set && PACKETS[set].pages[n];
    if (info) {
      const b = document.createElement('button');
      b.type = 'button'; b.className = 'pg'; b.textContent = n;
      b.setAttribute('aria-label', `Page ${n}, in English`);
      b.setAttribute('aria-pressed', n === PACKETS[set].open);
      b.addEventListener('click', () => {
        $$('button', ol).forEach(x => x.setAttribute('aria-pressed', x === b));
        $('#tell-' + set).innerHTML = `<b>Page ${n} is in English.</b> ${esc(info)}`;
      });
      li.append(b);
    } else {
      li.innerHTML = `<div class="pg${still === 'en' ? ' e still' : ''}">${n}</div>`;
    }
    ol.append(li);
  }
});
const tabs = $$('[role=tab]');
const openTab = t => tabs.forEach(x => {
  const on = x === t;
  x.setAttribute('aria-selected', on); x.tabIndex = on ? 0 : -1;
  document.getElementById(x.getAttribute('aria-controls')).hidden = !on;
});
tabs.forEach((t, i) => {
  t.addEventListener('click', () => openTab(t));
  t.addEventListener('keydown', e => {
    const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
    if (!step) return;
    const n = tabs[(i + step + tabs.length) % tabs.length];
    openTab(n); n.focus();
  });
});

/* ---- Copy and CSV links ---- */
$$('[data-copy]').forEach(b => b.addEventListener('click', () => {
  const label = b.firstElementChild, was = label.dataset.was || (label.dataset.was = label.textContent);
  navigator.clipboard.writeText($('#' + b.dataset.copy).textContent.trim())
    .then(() => { label.textContent = 'Copied'; }, () => { label.textContent = 'Select the text to copy'; })
    .finally(() => setTimeout(() => { label.textContent = was; }, 1800));
}));
$$('[data-csv]').forEach(a => {
  a.href = `https://raw.githubusercontent.com/devanwaltonai-blip/k12-registration-parity-dataset/main/data/${a.dataset.csv}.csv`;
  a.setAttribute('aria-label', `Open ${a.dataset.csv}.csv`);
});

/* ---- Look up a district ---- */
const STATES = { AL: 'Alabama', AK: 'Alaska', AZ: 'Arizona', AR: 'Arkansas', CA: 'California', CO: 'Colorado', CT: 'Connecticut', DE: 'Delaware', DC: 'Washington, D.C.', FL: 'Florida', GA: 'Georgia', HI: 'Hawaii', ID: 'Idaho', IL: 'Illinois', IN: 'Indiana', IA: 'Iowa', KS: 'Kansas', KY: 'Kentucky', LA: 'Louisiana', ME: 'Maine', MD: 'Maryland', MA: 'Massachusetts', MI: 'Michigan', MN: 'Minnesota', MS: 'Mississippi', MO: 'Missouri', MT: 'Montana', NE: 'Nebraska', NV: 'Nevada', NH: 'New Hampshire', NJ: 'New Jersey', NM: 'New Mexico', NY: 'New York', NC: 'North Carolina', ND: 'North Dakota', OH: 'Ohio', OK: 'Oklahoma', OR: 'Oregon', PA: 'Pennsylvania', RI: 'Rhode Island', SC: 'South Carolina', SD: 'South Dakota', TN: 'Tennessee', TX: 'Texas', UT: 'Utah', VT: 'Vermont', VA: 'Virginia', WA: 'Washington', WV: 'West Virginia', WI: 'Wisconsin', WY: 'Wyoming' };
const TILES = { AK: [1, 1], ME: [1, 12], VT: [2, 11], NH: [2, 12], WA: [3, 2], ID: [3, 3], MT: [3, 4], ND: [3, 5], MN: [3, 6], WI: [3, 8], MI: [3, 9], NY: [3, 10], MA: [3, 11], RI: [3, 12], OR: [4, 2], NV: [4, 3], WY: [4, 4], SD: [4, 5], IA: [4, 6], IL: [4, 7], IN: [4, 8], OH: [4, 9], PA: [4, 10], NJ: [4, 11], CT: [4, 12], CA: [5, 2], UT: [5, 3], CO: [5, 4], NE: [5, 5], MO: [5, 6], KY: [5, 7], WV: [5, 8], VA: [5, 9], MD: [5, 10], DE: [5, 11], AZ: [6, 3], NM: [6, 4], KS: [6, 5], AR: [6, 6], TN: [6, 7], NC: [6, 8], SC: [6, 9], DC: [6, 10], OK: [7, 5], LA: [7, 6], MS: [7, 7], AL: [7, 8], GA: [7, 9], HI: [8, 1], TX: [8, 5], FL: [8, 10] };
const STEPS = [[1, '#FFFFFF', '#1B1F5E', '1–5 packets'], [6, '#A9B7F7', '#1B1F5E', '6–19'], [20, '#5C70E0', '#FFFFFF', '20–49'], [50, '#1F2DA0', '#FFFFFF', '50 or more']];
const TOPICS = { signature_attestation: 'signature or consent', health_immunization: 'health or vaccines', medicaid_billing: 'Medicaid billing', records_ferpa: 'student records', housing_mckinney: 'temporary housing', language_hls: 'home language survey', media_directory: 'photo or directory permission', meal_free_reduced: 'school meals' };
const SMALL = /^(of|and|the|for|de|la|del|in)$/i, CAPS = /^(ISD|USD|CUSD|SD|RE|NE|NW|SE|SW|II|III|IV)$/;
const nice = d => d !== d.toUpperCase() ? d : d.split(' ').map((w, i) =>
  CAPS.test(w) ? w : i && SMALL.test(w) ? w.toLowerCase() : w.toLowerCase().replace(/(^|[-'(./])([a-z])/g, (m, a, b) => a + b.toUpperCase())).join(' ');

const PAGE = 8;
let SITE, hits = [], shown = PAGE, current = null;

const problems = r => {
  const p = [];
  if (r.lk) p.push(`${plural(r.lkp, 'page')} in English`);
  if (r.sl === 'en') p.push('Labeled English');
  if (r.ef === 1 && r.sf === 0) p.push('Only English can be typed in');
  if (r.syd !== null && r.syd > 0) p.push(`Spanish is ${plural(r.syd, 'year')} older`);
  return p;
};
const gapTest = {
  '': () => true, leak: r => r.lk, lang: r => r.sl === 'en', fill: r => r.ef === 1 && r.sf === 0,
  stale: r => r.syd !== null && r.syd > 0, clean: r => !r.gap
};

function search() {
  const q = $('#q').value.trim().toLowerCase(), st = $('#st').value, sz = $('#sz').value, tl = $('#tl').value;
  const gap = gapTest[$('[name=gap]:checked').value], main = ['ms_office', 'adobe', 'scanner_copier', 'google_chrome'];
  hits = SITE.rows.filter(r => (!st || r.st === st) && (!sz || r.sz === sz)
    && (!tl || (tl === 'other' ? !main.includes(r.tl) : r.tl === tl)) && gap(r)
    && (!q || r.d.toLowerCase().includes(q) || STATES[r.st].toLowerCase().includes(q) || r.id.toLowerCase() === q));
  shown = PAGE;
  if (!hits.includes(current)) current = hits[0] || null;
  drawList(); drawReport();
}

function drawList() {
  $('#count').textContent = hits.length ? `${plural(hits.length, 'packet')} found` : 'No packets match. Try fewer filters.';
  $('#list').innerHTML = hits.slice(0, shown).map(r =>
    `<button type="button" class="hit" data-id="${esc(r.id)}" aria-pressed="${r === current}"><strong>${esc(nice(r.d))}</strong><span>${esc(STATES[r.st])}</span><span>${esc(problems(r).join('. ') || 'No problem flagged')}</span></button>`).join('');
  $('#more').hidden = shown >= hits.length;
}

function drawReport() {
  const box = $('#report'), r = current;
  if (!r) { box.innerHTML = ''; return; }
  const p = problems(r);
  const label = (cls, own) => cls === own ? [own === 'en' ? 'Yes, labeled English' : 'Yes, labeled Spanish', 0]
    : cls === 'missing' ? ['No label', 0] : [cls === 'en' ? 'No, labeled English' : 'No, wrong language', cls === 'en'];
  const cell = ([t, bad]) => `<td>${bad ? `<span class="bad">${esc(t)}</span>` : esc(t)}</td>`;
  const year = y => y ? `${y}–${String(+y + 1).slice(-2)}` : 'Not printed';
  const rows = [
    ['Can you type in it?', [r.ef ? `Yes, ${plural(r.ew, 'box', 'boxes')}` : 'No', 0], [r.sf ? `Yes, ${plural(r.sw, 'box', 'boxes')}` : 'No', r.ef && !r.sf]],
    ['Does it read aloud in the right language?', label(r.el, 'en'), label(r.sl, 'es')],
    ['Pages', [String(r.ep), 0], [r.lk ? `${r.sp}, with ${r.lkp} in English` : String(r.sp), r.lk]],
    ['School year', [year(r.esy), 0], [year(r.ssy), r.syd > 0]]
  ];
  const topics = r.lkt ? r.lkt.split('|').map(t => TOPICS[t] || t).join(', ') : '';
  const url = /^https?:\/\//.test(r.url) ? r.url : '';
  box.innerHTML = `<div class="sheet">
    <div><h3>${esc(nice(r.d))}</h3><p>${esc(STATES[r.st])}${r.sc ? `, ${plural(r.sc, 'school')}` : ''}</p></div>
    <p class="ttl">${p.length ? `The Spanish packet fell short in ${plural(p.length, 'way')}.` : 'We flagged no Spanish gap in this pair.'}</p>
    <table><thead><tr><th><span class="vh">Question</span></th><th scope="col">English</th><th scope="col">Spanish</th></tr></thead>
    <tbody>${rows.map(([q, a, b]) => `<tr><th scope="row">${q}</th>${cell(a)}${cell(b)}</tr>`).join('')}</tbody></table>
    ${topics ? `<p>The English pages cover: ${esc(topics)}.</p>` : ''}
    ${url ? `<p><a href="${esc(url)}" target="_blank" rel="noopener">See the district’s page (opens a new tab)</a></p>` : ''}
    <p class="aside">Packet <code>${esc(r.id)}</code>, as posted in December 2026</p></div>`;
}

function drawFacts() {
  const st = $('#st').value, s = SITE.states[st];
  $$('#map button').forEach(b => b.setAttribute('aria-pressed', b.dataset.st === st));
  const n = s ? s.pairs : SITE.meta.pairs, count = f => SITE.rows.filter(r => (!st || r.st === st) && f(r)).length;
  $('#facts').innerHTML = `<h3>${st ? esc(STATES[st]) : 'All states'}</h3>
    <p><span class="big" style="display:block">${count(r => r.gap)} of ${n}</span></p>
    <p class="ttl">Spanish packets fell short in at least one way</p>
    <p>${count(gapTest.leak)} had pages left in English.<br>${count(gapTest.lang)} were labeled English.<br>${count(gapTest.fill)} could not be typed in when the English one could.<br>${count(gapTest.stale)} printed an older school year.</p>
    ${st && n < 10 ? '<p>This is a small number of packets, so don’t read it as a grade for the state.</p>' : ''}`;
}

fetch('data/site_data.json').then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }).then(d => {
  SITE = d;
  $('#st').insertAdjacentHTML('beforeend', Object.keys(STATES).filter(s => d.states[s]).sort((a, b) => STATES[a].localeCompare(STATES[b]))
    .map(s => `<option value="${s}">${STATES[s]} (${d.states[s].pairs})</option>`).join(''));
  $('#map').innerHTML = Object.entries(TILES).map(([s, [row, col]]) => {
    const n = d.states[s] ? d.states[s].pairs : 0, step = STEPS.filter(x => n >= x[0]).pop() || [0, 'transparent', '#1B1F5E'];
    return `<button type="button" data-st="${s}" aria-pressed="false" style="grid-area:${row}/${col};--f:${step[1]};--k:${step[2]}" aria-label="${STATES[s]}, ${plural(n, 'packet')}" title="${STATES[s]}: ${plural(n, 'packet')}">${s}</button>`;
  }).join('');
  $('#mapkey').innerHTML = STEPS.map(s => `<span><i style="background:${s[1]}"></i>${s[3]}</span>`).join('');
  $('#map').addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    const off = b.getAttribute('aria-pressed') === 'true';
    if (b.dataset.st === 'VT') { $('#st').value = ''; search(); drawFacts(); if (!off) showVermont(); return; }
    $('#st').value = off ? '' : b.dataset.st; search(); drawFacts();
  });
  const showVermont = () => {
    $$('#map button').forEach(b => b.setAttribute('aria-pressed', b.dataset.st === 'VT'));
    $('#facts').innerHTML = '<h3>Vermont</h3><p>We found no regular registration pairs here. Vermont has 4 school choice pairs, kept in a separate table.</p>';
  };
  $('#q').addEventListener('input', search);
  ['st', 'sz', 'tl'].forEach(id => $('#' + id).addEventListener('change', () => { search(); drawFacts(); }));
  $$('[name=gap]').forEach(x => x.addEventListener('change', search));
  $('#more').addEventListener('click', () => {
    const at = shown; shown += PAGE; drawList();
    const next = $$('.hit')[at]; if (next) next.focus({ preventScroll: true });
  });
  $('#reset').addEventListener('click', () => {
    $('#q').value = ''; ['st', 'sz', 'tl'].forEach(id => { $('#' + id).value = ''; });
    $('[name=gap][value=""]').checked = true; current = null; search(); drawFacts();
  });
  $('#list').addEventListener('click', e => {
    const b = e.target.closest('.hit'); if (!b) return;
    current = SITE.rows.find(r => r.id === b.dataset.id);
    $$('.hit').forEach(x => x.setAttribute('aria-pressed', x === b));
    drawReport();
    if (matchMedia('(max-width: 1000px)').matches) $('#report').scrollIntoView({ block: 'start' });
  });
  search(); drawFacts();
}).catch(() => {
  $('#count').textContent = 'The district list could not load. Reload the page, or open the full table under Data and methods.';
});
