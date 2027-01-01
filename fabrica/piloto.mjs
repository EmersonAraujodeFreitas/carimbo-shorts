// Piloto automático: quando não sobra nada programado no canal, faz vídeos com o que está em alta e programa nos picos.
// Só trabalha quando o dono liga em Ajustes. Uso: node fabrica/piloto.mjs PASTA_DO_ESTADO
import { readFile, writeFile } from 'node:fs/promises';
import { pathToFileURL } from 'node:url';
import { explica } from './publicar.mjs';
const H = 36e5, CANAL = 'UCnNKqYRZ_k6Iuz2D4wBgW0w', CAT = { geral: '24', fofoca: '24', politica: '25', futebol: '17', humor: '23', curiosidades: '27', games: '20', musica: '10', tv: '24', noticias: '25', familia: '22' };
// A estratégia do canal em 7 vídeos: 4 seguem o que estiver em alta na hora, qualquer que seja o assunto; os outros são o tema que mais rende (bandeiras, sempre com um desafio diferente), modelos em alta e 1 vídeo longo para somar horas.
const BAND = ['bandeiras-zoom', 'bandeiras-iguais', 'bandeiras-pb', 'bandeiras-americas', 'bandeiras-europa', 'bandeiras-africa', 'bandeiras-asia', 'bandeiras'], MOLD = ['pais', 'palavra', 'olho', 'soma', 'letra', 'escrita', 'conta', 'az'], LONG = ['bandeiras-zoom', 'pais', 'bandeiras-iguais', 'olho', 'bandeiras-pb', 'escrita'];
export const RECEITA = [
  { tipo: 'short', hype: 1, universo: '', medida: 'pe-60', n: 'Assunto mais falado' },
  { tipo: 'quiz', hype: 1, universo: 'atual', medida: 'pe-60', n: 'Quiz do que está em alta' },
  { tipo: 'quiz', de: BAND, medida: 'pe-60', n: 'Bandeiras, desafio novo' },
  { tipo: 'short', hype: 1, universo: '', medida: 'pe-60', n: 'Assunto mais falado' },
  { tipo: 'quiz', de: LONG, medida: 'deitado-480', n: 'Vídeo longo' },
  { tipo: 'dia', universo: '', medida: 'pe-60', n: 'Assuntos do dia' },
  { tipo: 'quiz', de: MOLD, medida: 'pe-60', n: 'Modelo em alta' }];
