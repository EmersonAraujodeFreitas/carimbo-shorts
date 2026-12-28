# Carimbo Shorts

Administrador de conteúdo para YouTube Shorts: radar de virais, estúdio, quadro, calendário, modelos, publicação, resultados e configurações.

| Arquivo | O que faz |
| --- | --- |
| `index.html`, `painel.css`, `painel.js` | Telas, temas e navegação |
| `app.js`, `dados.js` | Conteúdos, peças, kit e formatos |
| `cena.js`, `arte.js` | Robôs em SVG e visuais dos vídeos |
| `youtube.js` | Envio, agendamento e números do canal |
| `acesso.js`, `firebase-config.js` | Login com Google |
| `radar.js`, `coletor.mjs`, `.github/workflows/radar.yml` | Radar automático, 2 vezes por dia |

O painel fica fechado enquanto `firebase-config.js` estiver com `null`. Quem pode entrar é decidido pelas regras do Firestore, no servidor.

Nunca coloque aqui a chave da API do YouTube: ela fica em **Settings > Secrets and variables > Actions**, com o nome `YOUTUBE_API_KEY`.
