<p align="center">
  <img src="icone.png" alt="EternalCut" width="128">
</p>

# EternalCut

> Salve **trechos de filmes** (MKV) **sem perder nenhuma qualidade**: os pacotes de vídeo, áudio e legenda são copiados byte a byte, e o resultado é **conferido pacote por pacote** depois de gravar. Feito para usar antes do [EternalDub](https://github.com/EternalTools/EternalDub). Também salva em **MP4**: sem perda (vídeo copiado) ou **pronto para editar no celular** (H.264, corte no quadro exato, HDR convertido, conferido).

**⬇️ O jeito mais fácil:** baixe o **[EternalTools-Instalador.exe](https://github.com/EternalTools/EternalTools/releases/latest/download/EternalTools-Instalador.exe)**, abra e clique em **Instalar** no EternalCut. Ele cuida do FFmpeg e das atualizações, e não precisa de Python. Se o Windows avisar, clique em **Mais informações ▸ Executar assim mesmo**. [Conheça o EternalTools](https://github.com/EternalTools/EternalTools).

🇺🇸 **[Read in English](README.md)**

<!-- imagens -->
<p align="center">
  <img src="docs/demo.gif" alt="O EternalCut separa a cena da Lua sem recodificar" width="760">
</p>

<p align="center">
  <a href="docs/trecho.png"><img src="docs/trecho.png" alt="O trecho escolhido" title="O trecho escolhido" width="380"></a>
  <a href="docs/salvo.png"><img src="docs/salvo.png" alt="Salvo e conferido" title="Salvo e conferido" width="380"></a>
</p>

<sub>Nas imagens: <i>Viagem à Lua</i> (Georges Méliès, 1902), música brasileira gravada entre 1902 e 1914 (Internet Archive) e narrações do LibriVox, tudo em domínio público.</sub>
<!-- /imagens -->

**Idioma:** português ou inglês, em **Opções**. A escolha vale para todas as ferramentas EternalTools (o EternalDub e o EternalSite têm a opção deles).

---

## Por que este projeto existe?

O [EternalDub](https://github.com/EternalTools/EternalDub) junta um áudio bom (uma dublagem, ou a música de um disco digitalizado) a um vídeo bom. Muitas vezes o que interessa é só **uma cena**: uma música que aparece num filme, por exemplo. O EternalCut tira essa cena do filme sem recodificar nada, com a sincronia de áudio e vídeo intacta, para depois o EternalDub colocar o áudio bom nela.

Cortadores "sem perda" que já existem (como o LosslessCut) também copiam sem recodificar. O EternalCut tenta ir além na **precisão** e na **transparência**: mostra antes de gravar exatamente onde o corte vai cair e por quê, escolhe pacote por pacote o que entra e prova, depois de gravar, que nada mudou.

---

## Recursos

- **Sem perdas, de verdade.** Nada é recodificado. Cada pacote do arquivo novo é comparado com o do filme (MD5 do conteúdo, tamanho e horário). Se algo não bater, o arquivo não é entregue.
- **Imagens conferidas.** Os quadros do começo e do fim são decodificados nos dois arquivos e comparados: a imagem do trecho tem de ser idêntica à do filme.
- **Sincronia intacta.** Todas as faixas são deslocadas pelo mesmo valor, em milissegundos inteiros (nada é arredondado). O áudio começa num pacote com horário exato (veja *Como funciona*).
- **Corte no quadro exato (1.7, o padrão).** O MKV começa e termina **exatamente** nos quadros que você marcou: só os quadros do início marcado até o 1º quadro-chave (e os poucos do fim que dependem de um quadro de depois) são recodificados, na **qualidade máxima** do próprio formato (MPEG-2 q 1, ~50 dB; H.264 qp 1); todo o resto é copiado byte a byte, e o arquivo é conferido (pacotes copiados, emendas, som). Vale para MPEG-2 (DVD, VOB, gravações de TV) e H.264 sem quadros B; num vídeo que não dá para emendar (HEVC, AV1, H.264 com quadros B), o trecho sai do quadro-chave anterior, sem recodificar, e a prévia avisa.
- **Ou sem recodificar nada.** Nos modos de quadro-chave o vídeo só pode começar num **quadro-chave**: o EternalCut mostra qual, quantos quadros a mais entram, e deixa escolher o **anterior** (nada do que você marcou fica de fora) ou o **seguinte**. São esses modos que levam legendas, capítulos e anexos.
- **Nada estragado no começo nem no fim.** Num "GOP aberto", os quadros B logo depois do quadro-chave dependem de um quadro que ficou de fora: eles são tirados (são de antes do quadro-chave). No fim, entram todos os pacotes que os últimos quadros precisam, sem pular nenhum quadro.
- **Vídeo só de quadros completos é exato.** Capturas de VHS em FFV1, HuffYUV, MJPEG, ProRes, DV...: o corte começa e termina exatamente no quadro marcado.
- **Escolha pela onda, pelo tempo ou pela imagem.** A onda do filme inteiro (com zoom até os quadros), a imagem exata do quadro na linha azul, ouvir com a imagem acompanhando, e campos de tempo com milissegundos (`1:02:03,456`, `62:03.5`, `1h2m3s` ou `hh:mm:ss:quadros`). Tudo gruda no quadro certo.
- **Todas as faixas, com as marcas certas.** Vídeo, todos os áudios, legendas (SRT, ASS, PGS...), anexos (fontes) e capítulos que caem no trecho, com idioma, título e marcas (padrão, forçada, comentário) iguais às do filme. Uma fala de legenda que já estava na tela no começo do trecho entra a partir do primeiro quadro.
- **MP4 sem perda.** O mesmo corte por pacotes, gravado em MP4: o vídeo (H.264, HEVC ou AV1) é copiado byte a byte e conferido como no MKV. O áudio que você está ouvindo vai junto: copiado se for AAC ou MP3; senão vira AAC 256 kb/s, cortado na amostra exata do primeiro quadro (celular nenhum garante AC3 ou DTS) e conferido pela onda contra o do filme.
- **MP4 para editar no celular.** Recodificado em H.264 (qualidade alta, CRF 18) + AAC, **começando e terminando no quadro exato** que você marcou (não depende de quadro-chave). HDR (UHD) vira SDR com as cores certas, vídeo entrelaçado é desentrelaçado sem perder movimento (um quadro por campo), o pixel fica quadrado (DVD 4:3 sai 640×480), as barras pretas podem sair, um quadro-chave por segundo (leve para editar) e *faststart*. Depois de gravar, o MP4 é conferido: decodificado inteiro, quadros contados, imagem e som do começo e do fim comparados com o filme (nenhum quadro a mais ou a menos; som no mesmo lugar, com diferença máxima de 1 ms).
- **Abre rápido até um remux UHD de 60 GB.** O índice do MKV (Cues) é lido direto do arquivo: os quadros-chave do filme inteiro aparecem na hora, e o corte lê só a partir do quadro-chave certo. A onda é lida aos pedaços, **primeiro onde você está olhando**, todas as faixas de áudio numa passada só, e fica guardada aos pedaços (fechar e abrir de novo continua de onde parou). A imagem HDR aparece convertida (sem ficar lavada) e a placa de vídeo pode decodificar as prévias.
- **Tirar as propagandas de gravações de TV (1.2).** Aba **Propagandas**: o EternalCut lê a gravação inteira uma vez e acha os intervalos comerciais por sincronia (as técnicas do EternalDub): comerciais de 15/30/45/60 s seguidos (cortes de imagem com silêncio nessas distâncias exatas), o mesmo comercial passando de novo mais adiante (a "impressão digital" do som) e trechos avulsos bem mais claros que o show. Cada fronteira é acertada no **quadro exato** e, numa TV entrelaçada, no **campo exato** (quando a propaganda começa no meio do quadro, o campo do show fica). Você confere na lista e na onda (vermelho = sai), ajusta se quiser e grava o show inteiro num MKV: o vídeo MPEG-2 é **copiado byte a byte** entre os quadros-chave, só o pedacinho de cada emenda (no máximo ~0,5 s) é recodificado em qualidade máxima (~50 dB), e o áudio é copiado pacote por pacote, sincronizado exatamente como no arquivo. Depois de gravar, tudo é conferido.
- **Só o show (1.6).** Uma opção na aba Propagandas tira também o que não é o show: o noticiário no fim da transmissão, a vinheta do canal, os cartões de patrocínio, o "THE END" e um plantão no meio. Cada trecho aparece com o tipo (coluna **O que é**); a fronteira cai no quadro exato da tela preta entre o fim do programa e o que vem depois, e os créditos sobre a plateia ficam. Também abre e salva certo a partir de um MKV (por exemplo, um arquivo "sem propagandas" já gravado).
- **Som e imagem bem misturados (1.5).** O som do show é preparado antes (já nos horários do arquivo novo) e a gravação passa por dois FFmpeg em fila (o vídeo vira Matroska e só então é misturado com o som). Assim o arquivo toca com som no VLC e no Kodi com qualquer FFmpeg, inclusive o 9; antes, no FFmpeg 7+, o som podia ficar gravado inteiro depois da imagem. A conferência agora reprova o arquivo se o som ficar mais de 5 s longe da imagem dentro dele.
- **Vários trechos de uma vez.** Monte uma lista e salve todos (cada trecho vira um arquivo, cada um no formato escolhido).
- **Funciona sem Python.** Há um programa independente para Windows (`EternalCut.exe`); veja Instalação.

---

## Requisitos

| O quê | Observações |
|---|---|
| **Windows 10/11** | O alvo principal. Linux também funciona (os testes automáticos rodam nos dois). |
| **FFmpeg 6 ou mais novo** | `ffmpeg` e `ffprobe`: os mesmos do EternalDub. No PATH (no Windows: `winget install Gyan.FFmpeg`) **ou ao lado do `EternalCut.exe`** (ou do `EternalCut_gui.py`). |
| **Python 3.10+** | Só para rodar pelo código-fonte. Em [python.org](https://www.python.org/downloads/); marque **"Add python.exe to PATH"**. |
| **numpy, PySide6** | Só para rodar pelo código-fonte. Instalados sozinhos pelo `Iniciar_EternalCut.bat` na primeira vez. |

---

## Instalação

**Opção A: pelo EternalTools (o mais fácil)**
1. Baixe e abra o **[EternalTools-Instalador.exe](https://github.com/EternalTools/EternalTools/releases/latest/download/EternalTools-Instalador.exe)**.
2. Clique em **Instalar** no EternalCut.

**Opção B: programa independente (sem precisar de Python)**
1. Na página de **Releases**, baixe o `EternalCut-Windows-pasta.zip`.
2. Extraia e dê dois cliques em **`EternalCut.exe`**.

> O programa não tem assinatura digital, então o Windows SmartScreen pode avisar na primeira vez: **Mais informações ▸ Executar assim mesmo**.

**Opção C: código-fonte (precisa de Python)**
1. **Code ▸ Download ZIP** nesta página e extraia numa pasta nova.
2. Dê dois cliques em **`Iniciar_EternalCut.bat`**.

**Gerar o programa independente você mesmo**
- Com Python: dois cliques em **`Gerar_EXE.bat`** (o resultado fica em `dist\EternalCut\`).
- Sem instalar nada: no GitHub, **Actions ▸ Gerar EternalCut.exe ▸ Run workflow**; o zip aparece em **Artifacts** em uns 5 minutos.

---

## Como usar

1. **Abrir filme** (Ctrl+O) ou arraste o MKV para a janela. A onda vai aparecendo, primeiro onde você estiver olhando (as partes ainda não lidas ficam escuras; da segunda vez abre na hora).
2. **Ache a cena.** Clique na onda (ou na miniatura embaixo) para pôr a **linha azul**: a imagem daquele ponto aparece. **Espaço** toca o som com a imagem acompanhando. A roda do mouse dá zoom; com zoom aparecem os quadros (tracinhos) e os quadros-chave (laranja, "K").
3. **Marque o trecho:** arraste na onda, ou use **I** (início) e **O** (fim) na linha azul, ou digite os tempos exatos. As bordas amarelas se arrastam. Setas: quadro a quadro; **Ctrl+setas**: de quadro-chave em quadro-chave; **Shift+setas**: 1 segundo.
4. **Confira** em *Onde o corte cai de verdade*: no quadro exato, quantos quadros do começo são recodificados até o quadro-chave; nos modos de quadro-chave, onde o vídeo começa (quantos quadros antes) e onde cada áudio começa. A faixa laranja na onda mostra o que entra além do marcado. **Shift+Espaço** toca o trecho do começo ao fim.
5. **Escolha o formato** em *Salvar como*: **MKV** (sem perda nenhuma, todas as faixas), **MP4 sem perda** (vídeo copiado) ou **MP4 para editar no celular** (escolha o tamanho: 1080p, 720p ou original; e se as barras pretas saem). O MP4 leva um áudio só: o que você está ouvindo (aba **Faixas ▸ Onda e som de**).
6. **Salvar trecho** (Ctrl+S). O EternalCut grava, confere, e só então o arquivo ganha o nome final. O resumo fica na aba **Registro**.

**Tirar as propagandas de um show gravado da TV (1.2):**

1. Abra a gravação (`.mpg`, `.mpeg`, `.vob`, `.ts`, `.mkv`...) e vá na aba **Propagandas** ▸ **Procurar as propagandas**. A primeira vez lê o arquivo inteiro (uns 2 minutos num show de 1h40; da segunda vez é na hora).
2. Confira a lista. Ao clicar num intervalo aparecem 4 miniaturas: o último quadro do show, o 1º da propaganda, o último da propaganda e o 1º do show (cada uma relida no quadro exato; clique para ir até ela). ⚠ = a releitura achou perto uma troca de imagem mais forte: confira. *Certo*: comerciais de duração padrão (ou repetidos). *Provável*: um trecho avulso, bem mais claro que o show, entre dois cortes com silêncio (marcado). *Dúvida*: o pedaço logo depois de um intervalo que não tem duração padrão (começa **desmarcado**). Clique numa linha para ver o intervalo; **◀ Começo** e **Fim ▶** põem a linha azul na fronteira (use ← e → para ver o quadro de antes e o de depois). Um "½" no horário quer dizer que a troca foi no meio do quadro, entre os dois campos.
   **Só o show** (ligado de fábrica, 1.6): saem também o noticiário, a vinheta do canal e os cartões de patrocínio; veja a coluna **O que é** e desmarque o que quiser manter (por exemplo, a vinheta de agradecimento do fim do programa).
3. Para ajustar: marque o trecho certo na onda (teclas **I** e **O**) e clique **Usar a seleção**. **Novo** cria um intervalo que não foi achado; desmarque o que não for propaganda (o jornal, a vinheta do patrocinador...).
4. **Salvar o show sem as propagandas...** Modo **Quadro exato** (o padrão) ou **Sem recodificar nada** (pode sobrar até meio segundo de propaganda em cada emenda). O arquivo novo fica do tamanho do show (num show de 1h40, ~3 GB): escolha um disco com espaço.
5. Para vídeos que não são MPEG-2, **Mandar os trechos do show para a Lista** e salve cada trecho.

**Depois, no EternalDub:** abra o trecho (MKV) como *filme* e use **Adicionar música** (ou *Adicionar dublagem*) com o áudio bom. Dica: deixe 2 ou 3 segundos de folga antes e depois da música, para o EternalDub enxergar como ela entra e sai na cena.

**Para editar no celular:** salve como *MP4 para editar no celular* e passe o arquivo para o celular (cabo, nuvem, WhatsApp como documento). Ele abre em qualquer editor (CapCut, InShot, VN, iMovie...). Se o trecho já tiver o áudio bom do EternalDub, abra o MKV do EternalDub no EternalCut e salve o MP4 a partir dele.

### Atalhos

| Tecla | O quê |
|---|---|
| Espaço / Shift+Espaço | Ouvir da linha azul / ouvir o trecho |
| I / O | Início / fim do trecho na linha azul (o quadro da linha azul entra) |
| ← → | Quadro anterior / seguinte |
| Ctrl+← → | Quadro-chave anterior / seguinte |
| Shift+← → | 1 segundo |
| Home / End | Ir ao início / ao fim do trecho |
| + / − / Z / 0 | Aproximar / afastar / ver o trecho / filme inteiro |
| Ctrl+S / Ctrl+L | Salvar o trecho / adicionar à lista |

---

## Como funciona (técnico)

- **Plano pacote por pacote.** O `ffprobe` lista os pacotes em volta do trecho (com o MD5 de cada um). Para o vídeo, o corte começa no quadro-chave K escolhido; ficam os pacotes contínuos na ordem de decodificação a partir de K, menos os que aparecem antes de K (GOP aberto); o fim vai até o último pacote de que os quadros antes do fim precisam e fecha a sequência (se um quadro P depois do fim entrou porque um quadro B precisa dele, os quadros B entre eles também entram: a imagem nunca pula um quadro). Se a lista lida não alcança o quadro-chave, a leitura aumenta sozinha (30 s, 2 min, 10 min, desde o começo).
- **Áudio.** Entram os pacotes que tocam durante a imagem, mais um antes (o decodificador precisa do anterior para o primeiro som sair igual ao do filme; PCM e FLAC não precisam). Se a faixa marca dependências (TrueHD), o começo recua até um pacote independente.
- **Horário exato do áudio.** O MKV guarda horários em milissegundos, mas um pacote de AAC tem 21,333 ms: cada horário é arredondado, e o player ancora o som no horário do **primeiro** pacote. O EternalCut calcula o horário verdadeiro de cada pacote (todos têm o mesmo número de amostras, então os arredondamentos formam um padrão) e começa num pacote cujo horário gravado é exato, entre o primeiro e até 3 antes dele. Sem isso, o som do trecho poderia ficar até 0,5 ms fora do lugar.
- **A cópia.** O FFmpeg copia (`-c copy`) com `-copyts` e um filtro de pacotes por faixa (`noise=drop=...`) que descarta tudo fora dos horários calculados; `setts` só muda o horário de entrada das falas de legenda que já estavam na tela. Todas as faixas são deslocadas pelo mesmo valor (`-output_ts_offset`), em milissegundos inteiros. O `-ss` só serve para pular direto perto do trecho: o resultado não depende de como cada versão do FFmpeg interpreta `-ss`/`-to`.
- **Conferência.** (1) Cada pacote do arquivo novo tem de ser idêntico ao do filme (MD5 e tamanho) e estar no horário do filme menos o deslocamento comum. (2) Os quadros dos 2 primeiros e dos 2 últimos segundos são decodificados nos dois arquivos e comparados (MD5 da imagem). Se algo falhar, o arquivo fica com `_NAO_CONFERIDO` no nome.
- **Etiquetas.** Idioma, título e marcas de cada faixa passam iguais. Estatísticas gravadas por outros programas (número de quadros, bitrate) são apagadas, porque mentiriam no trecho. O arquivo novo ganha as etiquetas `ETERNALCUT_FONTE` e `ETERNALCUT_INICIO` (de que filme e de que ponto ele veio).
- **Índice do MKV (1.1).** O EternalCut lê os *Cues* do Matroska direto do arquivo (alguns KB, no começo ou no fim): o horário de cada quadro-chave do vídeo e de cada fala de legenda (com a duração). Com isso a lista de pacotes do corte começa 7 s antes do quadro-chave certo, em vez de 30 s antes (os 7 s cobrem os 200 pacotes de áudio do cálculo de horário exato, então o plano sai idêntico ao da 1.0); uma fala que ainda estava na tela estica a leitura só o necessário. Sem índice (ou num índice estranho), tudo funciona como na 1.0.
- **Onda aos pedaços (1.1).** Cada pedaço (~150 MB de arquivo) é lido com `-copyts -seek_timestamp 1 -ss` e cortado com `atrim` (amostra 0 = horário exato do filme, em qualquer versão do FFmpeg), todas as faixas de áudio juntas (`amerge`). Ordem: o pedaço da linha azul, os da tela, um esboço do filme inteiro (arquivos acima de 8 GB) e o resto em ordem. A leitura espera entre um pedaço e outro enquanto a imagem ou a prévia do corte são lidas. O cache inclui a versão do FFmpeg (versões diferentes decodificam o começo das faixas de jeitos diferentes).
- **MP4 sem perda (1.1).** O mesmo plano e a mesma cópia por pacotes (HEVC marcado `hvc1`, para o iPhone); o áudio não-AAC vira AAC por um filtro `atrim` de exatamente o primeiro ao último quadro (o atraso do codificador AAC fica na lista de edição do MP4). Conferência: pacotes do vídeo idênticos; o som pela correlação de fase (GCC-PHAT, a mesma do EternalDub) com o som do filme no começo e no fim: no máximo 1 ms de diferença.
- **MP4 para celular (1.1).** Os limites viram quadros de verdade (o quadro que estava na tela no início e no fim); o vídeo passa por `trim` com os horários do filme (`-copyts`), desentrelaçamento antes do corte (o `bwdif` vê os quadros de antes), barras pretas medidas com `cropdetect` dentro do trecho (adaptado do EternalFanEdit), tamanho e *tone mapping* HDR→SDR no mesmo `zscale` (4× menos conta num 4K) e `libx264` com quadro por segundo constante. A conferência adapta o `Exportar_para_o_site.bat`: H.264 4:2:0 do tamanho certo, número de quadros, decodificação inteira sem erro, imagem do começo e do fim comparada com a do filme (pelo mesmo caminho de filtros, com deslocamentos de −3 a +3 quadros: o certo tem de ser o 0) e o som medido como no MP4 sem perda.
- **Propagandas (1.2), a leitura.** Uma passada só do FFmpeg pelo arquivo (`-copyts`, `-lowres 2` no MPEG-2) dá ao mesmo tempo: a imagem 180×120 cinza de cada quadro (brilho e diferença para o anterior), o horário de cada quadro decodificado, a lista de pacotes do vídeo (horário, tamanho, quadro-chave) e o som em 8 kHz pelos horários. Pacotes sem horário (o PTS é opcional no MPEG-PS) são completados pelo tipo de cada quadro (`showinfo`): as âncoras (I/P) aparecem na ordem do arquivo, e os quadros B também.
- **Propagandas, a detecção.** Cortes de imagem (salto bem acima dos vizinhos, aceitando a troca no meio do quadro) com silêncio perto; cadeias desses cortes a 15/30/45/60 s um do outro (programação dinâmica, folga de 0,25 s); repetições do som por pares de picos do espectrograma com o deslocamento votado (como o Shazam), contando só quando as duas pontas caem em cortes com silêncio; trechos avulsos de 10 a 65 s, longe dos intervalos e bem mais claros que o show. Um intervalo a menos de 20 s do fim do arquivo vai até o fim. A fronteira é refinada comparando os **campos** em tamanho cheio (3 quadros antes e 3 depois): o maior salto entre dois campos seguidos é a troca.
- **Só o show (1.6), a detecção.** Janelas de 1 s: brilho médio, movimento mediano (diferença entre quadros em blocos de 4×4 pontos, para o chuvisco de TV/VHS não contar como movimento — 1.6.1), nível do som (p90) e "fala" (fração de pausas curtas). O show é o miolo do arquivo fora dos intervalos; fora do show = mediana de 7 s do movimento abaixo de max(1,2; 0,35 × o do show) e do brilho acima de max(55; 1,8 × o do show), por 8 s ou mais. As zonas juntam os intervalos comerciais no meio e buracos de até 15 s; contam só na ponta do arquivo (30 s), encostadas num intervalo, ou com 20 s e locutor. A borda do lado do show: volta até 20 s enquanto não é o show (parado, ou mexendo em silêncio) e cai no 1º quadro da tela preta e parada (≥ 3 quadros, 75% deles com diferença em blocos < 0,45, brilho < max(25; 0,6 × o do show)); sem ela, no corte com silêncio mais perto. O trecho é dividido nos cortes com silêncio: quase branco = patrocínio; com som = noticiário; em silêncio = vinheta. Pedaços seguidos do mesmo tipo viram um.
- **Propagandas, a gravação.** O vídeo do arquivo passa uma vez pelo programa (`-c copy -f mpeg2video`) e os pacotes escolhidos vão direto (byte a byte) para o FFmpeg que grava o MKV, sem arquivo temporário grande. Em cada trecho: copiam-se os pacotes do primeiro quadro I depois do começo até a última âncora antes do fim; os quadros antes desse I (≤ 14) e os quadros B depois dessa âncora (≤ 2) são decodificados e recodificados em MPEG-2 (q 1, só I e P, entrelaçado com o campo de cima primeiro, como o original). Num quadro meio show / meio propaganda, o campo da propaganda vira a média das linhas vizinhas do campo do show. Os horários do vídeo novo são seguidos (genpts) com degraus onde o arquivo tinha buraco; o áudio é copiado com `noise` + `setts`: entra o pacote cujo meio cai no trecho, no horário do arquivo menos o deslocamento do trecho (o mesmo do vídeo).
- **Propagandas, a conferência.** Cada pacote de vídeo copiado idêntico (MD5) e no horário certo; cada pacote de áudio idêntico, na ordem e no horário certo; os quadros em volta de cada emenda decodificados nos dois arquivos: os copiados idênticos, os recodificados a 38 dB ou mais (na gravação de teste, 49,6 dB no pior).
- **Cache:** as ondas ficam em `~/.eternalcut/cache` (dá para apagar em **Opções**).
- **Arquivos:** `EternalCut_gui.py` (interface), `EternalCut_core.py` (leitura, plano, corte, conferência), `EternalCut_anuncios.py` (propagandas: leitura, detecção, emenda e conferência), `EternalCut.spec` + `Gerar_EXE.bat` + `.github/workflows` (programa independente e testes), `tests/` (testes automáticos).

### Como foi testado

Os testes automáticos geram arquivos com o FFmpeg (H.264 com GOP aberto e quadros B em pirâmide, H.264 com GOP fechado, MPEG-2 entrelaçado como DVD, HEVC, FFV1 como captura de VHS, GOP de 10 s, MP4, HEVC 10 bits marcado como HDR, filme 2,39:1 com barras pretas; áudio AC3, E-AC3, AAC, FLAC, PCM, Opus, MP3, DTS e TrueHD; legendas SRT e ASS; capítulos e anexo). Cada arquivo tem um **quadro branco e um bipe no começo de cada segundo**: depois do corte, a distância entre os dois é medida decodificando como um player faria e tem de ser a mesma do filme (diferença máxima de 0,05 ms além do arredondamento do MKV, que é calculado). Também conferem o plano com GOPs inventados, a janela (sem tela) e a conferência pegando um deslocamento errado de propósito. Na 1.1: o índice do MKV igual à lista de quadros-chave do `ffprobe` e o plano com índice idêntico ao da 1.0; a onda aos pedaços (fora de ordem) igual à leitura inteira; os dois MP4 com a mesma medida "de fora" (quadro branco e bipe no lugar do filme, até 1 ms); e a conferência do MP4 pegando um quadro e 5 ms de som fora do lugar de propósito. Rodam sozinhos no Linux e no Windows (GitHub Actions) a cada envio de código; antes de cada versão foram rodados no Linux com o FFmpeg 6.1 e 7.0.

---

## Limitações

- **Quadro exato só no MKV, em MPEG-2 e H.264 sem quadros B** (1.7). Os quadros das pontas recodificados ficam na qualidade máxima (~50 dB no MPEG-2, praticamente indistinguíveis), mas não são bit a bit os do disco; todos os outros são. Nesse modo vão o vídeo e os áudios (sem legendas, capítulos e anexos). HEVC, AV1 e H.264 com quadros B (a maioria dos Blu-ray e vídeos da internet) e o **MP4 sem perda** continuam começando num quadro-chave: em vídeos com quadros-chave a cada 10 s, o trecho pode começar até 10 s antes do marcado (ou, no modo "seguinte", até 10 s depois). O **MP4 para celular** é recodificado inteiro e por isso começa no quadro exato.
- **O MP4 para celular é recodificado** (com qualidade alta, mas não é sem perda): é para editar, não para guardar. Para guardar, MKV.
- **O MP4 leva um áudio só** (o que você está ouvindo) e não leva legendas nem capítulos.
- **Horários em milissegundos.** O MKV gravado pelo FFmpeg guarda milissegundos. Vindo de um MKV, nada muda. Vindo de MP4 ou TS (horários mais finos), cada pacote pode variar até 0,5 ms (o programa avisa).
- **Legendas em imagem** (VobSub, DVB) que já estavam na tela no começo do trecho não entram; as de PGS e de texto entram.
- A prévia da imagem enquanto toca é pequena (12 quadros por segundo); a imagem exata de cada quadro aparece quando para.
- Enquanto um trecho é salvo, a leitura da onda pausa (um disco, um trabalho de cada vez).
- A leitura da onda de um arquivo enorme ainda precisa passar pelo arquivo inteiro para ficar completa (num HD comum, uns 7 minutos para 60 GB); o que muda na 1.1 é a ordem (onde você está primeiro) e que o que já foi lido fica guardado.

- **Propagandas (1.2):** a detecção foi feita e testada com uma gravação japonesa de 1987 (NTSC, 15/30/60 s). Emissoras com outras durações de comercial, ou intervalos sem silêncio entre os comerciais, podem precisar de mais ajuste à mão. A gravação inteira sem as propagandas é feita para MPEG-1/MPEG-2 (TV, DVD, gravador de DVD) e H.264 sem quadros B (1.4); outros vídeos (H.264 com quadros B, HEVC...) vão para a Lista. O arquivo novo leva o vídeo e os áudios (legendas de DVD/TV ficam de fora).

## Transparência

O código foi escrito com ajuda de IA (Claude, da Anthropic). O projeto foi idealizado e dirigido pelo autor. Revisão de desenvolvedores experientes é muito bem-vinda.

## Aviso legal

O EternalCut não inclui, baixa nem distribui nenhuma mídia (nem o FFmpeg). Use apenas com arquivos que você tem o direito de usar.

## Licença

[MIT](LICENSE). O EternalCut chama o FFmpeg como programa externo e usa PySide6 e NumPy como bibliotecas; nenhum deles está incluído aqui, e cada um mantém a própria licença.
