// Roda no GitHub Actions: busca os Shorts em alta e grava radar.json.
import { createRequire } from 'node:module';
import { readFile, writeFile } from 'node:fs/promises';
const { buscar } = createRequire(import.meta.url)('./radar.js');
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
const antigo = JSON.parse(await readFile('radar.json', 'utf8').catch(() => '{}'));
await writeFile('radar.json', JSON.stringify({ at: Date.now(), fonte: 'Números da API oficial do YouTube.', videos: [...vistos.values()].sort((a, b) => b.hora - a.hora), temas: antigo.temas || [] }, null, 1));
console.log(`${vistos.size} Shorts gravados.`);
