// Radar com números reais do YouTube. Funciona no navegador e no robô do GitHub (Node).
(function(raiz){
const BUSCAS={geral:'#shorts brasil',fofoca:'famosos fofoca|polêmica #shorts',politica:'política brasil|congresso|presidente #shorts',futebol:'futebol brasileirão|flamengo|corinthians|palmeiras #shorts',humor:'humor brasileiro|comédia|meme #shorts',curiosidades:'curiosidades|você sabia #shorts',games:'gameplay|roblox|gta|anime dublado #shorts',musica:'funk|sertanejo|trap brasileiro #shorts',tv:'bbb|reality|novela|podcast cortes #shorts',noticias:'notícias brasil hoje #shorts',familia:'família|mãe|filhos brasil #shorts'};
const seg=d=>{const m=/P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?/.exec(d||'')||[];return(+m[1]||0)*86400+(+m[2]||0)*3600+(+m[3]||0)*60+(+m[4]||0)};
async function api(rota,p,chave,f){const r=await f('https://www.googleapis.com/youtube/v3/'+rota+'?'+new URLSearchParams(p),{headers:chave.startsWith('Bearer ')?{Authorization:chave}:{'X-Goog-Api-Key':chave}});const j=await r.json().catch(()=>({}));if(!r.ok){const e=new Error(j.error?.message||'Erro '+r.status);e.motivo=j.error?.errors?.[0]?.reason||String(r.status);throw e}return j}
// Uma busca gasta 1 das 100 buscas diárias da cota gratuita.
async function buscar({chave,cat='geral',termo='',horas=48,f=fetch,agora=Date.now()}){
 const b=await api('search',{part:'snippet',type:'video',videoDuration:'short',order:'viewCount',regionCode:'BR',relevanceLanguage:'pt',maxResults:'50',publishedAfter:new Date(agora-horas*36e5).toISOString().replace(/\.\d+/,''),q:termo?termo+' #shorts':BUSCAS[cat]||BUSCAS.geral},chave,f);
 const ids=[...new Set((b.items||[]).map(i=>i.id?.videoId).filter(Boolean))];if(!ids.length)return[];
 const v=await api('videos',{part:'snippet,statistics,contentDetails',id:ids.join(','),maxResults:'50'},chave,f);
 const cs=[...new Set((v.items||[]).map(i=>i.snippet.channelId))],can={};if(cs.length)for(const c of(await api('channels',{part:'snippet,statistics',id:cs.join(','),maxResults:'50'},chave,f)).items||[])can[c.id]=c;
 return(v.items||[]).map(i=>{const s=i.snippet,c=can[s.channelId],l=(s.defaultAudioLanguage||s.defaultLanguage||'').toLowerCase(),h=Math.max(1,(agora-Date.parse(s.publishedAt))/36e5),n=+i.statistics?.viewCount||0,ins=c?.statistics?.hiddenSubscriberCount?0:+c?.statistics?.subscriberCount||0;
  return{id:i.id,titulo:s.title,canal:s.channelTitle,cat,dur:seg(i.contentDetails?.duration),publicado:s.publishedAt,total:n,hora:Math.round(n/h),vezes:ins?+(n/ins).toFixed(1):0,origem:'youtube',br:l?l.startsWith('pt')&&l!='pt-pt':c?.snippet?.country=='BR'}})
  .filter(x=>x.br&&x.dur>0&&x.dur<=180).map(({br,...x})=>x).sort((a,b)=>b.hora-a.hora)}
// Reacts longos e curtos em português, por visualizações, dos últimos 60 dias.
async function reacts({chave,termo='',f=fetch,agora=Date.now()}){const b=await api('search',{part:'snippet',type:'video',order:'viewCount',regionCode:'BR',relevanceLanguage:'pt',maxResults:'25',publishedAfter:new Date(agora-60*864e5).toISOString().replace(/\.\d+/,''),q:(termo||'filme|série|trailer')+' react'},chave,f),ids=(b.items||[]).map(i=>i.id?.videoId).filter(Boolean);if(!ids.length)return[];
 return((await api('videos',{part:'snippet,statistics',id:ids.join(',')},chave,f)).items||[]).filter(i=>/react|reag/i.test(i.snippet.title)&&!/^(?!pt)[a-z]/i.test(i.snippet.defaultAudioLanguage||'pt')).map(i=>({id:i.id,titulo:i.snippet.title,canal:i.snippet.channelTitle,publicado:i.snippet.publishedAt,total:+i.statistics?.viewCount||0})).sort((a,b)=>b.total-a.total).slice(0,12)}
const R={buscar,reacts,BUSCAS,seg};if(typeof module=='object'&&module.exports)module.exports=R;else raiz.Radar=R;
})(typeof self=='undefined'?globalThis:self);
