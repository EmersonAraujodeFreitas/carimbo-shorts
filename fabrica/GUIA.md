# Como fazer um Short nesta fábrica

Padrão de qualidade: `exemplos/ilha`. Leia os três arquivos dele antes de começar.

1. **Tema.** Veja `fila.json` na branch `videos` e não repita assunto. Pesquise o que está em alta no Brasil e escolha algo que renda surpresa e possa ser desenhado. Varie: curiosidade, história, futebol, música, TV, ciência, notícia explicada.
2. **Fatos.** Só o que estiver em pelo menos duas fontes confiáveis. Pessoas reais: só o que veículos publicaram, com atribuição; nada de saúde, sexualidade, menores ou acusação sem fonte oficial. Política: neutra, os dois lados com o mesmo peso. Na dúvida, troque de tema.
3. **`roteiro.json`.** 9 a 11 falas, 30 a 45 segundos. A primeira fala já é o gancho, sem saudação. Uma virada perto dos 70%. A última frase emenda com a primeira. Frases curtas e faladas. Números por extenso no texto. Use `dito` quando a pronúncia precisar ser escrita de outro jeito.
4. **`cenas.js`.** Uma cena desenhada sob medida para cada fala, com `Object.assign(CENAS,{nome(x,u,d,k){...}})`: `u` é o tempo na cena, `d` a duração, `k` de 0 a 1. Use as peças do `motor.js`. Tudo em movimento, cores fortes, uma ideia por cena, algo novo a cada 1 ou 2 segundos. O importante fica entre y=120 e y=1230: a legenda ocupa y=1395 e os botões do YouTube cobrem o resto. Nada de marcas, personagens conhecidos ou retrato de pessoa real.
5. **`ficha.json`.** Título de até 100 caracteres, fiel ao vídeo. Descrição com as fontes. Sem os sinais de menor e maior.
6. **Conferir.** `python3 fabrica/filmar.py PASTA --quadros 1,4,8,...` com um instante de cada cena. Olhe as fotos: texto cortado, sobreposto ou apagado, desenho estranho. Corrija antes de filmar.
7. **Filmar.** `python3 fabrica/filmar.py PASTA`. Precisa de `pip install kokoro-onnx soundfile playwright numpy` e ffmpeg.
8. **Entregar.** `python3 fabrica/entregar.py PASTA`. O vídeo aparece no site em Prontos. Ele não é publicado no YouTube: quem carimba é o dono.
