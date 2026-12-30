// Roda no GitHub Actions: busca os Shorts em alta e grava radar.json.
import { createRequire } from 'node:module';
import { readFile, writeFile } from 'node:fs/promises';
const { buscar, seg } = createRequire(import.meta.url)('./radar.js');
const chave = process.env.YOUTUBE_API_KEY;
if (!chave) { console.error('Falta o segredo YOUTUBE_API_KEY no repositório.'); process.exit(1); }
const CATS = ['geral', 'fofoca', 'politica', 'futebol', 'humor', 'curiosidades', 'games', 'musica', 'tv', 'noticias', 'familia'];
const vistos = new Map();
let erros = 0;
for (const cat of CATS) {
  try {
    for (const v of (await buscar({ chave, cat, horas: 48 })).slice(0, 12)) if (!vistos.has(v.id) || vistos.get(v.id).cat === 'geral') vistos.set(v.id, v);
  } catch (e) { erros++; console.error(cat, e.motivo || '', e.message); }
}
if (!vistos.size) { console.error('Nenhum vídeo encontrado. O radar anterior foi mantido.'); process.exit(erros ? 1 : 0); }
// Vídeos longos em alta no Brasil (lista oficial, 1 unidade de cota por página).
const longos = []; let pg = '';
for (let i = 0; i < 4; i++) {
  try {
    const r = await fetch('https://www.googleapis.com/youtube/v3/videos?' + new URLSearchParams({ part: 'snippet,statistics,contentDetails', chart: 'mostPopular', regionCode: 'BR', maxResults: '50', ...(pg ? { pageToken: pg } : {}) }), { headers: { 'X-Goog-Api-Key': chave } }), j = await r.json();
    if (!r.ok) throw new Error(j.error?.message || r.status);
    for (const v of j.items || []) { const d = seg(v.contentDetails?.duration), h = Math.max(1, (Date.now() - Date.parse(v.snippet.publishedAt)) / 36e5), n = +v.statistics?.viewCount || 0; if (d > 180 && v.snippet.liveBroadcastContent !== 'live') longos.push({ id: v.id, titulo: v.snippet.title, canal: v.snippet.channelTitle, dur: d, publicado: v.snippet.publishedAt, total: n, hora: Math.round(n / h) }); }
    pg = j.nextPageToken; if (!pg) break;
  } catch (e) { console.error('longos', e.message); break; }
}
// O que está em alta em cada tema do site (duas vezes por dia, para caber na cota de buscas).
const TEMAS = { animais: 'animais curiosidades', espaco: 'espaço planetas nasa', corpo: 'corpo humano curiosidades', geografia: 'geografia países curiosidades', historia: 'história curiosidades', ciencia: 'ciência experimento', esportes: 'esporte futebol lance', cinema: 'filmes séries', comida: 'comida receita', brasil: 'brasil cidades curiosidades' };
const alta = {}, h0 = new Date().getUTCHours();
if (h0 < 4 || (h0 >= 13 && h0 < 18) || process.env.TUDO) for (const [k, t] of Object.entries(TEMAS)) { try { alta[k] = (await buscar({ chave, termo: t, horas: 120 })).slice(0, 12).map(v => v.titulo); } catch (e) { console.error(k, e.message); } }
const antigo = JSON.parse(await readFile('radar.json', 'utf8').catch(() => '{}'));
const m = new Map((antigo.horas || []).map(x => [x[0], x])), ini = Date.now() - 21 * 864e5;
for (const [f, xs] of [['s', [...vistos.values()]], ['v', longos]]) for (const v of xs) m.set(v.id, [v.id, f, Date.parse(v.publicado), Math.max(v.hora, m.get(v.id)?.[3] || 0)]);
const horas = [...m.values()].filter(x => x[2] > ini).sort((a, b) => b[2] - a[2]).slice(0, 2500);
await writeFile('radar.json', JSON.stringify({ at: Date.now(), fonte: 'Números da API oficial do YouTube.', videos: [...vistos.values()].sort((a, b) => b.hora - a.hora), longos, horas, alta: { ...(antigo.alta || {}), ...alta }, temas: antigo.temas || [] }, null, 1));
console.log(`${vistos.size} Shorts e ${longos.length} vídeos gravados, ${horas.length} horários.`);
