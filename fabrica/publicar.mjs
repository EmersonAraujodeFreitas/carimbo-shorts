// Agenda no YouTube os vídeos novos da fila. Roda no GitHub Actions, sem ninguém por perto.
import { readFile, writeFile } from 'node:fs/promises';
import { pathToFileURL } from 'node:url';
const CAT = { geral: '24', fofoca: '24', politica: '25', futebol: '17', humor: '23', curiosidades: '27', games: '20', musica: '10', tv: '24', noticias: '25', familia: '22' };
const DIA = 864e5;
// Próximo dia livre no horário escolhido, com pelo menos 2 horas de folga para o dono cancelar.
export function proximaVaga(ocupados, horario, agora = Date.now()) {
  const dias = new Set(ocupados.map(t => new Date(Date.parse(t) - 3 * 36e5).toISOString().slice(0, 10)));
  for (let i = 0; i < 60; i++) {
    const d = new Date(agora - 3 * 36e5 + i * DIA).toISOString().slice(0, 10), t = Date.parse(`${d}T${horario}:00-03:00`);
    if (t > agora + 2 * 36e5 && !dias.has(d)) return new Date(t).toISOString();
  }
  throw new Error('Sem vaga na agenda');
}
// Diz qual segredo corrigir, sem mostrar nenhum valor (os registros são públicos).
export function explica(tr, id, seg, rt) {
  const d = [];
  if (!/^[\w-]+\.apps\.googleusercontent\.com$/.test(id)) d.push('YT_CLIENT_ID não parece um ID de cliente: ele termina em .apps.googleusercontent.com.');
  if (!seg.startsWith('GOCSPX-')) d.push('YT_CLIENT_SECRET não parece uma chave secreta: ela costuma começar com GOCSPX-.');
  if (!rt.startsWith('1//')) d.push('YT_REFRESH_TOKEN não parece um Refresh token: ele costuma começar com 1//.');
  if (!d.length) d.push(tr.error === 'invalid_client' ? (/not found/i.test(tr.error_description || '') ? 'O Google não achou esse YT_CLIENT_ID. Copie de novo o ID do cliente Carimbo automático.' : 'O YT_CLIENT_SECRET não é a chave desse YT_CLIENT_ID. Copie os dois do mesmo cliente.') : tr.error === 'unauthorized_client' ? 'O YT_REFRESH_TOKEN foi gerado com outro cliente. Gere de novo no Playground com as suas credenciais.' : 'Gere o YT_REFRESH_TOKEN de novo no Playground.');
  return `O Google recusou a conexão (${tr.error || '?'}).\n- ` + d.join('\n- ');
}
export async function rodar({ env = process.env, f = fetch, ler = p => readFile(p, 'utf8'), gravar = writeFile, agora = Date.now() } = {}) {
  const lim = k => String(env[k] || '').replace(/^[\s"']+|[\s"',]+$/g, ''), id = lim('YT_CLIENT_ID'), seg = lim('YT_CLIENT_SECRET'), rt = lim('YT_REFRESH_TOKEN'), repo = env.GITHUB_REPOSITORY;
  if (!id || !seg || !rt) return 'O envio automático ainda não foi ligado: faltam os segredos YT_CLIENT_ID, YT_CLIENT_SECRET e YT_REFRESH_TOKEN.';
  const ag = JSON.parse(await ler('agenda.json')); if (ag.automatico !== true) return 'Envio automático pausado no agenda.json.';
  const horario = /^([01]\d|2[0-3]):[0-5]\d$/.test(ag.horario) ? ag.horario : '18:00';
  const pub = JSON.parse(await ler('publicados.json')), base = `https://raw.githubusercontent.com/${repo}/videos/`;
  const fr = await f(base + 'fila.json?t=' + agora); if (!fr.ok) return 'A fila ainda está vazia.';
  const novos = (await fr.json()).filter(x => !pub[x.id] && agora - x.em < 3 * DIA).reverse(); if (!novos.length) return 'Nada novo para agendar.';
  const tr = await (await f('https://oauth2.googleapis.com/token', { method: 'POST', body: new URLSearchParams({ client_id: id, client_secret: seg, refresh_token: rt, grant_type: 'refresh_token' }) })).json();
  if (!tr.access_token) throw new Error(explica(tr, id, seg, rt));
  const H = { Authorization: 'Bearer ' + tr.access_token }, A = 'https://www.googleapis.com/youtube/v3/';
  const j = async (u, o) => { const r = await f(u, { headers: H, ...o }), b = await r.json().catch(() => ({})); if (!r.ok) throw new Error('YouTube: ' + (b.error?.message || r.status)); return b; };
  const canal = (await j(A + 'channels?part=contentDetails&mine=true')).items?.[0]; if (!canal) throw new Error('Esta conta não tem canal no YouTube.');
  // Olha o que já está no canal para nunca enviar o mesmo vídeo duas vezes.
  const pl = await f(A + 'playlistItems?part=contentDetails&maxResults=50&playlistId=' + canal.contentDetails.relatedPlaylists.uploads, { headers: H });
  if (!pl.ok && pl.status !== 404) throw new Error('Não consegui conferir os vídeos do canal.');
  const ids = pl.ok ? (await pl.json()).items.map(x => x.contentDetails.videoId) : [];
  const atuais = ids.length ? (await j(A + 'videos?part=snippet,status&id=' + ids.join(','))).items : [];
  const ocupados = [...atuais.map(v => v.status.publishAt).filter(Boolean), ...Object.values(pub).map(p => p.quando).filter(Boolean)];
  const x = novos[0], titulo = x.pagina.titulos[0].slice(0, 100), ja = atuais.find(v => v.snippet.title === titulo || v.snippet.tags?.includes('id-' + x.id));
  if (ja) { pub[x.id] = { yt: ja.id, quando: ja.status.publishAt || '', em: ja.snippet.publishedAt }; await gravar('publicados.json', JSON.stringify(pub, null, 1)); return `"${titulo}" já estava no canal.`; }
  const vr = await f(base + encodeURIComponent(x.video)); if (!vr.ok) throw new Error('Não achei o arquivo do vídeo.');
  const bytes = Buffer.from(await vr.arrayBuffer()), quando = proximaVaga(ocupados, horario, agora), limpo = t => String(t).replace(/[<>]/g, '');
  const ini = await f('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status', {
    method: 'POST', headers: { ...H, 'Content-Type': 'application/json; charset=UTF-8', 'X-Upload-Content-Type': 'video/mp4', 'X-Upload-Content-Length': String(bytes.length) },
    body: JSON.stringify({ snippet: { title: limpo(titulo), description: limpo(`${x.pagina.descricao}\n\n${x.pagina.hashtags.join(' ')}`).slice(0, 4500), tags: [...x.pagina.busca.slice(0, 10), 'id-' + x.id], categoryId: CAT[x.tema.cat] || '24', defaultLanguage: 'pt-BR', defaultAudioLanguage: 'pt-BR' }, status: { privacyStatus: 'private', publishAt: quando, selfDeclaredMadeForKids: false, containsSyntheticMedia: false } })
  });
  if (!ini.ok) throw new Error('YouTube recusou o envio: ' + (await ini.text()).slice(0, 300));
  const v = await j(ini.headers.get('location'), { method: 'PUT', headers: { ...H, 'Content-Type': 'video/mp4' }, body: bytes });
  pub[x.id] = { yt: v.id, quando: v.status?.publishAt || '', em: new Date(agora).toISOString() }; await gravar('publicados.json', JSON.stringify(pub, null, 1));
  return v.status?.publishAt ? `Agendado: "${titulo}" para ${quando}.` : `Enviado como privado, mas sem data: "${titulo}". Confira no YouTube Studio.`;
}
if (import.meta.url === pathToFileURL(process.argv[1]).href) rodar().then(m => console.log(m)).catch(e => { console.error(e.message); process.exit(1); });
