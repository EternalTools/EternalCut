# Novidades / Changelog

## 1.8.1

**Português**

- **Conserto: som LPCM de DVD e Blu-ray** (`pcm_dvd`, `pcm_bluray`). O Matroska não guarda esse formato como ele vem
  do disco, e o corte parava com "No wav codec tag found for codec pcm_dvd" (no quadro exato, no quadro-chave e no
  "show sem as propagandas"). Agora a faixa vai como PCM comum (16 bits → `pcm_s16le`, 20/24 bits → `pcm_s24le`):
  **as mesmas amostras, bit a bit**, cada pacote do disco no mesmo horário. Só muda a embalagem (o LPCM do disco é
  big-endian com um cabeçalho próprio). A conferência continua pacote a pacote: o pacote do filme é desembalado do
  mesmo jeito e o MD5 das amostras tem de bater.

**English**

- **Fix: DVD/Blu-ray LPCM audio** (`pcm_dvd`, `pcm_bluray`) can't be stored in Matroska as-is; cuts stopped with "No
  wav codec tag found for codec pcm_dvd". The track is now written as plain PCM (`pcm_s16le`/`pcm_s24le`) with the
  very same samples, bit for bit, one packet per disc packet at the same time; still verified packet by packet.

## 1.8

**Português**

- **Interface em inglês.** O programa inteiro (janelas, avisos, registro e relatórios) agora existe em português e inglês. A escolha fica em **Opções** e vale para todas as ferramentas EternalTools; na primeira vez, segue o idioma do Windows. O EternalDub e o EternalSite continuam com a opção deles.

**English**

- **English interface.** The whole program (windows, messages, log and reports) is now available in Portuguese and English. The choice is in **Options** and applies to all EternalTools; the first time, it follows the Windows language. EternalDub and EternalSite keep their own option.

## 1.7

**Português**

- **Interface com texto mínimo (22/12/2026):** rótulos de 1 ou 2 palavras; explicações, codecs e regras aparecem ao parar o mouse (e no leitor de tela). Nada mudou no funcionamento.
- **Corte no QUADRO EXATO, ligado de fábrica.** Na aba principal, o trecho em MKV agora começa e termina exatamente nos quadros marcados (antes começava no quadro-chave anterior ou no seguinte). É a mesma emenda do "show sem as propagandas": tudo entre os quadros-chave copiado byte a byte; só os quadros do início marcado até o 1º quadro-chave (e os quadros B do fim que dependem de um quadro de depois do corte) recodificados na qualidade máxima do próprio formato (MPEG-2 q 1, ~50 dB; H.264 qp 1). O arquivo é conferido depois de gravar (pacotes copiados, emendas, som).
  - Quem vinha usando o "quadro-chave ANTERIOR" passa uma vez para o quadro exato; depois vale a escolha.
  - A prévia mostra quantos quadros do começo vão ser recodificados (até qual quadro-chave), e a faixa na onda fica exatamente no marcado.
  - Vale para MPEG-2 (DVD, VOB, gravações de TV/MPEG-PS) e H.264 sem quadros B. HEVC, AV1 e H.264 com quadros B não têm como ser emendados assim: o trecho sai do quadro-chave anterior, sem recodificar, e a prévia e o registro dizem por quê. O MP4 sem perda continua no quadro-chave.
  - Nesse modo vão o vídeo e os áudios marcados; legendas, capítulos e anexos só nos modos de quadro-chave (a prévia avisa quando o filme tem).
  - Um trecho no fim de um arquivo grande não obriga a ler o arquivo todo: o trecho é copiado antes para uma peça de trabalho (num VOB/MPG, pelos bytes, achados pelo relógio dos pacotes), que é apagada no fim.
- **Conserto (propagandas): o som da análise ficava adiantado** pelo horário de início do arquivo (0,53 s num VOB): os silêncios entre as propagandas eram procurados no lugar errado. A análise guardada é lida de novo uma vez.
- **Autoteste:** corte no quadro exato num VOB e num H.264 com o FFmpeg instalado (número de quadros, 1º e último quadro iguais aos do filme).
- Testes novos: MPEG-2 em MKV, MPEG-2 em VOB (inclusive só uma das faixas de áudio), H.264 sem quadros B, começo já num quadro-chave, H.264 com quadros B (cai no quadro-chave), e a janela.

