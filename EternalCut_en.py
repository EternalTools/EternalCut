# SPDX-License-Identifier: MIT
# -*- coding: utf-8 -*-
"""EternalCut_en.py - interface em inglês: {texto em português: texto em inglês}.

A chave é o modelo exato passado a _t() no código, com os mesmos campos (%s, %d, {nome}...). Para melhorar uma
tradução, mude só o segundo texto. tests/test_idioma.py (ou rodar este arquivo) confere campos e sobras.
"""

EN = {
    "O arquivo não tem vídeo.":
        "The file has no video.",
    "Lendo o arquivo inteiro (imagem pequena, som e lista de pacotes)...":
        "Reading the whole file (small picture, sound and packet list)...",
    "O FFmpeg não conseguiu ler o arquivo:\n%s":
        "FFmpeg could not read the file:\n%s",
    "  %d quadros do vídeo não têm horário no arquivo (normal em MPEG-PS): lendo o tipo de cada quadro para "
    "completar...":
        "  %d video frames have no timestamp in the file (normal in MPEG-PS): reading each frame's type to fill "
        "them in...",
    "Não consegui descobrir o horário de todos os quadros deste arquivo (%d sem horário). Tente remuxar "
    "antes para MKV (sem recodificar).":
        "Could not work out the timestamp of every frame in this file (%d without one). Try remuxing it to MKV "
        "first (without re-encoding).",
    "  %d cortes de imagem com silêncio.":
        "  %d picture cuts with silence.",
    "  %d trechos de som que passam de novo mais adiante (comerciais repetidos).":
        "  %d stretches of sound that air again later (repeated commercials).",
    "%d comercia%s de duração padrão (%s)":
        "%d commercial%s of standard length (%s)",
    "l":
        "",
    "is":
        "s",
    "o mesmo som passa de novo em %s":
        "the same sound airs again at %s",
    "trecho sozinho entre dois cortes com silêncio, bem mais claro que o show":
        "a lone clip between two cuts with silence, much brighter than the show",
    "pedaço logo depois de um intervalo, fora da duração padrão: confira":
        "a piece right after a break, not a standard length: check it",
    "; vai até o fim do arquivo":
        "; runs to the end of the file",
    "; desde o começo do arquivo":
        "; from the start of the file",
    "%.1f s fora da duração padrão":
        "%.1f s off the standard length",
    "%d comercia%s (%s)":
        "%d commercial%s (%s)",
    "intervalo":
        "break",
    "vinheta / encerramento":
        "ident / closing",
    "cartões de patrocínio / vinheta do canal":
        "sponsor cards / channel ident",
    "noticiário":
        "news",
    "no fim da transmissão":
        "at the end of the broadcast",
    "na abertura":
        "at the opening",
    "entre partes do show":
        "between parts of the show",
    "  %d trecho(s) fora do show: %s":
        "  %d part(s) outside the show: %s",
    "imagem quase parada com locutor (estúdio, gráficos, cartazes)":
        "nearly still picture with an announcer (studio, graphics, cards)",
    "cartões claros e parados (\"提供\", logotipos, \"THE END\")":
        "bright, still cards (\"提供\", logos, \"THE END\")",
    "imagem mais clara e parada que o show, em silêncio":
        "picture brighter and stiller than the show, in silence",
    "fora do show %s — %s (~%d s): %s":
        "outside the show %s — %s (~%d s): %s",
    "Não consegui decodificar os quadros em volta de %s.":
        "Could not decode the frames around %s.",
    "não consegui reler a fronteira em tamanho cheio":
        "could not reread the boundary at full size",
    "no %s há uma troca de imagem mais forte %d quadro(s) %s: confira":
        "at the %s there is a stronger picture change %d frame(s) %s: check it",
    "começo":
        "start",
    "fim":
        "end",
    "antes":
        "before",
    "depois":
        "after",
    "último do show (1º campo)":
        "last of the show (1st field)",
    "1º da propaganda (2º campo)":
        "1st of the commercial (2nd field)",
    "último do show":
        "last of the show",
    "1º da propaganda":
        "1st of the commercial",
    "último da propaganda (1º campo)":
        "last of the commercial (1st field)",
    "1º do show (2º campo)":
        "1st of the show (2nd field)",
    "último da propaganda":
        "last of the commercial",
    "1º do show":
        "1st of the show",
    "Arquivo já lido antes (cache).":
        "File already read before (cache).",
    "Procurando os intervalos comerciais...":
        "Looking for the commercial breaks...",
    "Afinando cada fronteira no quadro (e no campo) exato...":
        "Refining each boundary to the exact frame (and field)...",
    "Quadro exato (recodifica só o pedacinho de cada emenda)":
        "Exact frame (re-encodes only the small piece at each splice)",
    "Sem recodificar nada (pode sobrar até ~0,5 s de propaganda em cada emenda)":
        "No re-encoding at all (up to ~0.5 s of commercial may remain at each splice)",
    "O vídeo é %s: a emenda no quadro exato está pronta para MPEG-2 (TV, DVD, gravador de DVD) e H.264. Use "
    "\"Mandar os trechos do show para a Lista\" e grave cada trecho.":
        "The video is %s: exact-frame splicing is ready for MPEG-2 (TV, DVD, DVD recorder) and H.264. Use \"Send "
        "the show clips to the List\" and save each clip.",
    "Este H.264 tem quadros B: a emenda no quadro exato ainda só funciona em H.264 sem quadros B (como os "
    "vídeos de celular, de captura e vários do YouTube). Use \"Mandar os trechos do show para a Lista\" e "
    "grave cada trecho.":
        "This H.264 has B-frames: exact-frame splicing still only works on H.264 without B-frames (such as "
        "phone, capture and many YouTube videos). Use \"Send the show clips to the List\" and save each clip.",
    "Plano da emenda inconsistente em %s (aviso para o desenvolvedor).":
        "Inconsistent splice plan at %s (note for the developer).",
    "Sem recodificar: em cada emenda pode sobrar até meio segundo de propaganda.":
        "No re-encoding: up to half a second of commercial may remain at each splice.",
    "Este FFmpeg não tem o libx264 (o codificador de H.264): não dá para recodificar as emendas. Use o modo "
    "\"Sem recodificar nada\" ou instale o FFmpeg completo.":
        "This FFmpeg does not have libx264 (the H.264 encoder): the splices cannot be re-encoded. Use the \"No "
        "re-encoding at all\" mode or install the full FFmpeg.",
    "O FFmpeg não conseguiu codificar MPEG-2 para as emendas:\n%s":
        "FFmpeg could not encode MPEG-2 for the splices:\n%s",
    "FFmpeg não encontrado.":
        "FFmpeg not found.",
    "O FFmpeg não conseguiu recodificar a emenda:\n%s":
        "FFmpeg could not re-encode the splice:\n%s",
    "Este vídeo H.264 tem quadros com duração diferente (buracos na linha do tempo): a gravação inteira "
    "ainda não sabe lidar com isso. Use \"Mandar os trechos do show para a Lista\".":
        "This H.264 video has frames of different durations (gaps in the timeline): saving it whole is not "
        "supported yet. Use \"Send the show clips to the List\".",
    "Separando o som do show (faixa %d de %d)...":
        "Extracting the show's sound (track %d of %d)...",
    "O FFmpeg não conseguiu separar o som (faixa %d):\n%s":
        "FFmpeg could not extract the sound (track %d):\n%s",
    "Recodificando %d quadros nas emendas (%s, qualidade máxima)...":
        "Re-encoding %d frames at the splices (%s, maximum quality)...",
    "Gravando o show sem as propagandas (vídeo copiado byte a byte)...":
        "Writing the show without the commercials (video copied byte for byte)...",
    "O FFmpeg que grava o arquivo parou no meio:\n%s":
        "The FFmpeg writing the file stopped midway:\n%s",
    "O FFmpeg não conseguiu ler o vídeo do arquivo:\n%s":
        "FFmpeg could not read the file's video:\n%s",
    "O vídeo do arquivo acabou antes do esperado (%d de %d pacotes).":
        "The file's video ended earlier than expected (%d of %d packets).",
    "O pacote %d do vídeo não tem o tipo de quadro esperado (aviso para o desenvolvedor).":
        "Video packet %d does not have the expected frame type (note for the developer).",
    "O FFmpeg não conseguiu gravar o arquivo:\n%s":
        "FFmpeg could not write the file:\n%s",
    "Não consegui ler os pacotes de %s:\n%s":
        "Could not read the packets of %s:\n%s",
    "Não consegui ler a ordem dos pacotes do arquivo novo:\n%s":
        "Could not read the packet order of the new file:\n%s",
    "Conferindo os pacotes de vídeo do arquivo novo...":
        "Verifying the new file's video packets...",
    "O vídeo novo tem %d quadros; deveria ter %d.":
        "The new video has %d frames; it should have %d.",
    "O pacote de vídeo copiado %d (%s) não ficou idêntico ao do arquivo.":
        "Copied video packet %d (%s) is not identical to the one in the file.",
    "O pacote de vídeo %d mudou de tamanho.":
        "Video packet %d changed size.",
    "Um quadro do vídeo novo ficou %.1f ms fora do horário certo.":
        "A frame of the new video is %.1f ms off its correct time.",
    "Conferindo se o som e a imagem estão bem misturados no arquivo...":
        "Checking that sound and picture are properly interleaved in the file...",
    "O som e a imagem ficaram mal misturados no arquivo novo (um pedaço de uma faixa foi gravado %.0f s "
    "depois do lugar). Os players (VLC, Kodi) tocariam sem som ou pulando.":
        "Sound and picture are badly interleaved in the new file (a piece of one track was written %.0f s after "
        "its place). Players (VLC, Kodi) would play it without sound or skipping.",
    "Vídeo: %d quadros; %d pacotes copiados idênticos ao arquivo (MD5) e %d quadros recodificados nas "
    "emendas; todos no horário certo (diferença máxima %.1f ms, o MKV guarda milissegundos).":
        "Video: %d frames; %d copied packets identical to the file (MD5) and %d frames re-encoded at the "
        "splices; all at the correct time (maximum difference %.1f ms, MKV stores milliseconds).",
    "Conferindo o áudio %d...":
        "Verifying audio %d...",
    "O áudio %d tem %d pacotes; deveria ter %d.":
        "Audio %d has %d packets; it should have %d.",
    "Um pacote do áudio %d não ficou idêntico ao do arquivo (em %s).":
        "A packet of audio %d is not identical to the one in the file (at %s).",
    "Um pacote do áudio %d ficou %.1f ms fora do horário certo.":
        "A packet of audio %d is %.1f ms off its correct time.",
    "Áudio %d: %d pacotes copiados idênticos ao arquivo, cada um no lugar exato (sincronia com o vídeo igual "
    "à do arquivo em cada trecho; diferença máxima %.1f ms).":
        "Audio %d: %d copied packets identical to the file, each in its exact place (sync with the video as in "
        "the file in every part; maximum difference %.1f ms).",
    "Conferindo os quadros em volta de cada emenda...":
        "Verifying the frames around each splice...",
    "O quadro recodificado de %s ficou diferente demais do original (%.1f dB).":
        "The re-encoded frame at %s is too different from the original (%.1f dB).",
    "O quadro copiado de %s não ficou idêntico ao original depois da emenda.":
        "The copied frame at %s is not identical to the original after the splice.",
    "Som e imagem bem misturados no arquivo (o maior atraso entre as faixas é de %.1f s): os players tocam "
    "os dois juntos.":
        "Sound and picture properly interleaved in the file (the largest lag between tracks is %.1f s): players "
        "play both together.",
    "Emendas: %d quadros copiados em volta delas decodificam idênticos ao arquivo%s.":
        "Splices: %d copied frames around them decode identical to the file%s.",
    "; os %d recodificados ficaram a %.1f dB ou mais do original (acima de 40 dB não se vê diferença)":
        "; the %d re-encoded ones are %.1f dB or more from the original (above 40 dB no difference is visible)",
    "o arquivo não tem vídeo":
        "the file has no video",
    "o vídeo é %s (a emenda no quadro exato está pronta para MPEG-2 e H.264 sem quadros B)":
        "the video is %s (exact-frame splicing is ready for MPEG-2 and H.264 without B-frames)",
    "este H.264 tem quadros B (a emenda no quadro exato só funciona em H.264 sem quadros B)":
        "this H.264 has B-frames (exact-frame splicing only works on H.264 without B-frames)",
    "O FFmpeg não conseguiu listar os pacotes do vídeo:\n%s":
        "FFmpeg could not list the video packets:\n%s",
    "O vídeo não tem pacotes neste trecho.":
        "The video has no packets in this clip.",
    "Não consegui o horário de todos os quadros do trecho.":
        "Could not get the timestamp of every frame in the clip.",
    "Quadro exato indisponível: %s. O trecho sai do quadro-chave anterior, sem recodificar.":
        "Exact frame unavailable: %s. The clip starts at the previous keyframe, without re-encoding.",
    "Quadro exato indisponível (%s): saiu do quadro-chave anterior, sem recodificar.":
        "Exact frame unavailable (%s): started at the previous keyframe, without re-encoding.",
    "legendas":
        "subtitles",
    "anexos":
        "attachments",
    "capítulos":
        "chapters",
    "Quadro exato: copiando o trecho para uma peça de trabalho (sem perda)...":
        "Exact frame: copying the clip to a working piece (lossless)...",
    "Lendo a lista de pacotes do vídeo da peça...":
        "Reading the piece's video packet list...",
    "Quadro exato indisponível: %s Gravando do quadro-chave anterior.":
        "Exact frame unavailable: %s Writing from the previous keyframe.",
    "Quadro exato indisponível (este vídeo tem quadros B): saiu do quadro-chave anterior, sem recodificar.":
        "Exact frame unavailable (this video has B-frames): started at the previous keyframe, without "
        "re-encoding.",
    "O trecho ficou vazio.":
        "The clip came out empty.",
    "Conferido: quadro exato, %s → %s (%d quadros): %d copiados byte a byte e %d recodificados nas pontas "
    "(%d no começo, %d no fim) na qualidade máxima do %s.":
        "Verified: exact frame, %s → %s (%d frames): %d copied byte for byte and %d re-encoded at the ends (%d "
        "at the start, %d at the end) at the maximum quality of %s.",
    "No quadro exato o arquivo leva o vídeo e os áudios; %s deste filme não foram junto (use o modo "
    "\"quadro-chave anterior\" se precisar deles).":
        "In exact-frame mode the file carries the video and the audio tracks; this movie's %s did not go along "
        "(use the \"previous keyframe\" mode if you need them).",
    " e ":
        " and ",
    "Não consegui gerar o vídeo de teste:\n%s":
        "Could not generate the test video:\n%s",
    "O corte no quadro exato não foi feito: %s":
        "The exact-frame cut was not made: %s",
    "O trecho saiu com %d quadros; deveriam ser %d.":
        "The clip came out with %d frames; it should have %d.",
    "O quadro %d do trecho não é o %d do filme (%s).":
        "Frame %d of the clip is not frame %d of the movie (%s).",
    "Conferido: ":
        "Verified: ",
    "A releitura das fronteiras errou o quadro (%.3f / %.3f).":
        "Rereading the boundaries missed the frame (%.3f / %.3f).",
    "%d quadros recodificados; %s":
        "%d frames re-encoded; %s",
    "MKV sem perda":
        "Lossless MKV",
    "MP4 sem perda":
        "Lossless MP4",
    "MP4 para editar no celular":
        "MP4 for phone editing",
    "janela curta (%s)":
        "short window (%s)",
    "O FFmpeg não foi encontrado (ffmpeg e ffprobe).":
        "FFmpeg was not found (ffmpeg and ffprobe).",
    "Este FFmpeg é antigo demais (falta o filtro '%s' com a opção '%s'). Instale o FFmpeg 6 ou mais novo.":
        "This FFmpeg is too old (the '%s' filter lacks the '%s' option). Install FFmpeg 6 or newer.",
    "filtro":
        "filter",
    "FFmpeg não encontrado (%s). Instale o FFmpeg ou indique o caminho em Opções.":
        "FFmpeg not found (%s). Install FFmpeg or set its path in Options.",
    "Digite um tempo (por exemplo 1:02:03.456).":
        "Type a time (for example 1:02:03.456).",
    "Para usar quadros (hh:mm:ss:qq) o filme precisa estar aberto.":
        "To use frames (hh:mm:ss:ff) the movie must be open.",
    "Não entendi o tempo \"%s\". Use por exemplo 1:02:03.456":
        "Could not understand the time \"%s\". Use for example 1:02:03.456",
    "Vídeo":
        "Video",
    "Áudio":
        "Audio",
    "Legenda":
        "Subtitle",
    "Anexo":
        "Attachment",
    "Dados":
        "Data",
    "entrelaçado":
        "interlaced",
    "%d canais":
        "%d channels",
    "padrão":
        "default",
    "forçada":
        "forced",
    "comentário":
        "commentary",
    "Não consegui abrir o arquivo:\n%s\n%s":
        "Could not open the file:\n%s\n%s",
    "EBML: número inválido":
        "EBML: invalid number",
    "O ffprobe não conseguiu ler os pacotes:\n%s":
        "ffprobe could not read the packets:\n%s",
    "Pedido: %s → %s (%s)":
        "Requested: %s → %s (%s)",
    "Vídeo: %s → %s (%s%s)":
        "Video: %s → %s (%s%s)",
    ", %d quadros":
        ", %d frames",
    "  começa no quadro-chave %s antes do início marcado (%d quadro(s))%s":
        "  starts at the keyframe %s before the marked start (%d frame(s))%s",
    ": sem recodificar, o vídeo só pode começar num quadro-chave":
        ": without re-encoding, video can only start at a keyframe",
    "  ATENÇÃO: começa %s DEPOIS do início marcado (no quadro-chave seguinte; %d quadro(s) do começo ficam "
    "de fora)":
        "  WARNING: starts %s AFTER the marked start (at the next keyframe; %d frame(s) of the start are left "
        "out)",
    "  começa exatamente no início marcado":
        "  starts exactly at the marked start",
    "  termina %d quadro(s) depois do fim marcado (necessários para decodificar os últimos)":
        "  ends %d frame(s) after the marked end (needed to decode the last ones)",
    "  termina no fim do vídeo do filme":
        "  ends at the end of the movie's video",
    "  %d quadro(s) B do GOP aberto ficaram de fora (são de antes do quadro-chave e dependiam de um quadro "
    "anterior)":
        "  %d open-GOP B-frame(s) were left out (they come before the keyframe and depended on an earlier frame)",
    "%s: nada dentro do trecho":
        "%s: nothing inside the clip",
    "vídeo":
        "video",
    "início marcado":
        "marked start",
    "%s: %s → %s (%d pacotes; %s)":
        "%s: %s → %s (%d packets; %s)",
    "começa junto com o %s":
        "starts together with the %s",
    "começa %s antes do %s":
        "starts %s before the %s",
    "começa %s depois do %s":
        "starts %s after the %s",
    "%s: %d fala(s)":
        "%s: %d line(s)",
    "%s: %s → %s (%d pacotes)":
        "%s: %s → %s (%d packets)",
    "O zero do arquivo novo é o tempo %s do filme (todas as faixas deslocadas igualmente).":
        "The new file's zero is time %s of the movie (all tracks shifted equally).",
    "A faixa de vídeo não tem nenhum quadro-chave marcado perto do trecho; não dá para cortar sem "
    "recodificar.":
        "The video track has no marked keyframe near the clip; it cannot be cut without re-encoding.",
    "Não há quadro-chave depois do início marcado.":
        "There is no keyframe after the marked start.",
    "O trecho é curto demais: não há nenhum quadro entre o quadro-chave (%s) e o fim marcado.":
        "The clip is too short: there is no frame between the keyframe (%s) and the marked end.",
    "O quadro-chave em %s não é um ponto de corte limpo (há quadros decodificados antes dele que aparecem "
    "depois). Tente o modo 'quadro-chave seguinte' ou outro ponto.":
        "The keyframe at %s is not a clean cut point (frames decoded before it are shown after it). Try the "
        "'next keyframe' mode or another point.",
    "vídeo só de quadros completos: o corte poderia começar em qualquer quadro":
        "intra-only video: the cut could start at any frame",
    "nenhum pacote perto do trecho":
        "no packets near the clip",
    "a faixa não tem som dentro do trecho":
        "the track has no sound inside the clip",
    "começa %d pacote(s) antes, num horário exato (o MKV guarda milissegundos e estes pacotes duram %s ms: o "
    "horário do primeiro erra %s ms em vez de %s ms)":
        "starts %d packet(s) earlier, at an exact timestamp (MKV stores milliseconds and these packets last %s "
        "ms: the first one's timestamp is off by %s ms instead of %s ms)",
    "%s: os horários dos pacotes não estão em ordem perto do trecho; não dá para cortar com segurança.":
        "%s: the packet timestamps are out of order near the clip; it cannot be cut safely.",
    "uma legenda em imagem que já estava na tela no começo não entra (só as que começam dentro do trecho)":
        "a picture subtitle already on screen at the start is left out (only those that start inside the clip go "
        "in)",
    "%d fala(s) que já estava(m) na tela no começo entra(m) a partir do primeiro quadro":
        "%d line(s) already on screen at the start go(es) in from the first frame",
    "O fim do trecho precisa vir depois do início.":
        "The end of the clip must come after the start.",
    "Nenhuma faixa escolhida.":
        "No track selected.",
    "capa embutida (não entra)":
        "embedded cover (not included)",
    "%s: há pacotes sem horário dentro do trecho; o EternalCut não corta este arquivo para não arriscar um "
    "buraco. Relate o problema na página do projeto.":
        "%s: there are packets without a timestamp inside the clip; EternalCut does not cut this file, to avoid "
        "the risk of a gap. Please report it on the project page.",
    "Não há nada do filme dentro do trecho escolhido.":
        "There is nothing from the movie inside the chosen clip.",
    "Aviso: os horários deste arquivo têm precisão diferente de 1 ms; o MKV gravado pelo FFmpeg guarda 1 ms, "
    "então cada pacote pode variar até 0,5 ms.":
        "Note: this file's timestamps have a precision other than 1 ms; the MKV written by FFmpeg stores 1 ms, "
        "so each packet can vary by up to 0.5 ms.",
    "Capítulo %d":
        "Chapter %d",
    "comment=EternalCut %s · %s · início %s":
        "comment=EternalCut %s · %s · start %s",
    "Lendo a lista de pacotes de %s a %s...":
        "Reading the packet list from %s to %s...",
    "Não consegui achar os quadros-chave em volta do trecho.":
        "Could not find the keyframes around the clip.",
    "Não consegui conferir o arquivo: %s":
        "Could not verify the file: %s",
    "%s\n\nO arquivo NÃO passou na conferência e ficou com o nome:\n%s":
        "%s\n\nThe file did NOT pass verification and was named:\n%s",
    "Falta espaço em %s: o trecho precisa de uns %d MB e há %d MB livres.":
        "Not enough space on %s: the clip needs about %d MB and %d MB are free.",
    "Formato desconhecido: %s":
        "Unknown format: %s",
    "O trecho não pode ser gravado por cima do próprio filme.":
        "The clip cannot be written over the movie itself.",
    "O MP4 sem perda precisa de um vídeo (este arquivo só tem som).":
        "Lossless MP4 needs a video (this file only has sound).",
    "O vídeo deste arquivo é %s: o MP4 sem perda só leva H.264, HEVC ou AV1 copiados.\n\nUse \"MP4 para editar "
    "no celular\" (recodifica em H.264) ou salve em MKV.":
        "This file's video is %s: lossless MP4 only carries copied H.264, HEVC or AV1.\n\nUse \"MP4 for phone "
        "editing\" (re-encodes to H.264) or save as MKV.",
    "%s: o MP4 vai com este áudio convertido para AAC %d kb/s estéreo (o celular não garante %s), de %s a %s "
    "do filme — o mesmo tempo do vídeo.":
        "%s: the MP4 carries this audio converted to AAC %d kb/s stereo (phones do not guarantee %s), from %s to "
        "%s of the movie — the same time span as the video.",
    "O MP4 vai sem áudio.":
        "The MP4 will have no audio.",
    "Gravando (cópia dos pacotes, sem recodificar%s)...":
        "Writing (packet copy, no re-encoding%s)...",
    " o vídeo":
        " of the video",
    "O FFmpeg não conseguiu gravar o trecho":
        "FFmpeg could not write the clip",
    "Conferindo pacote por pacote...":
        "Verifying packet by packet...",
    "Conferindo as imagens do começo e do fim...":
        "Verifying the pictures at the start and end...",
    "Conferindo o áudio AAC contra o do filme...":
        "Verifying the AAC audio against the movie's...",
    "O arquivo novo tem %d faixas e %d anexos; eram esperados %d e %d.":
        "The new file has %d tracks and %d attachments; %d and %d were expected.",
    "O anexo %s não veio igual.":
        "Attachment %s did not come out the same.",
    "A faixa %d mudou (%s %s -> %s %s).":
        "Track %d changed (%s %s -> %s %s).",
    "O arquivo novo tem pacotes numa faixa que não devia ter (%d).":
        "The new file has packets in a track that should have none (%d).",
    "%s: o arquivo novo tem pacotes a mais (o plano tinha %d).":
        "%s: the new file has extra packets (the plan had %d).",
    "%s: o pacote %d não é igual ao do filme (conteúdo diferente).":
        "%s: packet %d is not the same as the movie's (different content).",
    "%s: o pacote %d está em %s; devia estar em %s (a sincronia mudaria).":
        "%s: packet %d is at %s; it should be at %s (sync would change).",
    "As faixas do arquivo novo ficaram mal intercaladas (um pedaço de uma faixa foi gravado %.1f s depois do "
    "lugar). Os players podem pular ou perder a faixa.":
        "The new file's tracks are badly interleaved (a piece of one track was written %.1f s after its place). "
        "Players may skip or lose the track.",
    "%s: o arquivo novo tem %d pacotes; o plano tinha %d.":
        "%s: the new file has %d packets; the plan had %d.",
    "  %s: %d pacotes idênticos ao original":
        "  %s: %d packets identical to the original",
    "Não consegui ler as amostras do áudio para conferir:\n%s":
        "Could not read the audio samples to verify them:\n%s",
    "  %s: %d pacotes com as mesmas amostras do original (LPCM do disco gravado como PCM comum, sem perda)":
        "  %s: %d packets with the same samples as the original (disc LPCM stored as plain PCM, lossless)",
    "%s: falta o arquivo do filme para conferir as amostras.":
        "%s: the movie file is missing, so the samples cannot be verified.",
    "%s: não consegui ler as amostras do filme para conferir.":
        "%s: could not read the movie's samples to verify them.",
    "%s: o pacote %d não tem as mesmas amostras do filme.":
        "%s: packet %d does not have the same samples as the movie.",
    "Conferido: %d pacotes, todos idênticos aos do filme e com o mesmo deslocamento de horário (%s) em todas "
    "as faixas.":
        "Verified: %d packets, all identical to the movie's and with the same time shift (%s) on every track.",
    "Não consegui decodificar as imagens para conferir:\n%s":
        "Could not decode the pictures to verify them:\n%s",
    "As imagens do %s do trecho não ficaram iguais às do filme (%d quadros no filme, %d no trecho; diferem a "
    "partir do quadro %d).":
        "The pictures at the %s of the clip are not the same as the movie's (%d frames in the movie, %d in the "
        "clip; they differ from frame %d on).",
    "Conferido: %d quadros do começo e do fim decodificados nos dois arquivos, imagens idênticas.":
        "Verified: %d frames from the start and end decoded from both files, identical pictures.",
    "Não consegui ler o som para conferir:\n%s":
        "Could not read the sound to verify it:\n%s",
    "O arquivo novo ficou sem a faixa de áudio.":
        "The new file came out without the audio track.",
    "O áudio do arquivo novo dura %s; devia durar %s.":
        "The new file's audio lasts %s; it should last %s.",
    "O som do %s do trecho ficou %+.1f ms fora do lugar em relação ao filme.":
        "The sound at the %s of the clip is %+.1f ms out of place compared with the movie.",
    "Conferido: o som (%s) está no mesmo lugar que no filme (%s; diferença máxima %.2f ms).":
        "Verified: the sound (%s) is in the same place as in the movie (%s; maximum difference %.2f ms).",
    "começo e fim":
        "start and end",
    "O som do trecho é quase silêncio: a sincronia foi conferida só pelos horários.":
        "The clip's sound is nearly silent: sync was verified by timestamps only.",
    "Não achei os quadros do vídeo em volta do trecho.":
        "Could not find the video frames around the clip.",
    "O trecho é curto demais (nenhum quadro inteiro).":
        "The clip is too short (no whole frame).",
    "Recodificado para o celular (H.264 + AAC): começa EXATAMENTE em %s e termina em %s (%d quadros, %s).":
        "Re-encoded for the phone (H.264 + AAC): starts EXACTLY at %s and ends at %s (%d frames, %s).",
    "  imagem %dx%d (pixel quadrado), %s quadros/s%s":
        "  picture %dx%d (square pixels), %s frames/s%s",
    "; telecine 3:2 desfeito (os quadros originais do filme)":
        "; 3:2 telecine undone (the movie's original frames)",
    "; desentrelaçado (um quadro por campo: nada do movimento se perde)":
        "; deinterlaced (one frame per field: no motion is lost)",
    "O MP4 para celular precisa de um vídeo (este arquivo só tem som).":
        "The phone MP4 needs a video (this file only has sound).",
    "Este FFmpeg não tem o libx264 (o codificador H.264). Instale o FFmpeg do gyan.dev (winget install "
    "Gyan.FFmpeg).":
        "This FFmpeg does not have libx264 (the H.264 encoder). Install the gyan.dev FFmpeg (winget install "
        "Gyan.FFmpeg).",
    "Medindo as barras pretas dentro do trecho...":
        "Measuring the black bars inside the clip...",
    "Este vídeo é HDR e este FFmpeg não tem o filtro zscale para converter para SDR (sem isso a imagem fica "
    "lavada no celular). Use o FFmpeg do gyan.dev (winget install Gyan.FFmpeg).":
        "This video is HDR and this FFmpeg lacks the zscale filter to convert it to SDR (without it the picture "
        "looks washed out on the phone). Use the gyan.dev FFmpeg (winget install Gyan.FFmpeg).",
    "comment=EternalCut %s · %s · %s a %s":
        "comment=EternalCut %s · %s · %s to %s",
    "O vídeo do MP4 não saiu em H.264 4:2:0 (%s %s).":
        "The MP4 video did not come out as H.264 4:2:0 (%s %s).",
    "O vídeo saiu %dx%d; devia ser %dx%d.":
        "The video came out %dx%d; it should be %dx%d.",
    "O MP4 devia ter uma faixa de áudio AAC.":
        "The MP4 should have one AAC audio track.",
    "Não consegui contar os quadros do MP4: %s":
        "Could not count the MP4's frames: %s",
    "O MP4 tem %d quadros; o trecho tem %d.":
        "The MP4 has %d frames; the clip has %d.",
    "Conferido: %d quadros (%s), imagem %dx%d H.264.":
        "Verified: %d frames (%s), %dx%d H.264 picture.",
    "O MP4 não decodifica sem erros:\n%s":
        "The MP4 does not decode without errors:\n%s",
    "Conferido: o MP4 decodifica inteiro sem nenhum erro.":
        "Verified: the whole MP4 decodes without any error.",
    "A imagem do %s do MP4 está %+d quadro(s) fora do lugar em relação ao filme.":
        "The picture at the %s of the MP4 is %+d frame(s) out of place compared with the movie.",
    "Conferido: a imagem do começo%s é a do filme no mesmo instante (nenhum quadro a mais ou a menos).":
        "Verified: the picture at the start%s is the movie's at the same instant (no frame more or less).",
    " e do fim":
        " and end",
    "A imagem do começo e do fim é parada demais para medir quadro a quadro: conferida pelos horários.":
        "The picture at the start and end is too still to measure frame by frame: verified by timestamps.",
    "Achando os quadros exatos do começo e do fim...":
        "Finding the exact start and end frames...",
    "  barras pretas tiradas: fica a imagem de %dx%d (de %dx%d)":
        "  black bars removed: the picture becomes %dx%d (from %dx%d)",
    "  HDR convertido para SDR (BT.709), para as cores ficarem certas no celular":
        "  HDR converted to SDR (BT.709), so colors look right on the phone",
    "  áudio: %s → AAC %d kb/s estéreo, cortado na mesma amostra do primeiro quadro":
        "  audio: %s → AAC %d kb/s stereo, cut at the same sample as the first frame",
    "  sem áudio":
        "  no audio",
    "Gravando (recodificando em H.264, CRF %d)...":
        "Writing (re-encoding to H.264, CRF %d)...",
    "O FFmpeg não conseguiu gravar o MP4":
        "FFmpeg could not write the MP4",
    "A placa de vídeo falhou; gravando de novo sem ela...":
        "The graphics card failed; writing again without it...",
    "Conferindo o MP4 (quadros, decodificação inteira, imagem e som do começo e do fim)...":
        "Verifying the MP4 (frames, full decode, picture and sound at the start and end)...",
    "Não consegui ler o áudio para desenhar a onda (%s a %s):\n%s":
        "Could not read the audio to draw the waveform (%s to %s):\n%s",
    "Não consegui ler o áudio para desenhar a onda:\n":
        "Could not read the audio to draw the waveform:\n",
    "Falta o PySide6:   python -m pip install PySide6 numpy":
        "PySide6 is missing:   python -m pip install PySide6 numpy",
    "EternalCut_core.py (versão %s) e EternalCut_gui.py (versão %s) não combinam: %s":
        "EternalCut_core.py (version %s) and EternalCut_gui.py (version %s) do not match: %s",
    "Falta o arquivo EternalCut_core.py ao lado do EternalCut_gui.py (%s).":
        "EternalCut_core.py is missing next to EternalCut_gui.py (%s).",
    "Falta o arquivo EternalCut_anuncios.py ao lado do EternalCut_gui.py (%s).":
        "EternalCut_anuncios.py is missing next to EternalCut_gui.py (%s).",
    "Registro":
        "Log",
    "Copiar o registro":
        "Copy the log",
    "Abrir ou fechar o registro":
        "Open or close the log",
    "Esta instalação do Qt não tem suporte a áudio (QtMultimedia).":
        "This Qt installation has no audio support (QtMultimedia).",
    "Não encontrei nenhuma saída de áudio.":
        "No audio output found.",
    "A saída de áudio não aceita 48 kHz estéreo de 16 bits.":
        "The audio output does not accept 48 kHz 16-bit stereo.",
    "Abra um filme":
        "Open a movie",
    "Opções":
        "Options",
    "automático":
        "automatic",
    "Procurar…":
        "Browse…",
    "Conferir imagens":
        "Verify pictures",
    "Conferir também as imagens do começo e do fim (decodifica os dois arquivos)":
        "Also verify the pictures at the start and end (decodes both files)",
    "Placa de vídeo":
        "Graphics card",
    "Usar a placa de vídeo para decodificar (prévias e MP4 para celular; bem mais rápido em 4K/HDR)":
        "Use the graphics card for decoding (previews and phone MP4; much faster in 4K/HDR)",
    "Se a placa falhar, o EternalCut tenta de novo sem ela, sozinho.":
        "If the card fails, EternalCut tries again without it, on its own.",
    "Qualidade do H.264 (CRF): menor = melhor e maior. 18 = praticamente igual ao original; 23 = padrão do "
    "FFmpeg.":
        "H.264 quality (CRF): lower = better and larger. 18 = practically the same as the original; 23 = "
        "FFmpeg's default.",
    "rápido":
        "fast",
    "normal":
        "normal",
    "lento":
        "slow",
    "velocidade":
        "speed",
    "Celular:":
        "Phone:",
    "MP4 para celular":
        "MP4 for phones",
    "Limpar ondas":
        "Clear waveforms",
    "Apagar as ondas guardadas":
        "Delete the stored waveforms",
    "Onde está o %s?":
        "Where is %s?",
    ";;Todos (*)":
        ";;All (*)",
    "%d arquivo(s) de onda apagado(s). As ondas são lidas de novo quando precisar.":
        "%d waveform file(s) deleted. Waveforms are read again when needed.",
    "Abrir filme...":
        "Open movie...",
    "Escolher o MKV (ou arraste o arquivo para a janela)":
        "Choose the MKV (or drag the file onto the window)",
    "Salvar trecho...":
        "Save clip...",
    "Grava o trecho marcado num MKV novo, sem recodificar, e confere o resultado":
        "Writes the marked clip to a new MKV, without re-encoding, and verifies the result",
    "Ouvir":
        "Listen",
    "Ouvir (e ver) a partir da linha azul — Espaço":
        "Listen (and watch) from the blue line — Space",
    "Ouvir o trecho":
        "Listen to the clip",
    "Ouvir do início ao fim do trecho marcado — Shift+Espaço":
        "Listen from start to end of the marked clip — Shift+Space",
    "Marcar início":
        "Mark start",
    "O trecho começa no quadro da linha azul — tecla I":
        "The clip starts at the frame on the blue line — I key",
    "Marcar fim":
        "Mark end",
    "O trecho termina no quadro da linha azul (ele entra) — tecla O":
        "The clip ends at the frame on the blue line (it is included) — O key",
    "Quadro anterior":
        "Previous frame",
    "Quadro seguinte":
        "Next frame",
    "Voltar 1 s":
        "Back 1 s",
    "Avançar 1 s":
        "Forward 1 s",
    "Quadro-chave anterior":
        "Previous keyframe",
    "Quadro-chave seguinte":
        "Next keyframe",
    "Ir ao início do trecho":
        "Go to clip start",
    "Ir ao fim do trecho":
        "Go to clip end",
    "Aproximar":
        "Zoom in",
    "Aproximar (+)":
        "Zoom in (+)",
    "Afastar":
        "Zoom out",
    "Afastar (-)":
        "Zoom out (-)",
    "Filme inteiro":
        "Whole movie",
    "Ver o filme inteiro na onda (0)":
        "See the whole movie in the waveform (0)",
    "Ver o trecho":
        "See the clip",
    "Mostrar o trecho marcado (Z)":
        "Show the marked clip (Z)",
    "Adicionar à lista":
        "Add to list",
    "Guarda este trecho na lista para salvar vários de uma vez":
        "Keeps this clip in the list to save several at once",
    "Abrir":
        "Open",
    "Salvar":
        "Save",
    "Trecho":
        "Clip",
    "Início":
        "Start",
    "Fim":
        "End",
    "Tudo":
        "All",
    "Seleção":
        "Selection",
    "Opções...":
        "Options...",
    "Sobre o EternalCut":
        "About EternalCut",
    "Principal":
        "Main",
    "&Arquivo":
        "&File",
    "Sair":
        "Exit",
    "&Navegar":
        "&Navigate",
    "A&juda":
        "&Help",
    "⏮ chave":
        "⏮ key",
    "Quadro-chave anterior (Ctrl+←)":
        "Previous keyframe (Ctrl+←)",
    "◀ quadro":
        "◀ frame",
    "Quadro anterior (←)":
        "Previous frame (←)",
    "▶ Ouvir":
        "▶ Listen",
    "Ouvir e ver a partir daqui (Espaço)":
        "Listen and watch from here (Space)",
    "quadro ▶":
        "frame ▶",
    "Quadro seguinte (→)":
        "Next frame (→)",
    "chave ⏭":
        "key ⏭",
    "Quadro-chave seguinte (Ctrl+→)":
        "Next keyframe (Ctrl+→)",
    "Ir para este tempo (Enter)":
        "Go to this time (Enter)",
    "Ir para o tempo":
        "Go to time",
    "Faixas":
        "Tracks",
    "Lista":
        "List",
    "Propagandas":
        "Commercials",
    "Roda do mouse: zoom\nArrastar na onda: marcar o trecho\nBordas amarelas: ajustar\nClique: escolher o ponto\n"
    "Botão direito arrastado: mover\nMiniatura embaixo: ir para\nLaranja: quadros-chave":
        "Mouse wheel: zoom\nDrag on the waveform: mark the clip\nYellow edges: adjust\nClick: choose the point\nDrag "
        "with the right button: move\nThumbnail below: go to\nOrange: keyframes",
    "Onda do filme":
        "Movie waveform",
    "Cancelar":
        "Cancel",
    "Digite o tempo exato: 1:02:03.456 (vírgula também vale), 62:03.5, 1h2m3s ou hh:mm:ss:quadros. O valor "
    "gruda no quadro certo.":
        "Type the exact time: 1:02:03.456 (a comma also works), 62:03.5, 1h2m3s or hh:mm:ss:frames. The value "
        "snaps to the right frame.",
    "Marcar (%s)":
        "Mark (%s)",
    "Marcar na linha azul (%s)":
        "Mark at the blue line (%s)",
    "Ir":
        "Go",
    "Mostrar este quadro":
        "Show this frame",
    "Duração":
        "Duration",
    "Corte":
        "Cut",
    "Como cortar o começo e o fim":
        "How to cut the start and the end",
    "Quadro exato":
        "Exact frame",
    "No QUADRO EXATO: só os quadros das pontas recodificados na qualidade máxima, o resto copiado sem perda "
    "(recomendado)":
        "At the EXACT FRAME: only the frames at the ends are re-encoded at maximum quality, the rest is copied "
        "losslessly (recommended)",
    "Chave ◀":
        "Key ◀",
    "No quadro-chave ANTERIOR, sem recodificar nada: começa um pouco antes do marcado":
        "At the PREVIOUS keyframe, without any re-encoding: starts slightly before the mark",
    "Chave ▶":
        "Key ▶",
    "No quadro-chave SEGUINTE, sem recodificar nada: corta o que vem antes dele":
        "At the NEXT keyframe, without any re-encoding: cuts what comes before it",
    "O arquivo começa e termina EXATAMENTE nos quadros marcados (MKV).\nDo início marcado até o 1º "
    "quadro-chave (e alguns quadros do fim) o vídeo é recodificado na qualidade\nmáxima do próprio formato "
    "(MPEG-2 q 1, ~50 dB; H.264 qp 1); todo o resto é copiado byte a byte.\nFunciona com MPEG-2 (DVD, VOB, "
    "gravações de TV) e H.264 sem quadros B. Outros vídeos (HEVC, AV1,\nH.264 com quadros B) saem do "
    "quadro-chave anterior, sem recodificar, e o aviso diz por quê.\nVão o vídeo e os áudios; legendas, "
    "capítulos e anexos só no modo de quadro-chave.":
        "The file starts and ends EXACTLY at the marked frames (MKV).\nFrom the marked start to the 1st keyframe "
        "(and a few frames at the end) the video is re-encoded at the\nmaximum quality of its own format (MPEG-2 "
        "q 1, ~50 dB; H.264 qp 1); everything else is copied byte for byte.\nWorks with MPEG-2 (DVD, VOB, TV "
        "recordings) and H.264 without B-frames. Other videos (HEVC, AV1,\nH.264 with B-frames) start at the "
        "previous keyframe, without re-encoding, and the notice says why.\nVideo and audio tracks are included; "
        "subtitles, chapters and attachments only in keyframe mode.",
    "Formato":
        "Format",
    "Salvar como":
        "Save as",
    "MKV sem perda (todas as faixas; guardar e EternalDub)":
        "Lossless MKV (all tracks; for archiving and EternalDub)",
    "MP4 sem perda (vídeo copiado; áudio AAC)":
        "Lossless MP4 (video copied; AAC audio)",
    "MP4 celular":
        "Phone MP4",
    "MP4 para editar no celular (H.264, quadro exato)":
        "MP4 for phone editing (H.264, exact frame)",
    "Nada é recodificado: vídeo, todos os áudios, legendas, anexos e capítulos copiados byte a byte e "
    "conferidos pacote por pacote.":
        "Nothing is re-encoded: video, all audio tracks, subtitles, attachments and chapters copied byte for "
        "byte and verified packet by packet.",
    "O vídeo é copiado byte a byte (H.264, HEVC ou AV1), cortado no quadro-chave como o MKV.\nO áudio que "
    "você está ouvindo vai junto: copiado se for AAC ou MP3; senão vira AAC 256 kb/s,\ncortado na amostra "
    "exata do primeiro quadro (o celular não garante AC3/DTS).":
        "The video is copied byte for byte (H.264, HEVC or AV1), cut at the keyframe like the MKV.\nThe audio you "
        "are listening to goes along: copied if it is AAC or MP3; otherwise it becomes AAC 256 kb/s,\ncut at the "
        "exact sample of the first frame (phones do not guarantee AC3/DTS).",
    "Recodifica em H.264 (qualidade alta, CRF 18) e AAC 256 kb/s: começa e termina no quadro EXATO marcado,\n"
    "sem depender de quadro-chave. HDR vira SDR (cores certas no celular), entrelaçado é desentrelaçado,\no "
    "pixel fica quadrado e as barras pretas podem sair. Um quadro-chave por segundo: leve para editar.":
        "Re-encodes to H.264 (high quality, CRF 18) and AAC 256 kb/s: starts and ends at the EXACT marked frame,\n"
        "without depending on a keyframe. HDR becomes SDR (right colors on the phone), interlaced is "
        "deinterlaced,\npixels become square and the black bars can be removed. One keyframe per second: light to "
        "edit.",
    "Tamanho:":
        "Size:",
    "1080p (cabe em 1920×1080)":
        "1080p (fits in 1920×1080)",
    "720p (arquivo menor)":
        "720p (smaller file)",
    "480p (bem leve, como o do site)":
        "480p (very light, like the website's)",
    "original (até 4K: pesado)":
        "original (up to 4K: heavy)",
    "Sem barras":
        "No bars",
    "Tirar as barras pretas":
        "Remove the black bars",
    "Mede as barras pretas dentro do trecho (cropdetect) e corta só elas.":
        "Measures the black bars inside the clip (cropdetect) and crops only them.",
    "Resultado":
        "Result",
    "Onde o corte cai de verdade (sem recodificar)":
        "Where the cut really lands (without re-encoding)",
    "Marque um trecho":
        "Mark a clip",
    "Marque um trecho arrastando na onda, ou digite o início e o fim.":
        "Mark a clip by dragging on the waveform, or type the start and end.",
    "1º quadro":
        "1st frame",
    "Ver o 1º quadro do arquivo":
        "See the file's 1st frame",
    "Último":
        "Last",
    "Ver o último quadro":
        "See the last frame",
    "  Salvar…  ":
        "  Save…  ",
    "  Salvar trecho...  ":
        "  Save clip...  ",
    "+ Lista":
        "+ List",
    "Faixas que entram no trecho (copiadas sem mudar nada):":
        "Tracks included in the clip (copied without any change):",
    "Som:":
        "Sound:",
    "Onda e som de":
        "Waveform and sound of",
    "Nome":
        "Name",
    "Remover":
        "Remove",
    "Salvar todos…":
        "Save all…",
    "Clique num trecho para vê-lo; dois cliques no nome para renomear. Cada trecho vira um arquivo.":
        "Click a clip to see it; double-click the name to rename it. Each clip becomes a file.",
    "Não consegui ler um pedaço da onda: %s":
        "Could not read a piece of the waveform: %s",
    "Não consegui tocar: %s":
        "Could not play: %s",
    "O FFmpeg não foi encontrado.":
        "FFmpeg was not found.",
    "O EternalCut usa o FFmpeg (o mesmo do EternalDub) para ler e copiar os arquivos.\n\nColoque ffmpeg.exe e "
    "ffprobe.exe ao lado do EternalCut.exe, ou instale com:\n    winget install Gyan.FFmpeg\n\nDepois abra o "
    "EternalCut de novo, ou indique o caminho em Opções.":
        "EternalCut uses FFmpeg (the same as EternalDub) to read and copy files.\n\nPut ffmpeg.exe and ffprobe.exe "
        "next to EternalCut.exe, or install it with:\n    winget install Gyan.FFmpeg\n\nThen open EternalCut again, "
        "or set the path in Options.",
    "Este FFmpeg não serve.":
        "This FFmpeg does not work.",
    "Abrir filme":
        "Open movie",
    "Vídeos (*.mkv *.mka *.mp4 *.m4v *.mov *.webm *.avi *.ts *.m2ts *.mts *.mpg *.mpeg *.vob);;Todos os "
    "arquivos (*)":
        "Videos (*.mkv *.mka *.mp4 *.m4v *.mov *.webm *.avi *.ts *.m2ts *.mts *.mpg *.mpeg *.vob);;All files (*)",
    "Não consegui abrir o arquivo.":
        "Could not open the file.",
    "O arquivo não tem nenhuma faixa.":
        "The file has no tracks.",
    "Capa embutida: não faz parte do filme":
        "Embedded cover: not part of the movie",
    "%s\nDuração %s · %s · %s":
        "%s\nDuration %s · %s · %s",
    "Aberto: %s":
        "Opened: %s",
    "  (o EternalCut foi feito para MKV; este arquivo é %s: o trecho sai em MKV, com os horários em "
    "milissegundos)":
        "  (EternalCut was made for MKV; this file is %s: the clip is saved as MKV, with timestamps in "
        "milliseconds)",
    "  O vídeo só tem quadros completos (%s): o corte é exato em qualquer quadro.":
        "  The video only has intra frames (%s): the cut is exact at any frame.",
    "  Índice do MKV lido: %d quadros-chave (aparecem na hora; a onda é lida primeiro onde você estiver "
    "olhando).":
        "  MKV index read: %d keyframes (they show at once; the waveform is read first where you are looking).",
    "  Vídeo HDR (%s): a imagem da prévia é convertida para SDR, para não aparecer lavada.":
        "  HDR video (%s): the preview picture is converted to SDR, so it does not look washed out.",
    "sem áudio":
        "no audio",
    "Linha azul: %s":
        "Blue line: %s",
    "   ·   quadro que começa em %s%s":
        "   ·   frame starting at %s%s",
    "  (QUADRO-CHAVE)":
        "  (KEYFRAME)",
    "   ·   nº %d":
        "   ·   no. %d",
    " · q%d":
        " · f%d",
    " · ◆ chave":
        " · ◆ key",
    "Lendo os quadros-chave daqui... tente de novo num instante.":
        "Reading the keyframes around here... try again in a moment.",
    "Lendo os quadros-chave do bloco vizinho... tente de novo num instante.":
        "Reading the keyframes of the neighboring block... try again in a moment.",
    "%s%d quadros":
        "%s%d frames",
    "Calculando…":
        "Calculating…",
    "Calculando onde o corte cai...":
        "Calculating where the cut lands...",
    "MP4 celular %s":
        "Phone MP4 %s",
    "  Salvar %s…  ":
        "  Save %s…  ",
    "  Salvar trecho (%s)...  ":
        "  Save clip (%s)...  ",
    "O vídeo deste arquivo é %s: o MP4 sem perda só leva H.264, HEVC ou AV1. Use o MP4 para celular "
    "(recodifica) ou o MKV.":
        "This file's video is %s: lossless MP4 only carries H.264, HEVC or AV1. Use the phone MP4 (re-encodes) "
        "or MKV.",
    "nenhum":
        "none",
    "✗ MP4 não leva %s":
        "✗ MP4 cannot carry %s",
    "este arquivo":
        "this file",
    "O MP4 vai sem áudio (nenhuma faixa de áudio marcada na aba Faixas).":
        "The MP4 will have no audio (no audio track ticked in the Tracks tab).",
    "⚠ sem áudio":
        "⚠ no audio",
    "copiado":
        "copied",
    "convertido para AAC %d kb/s estéreo":
        "converted to AAC %d kb/s stereo",
    "O MP4 leva 1 áudio — o que você está ouvindo (aba Faixas → \"Onda e som de\"): %s, %s.":
        "The MP4 carries 1 audio track — the one you are listening to (Tracks tab → \"Waveform and sound of\"): "
        "%s, %s.",
    " A imagem HDR vira SDR (cores certas no celular).":
        " The HDR picture becomes SDR (right colors on the phone).",
    " Atenção: o vídeo continua HDR (%s) — muitos editores de celular mostram HDR lavado; o MP4 para celular "
    "converte.":
        " Note: the video stays HDR (%s) — many phone editors show HDR washed out; the phone MP4 converts it.",
    "⚠ Sem faixas":
        "⚠ No tracks",
    "<b>Nenhuma faixa marcada</b> na aba Faixas.":
        "<b>No track ticked</b> in the Tracks tab.",
    "<span style='color:#f88'>O MP4 para celular precisa de um vídeo.</span>":
        "<span style='color:#f88'>The phone MP4 needs a video.</span>",
    " (%d quadros)":
        " (%d frames)",
    "<b>MP4 para celular:</b> %s → %s (%s%s)":
        "<b>Phone MP4:</b> %s → %s (%s%s)",
    "<span style='color:#7d7'>Começa e termina EXATAMENTE nos quadros marcados: o vídeo é recodificado, não "
    "precisa de quadro-chave.</span>":
        "<span style='color:#7d7'>Starts and ends EXACTLY at the marked frames: the video is re-encoded, no "
        "keyframe needed.</span>",
    "<b>Áudio:</b> %s → AAC, cortado na mesma amostra do primeiro quadro.":
        "<b>Audio:</b> %s → AAC, cut at the same sample as the first frame.",
    "<span style='color:#999'>Imagem até %dx%d, H.264 CRF %s%s. Conferido depois de gravar (quadros, imagem "
    "e som das pontas).</span>":
        "<span style='color:#999'>Picture up to %dx%d, H.264 CRF %s%s. Verified after writing (frames, picture "
        "and sound at the ends).</span>",
    ", sem as barras pretas":
        ", without the black bars",
    "<span style='color:#f88'>✗ sem vídeo</span>":
        "<span style='color:#f88'>✗ no video</span>",
    "%s → %s · %s<br><span style='color:#7d7'>✓ exato</span> · %dx%d":
        "%s → %s · %s<br><span style='color:#7d7'>✓ exact</span> · %dx%d",
    "falta o EternalCut_anuncios":
        "EternalCut_anuncios is missing",
    "<span style='color:%s'>O quadro exato com remendo é só no MKV: o MP4 sem perda sai do quadro-chave "
    "anterior.</span>":
        "<span style='color:%s'>Patched exact frame is MKV only: lossless MP4 starts at the previous "
        "keyframe.</span>",
    "⚠ exato só em MKV":
        "⚠ exact in MKV only",
    "<span style='color:%s'>Quadro exato indisponível: %s. Sai do quadro-chave anterior, sem "
    "recodificar:</span>":
        "<span style='color:%s'>Exact frame unavailable: %s. Starts at the previous keyframe, without "
        "re-encoding:</span>",
    "⚠ sem quadro exato":
        "⚠ no exact frame",
    "<b>Vídeo:</b> %s → %s (%s)":
        "<b>Video:</b> %s → %s (%s)",
    "<span style='color:%s'>Começa %s antes do marcado (%d quadro(s)), no quadro-chave.</span>":
        "<span style='color:%s'>Starts %s before the mark (%d frame(s)), at the keyframe.</span>",
    "⚠ início −%s · %d q":
        "⚠ start −%s · %d f",
    "O quadro-chave seguinte é em %s (%d quadro(s) depois do início marcado): escolha \"quadro-chave "
    "SEGUINTE\" se puder começar ali.":
        "The next keyframe is at %s (%d frame(s) after the marked start): choose \"NEXT keyframe\" if it can start "
        "there.",
    "O quadro-chave seguinte é em %s (%s depois do início marcado): escolha \"quadro-chave SEGUINTE\" se puder "
    "começar ali.":
        "The next keyframe is at %s (%s after the marked start): choose \"NEXT keyframe\" if it can start there.",
    "<span style='color:#f77'>Começa %s DEPOIS do marcado: %d quadro(s) do começo ficam de fora.</span>":
        "<span style='color:#f77'>Starts %s AFTER the mark: %d frame(s) of the start are left out.</span>",
    "⚠ início +%s · faltam %d q":
        "⚠ start +%s · %d f missing",
    "<span style='color:%s'>Começa exatamente no marcado.</span>":
        "<span style='color:%s'>Starts exactly at the mark.</span>",
    "✓ início exato":
        "✓ exact start",
    "<span style='color:%s'>Termina %d quadro(s) depois do marcado (o vídeo precisa deles para mostrar os "
    "últimos).</span>":
        "<span style='color:%s'>Ends %d frame(s) after the mark (the video needs them to show the last "
        "ones).</span>",
    "⚠ fim +%d q":
        "⚠ end +%d f",
    "<span style='color:%s'>Termina exatamente no marcado.</span>":
        "<span style='color:%s'>Ends exactly at the mark.</span>",
    "✓ fim exato":
        "✓ exact end",
    "Os %d quadro(s) de \"GOP aberto\" logo depois do quadro-chave ficam de fora (são de antes dele e sairiam "
    "estragados).":
        "The %d \"open GOP\" frame(s) right after the keyframe are left out (they come before it and would be "
        "broken).",
    "<span style='color:%s'>Vídeo só de quadros completos: corte exato em qualquer quadro.</span>":
        "<span style='color:%s'>Intra-only video: exact cut at any frame.</span>",
    "<b>%s:</b> começa junto com o %s":
        "<b>%s:</b> starts together with the %s",
    "<b>%s:</b> começa %s %s do %s":
        "<b>%s:</b> starts %s %s the %s",
    "<span style='color:#999'>Tudo é copiado sem recodificar; o arquivo novo começa no tempo %s do filme. "
    "Uns %s.</span>":
        "<span style='color:#999'>Everything is copied without re-encoding; the new file starts at time %s of "
        "the movie. About %s.</span>",
    "⚠ %d aviso%s":
        "⚠ %d warning%s",
    "<b>Vídeo:</b> %s → %s (%s%s)":
        "<b>Video:</b> %s → %s (%s%s)",
    "<span style='color:%s'>Começa e termina EXATAMENTE nos quadros marcados.</span>":
        "<span style='color:%s'>Starts and ends EXACTLY at the marked frames.</span>",
    "copia tudo":
        "copies all",
    "<span style='color:%s'>Vídeo só de quadros completos: nada é recodificado.</span>":
        "<span style='color:%s'>Intra-only video: nothing is re-encoded.</span>",
    "refaz tudo":
        "redoes all",
    "refaz %s":
        "redoes %s",
    "%d q":
        "%d f",
    "Recodificados na qualidade máxima (%s): %s do início marcado até o quadro-chave de %s; do quadro-chave "
    "em diante, copiado byte a byte.":
        "Re-encoded at maximum quality (%s): %s from the marked start to the keyframe at %s; from the keyframe "
        "on, copied byte for byte.",
    "%d quadro(s)":
        "%d frame(s)",
    "O trecho inteiro fica antes do próximo quadro-chave: é todo recodificado na qualidade máxima (%s).":
        "The whole clip comes before the next keyframe: it is all re-encoded at maximum quality (%s).",
    "No fim, os quadros que dependem de um quadro de depois do corte (até %d) também são recodificados.":
        "At the end, the frames that depend on a frame after the cut (up to %d) are also re-encoded.",
    "<span style='color:%s'>O início marcado já é um quadro-chave: o começo é copiado sem recodificar.</span>":
        "<span style='color:%s'>The marked start is already a keyframe: the start is copied without "
        "re-encoding.</span>",
    "<b>%s:</b> copiado sem perda, cortado no pacote mais perto do primeiro quadro":
        "<b>%s:</b> copied losslessly, cut at the packet closest to the first frame",
    "as legendas":
        "the subtitles",
    "os capítulos":
        "the chapters",
    "os anexos":
        "the attachments",
    "<span style='color:#fb5'>No quadro exato vão o vídeo e os áudios; %s ficam de fora (use \"quadro-chave "
    "ANTERIOR\" se precisar).</span>":
        "<span style='color:#fb5'>In exact-frame mode the video and the audio tracks are included; %s are left "
        "out (use \"PREVIOUS keyframe\" if you need them).</span>",
    "<span style='color:#999'>Conferido depois de gravar (pacotes copiados, emendas e som). Uns %s.</span>":
        "<span style='color:#999'>Verified after writing (copied packets, splices and sound). About %s.</span>",
    "<span style='color:%s'>✓ exato</span> · %s":
        "<span style='color:%s'>✓ exact</span> · %s",
    "<span style='color:#fb5'>⚠ sem %s</span>":
        "<span style='color:#fb5'>⚠ no %s</span>",
    "O arquivo não tem áudio para tocar.":
        "The file has no audio to play.",
    "■ Parar":
        "■ Stop",
    "Parar":
        "Stop",
    "trecho %s-%s":
        "clip %s-%s",
    "Marque um trecho primeiro.":
        "Mark a clip first.",
    "Trecho adicionado à lista (%d).":
        "Clip added to the list (%d).",
    "trecho":
        "clip",
    " celular":
        " phone",
    "Salvar trecho — %s":
        "Save clip — %s",
    "A lista está vazia: marque um trecho e use \"Adicionar à lista\".":
        "The list is empty: mark a clip and use \"Add to list\".",
    "Pasta para os trechos":
        "Folder for the clips",
    "Já existe um arquivo com este nome:\n%s\n\nSubstituir?":
        "A file with this name already exists:\n%s\n\nReplace it?",
    "=== Salvando %s":
        "=== Saving %s",
    "Salvando %s…":
        "Saving %s…",
    "Pronto em %.1f s: %s":
        "Done in %.1f s: %s",
    "Trecho salvo e conferido (%s).":
        "Clip saved and verified (%s).",
    "%s\n\n%s\n\nO vídeo vai de %s a %s do filme (%s).":
        "%s\n\n%s\n\nThe video goes from %s to %s of the movie (%s).",
    "Abrir a pasta":
        "Open the folder",
    "Cancelado.":
        "Canceled.",
    "FALHOU NA CONFERÊNCIA: ":
        "VERIFICATION FAILED: ",
    "O trecho não passou na conferência.":
        "The clip did not pass verification.",
    "Erro: ":
        "Error: ",
    "Não deu para salvar o trecho.":
        "Could not save the clip.",
    "Ocorreu um erro inesperado.":
        "An unexpected error occurred.",
    "Copie os detalhes e relate em %s/issues":
        "Copy the details and report them at %s/issues",
    "Procurar":
        "Search",
    "Procurar as propagandas":
        "Find the commercials",
    "Lê o arquivo inteiro uma vez (imagem pequena, som e quadros) e acha os intervalos comerciais: "
    "comerciais de 15/30/60 s, o mesmo som passando de novo, cortes com silêncio. Com \"Só o show\", acha "
    "também o que não é o show (noticiário, vinheta, patrocínio). Depois acerta cada fronteira no quadro (e "
    "no campo) exato.":
        "Reads the whole file once (small picture, sound and frames) and finds the commercial breaks: 15/30/60 s "
        "spots, the same sound airing again, cuts with silence. With \"Show only\", it also finds what is not the "
        "show (news, ident, sponsors). Then it sets each boundary to the exact frame (and field).",
    "Só o show":
        "Show only",
    "Tira também o que não é o show, além das propagandas: o noticiário no fim da transmissão, a vinheta do "
    "canal, os cartões de patrocínio (\"提供\"), o \"THE END\" e um plantão de notícias no meio. Esses trechos "
    "aparecem na lista com o tipo; desmarque o que quiser manter.":
        "Also removes what is not the show, besides the commercials: the news at the end of the broadcast, the "
        "channel ident, the sponsor cards (\"提供\"), \"THE END\" and a news flash in the middle. These parts appear "
        "in the list with their type; untick what you want to keep.",
    "Abra a gravação do show e clique em Procurar.":
        "Open the show recording and click Search.",
    "Tirar":
        "Remove",
    "Começo":
        "Start",
    "Tipo":
        "Type",
    "Certeza":
        "Certainty",
    "Motivo":
        "Reason",
    "◀ Começo":
        "◀ Start",
    "Linha azul no 1º quadro da propaganda (veja o quadro antes com ← para conferir que ainda é o show)":
        "Blue line at the commercial's 1st frame (look at the frame before with ← to check it is still the show)",
    "Fim ▶":
        "End ▶",
    "Linha azul no 1º quadro do show depois da propaganda":
        "Blue line at the show's 1st frame after the commercial",
    "O intervalo escolhido passa a ser exatamente o trecho marcado na onda (amarelo). Ajuste com as teclas I "
    "e O.":
        "The chosen break becomes exactly the clip marked on the waveform (yellow). Adjust with the I and O keys.",
    "Novo":
        "New",
    "Cria um intervalo com o trecho marcado na onda (amarelo)":
        "Creates a break from the clip marked on the waveform (yellow)",
    "Apaga o intervalo escolhido da lista":
        "Deletes the chosen break from the list",
    "Gravar":
        "Write",
    "Gravar o show sem as propagandas":
        "Write the show without the commercials",
    "Tudo entre um quadro-chave e outro é copiado byte a byte. Só os quadros do começo de cada trecho até o "
    "próximo quadro-chave (no máximo ~0,5 s) e até 2 do fim são recodificados em MPEG-2 na qualidade máxima "
    "(~50 dB: não se vê diferença). Corta no quadro exato, e no campo exato quando a troca foi no meio do "
    "quadro.":
        "Everything between one keyframe and the next is copied byte for byte. Only the frames from the start of "
        "each part to the next keyframe (at most ~0.5 s) and up to 2 at the end are re-encoded in MPEG-2 at "
        "maximum quality (~50 dB: no visible difference). Cuts at the exact frame, and at the exact field when "
        "the change happened mid-frame.",
    "Só cópia":
        "Copy only",
    "Nada é recodificado: cada trecho começa no quadro-chave de antes e termina no seguinte, então pode "
    "sobrar até meio segundo de propaganda nas emendas.":
        "Nothing is re-encoded: each part starts at the keyframe before and ends at the next one, so up to half "
        "a second of commercial may remain at the splices.",
    "→ Lista":
        "→ List",
    "Mandar os trechos do show para a Lista":
        "Send the show clips to the List",
    "Cada pedaço do show entre as propagandas vira um trecho na aba Lista (serve para vídeos que não são "
    "MPEG-2, ou para salvar em partes)":
        "Each piece of the show between commercials becomes a clip in the List tab (useful for videos that are "
        "not MPEG-2, or to save in parts)",
    "Salvar show…":
        "Save show…",
    "Salvar o show sem as propagandas...":
        "Save the show without the commercials...",
    "Vermelho na onda = sai do arquivo. Clique numa linha para ver o intervalo; desmarque o que não for "
    "propaganda. \"Provável\" e \"dúvida\": confira antes (dúvida começa desmarcada). Com \"Só o show\", saem "
    "também o noticiário, a vinheta do canal e os cartões de patrocínio (coluna \"Tipo\"); os créditos sobre a "
    "plateia ficam.":
        "Red on the waveform = removed from the file. Click a row to see the break; untick what is not a "
        "commercial. \"Likely\" and \"doubtful\": check them first (doubtful starts unticked). With \"Show only\", the "
        "news, the channel ident and the sponsor cards are also removed (\"Type\" column); credits over the "
        "audience stay.",
    "provável":
        "likely",
    "dúvida":
        "doubtful",
    " — ATENÇÃO: ":
        " — WARNING: ",
    "A troca foi no meio do quadro (entre os dois campos): o campo do show fica, o da propaganda sai.":
        "The change happened mid-frame (between the two fields): the show's field stays, the commercial's is "
        "removed.",
    "−%d · fica %s":
        "−%d · %s stays",
    "%d intervalos marcados para sair (%s); o show fica com %s.":
        "%d breaks ticked for removal (%s); the show keeps %s.",
    "fora do show":
        "outside the show",
    "Só o show %s: %d trecho(s) fora do show %s.":
        "Show only %s: %d part(s) outside the show %s.",
    "ligado":
        "on",
    "desligado":
        "off",
    "marcados para sair":
        "ticked for removal",
    "ficam":
        "stay",
    "=== Procurando as propagandas em %s":
        "=== Looking for the commercials in %s",
    "Procurando propagandas…":
        "Looking for commercials…",
    "O arquivo não passou na conferência.":
        "The file did not pass verification.",
    "Não deu para terminar.":
        "Could not finish.",
    "Achados %d intervalos%s:":
        "Found %d breaks%s:",
    " (%d fora do show%s)":
        " (%d outside the show%s)",
    ": ficam, porque o Só o show está desligado":
        ": they stay, because Show only is off",
    "Escolha um intervalo na lista.":
        "Choose a break in the list.",
    "Escolha um intervalo na lista e marque o trecho certo na onda.":
        "Choose a break in the list and mark the right clip on the waveform.",
    "Intervalo ajustado: %s → %s":
        "Break adjusted: %s → %s",
    "Procure as propagandas primeiro e marque o trecho na onda.":
        "Search for the commercials first and mark the clip on the waveform.",
    "marcado à mão":
        "marked by hand",
    "show parte %d":
        "show part %d",
    "%d trechos do show foram para a Lista.":
        "%d show clips went to the List.",
    "Não dá para juntar o show neste arquivo.":
        "The show cannot be joined in this file.",
    "Nenhum intervalo marcado para sair.":
        "No break ticked for removal.",
    "Salvar o show sem as propagandas":
        "Save the show without the commercials",
    " - sem propagandas.mkv":
        " - no commercials.mkv",
    "Escolha outro nome.":
        "Choose another name.",
    "O arquivo novo não pode substituir o original.":
        "The new file cannot replace the original.",
    "=== Salvando sem as propagandas: %s":
        "=== Saving without the commercials: %s",
    "  trecho %d: %s → %s (no arquivo novo em %s) · recodifica %d + %d quadros":
        "  part %d: %s → %s (in the new file at %s) · re-encodes %d + %d frames",
    "Gravando o show…":
        "Writing the show…",
    "Pronto em %.0f s: %s":
        "Done in %.0f s: %s",
    "Show salvo sem as propagandas e conferido (%s).":
        "Show saved without the commercials and verified (%s).",
    "Sobre o ":
        "About ",
    "<h3>%s %s</h3>Salva trechos de filmes sem perder nenhuma qualidade: os pacotes de vídeo, áudio e "
    "legenda são copiados byte a byte e conferidos depois de gravar.<br><br>Feito para usar antes do "
    "<b>EternalDub</b> (juntar o áudio bom ao trecho).<br><br><b>1.2–1.4:</b> acha os intervalos comerciais "
    "de gravações de TV (MPEG-2 e H.264) e grava o show sem eles, cortando no quadro (e no campo) "
    "exato.<br><br>Por %s · Software livre (licença %s)<br><a href='%s'>%s</a><br><br>%s":
        "<h3>%s %s</h3>Saves movie clips without losing any quality: the video, audio and subtitle packets are "
        "copied byte for byte and verified after writing.<br><br>Made to be used before <b>EternalDub</b> "
        "(adding the good audio to the clip).<br><br><b>1.2–1.4:</b> finds the commercial breaks in TV "
        "recordings (MPEG-2 and H.264) and saves the show without them, cutting at the exact frame (and "
        "field).<br><br>By %s · Free software (%s license)<br><a href='%s'>%s</a><br><br>%s",
    "Um trecho está sendo salvo. Cancelar e sair?":
        "A clip is being saved. Cancel and quit?",
    "(FFmpeg não encontrado: normal neste teste)":
        "(FFmpeg not found: normal in this test)",
    "recursos ok":
        "resources ok",
    "AUSENTE (sem MP4 para celular)":
        "MISSING (no phone MP4)",
    "AUSENTE (sem HDR→SDR)":
        "MISSING (no HDR→SDR)",
    "(FFmpeg com libx264 não encontrado: normal neste teste)":
        "(FFmpeg with libx264 not found: normal in this test)",
    "Os arquivos do EternalCut não combinam:\n\n%s\n\nExtraia o EternalCut numa pasta nova e vazia.":
        "The EternalCut files do not match:\n\n%s\n\nExtract EternalCut to a new, empty folder.",
    "Copie o texto dos detalhes e relate o problema em:\n%s/issues":
        "Copy the details text and report the problem at:\n%s/issues",
    "Não consegui guardar o idioma: %s":
        "Could not save the language: %s",
    # partes de frase que o programa procura ou monta
    "Conferido: quadro exato":
        "Verified: exact frame",
    "Conferido":
        "Verified",
    # partes de frase que o programa procura ou monta
    "certo":
        "sure",
}
