// O Vigia: lê os números públicos do canal, compara com o mercado e tira lições para a fábrica.
// Roda no GitHub Actions a cada 30 minutos. Grava canal.json na branch "dados". Nunca publica nada.
import { readFile, writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';
const { seg } = createRequire(import.meta.url)('./radar.js');
const H = 36e5, DIA = 864e5;
const med = a => { const s = [...a].sort((x, y) => x - y); return s.length ? s.length % 2 ? s[s.length >> 1] : (s[s.length / 2 - 1] + s[s.length / 2]) / 2 : 0; };
const nz = t => String(t).toLowerCase().normalize('NFD').replace(/[^a-z0-9]+/g, ' ').trim();
const NOME = { novela: 'novelinha', react: 'react', dia: 'assuntos do dia', short: 'Short de curiosidade', video: 'vídeo longo', quiz: 'quiz', corrida: 'corrida de dados', escolha: 'isso ou aquilo' };
// Short: até 3 minutos e em pé (ou quadrado). O resto é vídeo.
export const formatoDe = (dur, p) => dur > 180 || (+p?.embedWidth > +p?.embedHeight) ? 'video' : 'short';
export const tipoDe = (t, dur) => /\bcap(\.|itulo|ítulo)?\s*\d/i.test(t) ? 'novela' : /react|reag/i.test(t) ? 'react' : /assuntos (de|do)|resumo do dia/i.test(t) ? 'dia' : /quiz|perguntas|teste (rápido|de)|adivinhe|complete a palavra|diga .+ com a letra|de a a z|ache o diferente|quantos (quadrados|você)/i.test(t) ? 'quiz' : dur > 180 ? 'video' : 'short';
// Views nas primeiras 24 horas: é a comparação justa entre vídeo novo e vídeo velho.
export function primeiroDia(v) {
  const r = (v.r || []).filter(x => x[0] - v.em <= 26 * H), u = r.at(-1);
  if (u && u[0] - v.em >= 20 * H) return u[1];
  return null;
}
export function licoes(vs, radar, agora = Date.now()) {
  const o = [], P = vs.map(v => ({ ...v, p: v.v24 ?? null })).filter(v => v.p != null), geral = med(P.map(v => v.p));
  const compara = (nome, chave) => {
    const g = {}; for (const v of P) (g[chave(v)] ??= []).push(v.p);
    const xs = Object.entries(g).filter(([, a]) => a.length >= 3).map(([k, a]) => [k, med(a), a.length]).sort((a, b) => b[1] - a[1]);
    if (P.length >= 6 && xs.length > 1 && xs[0][1] > xs.at(-1)[1] * 1.25) o.push({ de: 'canal', t: nome(xs[0], xs.at(-1)) });
  };
  compara((a, b) => `${NOME[a[0]]} rende ${(a[1] / Math.max(1, b[1])).toFixed(1).replace('.', ',')} vezes mais que ${NOME[b[0]]} no primeiro dia`, v => v.tipo);
  compara((a) => `postar ${a[0]} dá mais views no primeiro dia`, v => { const h = new Date(v.em - 3 * H).getUTCHours(); return h < 12 ? 'de manhã' : h < 17 ? 'à tarde' : 'à noite'; });
  compara((a) => `título ${a[0]} vai melhor neste canal`, v => v.t.length <= 45 ? 'curto, até 45 letras,' : 'mais longo, acima de 45 letras,');
  const R = (radar?.videos || []).filter(v => v.hora > 0);
  if (R.length >= 12) {
    const c = {}; for (const v of R) (c[v.cat] ??= []).push(v.hora);
    const cs = Object.entries(c).filter(([k, a]) => a.length >= 3 && k !== 'geral').map(([k, a]) => [k, med(a)]).sort((a, b) => b[1] - a[1]);
    if (cs.length > 1) o.push({ de: 'mercado', t: `hoje os Shorts de ${cs[0][0]} e ${cs[1][0]} são os que mais crescem por hora no Brasil` });
    const top = [...R].sort((a, b) => b.hora - a.hora).slice(0, 20);
    o.push({ de: 'mercado', t: `os 20 Shorts mais fortes têm cerca de ${Math.round(med(top.map(v => v.dur)))} segundos` });
    o.push({ de: 'mercado', t: `o título típico deles tem ${Math.round(med(top.map(v => v.titulo.replace(/#\S+/g, '').trim().length)))} letras` });
  }
  return { lista: o, medidos: P.length, precisa: 6, geral, em: agora };
}
// Estado real da cota de imagens: ok, fim ou erro.
async function cota() {
  const c = (await readFile('/tmp/ia.cod', 'utf8').catch(() => '')).trim(), t = await readFile('/tmp/ia.json', 'utf8').catch(() => '');
  const e = c === '200' ? 'ok' : /4006|3036|daily free allocation/.test(t) ? 'fim' : 'erro';
  console.log(`cota de imagens: ${e} (${c}) ${e === "erro" ? t.slice(0, 200) : ""}`); return { e, em: Date.now() };
}
export async function rodar({ chave, f = fetch, agora = Date.now(), antigo = {}, radar = {}, fila = [], semente = '' }) {
  const api = async (rota, p) => { const r = await f('https://www.googleapis.com/youtube/v3/' + rota + '?' + new URLSearchParams(p), { headers: { 'X-Goog-Api-Key': chave } }), j = await r.json().catch(() => ({})); if (!r.ok) throw new Error(`${rota}: ${j.error?.errors?.[0]?.reason || r.status}`); return j; };
  let id = antigo.canal?.id;
  if (!id) { if (!semente) throw new Error('Nenhum vídeo publicado ainda para achar o canal.'); id = (await api('videos', { part: 'snippet', id: semente })).items?.[0]?.snippet.channelId; if (!id) throw new Error('Não achei o canal a partir do vídeo publicado.'); }
  const c = (await api('channels', { part: 'snippet,statistics,contentDetails', id })).items?.[0]; if (!c) throw new Error('Canal não encontrado.');
  const ids = []; let pg = '';
  for (let i = 0; i < 2; i++) { const r = await api('playlistItems', { part: 'contentDetails', playlistId: c.contentDetails.relatedPlaylists.uploads, maxResults: '50', ...(pg ? { pageToken: pg } : {}) }).catch(e => { if (/notFound/i.test(e.message)) return { items: [] }; throw e; }); ids.push(...r.items.map(x => x.contentDetails.videoId)); pg = r.nextPageToken; if (!pg) break; }
  const vs = []; for (let i = 0; i < ids.length; i += 50) vs.push(...((await api('videos', { part: 'snippet,statistics,contentDetails,player', maxWidth: '720', id: ids.slice(i, i + 50).join(','), maxResults: '50' })).items || []));
  const an = Object.fromEntries((antigo.videos || []).map(v => [v.id, v]));
  const videos = vs.map(v => {
    const a = an[v.id] || {}, t = v.snippet.title, em = Date.parse(v.snippet.publishedAt), dur = seg(v.contentDetails?.duration), n = +v.statistics?.viewCount || 0;
    const q = fila.find(x => (x.pagina?.titulos || []).some(k => nz(k) === nz(t))), tipo = a.tipo || (q ? q.novela ? 'novela' : q.react ? 'react' : q.tema?.tipo === 'assuntos do dia' ? 'dia' : ['quiz', 'corrida', 'escolha'].includes(q.tema?.tipo) ? q.tema.tipo : q.formato === 'video' ? 'video' : 'short' : tipoDe(t, dur));
    const novo = agora - em < 3 * DIA, r = [...(a.r || [])]; if (!r.length || novo || agora - r.at(-1)[0] > 20 * H) r.push([agora, n]);
    const o = { id: v.id, t, em, dur, tipo, f: formatoDe(dur, v.player), cat: a.cat || q?.tema?.cat || '', novela: a.novela || q?.novela?.id || '', v: n, l: +v.statistics?.likeCount || 0, c: +v.statistics?.commentCount || 0, r: r.slice(-160) };
    const ref = [...o.r].reverse().find(x => agora - x[0] >= 5 * H) || [em, 0]; o.ritmo = Math.max(0, Math.round((n - ref[1]) / Math.max(1, (agora - ref[0]) / H) * 10) / 10);
    const p = a.v24 ?? primeiroDia(o); if (p != null) o.v24 = p; return o;
  }).sort((a, b) => b.em - a.em);
  const d = new Date(agora - 3 * H).toISOString().slice(0, 10), ins = +c.statistics.subscriberCount || 0, tot = Math.max(+c.statistics.viewCount || 0, videos.reduce((s, v) => s + v.v, 0)); // o total do canal demora a atualizar no YouTube
  const curva = [...(antigo.curva || []), [agora, tot, ins, videos.length]].slice(-900);
  const hist = Object.fromEntries(Object.entries({ ...(antigo.hist || {}), [d]: [ins, tot] }).sort().slice(-90)), lic = licoes(videos, radar, agora);
  // Diário: uma entrada por dia, com o que mudou de lição.
  const di = [...(antigo.diario || [])], txt = lic.lista.map(x => x.t); if (di[0]?.d === d) di[0] = { d, t: txt }; else di.unshift({ d, t: txt });
  return { em: agora, canal: { id, nome: c.snippet.title, inscritos: ins, views: tot }, videos, hist, curva, licoes: lic, diario: di.slice(0, 30), leituras: (antigo.leituras || 0) + 1 };
}
if (import.meta.url === pathToFileURL(process.argv[1] || '').href) {
  const le = async p => JSON.parse(await readFile(p, 'utf8').catch(() => 'null')), chave = (process.env.YOUTUBE_API_KEY || '').trim();
  if (!chave) { console.error('Falta o segredo YOUTUBE_API_KEY no repositório.'); process.exit(1); }
  const pub = Object.values(await le('publicados.json') || {}).map(x => x.yt).filter(Boolean);
  try { const r = await rodar({ chave, antigo: await le('/tmp/dados/canal.json') || {}, radar: await le('radar.json') || {}, fila: await le('/tmp/fila.json') || [], semente: pub[0] }); r.imagens = await cota(); await writeFile('/tmp/dados/canal.json', JSON.stringify(r)); console.log(`${r.canal.nome}: ${r.canal.inscritos} inscritos, ${r.videos.length} vídeos, ${r.licoes.lista.length} lições`); } catch (e) { console.error(e.message); process.exit(1); }
}