**English**

- **Minimal-text interface (Dec 22, 2026):** one- or two-word labels; explanations, codecs and rules show on hover (and in screen readers). Behavior is unchanged.
- **Frame-exact cut, on by default** (MKV): only the frames from the marked start to the first keyframe (and end B-frames depending on a later frame) are re-encoded at maximum quality (MPEG-2 q 1 / H.264 qp 1); the rest is copied byte for byte and verified. MPEG-2 and H.264 without B-frames; other codecs fall back to the previous keyframe with a notice. Video and audio only in this mode. Existing users are migrated once from "previous keyframe".
- **Fix (commercials): analysis audio was offset** by the file start time (0.53 s in a VOB). Analysis cache is re-read once.
- Self-test and new tests for the frame-exact cut.

## 1.6.1

**Português**

- **Só o show na gravação original (com chuvisco).** Na NNN original (`.mpeg`), o noticiário do fim (1:41:49 → 1:43:19) ficava: o chuvisco da gravação de TV faz até o estúdio parado parecer "mexendo" quando se compara um quadro com o outro ponto a ponto. Agora a parte "parado ou mexendo" compara os quadros em blocos de 4×4 pontos (`dif_suave`): o chuvisco, que muda a cada quadro, se cancela na média; o movimento de verdade fica. Nas cópias "sem propagandas" (mais limpas) o resultado continua o mesmo.
  - Resultado na NNN original: vinheta 1:34:49,016 → 1:34:57,759, cartões 1:36:57,745 → 1:37:19,534 e noticiário 1:41:49,570 → 1:43:19,560 (o pedaço de 17 s "dúvida" no começo do noticiário foi trocado por ele). Nenhum pedaço do show marcado.
- **A borda do show cai no começo da tela preta** mesmo com chuvisco: uma interrupção de 1 ou 2 quadros na tela preta não a divide mais, e um fade (quadros escuros alternados) não conta como tela preta. Na NNN original, a vinheta começa no 1º quadro preto depois dos créditos (1:34:49,016), não mais no meio da imagem do ônibus.
- O arquivo é lido de novo uma vez (a análise guardada da 1.6 não tem a diferença em blocos).
- Teste novo: a mesma gravação de teste com chuvisco em tudo.

**English**

- **Show only on noisy TV recordings**: the still/moving test now uses a 4×4-block frame difference, so analog noise no longer hides a static news studio. Black-frame boundary search tolerates 1–2 noisy frames and ignores fades. Analysis cache is re-read once.

## 1.6

**Português**

- **Só o show.** Nova opção na aba Propagandas (ligada de fábrica): além das propagandas, marca para sair o que **não é o show**: o noticiário no fim da transmissão, a vinheta do canal, os cartões de patrocínio ("提供"), o "THE END" e um plantão de notícias no meio. Cada trecho aparece na lista com o tipo (nova coluna **O que é**: *propaganda*, *vinheta / encerramento*, *cartões de patrocínio / vinheta do canal*, *noticiário*), como *provável*; desmarque o que quiser manter. Desligar a opção desmarca todos de uma vez.
  - Como acha: o modelo do show sai do próprio arquivo (o miolo, fora dos intervalos). Um concerto é escuro e mexe muito; a moldura da transmissão é clara (estúdio, cartões, gráficos) e quase parada. Um trecho fora do show tem de ficar pelo menos 8 s bem mais claro e parado que o show, e estar na ponta do arquivo, encostado num intervalo, ou ser longo (20 s) e com locutor. Uma luz de palco parada no meio do show, com música, fica.
  - A fronteira do lado do show cai na tela preta/parada que separa o fim do programa do que vem depois, no quadro exato; os créditos que rolam sobre a plateia ficam.
  - Testado nas duas gravações do show do Michael Jackson (NTV, 1987): sai tudo a partir de 1:24:28,23 na cópia NNN (e 1:35:48,20 na cópia completa); nenhum pedaço do show marcado.
- **Conserto: salvar a partir de um MKV** (por exemplo, um arquivo "sem propagandas" gravado pelo próprio EternalCut). O MKV guarda os horários em milissegundos, então o passo entre quadros sai 33 ou 34 ms; o EternalCut achava 30,3 quadros/s e o H.264 era recusado ("quadros com duração diferente") e o MPEG-2 não passava na conferência. Agora a taxa vem da média dos passos e encaixa na taxa padrão (29,97).
- Testes novos (MPEG-2 e H.264 em MKV): a moldura sai do 1º quadro preto em diante, nada do show sai, e o arquivo gravado tem exatamente os quadros do show.