// O assunto mais quente do termômetro que já passou na revisão e que o piloto não fez nos últimos 7 dias.
export function daVez(hype, feitos, agora, min = 45, tipo = '') {
  if (!hype?.temas || agora - hype.em > 6 * H) return null;
  return hype.temas.filter(t => t.ok === true && t.ia && t.nota >= min && !(agora - (feitos[t.k] || 0) < 7 * 24 * H)).map(t => [t.nota + (t.sobe || 0) + (t.formato === tipo ? 8 : 0), t]).sort((a, b) => b[0] - a[0])[0]?.[1] || null;
}
export const pede = vez => { const r = RECEITA[vez % RECEITA.length], volta = Math.floor(vez / RECEITA.length); return { ...r, universo: r.de ? r.de[(volta + (r.pulo || 0)) % r.de.length] : r.universo }; };
// Nunca repete título do canal: usa outra opção da fábrica ou ganha um número de série.
export const inedito = (ops, usados) => { const u = new Set(usados.map(nz)), l = ops.find(t => !u.has(nz(t))); if (l) return l; let k = 2; while (u.has(nz(`${ops[0].slice(0, 84)} Parte ${k}`))) k++; return `${ops[0].slice(0, 84)} | Parte ${k}`; };
const br = t => new Date(t - 3 * H), nz = t => String(t).toLowerCase().normalize('NFD').replace(/[^a-z0-9]+/g, ' ').trim();
// Horas fortes para Shorts: quando os vídeos em alta foram postados, pesado pela velocidade deles. Igual ao site.
export function picos(horas) {
  const xs = (horas || []).filter(x => x[1] === 's'); if (xs.length < 20) return [12, 18, 21];
  const b = Array(24).fill(0); for (const x of xs) b[br(x[2]).getUTCHours()] += Math.sqrt(Math.max(1, x[3]));
  const l = b.map((v, i) => v * .5 + b[(i + 23) % 24] * .25 + b[(i + 1) % 24] * .25), r = [];
  for (const [i] of l.map((v, i) => [i, v]).filter(([i]) => i >= 8 && i <= 22).sort((a, c) => c[1] - a[1])) { if (r.every(z => Math.abs(z - i) >= 3)) r.push(i); if (r.length === 3) break; }
  return r;
}
// Próximo pico livre, a pelo menos 30 minutos daqui e 1 hora de qualquer outro vídeo.
export function vaga(hs, ocupados, agora) {
  const d0 = br(agora); d0.setUTCHours(0, 0, 0, 0);
  for (let d = 0; d < 14; d++) for (const h of [...hs].sort((a, b) => a - b)) { const t = +d0 + 3 * H + d * 24 * H + h * H; if (t > agora + H / 2 && ocupados.every(o => Math.abs(o - t) >= H)) return t; }
  throw new Error('Sem horário livre.');
}
const HORAS = Array.from({ length: 15 }, (_, i) => i + 8);
export async function rodar({ E, env, f = fetch, radar, hype = null, agora = Date.now(), espera = ms => new Promise(r => setTimeout(r, ms)) }) {
  const nota = (t, tipo = 'info') => { E.log = [{ em: agora, t, tipo }, ...(E.log || [])].slice(0, 40); console.log(t); }, lim = k => String(env[k] || '').replace(/^[\s"']+|[\s"',]+$/g, ''), fim = (e, m) => { E.estado = e; E.msg = m; E.em = agora; return E; };
  E.fila ??= []; E.pubs ??= {}; E.pordia ??= 2;
  if (env.ACAO === 'ligar') { E.pordia = Math.max(1, Math.min(3, +env.PORDIA || 2)); if (!E.ligado) { E.ligado = true; E.desde = agora; E.falhas = 0; E.pausa = 0; nota('Piloto ligado.'); } else nota(`Ritmo mudado para ${E.pordia} por dia.`); }
  if (env.ACAO === 'furar' || env.ACAO === 'naofurar') { E.furar = env.ACAO === 'furar'; nota(E.furar ? 'Fura-fila do hype ligado.' : 'Fura-fila do hype desligado.'); }
  E.hype ??= {}; for (const k in E.hype) if (agora - E.hype[k] > 14 * 24 * H) delete E.hype[k];
  if (env.ACAO === 'desligar') { E.ligado = false; nota('Piloto desligado.'); }
  if (!E.ligado && env.ACAO !== 'testar') return fim('desligado', 'Desligado.');
  const id = lim('YT_CLIENT_ID'), seg = lim('YT_CLIENT_SECRET'), rt = lim('YT_REFRESH_TOKEN');
  if (!id || !seg || !rt) return fim('semchave', 'Falta a chave do YouTube para publicar sem você por perto.');
  const tr = await (await f('https://oauth2.googleapis.com/token', { method: 'POST', body: new URLSearchParams({ client_id: id, client_secret: seg, refresh_token: rt, grant_type: 'refresh_token' }) })).json();
  if (!tr.access_token) return fim('chaveruim', explica(tr, id, seg, rt).slice(0, 500));
  const A = 'https://www.googleapis.com/youtube/v3/', HY = { Authorization: 'Bearer ' + tr.access_token }, j = async (u, o) => { const r = await f(u, { headers: HY, ...o }), b = await r.json().catch(() => ({})); if (!r.ok) throw new Error('YouTube: ' + (b.error?.message || r.status)); return b; };
  const canal = (await j(A + 'channels?part=contentDetails,snippet&mine=true')).items?.[0];
  if (canal?.id !== CANAL) return fim('chaveruim', `A chave é do canal "${canal?.snippet?.title || 'sem nome'}", e não do CarimbooN. Nada foi enviado.`);
  // tudo que já está no canal, inclusive o que você programou pelo site
  const vs = []; let pg = ''; for (let k = 0; k < 3; k++) { const r = await j(A + 'playlistItems?part=contentDetails&maxResults=50&playlistId=' + canal.contentDetails.relatedPlaylists.uploads + (pg ? '&pageToken=' + pg : '')).catch(e => { if (/not ?found|cannot be found/i.test(e.message)) return { items: [] }; throw e; }), ids = r.items.map(x => x.contentDetails.videoId); if (ids.length) vs.push(...(await j(A + 'videos?part=snippet,status&id=' + ids.join(','))).items); pg = r.nextPageToken; if (!pg) break; }
  const marcados = vs.map(v => Date.parse(v.status.publishAt || 0)).filter(t => t > agora), ocup = [...marcados, ...vs.filter(v => v.status.privacyStatus === 'public').map(v => Date.parse(v.snippet.publishedAt))], base = `https://raw.githubusercontent.com/${env.GITHUB_REPOSITORY}/videos/`;
  const rq = await f(base + 'fila.json?t=' + agora), fila = rq.ok ? await rq.json() : [], hs = picos(radar?.horas);
  // teste: só lê, não faz nem envia nada
  if (!E.ligado) return fim('desligado', `Chave do YouTube conferida. ${marcados.length} programado${marcados.length === 1 ? '' : 's'} no canal.`);
  // 1. o que a fábrica já entregou
  for (const p of [...E.fila]) {
    const x = fila.find(x => x.pedido === p.pedido); if (!x || E.pubs[x.id]) { if (x) E.fila = E.fila.filter(q => q !== p); else if (agora - p.em > 3.5 * H) { E.fila = E.fila.filter(q => q !== p); E.falhas = (E.falhas || 0) + 1; nota(`A fábrica não terminou: ${p.n}.`, 'ruim'); } continue; }
    const ops = x.pagina.titulos.map(t => t.replace(/[<>]/g, '').slice(0, 100)), igual = vs.find(v => v.snippet.tags?.includes('id-' + x.id) || ops.some(t => nz(t) === nz(v.snippet.title)) && Date.parse(v.snippet.publishedAt) > x.em), titulo = igual?.snippet.title || inedito(ops, [...vs.map(v => v.snippet.title), ...Object.values(E.pubs).map(p => p.t || '')]);
    if (igual) { E.pubs[x.id] = { yt: igual.id, quando: igual.status.publishAt || '', t: titulo }; E.fila = E.fila.filter(q => q !== p); continue; }
    if (!x.rh?.aprovado) { E.pubs[x.id] = { fora: 1, t: titulo }; E.fila = E.fila.filter(q => q !== p); E.falhas = (E.falhas || 0) + 1; nota(`Sem aprovação do RH, não vai ao ar: "${titulo}".`, 'ruim'); continue; }
    const vr = await f(base + encodeURIComponent(x.video)); if (!vr.ok) throw new Error('Não achei o arquivo do vídeo.');
    const bytes = Buffer.from(await vr.arrayBuffer()), quando = vaga(p.fura ? HORAS : hs, ocup, agora), limpo = t => String(t).replace(/[<>]/g, '');
    const ini = await f('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status', { method: 'POST', headers: { ...HY, 'Content-Type': 'application/json; charset=UTF-8', 'X-Upload-Content-Type': 'video/mp4', 'X-Upload-Content-Length': String(bytes.length) }, body: JSON.stringify({ snippet: { title: limpo(titulo), description: limpo(`${x.pagina.descricao}\n\n${x.pagina.hashtags.join(' ')}`).slice(0, 4500), tags: [...x.pagina.busca.slice(0, 10), 'id-' + x.id], categoryId: CAT[x.tema.cat] || '24', defaultLanguage: 'pt-BR', defaultAudioLanguage: 'pt-BR' }, status: { privacyStatus: 'private', publishAt: new Date(quando).toISOString(), selfDeclaredMadeForKids: false, containsSyntheticMedia: !!x.realista } }) });
    if (!ini.ok) throw new Error('O YouTube recusou o envio: ' + (await ini.text()).replace(/\s+/g, ' ').slice(0, 220));
    const v = await j(ini.headers.get('location'), { method: 'PUT', headers: { ...HY, 'Content-Type': 'video/mp4' }, body: bytes });
    E.pubs[x.id] = { yt: v.id, quando: v.status?.publishAt || '', t: titulo, em: agora }; E.fila = E.fila.filter(q => q !== p); E.falhas = 0; ocup.push(quando); marcados.push(quando);
    const z = br(quando).toISOString(); nota(v.status?.publishAt ? `Programado para ${z.slice(8, 10)}/${z.slice(5, 7)}/${z.slice(0, 4)} às ${z.slice(11, 16)}: "${titulo}".` : `Enviado, mas sem data. Confira no Studio: "${titulo}".`, 'bom');
    // Em Shorts a miniatura só entra depois do processamento. Se não der, o vídeo segue com a capa do YouTube.
    if (x.mini) try { const mi = Buffer.from(await (await f(base + encodeURIComponent(x.mini))).arrayBuffer()); for (let k = 0; k < 24; k++) { const s = (await j(A + 'videos?part=processingDetails&id=' + v.id)).items?.[0]?.processingDetails?.processingStatus; if (s !== 'processing') break; await espera(15e3); } const r = await f('https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId=' + v.id, { method: 'POST', headers: { ...HY, 'Content-Type': 'image/jpeg' }, body: mi }); if (!r.ok) nota('A miniatura não entrou. Coloque pelo site.', 'info'); } catch { }
  }
  const ks = Object.keys(E.pubs); for (const k of ks.slice(0, Math.max(0, ks.length - 120))) delete E.pubs[k];
  if (E.fila.length) return fim('produzindo', `${E.fila.length} vídeo${E.fila.length > 1 ? 's' : ''} sendo feito${E.fila.length > 1 ? 's' : ''} seguindo a estratégia.`);
  const manda = async (r, k, extra = {}) => {
    const pedido = `piloto${agora.toString(36)}${k}`, t = r.hype ? daVez(hype, E.hype, agora, extra.fura ? 65 : 45, r.tipo) : null, inputs = { tipo: r.tipo, universo: t && r.tipo === 'short' ? 'hype' : r.universo, medida: r.medida, ajuda: t ? t.nome : '', pedido };
    const d = await f(`https://api.github.com/repos/${env.GITHUB_REPOSITORY}/actions/workflows/gerar.yml/dispatches`, { method: 'POST', headers: { Authorization: 'Bearer ' + env.TOKEN, Accept: 'application/vnd.github+json', 'Content-Type': 'application/json' }, body: JSON.stringify({ ref: 'main', inputs }) });
    if (!d.ok) throw new Error('O GitHub não aceitou o pedido: ' + d.status); if (t) E.hype[t.k] = agora; E.fila.push({ pedido, em: agora, n: t ? `${r.tipo === 'quiz' ? 'Quiz' : 'Short'} do hype: ${t.nome}` : r.n, ...extra });
  };
  // Fura-fila: um assunto explodiu. Faz um Short já e usa a próxima hora livre, no máximo um por dia.
  if (E.furar && marcados.length && (E.pausa || 0) <= agora && agora - (E.furou || 0) > 22 * H && daVez(hype, E.hype, agora, 65)) { E.furou = agora; await manda({ tipo: 'short', hype: 1, universo: '', medida: 'pe-60' }, 'f', { fura: 1 }); nota(`Explodiu agora: ${E.fila[0].n}. Passei na frente da fila.`, 'bom'); return fim('produzindo', 'Fazendo um Short do assunto que explodiu.'); }
  if (marcados.length) return fim('esperando', `${marcados.length} programado${marcados.length > 1 ? 's' : ''} no canal. Começo quando o último for ao ar.`);
  // 2. muitas falhas seguidas: descansa em vez de insistir
  if ((E.falhas || 0) >= 4) { E.falhas = 0; E.pausa = agora + 12 * H; nota('Quatro falhas seguidas. Descanso de 12 horas.', 'ruim'); }
  if (E.pausa > agora) return fim('pausa', 'Descansando depois de falhas seguidas. Volto sozinho.');
  // 3. nada programado: faz a próxima leva
  E.vez = E.vez || 0; for (let k = 0; k < E.pordia; k++) {
    await manda(pede(E.vez++), k);
  }
  nota(`Nada programado. Mandei fazer: ${E.fila.map(x => x.n).join(', ')}.`, 'bom'); return fim('produzindo', `${E.fila.length} vídeo${E.fila.length > 1 ? 's' : ''} sendo feito${E.fila.length > 1 ? 's' : ''} seguindo a estratégia.`);
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const arq = process.argv[2] + '/piloto.json', E = await readFile(arq, 'utf8').then(JSON.parse).catch(() => ({})), radar = await readFile('radar.json', 'utf8').then(JSON.parse).catch(() => null), hype = await fetch(`https://raw.githubusercontent.com/${process.env.GITHUB_REPOSITORY}/hype/hype.json?t=${Math.floor(Date.now() / 3e5)}`).then(r => r.ok ? r.json() : null).catch(() => null);
  try { await rodar({ E, env: process.env, radar, hype }); } catch (e) { E.estado = 'erro'; E.msg = String(e.message).slice(0, 300); E.em = Date.now(); E.log = [{ em: Date.now(), t: E.msg, tipo: 'ruim' }, ...(E.log || [])].slice(0, 40); console.log(E.msg); }
  await writeFile(arq, JSON.stringify(E, null, 1));
}
