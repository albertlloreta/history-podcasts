#!/usr/bin/env node
// Graella de la ràdio (adaptada de portes-de-troia/scripts/radio-graella.mjs).
//   node scripts/radio-schedule.mjs          genera les fitxes → radio/f/*.json (cal abans de cada deploy)
//   node scripts/radio-schedule.mjs --new    a més, sorteja una graella nova → radio/schedule.json
// Llista fixa [id, segons] a partir d'un instant («inici»); en acabar-se, torna a començar. --new respecta el que sona i les 24 h següents.
import { readFileSync, writeFileSync, mkdirSync, rmSync, existsSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { norm, arrel } from '../search.js';
process.chdir(new URL('..', import.meta.url).pathname);
const json = f => JSON.parse(readFileSync(f, 'utf8'));

// Part del temps d'emissió de cada època (a les dades: 3, 33, 20, 15 i 29 %)
const QUOTA = { prehistoria: 0.03, antiguitat: 0.27, medieval: 0.23, moderna: 0.2, contemporania: 0.27 };
const DIES = 200;                  // llargada mínima; s'allarga fins que hagin sonat tots els capítols
const DESCANS = 30 * 86400;        // temps mínim abans de repetir un capítol
const DURADA = [8 * 60, 4 * 3600];   // Fall of Civilizations dura unes tres hores
const PAUSA = 4;
const TRAM = 3;                    // les parts d'una sèrie van seguides, de tres en tres
const ENTRE_TRAMS = 20 * 3600;     // i el tram següent, l'endemà
const FORA = /sneak preview/i;     // promocions

const rang = s => { const m = String(s ?? '').match(/^(-?\d+)(?:-(-?\d+))?$/); return m && [+m[1], +(m[2] ?? m[1])]; };
// Mateixos talls que getEra (index.html)
const epoca = y => (y < -3000 ? 'prehistoria' : y < 500 ? 'antiguitat' : y < 1500 ? 'medieval' : y < 1800 ? 'moderna' : 'contemporania');
const idDe = k => createHash('sha1').update(k).digest('hex').slice(0, 10);

const durades = json('radio/durations.json');
const tots = json('episodes.json').map(e => {
  const clau = `${e.podcast}:${e.id}`, r = rang(e.data_historica), seg = durades[clau] || 0;
  return { e, clau, id: idDe(clau), r, era: r && epoca(r[0]), seg, emet: !!r && !!e.audio && !FORA.test(e.titol) && seg >= DURADA[0] && seg <= DURADA[1] };
});
const perId = new Map(tots.map(x => [x.id, x]));
if (perId.size !== tots.length) throw new Error('Identificadors repetits');
const emissio = tots.filter(x => x.emet);

// Pes de cada font: creix amb les hores que té, però menys que en proporció, perquè les grans no ho omplin tot
const hores = {};
for (const x of emissio) hores[x.e.podcast] = (hores[x.e.podcast] || 0) + x.seg;
const suma = Object.values(hores).reduce((s, h) => s + h ** 0.75, 0);
const FONT = Object.fromEntries(Object.entries(hores).map(([k, h]) => [k, h ** 0.75 / suma]));

// ── Sèries ── [nom, número de part]
const NUM = { one: 1, two: 2, three: 3, four: 4, five: 5, six: 6, i: 1, ii: 2, iii: 3, iv: 4, v: 5, vi: 6, vii: 7, viii: 8, ix: 9, x: 10 };
function part(t) {
  const m = t.match(/^(.*?)[\s:,.(–-]*\b(?:part|pt|ep|episode)\.?\s+(\d+|one|two|three|four|five|six|[ivx]+)\b/i);
  if (!m) return null;
  const n = NUM[m[2].toLowerCase()] ?? +m[2];
  // «The Fall of the Incas: Empire of Gold (Part 1)» → la sèrie és el que hi ha abans dels dos punts
  const nom = (/\((?:part|pt|ep)/i.test(t) && m[1].includes(':') ? m[1].slice(0, m[1].indexOf(':')) : m[1]).trim().toLowerCase();
  return n ? [nom, n] : null;
}
const serieDe = x => { const p = part(x.e.titol); return p && p[0] ? `${x.e.podcast}|${p[0]}` : null; };

function sorteja(inicials) {
  const series = new Map();
  for (const x of emissio) {
    const k = serieDe(x) || x.id;
    (series.get(k) || series.set(k, []).get(k)).push({ x, n: part(x.e.titol)?.[1] || 0 });
  }
  if (process.env.SERIES) for (const b of series.values()) if (b.length > 1) console.log(b.sort((a, c) => a.n - c.n).map(o => `${o.n} ${o.x.e.titol}`).join(' → '));
  const pots = Object.fromEntries(Object.keys(QUOTA).map(k => [k, []]));
  for (const b of series.values()) {
    b.sort((a, c) => a.n - c.n);
    let abans = null;
    for (let i = 0; i < b.length; i += TRAM) {
      const bloc = { xs: b.slice(i, i + TRAM).map(o => o.x), cops: 0, darrer: -Infinity, abans };
      pots[b[0].x.era].push(bloc); abans = bloc;
    }
  }
  const emes = Object.fromEntries([...Object.keys(QUOTA), ...Object.keys(FONT)].map(k => [k, 0]));
  const out = [...inicials];
  let total = 0, ult = inicials.at(-1);
  for (const x of inicials) for (const l of Object.values(pots)) for (const b of l) if (b.xs.includes(x)) { b.cops = 1; b.darrer = 0; }
  const deute = (k, q) => (q * total - emes[k]) / q + Math.random();
  const mes = (l, f) => l.reduce((a, b) => (f(b) > f(a) ? b : a));
  const aPunt = b => !b.abans || (b.abans.cops > b.cops && total - b.abans.darrer >= ENTRE_TRAMS);
  while (total < DIES * 86400 || Object.values(pots).some(l => l.some(b => !b.cops))) {
    const era = mes(Object.keys(QUOTA).filter(k => k !== ult?.era && pots[k].length), k => deute(k, QUOTA[k]));
    let lliures = pots[era].filter(b => total - b.darrer >= DESCANS && aPunt(b));
    if (!lliures.length) lliures = [pots[era].filter(b => !b.abans).reduce((a, b) => (b.darrer < a.darrer ? b : a))];
    const altres = lliures.filter(b => b.xs[0].e.podcast !== ult?.e.podcast);
    if (altres.length) lliures = altres;
    // Primer els que han sonat menys, de qualsevol font: si una font d'aquesta època s'ha esgotat, no es repeteix mentre en quedin de nous
    const min = Math.min(...lliures.map(b => b.cops));
    lliures = lliures.filter(b => b.cops === min);
    const font = mes([...new Set(lliures.map(b => b.xs[0].e.podcast))], k => deute(k, FONT[k]));
    const punts = b => (b.xs[0].e.tematiques || []).filter(t => ult?.e.tematiques?.includes(t)).length;
    const bloc = lliures.filter(b => b.xs[0].e.podcast === font).map(b => [Math.random(), b]).sort((a, b) => a[0] - b[0]).slice(0, 12)
      .map(b => b[1]).reduce((a, b) => (punts(b) < punts(a) ? b : a));
    for (const x of bloc.xs) { out.push(x); emes[era] += x.seg; emes[font] += x.seg; total += x.seg; ult = x; }
    bloc.cops++; bloc.darrer = total;
  }
  return out;
}

if (process.argv.includes('--new')) {
  const ara = Math.floor(Date.now() / 1000);
  let inici = ara, conserva = [];
  if (existsSync('radio/schedule.json') && !process.argv.includes('--reset')) {
    const g = json('radio/schedule.json'), cicle = g.items.reduce((s, i) => s + i[1], 0);
    let t = ara - ((ara - g.inici) % cicle), i = 0;
    while (t + g.items[i][1] <= ara) t += g.items[i++][1];
    inici = t;
    for (; t < ara + 86400; i = (i + 1) % g.items.length) { conserva.push(g.items[i]); t += g.items[i][1]; }
  }
  const fixos = conserva.map(([id]) => perId.get(id)).filter(Boolean);
  if (fixos.length !== conserva.length) throw new Error('Hi ha capítols ja programats que no són a les dades');
  const items = sorteja(fixos).map((x, i) => (i < conserva.length ? conserva[i] : [x.id, x.seg + PAUSA]));
  writeFileSync('radio/schedule.json', JSON.stringify({ inici, items }).replace(/\],\[/g, '],\n['));
  const s = items.reduce((t, i) => t + i[1], 0);
  console.log(`Graella: ${items.length} emissions, ${(s / 86400).toFixed(0)} dies, ${new Set(items.map(i => i[0])).size} capítols diferents de ${emissio.length}`);
  const part100 = f => (100 * items.reduce((t, [id, d]) => t + (f(perId.get(id)) ? d : 0), 0) / s).toFixed(1);
  for (const k in QUOTA) console.log(`  ${k}: ${part100(x => x.era === k)} %`);
  console.log(' ', Object.keys(FONT).sort((a, b) => FONT[b] - FONT[a]).map(k => `${k} ${part100(x => x.e.podcast === k)}`).join(' · '));
}

// ── Capítols semblants ── pes dels noms propis compartits segons com són de rars, lloc, regió i temes, i proximitat en el temps
const NOMS = /\p{Lu}[\p{L}’']+/gu;
const COMU = new Set('the and with part episode interview professor history podcast prof doctor this that what when how why who where his her their its was were from for but not new great old war empire king queen world age life death rise fall first last after before into over under our your are you did they about tom dominic william anita dan matt lewis janega eleanor tristan hughes patrick melvyn bragg guests university book author join joins joined talk talks episodes discuss tell tells series century emperor battle story origins secrets mystery truth explained saint saints imperial work works ship ships ancient medieval modern golden emperors greatest real legend legends daily high speed race making unmaking life lives times early late dark power people worst best'.split(' '));
const mots = t => [...new Set((t || '').normalize('NFC').match(NOMS) || [])].map(w => norm(w).replace(/[’']s?$/, '')).filter(w => w.length > 3 && !COMU.has(w)).map(arrel);
const trets = x => {
  const e = x.e, t = new Map();
  const amb = new Set(mots([...(e.ponents || [])].join(' ')));
  for (const w of mots(e.descripcio)) if (!amb.has(w)) t.set('w:' + w, 0.8);
  for (const w of mots(e.titol)) t.set('w:' + w, 3);
  if (e.lloc) t.set('l:' + e.lloc.nom, 1);
  for (const k of e.tematiques || []) t.set('t:' + k, 0.6);
  for (const k of e.regions || []) t.set('r:' + k, 0.8);
  return t;
};
const index = new Map();
for (const x of tots) for (const k of (x.t = trets(x)).keys()) (index.get(k) || index.set(k, []).get(k)).push(x);
const mig = r => (r[0] + r[1]) / 2;
function semblants(x) {
  const p = new Map();
  for (const [k, w] of x.t) {
    const l = index.get(k);
    if (l.length > 2500) continue;
    const v = Math.log(tots.length / l.length);
    for (const y of l) if (y !== x) p.set(y, (p.get(y) || 0) + v * Math.min(w, y.t.get(k)) + (w === 3 && y.t.get(k) === 3 && l.length < 60 ? v : 0));
  }
  const s = serieDe(x);
  const llista = [...p].map(([y, v]) => {
    if (s && serieDe(y) === s) v += 20;
    if (x.r && y.r) v += 6 * Math.exp(-Math.abs(mig(x.r) - mig(y.r)) / Math.max(40, (2030 - mig(x.r)) / 12));
    return [y, v];
  }).sort((a, b) => b[1] - a[1]);
  // Quatre, i com a molt dos de cada font, per descobrir-ne d'altres
  const out = [], vistos = new Set([x.e.titol.toLowerCase()]), perFont = {};
  for (const [y] of llista) {
    const t = y.e.titol.toLowerCase(), f = y.e.podcast;
    if (vistos.has(t) || (perFont[f] || 0) >= 2) continue;
    vistos.add(t); perFont[f] = (perFont[f] || 0) + 1; out.push(y);
    if (out.length === 4) break;
  }
  return out;
}

// ── Països que es pinten al mapa quan no hi ha un lloc concret: els que anomena el títol ──
const PAISOS = { EG: /egypt|pharaoh/i, CN: /\bchin(a|ese)\b|\b(ming|qing|tang|song) dynasty|\bmao\b|deng xiaoping|zhou enlai/i, JP: /japan|samurai|shogun/i, KR: /\bkorea/i, KP: /\bkorea/i, FR: /\bfrance\b|\bfrench\b|napoleon/i, DE: /german|prussia|weimar|\bnazis?\b|hitler/i, RU: /russia|soviet|tsar|stalin\b|bolshevik/i, UA: /ukrain/i, IE: /ireland|\birish\b/i, GB: /\bbritain\b|\bengland\b|\benglish\b|scotland|scottish|\bwales\b|tudor|anglo-saxon/i, IT: /\bital(y|ian)/i, GR: /\bgree(ce|ks?)\b|\bathen(s|ian)|\bsparta/i, ES: /\bspain\b|\bspanish civil/i, PT: /portug/i, NL: /\bdutch\b|netherlands/i, SE: /swed(en|ish)/i, DK: /denmark|danish/i, PL: /poland|\bpolish\b/i, HU: /hungar/i, AT: /austria/i, IN: /\bindian? (?!ocean)|\bindia\b|mughal|\braj\b/i, PK: /pakistan/i, AF: /afghan/i, IR: /\biran|persia/i, IQ: /\biraq|mesopotamia|babylon|assyria/i, TR: /turk(ey|ish)|ottoman|hittite/i, PS: /palestin|israel|\bgaza\b/i, IL: /palestin|israel|\bgaza\b/i, SY: /\bsyria/i, MX: /mexic|aztec/i, CU: /\bcuba/i, HT: /haiti/i, AR: /argentin|per[oó]n\b|evita/i, BR: /brazil/i, CL: /\bchile/i, PE: /\bperu\b|\binca/i, CO: /colombia/i, VN: /vietnam/i, MN: /mongol/i, ET: /ethiopia/i, ZA: /south africa|apartheid|mandela|\bzulu/i, CD: /\bcongo/i, NG: /nigeria/i, GH: /\bghana/i, KE: /\bkenya/i, DZ: /algeria/i, US: /\bamerica(n|ns)?\b(?<!(latin|south|central) americas?n?)|united states|\bUSA?\b|lincoln|kennedy|\bJFK\b|nixon|watergate/, CA: /canad/i, AU: /austral/i, MM: /\bburma|myanmar/i, KH: /cambodia|khmer/i, ID: /indonesia/i };
const DEFECTE = { 'history-of-egypt': ['EG'], 'china-history': ['CN'], 'history-of-persia': ['IR'] };
function zona(e) {
  if (e.lloc) return { punt: [e.lloc.lat, e.lloc.lon], formes: [] };
  const l = Object.keys(PAISOS).filter(k => PAISOS[k].test(e.titol));
  return { formes: l.length ? l : DEFECTE[e.podcast] || [] };
}

const cops = new Map();
for (const { e } of tots) if (e.lloc) cops.set(e.lloc.nom, (cops.get(e.lloc.nom) || 0) + 1);
const curt = x => ({ titol: x.e.titol, font: x.e.podcast, rang: x.r, clau: x.clau });
rmSync('radio/f', { recursive: true, force: true });
mkdirSync('radio/f', { recursive: true });
const ids = new Set(json('radio/schedule.json').items.map(i => i[0]));
for (const id of ids) {
  const x = perId.get(id);
  if (!x) throw new Error(`La graella té un capítol que no és a les dades: ${id}`);
  const { e } = x;
  writeFileSync(`radio/f/${id}.json`, JSON.stringify({
    ...curt(x), era: x.era, audio: e.audio, enllac: e.enllac, descripcio: e.descripcio || undefined, ...zona(e),
    lloc: e.lloc && [e.lloc.nom, cops.get(e.lloc.nom)], regions: e.regions, tematiques: e.tematiques,
    emes: e.data_emissio, veus: e.ponents, semblants: semblants(x).map(curt),
  }));
}
const segons = [...ids].reduce((t, id) => t + perId.get(id).seg, 0);
writeFileSync('radio/f/totals.json', JSON.stringify({ capitols: ids.size, hores: Math.round(segons / 3600), dies: Math.floor(segons / 86400), fonts: new Set([...ids].map(i => perId.get(i).e.podcast)).size }));
console.log(`${ids.size} fitxes a radio/f, ${Math.round(segons / 3600)} hores (${Math.floor(segons / 86400)} dies)`);