**English**

- **Show only** option (Propagandas tab, on by default): besides commercials, marks non-show content for removal — end-of-broadcast news, channel idents, sponsor cards, "THE END", mid-show news flashes — each with a type in the new **What** column. Detection uses a show model taken from the file itself (dark, moving concert vs bright, static wrapper), requires adjacency to the file edges or a commercial break (or a long spoken segment), and snaps the show-side boundary to the black/still frame between program and wrapper.
- **Fix: saving from MKV input** (ms timestamps): the frame rate was estimated as 1000/33; now the mean frame step is used and snapped to the standard rate.

## 1.5

**Português**

- **Conserto: o show gravado ficava sem som no VLC e no Kodi com o FFmpeg 9** (o do PC). O som estava no arquivo, mas inteiro depois da imagem (no show de 5 GB, o 1º pacote de som ficou na posição 5,12 GB): os players leem o arquivo em ordem e não acham o som. Causa: o FFmpeg 7+ decide a ordem em que lê as entradas pelos horários de antes dos filtros de pacotes, e o som era deslocado por um filtro na própria gravação; além disso, o vídeo cru vindo do EternalCut confundia a mistura. Agora (1) o som do show é separado antes, já com os horários do arquivo novo, e (2) a gravação passa por dois FFmpeg em fila (o vídeo cru vira Matroska e só então é misturado com o som). Testado no próprio PC com o FFmpeg 9.0.2: som e imagem misturados (maior atraso 0,0 s).
- **A conferência agora confere a mistura** das faixas dentro do arquivo: se o som ficar mais de 5 s longe da imagem, o arquivo não passa (antes passava, porque cada pacote estava certo).
- O autoteste usa uma propaganda de 20 s (passa dos 10 s em que o FFmpeg segura as faixas), então pega esse tipo de problema com o FFmpeg instalado.
- A faixa de vídeo do arquivo novo vem marcada como padrão.

**English**

- **Fix: no sound in VLC/Kodi with FFmpeg 9**: audio was written entirely after the video (FFmpeg 7+ input scheduling uses pre-bitstream-filter timestamps; raw elementary video input confused interleaving). Audio is now prepared beforehand with final timestamps and muxing goes through two chained FFmpeg processes (raw ES → Matroska → final mux). Verified on the user's FFmpeg 9.0.2.
- Verification now checks interleaving (fails above 5 s); self-test uses a 20 s ad to exercise it.

## 1.4

**Português**

- **Tirar as propagandas também de vídeos H.264** (MP4, MKV, TS; sem quadros B, como os de captura, celular e muitos do YouTube). Os pacotes de vídeo são copiados byte a byte entre os quadros-chave; só os quadros do começo de cada trecho até o próximo quadro-chave são recodificados com o libx264 no menor quantizador que emenda sem estragar o resto (qp 1, perfil da base, SPS/PPS com outro número; no show de teste o pior quadro ficou a 67,5 dB). Áudio AAC copiado pacote por pacote. A mesma conferência de tudo.
- **Detecção mais sensível nas bordas:** um comercial que começa escuro, num vídeo com barras pretas dos lados (SD ampliado para 1080p), passava despercebido (o 1º comercial de um intervalo ficava de fora). E os 2 segundos do logotipo no fim de um comercial "fora da duração padrão" agora saem junto (era um comercial de 30 s com o final escuro).
- Os quadros por segundo da emenda vêm dos próprios quadros do arquivo (um MP4 de 30 quadros/s exatos era tratado como 29,97).
- Autoteste também com H.264.

**English**

- **Commercial removal for H.264** (without B-frames): byte-exact copy between keyframes, only the head of each segment re-encoded with libx264 qp 1 in the base profile with a different SPS id (worst frame 67.5 dB in the test show); AAC copied packet by packet; full verification.
- More sensitive cut detection (dark ad starts in pillarboxed upscaled video); real frame rate from the file's own frames.

## 1.3

**Português**

