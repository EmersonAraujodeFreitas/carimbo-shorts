# Carimbo Shorts

Radar de Shorts em alta no Brasil e painel com 12 robôs que preparam o vídeo.

- `index.html`, `dados.js`, `arte.js`, `cena.js`, `radar.js`, `app.js`: o painel.
- `coletor.mjs` e `.github/workflows/radar.yml`: buscam os virais duas vezes por dia e gravam `radar.json`.

## Ligar o radar automático

1. Em https://console.cloud.google.com crie um projeto, ative **YouTube Data API v3** e crie uma **chave de API**. Restrinja a chave a essa API.
2. No repositório: **Settings > Secrets and variables > Actions > New repository secret**. Nome: `YOUTUBE_API_KEY`. Valor: a chave.
3. Em **Actions > Radar de virais**, toque em **Run workflow**.

Nunca escreva a chave em um arquivo do repositório.

## Colocar no ar

Em **Settings > Pages**, escolha **Deploy from a branch**, branch `main`, pasta `/ (root)`. O endereço será `https://SEU-USUARIO.github.io/carimbo-shorts/` e abre o radar mais recente sozinho.

## O que é público

O código, o radar e o endereço do Pages. A chave fica só em Secrets. Shorts criados, resultados e metas ficam no navegador de quem usa ou na conta do Claude, nunca aqui.

Os robôs que escrevem usam o Claude e só funcionam no painel aberto dentro do Claude.