- **Conserto: não salvava com o FFmpeg 8** ("Codec AVOption top ... is not a encoding option"). O FFmpeg 8 tirou a opção `-top`; o campo de cima primeiro agora vai pelo filtro `setfield`, e as opções do codificador das emendas são testadas uma vez com o FFmpeg instalado (cai para as mais simples se alguma não existir).
- **Imagem exata em gravações de TV/DVD (MPEG-PS).** A busca do FFmpeg num `.mpg/.mpeg/.vob` mostrava o quadro 7 a 15 quadros DEPOIS do pedido: na linha azul parecia que a propaganda ainda estava ali, uns quadros antes do vermelho. Agora a imagem é escolhida pelo horário do próprio quadro. A imagem parada de um vídeo entrelaçado mostra só um campo do quadro (o desentrelaçador misturava o quadro seguinte); num quadro meio show / meio propaganda, mostra o campo do show.
- **Fronteiras relidas e conferidas.** Cada fronteira é relida em tamanho cheio meio segundo antes e depois; se houver ali uma troca de imagem mais forte que a escolhida, o intervalo aparece com ⚠ para conferir.
- **Miniaturas das 4 bordas** do intervalo escolhido (último quadro do show, 1º da propaganda, último da propaganda, 1º do show), relidas no quadro exato; clique para levar a linha azul até ela.
- Autoteste novo: grava uma gravação de TV pequena com o FFmpeg instalado e confere tudo (pega mudanças de versão do FFmpeg antes de um arquivo de 3 GB).

**English**

- **Fix: saving failed with FFmpeg 8** (`-top` was removed): field order via `setfield`, encoder options probed once.
- **Exact still frames for MPEG-PS** (FFmpeg's seek landed 7–15 frames late); interlaced stills show a single field (no bleeding from the next frame).
- Boundaries re-read at full size ±0.5 s with a warning if a stronger cut is nearby; 4 exact edge thumbnails; end-to-end self-test with the installed FFmpeg.

## 1.2

**Português**

- **Tirar as propagandas de gravações de TV** (aba *Propagandas*, módulo novo `EternalCut_anuncios.py`). Uma passada pelo arquivo (imagem pequena, som, lista de pacotes); intervalos achados por cadeias de comerciais de 15/30/45/60 s (cortes com silêncio), por repetição do som (impressão digital, como no EternalDub) e por trechos avulsos bem mais claros que o show; fronteira afinada no quadro e no campo. Lista com *certo / provável / dúvida*, zonas vermelhas na onda, ajuste pela seleção, intervalos novos à mão.
- **Gravar o show sem as propagandas** (MPEG-1/2): pacotes de vídeo copiados byte a byte entre quadros-chave, só os quadros de cada emenda recodificados (q 1, ~50 dB) com o campo da propaganda trocado pelo do show quando a troca foi no meio do quadro; ou "sem recodificar nada". Áudio copiado pacote por pacote, no lugar exato. Conferência: pacotes de vídeo e áudio idênticos e no horário certo, quadros das emendas decodificados e comparados.
- Pacotes de vídeo sem horário (MPEG-PS) completados pelo tipo de cada quadro.
- Abrir `.mpg`, `.mpeg`, `.vob`, `.mts` direto pela janela de abrir.
- Os quadros e quadros-chave do arquivo inteiro aparecem na onda depois de procurar as propagandas (navegação quadro a quadro na hora, também em MPEG-PS).

**English**

- **Commercial removal for TV recordings** (*Propagandas* tab, new `EternalCut_anuncios.py`): single-pass analysis, detection by chains of standard-length spots with silent cuts, repeated audio (fingerprinting) and lone bright segments; boundaries refined to the exact frame and field.
- **Save the show without commercials** (MPEG-1/2): byte-exact packet copy between keyframes, only the joint frames re-encoded (q 1, ~50 dB) with field repair for mid-frame transitions, or a no-re-encode mode; audio copied packet by packet with exact sync; full verification.
- Missing PTS in MPEG-PS video reconstructed from picture types; `.mpg/.mpeg/.vob/.mts` in the open dialog.

## 1.1

**Português**

- **Salvar em MP4.** *MP4 sem perda*: o mesmo corte por pacotes do MKV, com o vídeo (H.264, HEVC ou AV1) copiado e conferido pacote por pacote; o áudio que você está ouvindo vai copiado se for AAC/MP3, senão vira AAC 256 kb/s cortado na amostra exata do primeiro quadro. *MP4 para editar no celular*: H.264 + AAC recodificados, corte no quadro exato (sem depender de quadro-chave), HDR convertido para SDR, desentrelaçado, pixel quadrado, barras pretas tiradas (opcional), 1080p/720p/original, um quadro-chave por segundo, faststart. Adaptado do `Exportar_para_o_site.bat` e do EternalFanEdit.
- **Conferência do MP4.** Pacotes do vídeo idênticos (sem perda); decodificação inteira sem erro, número de quadros, imagem do começo e do fim igual à do filme no mesmo instante (o teste pega um quadro a mais) e som medido contra o do filme (o teste pega 5 ms).
- **Leitura muito mais rápida em arquivos grandes.** Índice do MKV (Cues) lido direto do arquivo: quadros-chave do filme inteiro na hora, Ctrl+setas instantâneo, e a lista de pacotes do corte começa no quadro-chave certo (num UHD, ~250 MB a menos por corte; o plano sai idêntico). A onda é lida aos pedaços, primeiro onde você está olhando, todas as faixas numa passada só (trocar de faixa é instantâneo) e guardada aos pedaços. Blocos da lista de quadros do tamanho do arquivo (10 s num UHD, 2 min num DVD).
- **Prévias:** imagem HDR convertida para SDR (não fica mais lavada), placa de vídeo para decodificar (opcional, volta sozinho para o processador se falhar) e prévia ao tocar mais leve.
- **Conferência de intercalação:** o MKV/MP4 gravado é conferido também quanto à mistura das faixas (armadilha dos anexos no FFmpeg 7+).
- Cache das ondas com a versão do FFmpeg na chave (outra versão não reaproveita uma onda que poderia estar deslocada).

**English**

- **MP4 output.** *Lossless MP4*: the same packet-level cut, video (H.264/HEVC/AV1) copied and verified packet by packet; the audio track being listened to is copied if AAC/MP3, otherwise converted to AAC 256 kb/s trimmed at the first frame's exact sample. *MP4 for phone editing*: re-encoded H.264 + AAC, frame-exact cut, HDR→SDR, deinterlacing, square pixels, optional black-bar crop, 1080p/720p/original, 1-second GOP, faststart.
- **MP4 verification**: identical video packets (lossless); full decode, frame count, first/last frames matched against the movie, audio sync measured.
- **Much faster on large files**: MKV Cues read directly (instant keyframes, smaller packet windows with an identical plan), chunked waveform reading where you are looking first, all tracks in one pass, chunk-level cache; index blocks sized by bitrate.
- **Previews**: HDR tone-mapped, optional GPU decoding with automatic fallback, lighter playback preview.
- Interleaving check after writing; waveform cache keyed by FFmpeg identity.

## 1.0

**Português**

- Primeira versão. Salva trechos de filmes (MKV) sem recodificar nada, com plano pacote por pacote (quadro-chave anterior ou seguinte, GOP aberto, fim sem quadros estragados, áudio com um pacote de aquecimento e horário exato), cópia com o FFmpeg e conferência depois de gravar (cada pacote idêntico e no mesmo deslocamento; imagens do começo e do fim idênticas).
- Interface com a onda do filme inteiro (zoom até os quadros, quadros-chave em laranja, miniatura para navegar), imagem exata do quadro, som com imagem acompanhando, tempos com milissegundos, lista de trechos e registro.
- Legendas (a fala que já estava na tela entra no primeiro quadro), anexos, capítulos do trecho e marcas das faixas preservadas.
- Programa independente para Windows (PyInstaller) e testes automáticos no Linux e no Windows.

**English**

- First release. Saves movie clips (MKV) without re-encoding, with a packet-level plan (previous or next keyframe, open GOP, no broken frames at the end, audio with one warm-up packet and an exact timestamp), an FFmpeg stream copy and verification after writing (every packet identical and equally shifted; first and last frames identical).
- Interface with the whole-movie waveform (zoom down to frames, keyframes in orange, overview strip), exact frame preview, playback with the picture following, millisecond time fields, clip list and log.
- Subtitles (a line already on screen starts on the first frame), attachments, chapters inside the clip and track flags preserved.
- Standalone Windows build (PyInstaller) and automatic tests on Linux and Windows.
