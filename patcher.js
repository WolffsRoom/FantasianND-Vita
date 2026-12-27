// Liga a interface ao conversor (motor/conversor.js). Tudo roda no navegador: le a pasta da Steam, converte e grava na pasta escolhida.
// Os textos daqui entram por cima dos de app.js, nos 7 idiomas da interface.
(() => {
  const S = window.FND;
  const { I18N, t, setTab, showToast, playConfirm, playComplete } = S;

  const TXT = {
    en: {
      btn_select_steam: 'Select folder', steam_checking: 'CHECKING...', steam_missing: 'NOT FOUND', steam_incomplete: 'INCOMPLETE', steam_verified: 'VERIFIED',
      steam_path_hint: 'Expected folder: C:\\Program Files (x86)\\Steam\\steamapps\\common\\FANTASIAN Neo Dimension',
      err_file_proto: 'Open the site using START-PATCHER.bat (http://localhost) so the browser can run the converter.',
      btn_dl_langs_only: '↓ Download translations only',
      dl_langs_none: 'Select at least one fan translation first.',
      dl_langs_busy: 'Saving translations ({a}/{b})...',
      dl_langs_done: 'Translations saved! Copy the idiomas folder to ux0:data/FANTASIAN/idiomas/.',
      state_scanning: 'Scanning...',
      state_pending: 'Pending', state_missing: 'Missing', 
      toast_steam_ok: 'Steam files verified.', toast_steam_bad: 'This folder does not contain the game files.', toast_steam_part: '{n} files are missing. Verify the game files in Steam and try again.',
      log_title: 'Conversion log', btn_run_sim: '▶ Start conversion', btn_resume: '▶ Resume', btn_stop: '■ Stop', log_ready: 'Select the Steam folder, then start the conversion.',
      head_bundles: 'Converting game files', head_videos: 'Converting cutscenes', head_idiomas: 'Copying translations', head_done: 'Conversion complete', head_stopped: 'Stopped', head_error: 'Conversion failed', head_start: 'Starting...',
      left: '{t} left', log_resume: 'Resuming: {n} files already converted', log_video: 'Cutscene ready: {f}', log_stop: 'Stopped. Start again to resume from this point.',
      pkg_none: 'Convert the game first', 
      err_packA: 'Select the Steam folder first.',
      inst_1_desc: 'Choose the folder of your own PC copy of FANTASIAN Neo Dimension. Everything is converted inside this browser: nothing is uploaded and nothing needs to be installed.', path_placeholder: 'No folder selected. You can also drop it here.', out_label: 'Output folder (7 GB free)', btn_change: 'Select folder', upload_note: 'The browser may ask to “upload” the folder. The files are only read on this computer and are never sent.', log_proc: '{n} files at a time', log_mem: 'Low memory: continuing with {n} files at a time', log_pak: '{f} ready', log_done: '{n} files, {g} GB, in {t}. All checked.', pkg_sub: 'Copy the FANTASIAN folder to ux0:data/ (USB or FTP)', err_saida: 'Choose an output folder first.', err_negado: 'The browser was not allowed to write to this folder. Select it again and accept.', err_dentro: 'Choose a folder outside the game folder.', err_disco: 'Could not write the files. Check that the drive has 7 GB free.', err_rede: 'The patcher files could not be downloaded. Check your connection and resume.', err_item: 'Could not convert {f} ({e}). Verify the game files in Steam and resume.', toast_steam_other: '{n} files are from a different game version. Update or verify the game in Steam.', offline_title: 'Browser not supported', offline: 'Open this page in Chrome or Edge on a computer. Other browsers cannot write the converted folder.', aberto: 'Keep this tab open until it finishes.',
    },
    'pt-BR': {
      btn_select_steam: 'Selecionar pasta', steam_checking: 'VERIFICANDO...', steam_missing: 'NÃO ENCONTRADO', steam_incomplete: 'INCOMPLETO', steam_verified: 'VERIFICADO',
      steam_path_hint: 'Pasta esperada: C:\\Program Files (x86)\\Steam\\steamapps\\common\\FANTASIAN Neo Dimension',
      err_file_proto: 'Abra o site usando o START-PATCHER.bat (http://localhost) para o navegador liberar o conversor.',
      btn_dl_langs_only: '↓ Baixar apenas tradução',
      dl_langs_none: 'Selecione pelo menos uma tradução primeiro.',
      dl_langs_busy: 'Salvando tradução ({a}/{b})...',
      dl_langs_done: 'Tradução salva! Copie a pasta idiomas para ux0:data/FANTASIAN/idiomas/.',
      state_scanning: 'Analisando...',
      state_pending: 'Pendente', state_missing: 'Faltando', 
      toast_steam_ok: 'Arquivos da Steam verificados.', toast_steam_bad: 'Esta pasta não contém os arquivos do jogo.', toast_steam_part: 'Faltam {n} arquivos. Verifique a integridade do jogo na Steam e tente de novo.',
      log_title: 'Registro da conversão', btn_run_sim: '▶ Iniciar conversão', btn_resume: '▶ Continuar', btn_stop: '■ Parar', log_ready: 'Selecione a pasta da Steam e inicie a conversão.',
      head_bundles: 'Convertendo os arquivos do jogo', head_videos: 'Convertendo as cutscenes', head_idiomas: 'Copiando as traduções', head_done: 'Conversão concluída', head_stopped: 'Parado', head_error: 'A conversão falhou', head_start: 'Iniciando...',
      left: 'faltam {t}', log_resume: 'Continuando: {n} arquivos já convertidos', log_video: 'Cutscene pronta: {f}', log_stop: 'Parado. Inicie de novo para continuar deste ponto.',
      pkg_none: 'Converta o jogo primeiro', 
      err_packA: 'Selecione primeiro a pasta da Steam.',
      inst_1_desc: 'Escolha a pasta da sua cópia de PC de FANTASIAN Neo Dimension. Tudo é convertido dentro deste navegador: nada é enviado e nada precisa ser instalado.', path_placeholder: 'Nenhuma pasta selecionada. Você também pode soltá-la aqui.', out_label: 'Pasta de saída (7 GB livres)', btn_change: 'Selecionar pasta', upload_note: 'O navegador pode perguntar se você quer “enviar” a pasta. Os arquivos são apenas lidos neste computador e nunca saem dele.', log_proc: '{n} arquivos por vez', log_mem: 'Pouca memória: seguindo com {n} arquivos por vez', log_pak: '{f} pronto', log_done: '{n} arquivos, {g} GB, em {t}. Tudo conferido.', pkg_sub: 'Copie a pasta FANTASIAN para ux0:data/ (USB ou FTP)', err_saida: 'Escolha primeiro a pasta de saída.', err_negado: 'O navegador não recebeu permissão para gravar nesta pasta. Selecione de novo e aceite.', err_dentro: 'Escolha uma pasta fora da pasta do jogo.', err_disco: 'Não foi possível gravar os arquivos. Confira se há 7 GB livres na unidade.', err_rede: 'Não foi possível baixar os arquivos do patcher. Confira a conexão e continue.', err_item: 'Não foi possível converter {f} ({e}). Verifique a integridade do jogo na Steam e continue.', toast_steam_other: '{n} arquivos são de outra versão do jogo. Atualize ou verifique o jogo na Steam.', offline_title: 'Navegador sem suporte', offline: 'Abra esta página no Chrome ou no Edge, em um computador. Os outros navegadores não conseguem gravar a pasta convertida.', aberto: 'Mantenha esta aba aberta até terminar.',
    },
    es: {
      btn_select_steam: 'Seleccionar carpeta', steam_checking: 'COMPROBANDO...', steam_missing: 'NO ENCONTRADO', steam_incomplete: 'INCOMPLETO', steam_verified: 'VERIFICADO',
      steam_path_hint: 'Carpeta esperada: C:\\Program Files (x86)\\Steam\\steamapps\\common\\FANTASIAN Neo Dimension',
      err_file_proto: 'Abre el sitio con START-PATCHER.bat (http://localhost) para que el navegador pueda ejecutar el conversor.',
      btn_dl_langs_only: '↓ Descargar solo traducciones',
      dl_langs_none: 'Selecciona al menos una traducción primero.',
      dl_langs_busy: 'Guardando traducciones ({a}/{b})...',
      dl_langs_done: '¡Traducciones guardadas! Copia la carpeta idiomas a ux0:data/FANTASIAN/idiomas/.',
      state_scanning: 'Analizando...',
      state_pending: 'Pendiente', state_missing: 'Falta', 
      toast_steam_ok: 'Archivos de Steam verificados.', toast_steam_bad: 'Esta carpeta no contiene los archivos del juego.', toast_steam_part: 'Faltan {n} archivos. Verifica los archivos del juego en Steam e inténtalo de nuevo.',
      log_title: 'Registro de conversión', btn_run_sim: '▶ Iniciar conversión', btn_resume: '▶ Continuar', btn_stop: '■ Detener', log_ready: 'Selecciona la carpeta de Steam e inicia la conversión.',
      head_bundles: 'Convirtiendo los archivos del juego', head_videos: 'Convirtiendo las cinemáticas', head_idiomas: 'Copiando las traducciones', head_done: 'Conversión completada', head_stopped: 'Detenido', head_error: 'La conversión falló', head_start: 'Iniciando...',
      left: 'quedan {t}', log_resume: 'Continuando: {n} archivos ya convertidos', log_video: 'Cinemática lista: {f}', log_stop: 'Detenido. Inicia de nuevo para continuar desde aquí.',
      pkg_none: 'Convierte el juego primero', 
      err_packA: 'Selecciona primero la carpeta de Steam.',
      inst_1_desc: 'Elige la carpeta de tu copia de PC de FANTASIAN Neo Dimension. Todo se convierte dentro de este navegador: no se envía nada y no hay que instalar nada.', path_placeholder: 'Ninguna carpeta seleccionada. También puedes soltarla aquí.', out_label: 'Carpeta de salida (7 GB libres)', btn_change: 'Seleccionar carpeta', upload_note: 'El navegador puede preguntar si quieres “subir” la carpeta. Los archivos solo se leen en este equipo y nunca salen de él.', log_proc: '{n} archivos a la vez', log_mem: 'Poca memoria: se sigue con {n} archivos a la vez', log_pak: '{f} listo', log_done: '{n} archivos, {g} GB, en {t}. Todo comprobado.', pkg_sub: 'Copia la carpeta FANTASIAN a ux0:data/ (USB o FTP)', err_saida: 'Elige primero la carpeta de salida.', err_negado: 'El navegador no tiene permiso para escribir en esta carpeta. Selecciónala otra vez y acepta.', err_dentro: 'Elige una carpeta fuera de la carpeta del juego.', err_disco: 'No se pudieron escribir los archivos. Comprueba que haya 7 GB libres.', err_rede: 'No se pudieron descargar los archivos del patcher. Revisa la conexión y continúa.', err_item: 'No se pudo convertir {f} ({e}). Verifica los archivos del juego en Steam y continúa.', toast_steam_other: '{n} archivos son de otra versión del juego. Actualiza o verifica el juego en Steam.', offline_title: 'Navegador no compatible', offline: 'Abre esta página en Chrome o Edge en un ordenador. Los demás navegadores no pueden escribir la carpeta convertida.', aberto: 'Mantén esta pestaña abierta hasta que termine.',
    },
    de: {
      btn_select_steam: 'Ordner wählen', steam_checking: 'WIRD GEPRÜFT...', steam_missing: 'NICHT GEFUNDEN', steam_incomplete: 'UNVOLLSTÄNDIG', steam_verified: 'GEPRÜFT',
      steam_path_hint: 'Erwarteter Ordner: C:\\Program Files (x86)\\Steam\\steamapps\\common\\FANTASIAN Neo Dimension',
      err_file_proto: 'Öffne die Seite über START-PATCHER.bat (http://localhost), damit der Browser den Konverter ausführen kann.',
      btn_dl_langs_only: '↓ Nur Übersetzungen laden',
      dl_langs_none: 'Wähle zuerst mindestens eine Übersetzung aus.',
      dl_langs_busy: 'Speichere Übersetzungen ({a}/{b})...',
      dl_langs_done: 'Übersetzungen gespeichert! Kopiere den Ordner idiomas nach ux0:data/FANTASIAN/idiomas/.',
      state_scanning: 'Prüfe...',
      state_pending: 'Ausstehend', state_missing: 'Fehlt', 
      toast_steam_ok: 'Steam-Dateien geprüft.', toast_steam_bad: 'Dieser Ordner enthält die Spieldateien nicht.', toast_steam_part: '{n} Dateien fehlen. Prüfe die Spieldateien in Steam und versuche es erneut.',
      log_title: 'Konvertierungsprotokoll', btn_run_sim: '▶ Konvertierung starten', btn_resume: '▶ Fortsetzen', btn_stop: '■ Stoppen', log_ready: 'Wähle den Steam-Ordner und starte die Konvertierung.',
      head_bundles: 'Spieldateien werden konvertiert', head_videos: 'Videos werden konvertiert', head_idiomas: 'Übersetzungen werden kopiert', head_done: 'Konvertierung abgeschlossen', head_stopped: 'Gestoppt', head_error: 'Konvertierung fehlgeschlagen', head_start: 'Startet...',
      left: 'noch {t}', log_resume: 'Fortsetzung: {n} Dateien bereits konvertiert', log_video: 'Video fertig: {f}', log_stop: 'Gestoppt. Starte erneut, um hier fortzufahren.',
      pkg_none: 'Zuerst das Spiel konvertieren', 
      err_packA: 'Wähle zuerst den Steam-Ordner.',
      inst_1_desc: 'Wähle den Ordner deiner eigenen PC-Version von FANTASIAN Neo Dimension. Alles wird in diesem Browser konvertiert: Nichts wird hochgeladen, nichts muss installiert werden.', path_placeholder: 'Kein Ordner gewählt. Du kannst ihn auch hier ablegen.', out_label: 'Zielordner (7 GB frei)', btn_change: 'Ordner wählen', upload_note: 'Der Browser fragt eventuell, ob du den Ordner „hochladen“ möchtest. Die Dateien werden nur auf diesem Computer gelesen und nie gesendet.', log_proc: '{n} Dateien gleichzeitig', log_mem: 'Wenig Speicher: weiter mit {n} Dateien gleichzeitig', log_pak: '{f} fertig', log_done: '{n} Dateien, {g} GB, in {t}. Alles geprüft.', pkg_sub: 'Kopiere den Ordner FANTASIAN nach ux0:data/ (USB oder FTP)', err_saida: 'Wähle zuerst einen Zielordner.', err_negado: 'Der Browser darf nicht in diesen Ordner schreiben. Wähle ihn erneut und stimme zu.', err_dentro: 'Wähle einen Ordner außerhalb des Spielordners.', err_disco: 'Die Dateien konnten nicht geschrieben werden. Prüfe, ob 7 GB frei sind.', err_rede: 'Die Patcher-Dateien konnten nicht geladen werden. Prüfe die Verbindung und setze fort.', err_item: '{f} konnte nicht konvertiert werden ({e}). Prüfe die Spieldateien in Steam und setze fort.', toast_steam_other: '{n} Dateien stammen aus einer anderen Spielversion. Aktualisiere oder prüfe das Spiel in Steam.', offline_title: 'Browser nicht unterstützt', offline: 'Öffne diese Seite in Chrome oder Edge auf einem Computer. Andere Browser können den konvertierten Ordner nicht schreiben.', aberto: 'Lass diesen Tab bis zum Ende geöffnet.',
    },
    it: {
      btn_select_steam: 'Seleziona cartella', steam_checking: 'VERIFICA...', steam_missing: 'NON TROVATO', steam_incomplete: 'INCOMPLETO', steam_verified: 'VERIFICATO',
      steam_path_hint: 'Cartella prevista: C:\\Program Files (x86)\\Steam\\steamapps\\common\\FANTASIAN Neo Dimension',
      err_file_proto: 'Apri il sito tramite START-PATCHER.bat (http://localhost) per consentire al browser di eseguire il convertitore.',
      btn_dl_langs_only: '↓ Scarica solo traduzioni',
      dl_langs_none: 'Seleziona prima almeno una traduzione.',
      dl_langs_busy: 'Salvataggio traduzioni ({a}/{b})...',
      dl_langs_done: 'Traduzioni salvate! Copia la cartella idiomas in ux0:data/FANTASIAN/idiomas/.',
      state_scanning: 'Analisi...',
      state_pending: 'In attesa', state_missing: 'Mancante', 
      toast_steam_ok: 'File di Steam verificati.', toast_steam_bad: 'Questa cartella non contiene i file del gioco.', toast_steam_part: 'Mancano {n} file. Verifica i file del gioco su Steam e riprova.',
      log_title: 'Registro di conversione', btn_run_sim: '▶ Avvia conversione', btn_resume: '▶ Riprendi', btn_stop: '■ Ferma', log_ready: 'Seleziona la cartella di Steam e avvia la conversione.',
      head_bundles: 'Conversione dei file del gioco', head_videos: 'Conversione dei filmati', head_idiomas: 'Copia delle traduzioni', head_done: 'Conversione completata', head_stopped: 'Fermato', head_error: 'Conversione non riuscita', head_start: 'Avvio...',
      left: 'mancano {t}', log_resume: 'Ripresa: {n} file già convertiti', log_video: 'Filmato pronto: {f}', log_stop: 'Fermato. Avvia di nuovo per riprendere da qui.',
      pkg_none: 'Prima converti il gioco', 
      err_packA: 'Seleziona prima la cartella di Steam.',
      inst_1_desc: 'Scegli la cartella della tua copia PC di FANTASIAN Neo Dimension. Tutto viene convertito in questo browser: nulla viene inviato e nulla va installato.', path_placeholder: 'Nessuna cartella selezionata. Puoi anche trascinarla qui.', out_label: 'Cartella di destinazione (7 GB liberi)', btn_change: 'Seleziona cartella', upload_note: 'Il browser potrebbe chiedere di “caricare” la cartella. I file vengono solo letti su questo computer e non vengono mai inviati.', log_proc: '{n} file alla volta', log_mem: 'Poca memoria: si continua con {n} file alla volta', log_pak: '{f} pronto', log_done: '{n} file, {g} GB, in {t}. Tutto controllato.', pkg_sub: 'Copia la cartella FANTASIAN in ux0:data/ (USB o FTP)', err_saida: 'Scegli prima la cartella di destinazione.', err_negado: 'Il browser non ha il permesso di scrivere in questa cartella. Selezionala di nuovo e accetta.', err_dentro: 'Scegli una cartella fuori da quella del gioco.', err_disco: 'Impossibile scrivere i file. Controlla che ci siano 7 GB liberi.', err_rede: 'Impossibile scaricare i file del patcher. Controlla la connessione e riprendi.', err_item: 'Impossibile convertire {f} ({e}). Verifica i file del gioco su Steam e riprendi.', toast_steam_other: '{n} file sono di un\'altra versione del gioco. Aggiorna o verifica il gioco su Steam.', offline_title: 'Browser non supportato', offline: 'Apri questa pagina in Chrome o Edge su un computer. Gli altri browser non possono scrivere la cartella convertita.', aberto: 'Tieni aperta questa scheda fino alla fine.',
    },
    ru: {
      btn_select_steam: 'Выбрать папку', steam_checking: 'ПРОВЕРКА...', steam_missing: 'НЕ НАЙДЕНО', steam_incomplete: 'НЕПОЛНАЯ', steam_verified: 'ПРОВЕРЕНО',
      steam_path_hint: 'Ожидаемая папка: C:\\Program Files (x86)\\Steam\\steamapps\\common\\FANTASIAN Neo Dimension',
      err_file_proto: 'Откройте сайт через START-PATCHER.bat (http://localhost), чтобы браузер смог запустить конвертер.',
      btn_dl_langs_only: '↓ Скачать только переводы',
      dl_langs_none: 'Сначала выберите хотя бы один перевод.',
      dl_langs_busy: 'Сохранение переводов ({a}/{b})...',
      dl_langs_done: 'Переводы сохранены! Скопируйте папку idiomas в ux0:data/FANTASIAN/idiomas/.',
      state_scanning: 'Проверка...',
      state_pending: 'Ожидание', state_missing: 'Нет файлов', 
      toast_steam_ok: 'Файлы Steam проверены.', toast_steam_bad: 'В этой папке нет файлов игры.', toast_steam_part: 'Не хватает файлов: {n}. Проверьте целостность игры в Steam и повторите.',
      log_title: 'Журнал конвертации', btn_run_sim: '▶ Начать конвертацию', btn_resume: '▶ Продолжить', btn_stop: '■ Остановить', log_ready: 'Выберите папку Steam и начните конвертацию.',
      head_bundles: 'Конвертация файлов игры', head_videos: 'Конвертация роликов', head_idiomas: 'Копирование переводов', head_done: 'Конвертация завершена', head_stopped: 'Остановлено', head_error: 'Ошибка конвертации', head_start: 'Запуск...',
      left: 'осталось {t}', log_resume: 'Продолжение: уже готово файлов: {n}', log_video: 'Ролик готов: {f}', log_stop: 'Остановлено. Запустите снова, чтобы продолжить с этого места.',
      pkg_none: 'Сначала конвертируйте игру', 
      err_packA: 'Сначала выберите папку Steam.',
      inst_1_desc: 'Выберите папку своей копии FANTASIAN Neo Dimension для ПК. Всё конвертируется в этом браузере: ничего не отправляется и ничего не нужно устанавливать.', path_placeholder: 'Папка не выбрана. Её можно перетащить сюда.', out_label: 'Папка результата (7 ГБ свободно)', btn_change: 'Выбрать папку', upload_note: 'Браузер может спросить, нужно ли «загрузить» папку. Файлы только читаются на этом компьютере и никуда не отправляются.', log_proc: 'Файлов одновременно: {n}', log_mem: 'Мало памяти: файлов одновременно теперь {n}', log_pak: '{f} готов', log_done: 'Файлов: {n}, {g} ГБ, время: {t}. Всё проверено.', pkg_sub: 'Скопируйте папку FANTASIAN в ux0:data/ (USB или FTP)', err_saida: 'Сначала выберите папку результата.', err_negado: 'Браузеру не разрешена запись в эту папку. Выберите её снова и подтвердите.', err_dentro: 'Выберите папку вне папки игры.', err_disco: 'Не удалось записать файлы. Проверьте, что на диске свободно 7 ГБ.', err_rede: 'Не удалось загрузить файлы патчера. Проверьте соединение и продолжите.', err_item: 'Не удалось конвертировать {f} ({e}). Проверьте файлы игры в Steam и продолжите.', toast_steam_other: 'Файлов от другой версии игры: {n}. Обновите или проверьте игру в Steam.', offline_title: 'Браузер не поддерживается', offline: 'Откройте эту страницу в Chrome или Edge на компьютере. Другие браузеры не могут записать готовую папку.', aberto: 'Не закрывайте эту вкладку до завершения.',
    },
    ja: {
      btn_select_steam: 'フォルダを選択', steam_checking: '確認中...', steam_missing: '見つかりません', steam_incomplete: 'ファイル不足', steam_verified: '確認済み',
      steam_path_hint: '対象フォルダ: C:\\Program Files (x86)\\Steam\\steamapps\\common\\FANTASIAN Neo Dimension',
      err_file_proto: 'ブラウザで変換を実行するため、START-PATCHER.bat (http://localhost) から開いてください。',
      btn_dl_langs_only: '↓ 翻訳ファイルのみ保存',
      dl_langs_none: '先に翻訳を1つ以上選択してください。',
      dl_langs_busy: '翻訳を保存中 ({a}/{b})...',
      dl_langs_done: '翻訳を保存しました！idiomas フォルダを ux0:data/FANTASIAN/idiomas/ にコピーしてください。',
      state_scanning: '確認中...',
      state_pending: '未確認', state_missing: '不足', 
      toast_steam_ok: 'Steamファイルを確認しました。', toast_steam_bad: 'このフォルダにゲームのファイルがありません。', toast_steam_part: '{n} 個のファイルが不足しています。Steamでファイルの整合性を確認してください。',
      log_title: '変換ログ', btn_run_sim: '▶ 変換を開始', btn_resume: '▶ 再開', btn_stop: '■ 停止', log_ready: 'Steamフォルダを選択して変換を開始してください。',
      head_bundles: 'ゲームファイルを変換中', head_videos: 'ムービーを変換中', head_idiomas: '翻訳をコピー中', head_done: '変換完了', head_stopped: '停止しました', head_error: '変換に失敗しました', head_start: '開始しています...',
      left: '残り {t}', log_resume: '再開: 変換済み {n} ファイル', log_video: 'ムービー完了: {f}', log_stop: '停止しました。もう一度開始すると続きから再開します。',
      pkg_none: '先にゲームを変換してください', 
      err_packA: '先にSteamフォルダを選択してください。',
      inst_1_desc: 'お持ちのPC版 FANTASIAN Neo Dimension のフォルダを選択します。変換はすべてこのブラウザ内で行われ、ファイルの送信もインストールも不要です。', path_placeholder: 'フォルダ未選択（ここにドロップも可）', out_label: '出力フォルダ（空き7 GB）', btn_change: 'フォルダを選択', upload_note: 'ブラウザに「アップロード」の確認が出ることがありますが、ファイルはこのパソコン内で読み込むだけで、送信されません。', log_proc: '同時に処理するファイル数: {n}', log_mem: 'メモリ不足のため、同時処理数を {n} に減らして続行します', log_pak: '{f} 完了', log_done: '{n} ファイル、{g} GB、所要時間 {t}。すべて確認済みです。', pkg_sub: 'FANTASIAN フォルダを ux0:data/ にコピーします（USB / FTP）', err_saida: '先に出力フォルダを選択してください。', err_negado: 'このフォルダへの書き込みが許可されていません。もう一度選択して許可してください。', err_dentro: 'ゲームフォルダの外を選んでください。', err_disco: 'ファイルを書き込めませんでした。空き容量が7 GBあるか確認してください。', err_rede: 'パッチャーのファイルをダウンロードできませんでした。接続を確認して再開してください。', err_item: '{f} を変換できませんでした（{e}）。Steamで整合性を確認して再開してください。', toast_steam_other: '{n} 個のファイルが別のバージョンです。Steamでゲームを更新または確認してください。', offline_title: '対応していないブラウザです', offline: 'パソコンの Chrome または Edge でこのページを開いてください。他のブラウザでは変換後のフォルダを書き込めません。', aberto: '完了するまでこのタブを閉じないでください。',
    },
  };
  Object.keys(TXT).forEach((l) => Object.assign(I18N[l], TXT[l]));

  const $ = (id) => document.getElementById(id);
  const usa = (k, v = {}) => Object.keys(v).reduce((s, x) => s.replace(`{${x}}`, v[x]), t(k));
  const gb = (b) => (b / 1073741824).toFixed(1);
  const tempo = (s) => { const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60); return h ? `${h} h ${String(m).padStart(2, '0')} min` : m ? `${m} min` : `${Math.max(1, Math.round(s))} s`; };
  const guarda = (k, v) => { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch { return null; } };
  // O que o conversor precisa na pagina e criado aqui, para index.html e styles.css poderem mudar sem levar isto embora.
  (() => {
    const novo = (tag, props, pai, antes) => { const e = Object.assign(document.createElement(tag), props); pai.insertBefore(e, antes || null); return e; };
    for (const i of ['steamPath', 'outPath']) { $(i).readOnly = true; $(i).tabIndex = -1; } $('outPath').placeholder = 'FANTASIAN';
    if (!$('steamFolder')) novo('input', { type: 'file', id: 'steamFolder', webkitdirectory: true, multiple: true, hidden: true }, $('steamPath').parentNode);
    if (!document.querySelector('.upload-note')) { const l = $('steamChecklist'), n = novo('p', { className: 'menu-footnote upload-note', textContent: t('upload_note') }, l.parentNode, l); n.dataset.i18n = 'upload_note'; }
    $('btnDemoDownload')?.remove(); document.querySelectorAll('.offline-note [data-i18n]').forEach((e) => { e.textContent = t(e.dataset.i18n); });
    novo('style', { textContent: '.upload-note{margin:.6rem .4rem .8rem}#steamDropCard.is-drop{outline:2px dashed #2a5d64;outline-offset:3px}.sem-patcher .offline-note{display:block}' }, document.head);
  })();
  const lingua = guarda('fnd-lang') || 'en', apto = 'showDirectoryPicker' in window && 'DecompressionStream' in window;
  const campo = $('steamPath'), selo = $('steamBadge'), saida = $('outPath'), botao = $('btnRunBuildSim'), registro = $('buildLog'), escolha = $('steamFolder');
  let C = null, steam = null, verificando = false, pasta = null, obra = null, fase = 'parado', andamento = null, linhas = [];
  const motor = async () => (C ||= await import('./motor/conversor.js'));

  // ---- pasta da Steam (feedback imediato, sem travar, análise gradual em tempo real) ----
  const alvo = $('steamDropCard');
  const frame = () => new Promise((ok) => requestAnimationFrame(() => setTimeout(ok, 0)));
  const cartao = (nome, ok, estado, scanning = false) => {
    const c = document.querySelector(`#steamChecklist [data-file="${nome}"]`), e = c.querySelector('.status-state');
    c.classList.toggle('is-ok', ok === true);
    c.classList.toggle('is-bad', ok === false);
    c.classList.toggle('is-scanning', Boolean(scanning));
    if (ok === null && !scanning) { e.dataset.i18n = 'state_pending'; e.textContent = t('state_pending'); }
    else { delete e.dataset.i18n; e.textContent = estado; }
  };
  const seloDiz = (k) => { selo.dataset.i18n = k; selo.textContent = t(k); };
  const mostraCaminho = (txt) => { campo.value = txt; campo.title = txt; };

  function mostraSteam() {
    alvo.classList.toggle('is-scanning', verificando);
    if (verificando) return seloDiz('steam_checking');
    if (!steam) { seloDiz('steam_waiting'); ['exe', 'bundles', 'audio', 'movies'].forEach((n) => cartao(n, null)); return; }
    if (steam.vazio) { seloDiz('steam_missing'); ['exe', 'bundles', 'audio', 'movies'].forEach((n) => cartao(n, false, t('state_missing'))); return; }
    seloDiz(steam.ok ? 'steam_verified' : 'steam_incomplete');
    const par = ([a, b]) => `${a.toLocaleString()} / ${b.toLocaleString()}`;
    cartao('exe', steam.exe || steam.ok ? true : false, steam.exe ? 'OK' : steam.ok ? 'OK' : t('state_missing'));
    if (steam.exe) document.querySelector('#steamChecklist [data-file="exe"] strong').textContent = steam.exe;
    else if (steam.ok) document.querySelector('#steamChecklist [data-file="exe"] strong').textContent = 'FantasianND_Data';
    for (const [n, x] of [['bundles', steam.bundles], ['audio', steam.audio], ['movies', steam.video]]) cartao(n, x[0] === x[1], par(x));
  }

  function criaEstadoScan(I) {
    const som = (n) => n.startsWith('wav/'), vid = (n) => n.startsWith('mp4/');
    let totB = 0, totA = 0, totV = 0;
    I.nome.forEach((n) => { if (som(n)) totA++; else if (vid(n)) totV++; else totB++; });
    return {
      I, som, vid, totB, totA, totV,
      arq: new Array(I.nome.length),
      exe: '', outro: 0, okB: 0, okA: 0, okV: 0,
      doneExe: false, doneB: false, doneA: false, doneV: false,
      caminhoPackA: '',
    };
  }

  function registraArquivo(st, caminho, arquivo) {
    const c = caminho.replace(/\\/g, '/');
    if (!st.caminhoPackA) {
      const idx = c.toLowerCase().indexOf('/packa/');
      if (idx !== -1) {
        st.caminhoPackA = c.slice(0, idx + 6).replace(/\//g, '\\');
        mostraCaminho(st.caminhoPackA);
      }
    }
    const mm = /(?:^|\/)packA\/([^/]+\/[^/]+)$/i.exec(c);
    if (mm) {
      const i = st.I.num.get(mm[1].toLowerCase());
      if (i !== undefined) {
        if (arquivo.size === st.I.fonte[i]) {
          if (!st.arq[i]) {
            st.arq[i] = arquivo;
            const nm = st.I.nome[i];
            if (st.som(nm)) st.okA++; else if (st.vid(nm)) st.okV++; else st.okB++;
          }
        } else st.outro++;
      }
    } else if (/\.exe$/i.test(c) && !/crash/i.test(c) && c.split('/').length <= 2) {
      st.exe = c.split('/').pop();
    }
  }

  function pintaProgresso(st) {
    if (st.exe && !st.doneExe) {
      st.doneExe = true;
      document.querySelector('#steamChecklist [data-file="exe"] strong').textContent = st.exe;
      cartao('exe', true, 'OK', false);
      playConfirm();
    }
    const bOk = st.okB === st.totB && st.totB > 0;
    const aOk = st.okA === st.totA && st.totA > 0;
    const vOk = st.okV === st.totV && st.totV > 0;
    if (bOk && !st.doneB) { st.doneB = true; playConfirm(); }
    if (aOk && !st.doneA) { st.doneA = true; playConfirm(); }
    if (vOk && !st.doneV) { st.doneV = true; playConfirm(); }

    cartao('bundles', bOk ? true : null, `${st.okB.toLocaleString()} / ${st.totB.toLocaleString()}`, !bOk);
    cartao('audio', aOk ? true : null, `${st.okA.toLocaleString()} / ${st.totA.toLocaleString()}`, !aOk);
    cartao('movies', vOk ? true : null, `${st.okV.toLocaleString()} / ${st.totV.toLocaleString()}`, !vOk);
  }

  function finalizaEstado(st) {
    const tem = st.okB + st.okA + st.okV;
    return {
      ok: tem === st.I.nome.length,
      vazio: !tem && !st.outro,
      falta: st.I.nome.length - tem,
      outro: st.outro,
      exe: st.exe,
      audio: [st.okA, st.totA],
      video: [st.okV, st.totV],
      bundles: [st.okB, st.totB],
      arquivos: st.arq,
    };
  }

  // Varredura assíncrona em tempo real via FileSystemDirectoryHandle (sem travar a tela!)
  async function analisaHandle(rootHandle, st) {
    mostraCaminho(`${rootHandle.name}\\...`);
    let ultimoPaint = performance.now();

    async function anda(dir, pref) {
      // Ordena subpastas para validar primeiro raiz (.exe), depois bundles, wav e mp4
      const pastas = [];
      for await (const [nome, h] of dir.entries()) {
        if (h.kind === 'file') {
          const f = await h.getFile();
          registraArquivo(st, `${pref}${nome}`, f);
          const now = performance.now();
          if (now - ultimoPaint > 55) {
            ultimoPaint = now;
            pintaProgresso(st);
            await frame();
          }
        } else if (!/backupthisfolder/i.test(nome)) {
          pastas.push([nome, h]);
        }
      }
      pastas.sort((a, b) => a[0].localeCompare(b[0]));
      for (const [nome, h] of pastas) {
        if (nome.toLowerCase() === 'packa') {
          mostraCaminho(`${pref}${nome}`.replace(/\//g, '\\'));
          await frame();
        }
        await anda(h, `${pref}${nome}/`);
        pintaProgresso(st);
        await frame();
      }
    }

    await anda(rootHandle, `${rootHandle.name}/`);
    pintaProgresso(st);
    return finalizaEstado(st);
  }

  // Varredura gradual para drag & drop / fallback FileList
  async function analisaLista(lista, st, nomeBase) {
    if (nomeBase) mostraCaminho(nomeBase);
    const LOTE = 450;
    for (let k = 0; k < lista.length; k += LOTE) {
      const fim = Math.min(lista.length, k + LOTE);
      for (let j = k; j < fim; j += 1) {
        registraArquivo(st, lista[j].caminho, lista[j].arquivo);
      }
      pintaProgresso(st);
      await frame();
    }
    return finalizaEstado(st);
  }

  async function iniciaVerificacao(executor, nomeInicial = '') {
    if (fase === 'rodando') return;
    if (location.protocol === 'file:') {
      showToast(t('err_file_proto'));
      return;
    }
    verificando = true;
    mostraCaminho(nomeInicial || '...');
    ['exe', 'bundles', 'audio', 'movies'].forEach((n) => cartao(n, null, t('state_scanning'), true));
    mostraSteam();
    await frame(); // Garante pintura imediata antes de iniciar a leitura!

    try {
      const m = await motor();
      const I = await m.indice();
      const st = criaEstadoScan(I);
      steam = await executor(m, st);
      verificando = false;
      mostraSteam();
      if (steam && steam.ok) playComplete();
      if (steam) {
        showToast(steam.ok ? t('toast_steam_ok') : steam.vazio ? t('toast_steam_bad') : steam.outro ? usa('toast_steam_other', { n: steam.outro.toLocaleString() }) : usa('toast_steam_part', { n: steam.falta.toLocaleString() }));
      }
    } catch (e) {
      verificando = false;
      steam = null;
      mostraSteam();
      showToast(frase({ tipo: 'falhou', erro: e }));
    }
  }

  $('btnSelectSteam').addEventListener('click', async () => {
    playConfirm();
    if (location.protocol === 'file:') { showToast(t('err_file_proto')); return; }
    if (window.showDirectoryPicker) {
      try {
        const h = await window.showDirectoryPicker({ id: 'fnd-steam', mode: 'read' });
        await iniciaVerificacao((_m, st) => analisaHandle(h, st), h.name);
        return;
      } catch (e) {
        if (e?.name === 'AbortError') return;
      }
    }
    escolha.value = '';
    escolha.click();
  });

  escolha.addEventListener('change', () => {
    const f = escolha.files;
    if (f.length) {
      const base = (f[0].webkitRelativePath || '').split('/')[0];
      iniciaVerificacao((m, st) => analisaLista(m.daEntrada(f), st, base), base);
    }
  });

  window.addEventListener('dragover', (e) => e.preventDefault()); window.addEventListener('drop', (e) => e.preventDefault());
  ['dragenter', 'dragover'].forEach((n) => alvo.addEventListener(n, () => alvo.classList.add('is-drop'))); ['dragleave', 'drop'].forEach((n) => alvo.addEventListener(n, () => alvo.classList.remove('is-drop')));
  alvo.addEventListener('drop', (e) => {
    const items = [...e.dataTransfer.items];
    // Usa FileSystemDirectoryHandle quando disponível no drag & drop (muito mais rápido e gradual!)
    if (items.length && items[0].getAsFileSystemHandle) {
      items[0].getAsFileSystemHandle().then((h) => {
        if (h && h.kind === 'directory') {
          iniciaVerificacao((_m, st) => analisaHandle(h, st), h.name);
        }
      }).catch(() => {});
      return;
    }
    const it = items.map((i) => i.webkitGetAsEntry?.()).filter(Boolean);
    if (it.length) iniciaVerificacao(async (m, st) => analisaLista(await m.doArrasto(it), st, it[0].name || ''), it[0].name || '');
  });

  // ---- baixar apenas os arquivos de tradução (idiomas/) ----
  const btnDlLangs = $('btnDownloadLangsOnly');
  btnDlLangs?.addEventListener('click', async () => {
    playConfirm();
    if (location.protocol === 'file:') { showToast(t('err_file_proto')); return; }
    const selecionados = [...document.querySelectorAll('.lang-list input[data-lang-file]:checked')].map((i) => i.dataset.langFile);
    if (!selecionados.length) { showToast(t('dl_langs_none')); return; }
    let dir;
    try {
      dir = await window.showDirectoryPicker({ id: 'fnd-idiomas', mode: 'readwrite' });
    } catch (e) {
      if (e?.name !== 'AbortError') showToast(t('err_negado'));
      return;
    }
    let pastaIdiomas;
    try {
      pastaIdiomas = dir.name.toLowerCase() === 'idiomas' ? dir : await dir.getDirectoryHandle('idiomas', { create: true });
    } catch {
      showToast(t('err_negado'));
      return;
    }
    const lista = ['chaves.bin', 'vozes.bin', 'idiomas.idx', 'idiomas.pak', ...selecionados.map((i) => `${i}.bin`)];
    btnDlLangs.disabled = true;
    try {
      for (let i = 0; i < lista.length; i += 1) {
        btnDlLangs.textContent = usa('dl_langs_busy', { a: i + 1, b: lista.length });
        const resp = await fetch(`idiomas/${lista[i]}`);
        if (!resp.ok) throw new Error('rede');
        const w = await (await pastaIdiomas.getFileHandle(lista[i], { create: true })).createWritable();
        await resp.body.pipeTo(w);
      }
      playComplete();
      showToast(t('dl_langs_done'));
    } catch (e) {
      showToast(porque(e));
    } finally {
      btnDlLangs.disabled = false;
      btnDlLangs.textContent = t('btn_dl_langs_only');
    }
  });

  // ---- pasta de saida ----
  async function escolheSaida() {
    let h; try { h = await window.showDirectoryPicker({ id: 'fnd-saida', mode: 'readwrite' }); } catch (e) { if (e.name !== 'AbortError') showToast(t('err_negado')); return false; }
    for await (const n of h.keys()) if (/^(StreamingAssets|packA|FantasianND.*(\.exe|_Data)|GameAssembly\.dll)$/i.test(n)) { showToast(t('err_dentro')); return false; }
    try { pasta = h.name.toUpperCase() === 'FANTASIAN' ? h : await h.getDirectoryHandle('FANTASIAN', { create: true }); } catch { showToast(t('err_negado')); return false; }
    saida.value = pasta === h ? h.name : `${h.name} / FANTASIAN`; if (fase !== 'rodando') { fase = 'parado'; andamento = null; barras(); } return true;
  }
  $('btnOutput').addEventListener('click', () => { if (fase === 'rodando') return; playConfirm(); escolheSaida(); });

  // ---- andamento ----
  function barras() {
    const a = andamento; let total = 0, etapa = 0, k = 'build_ready', extra = '';
    if (a) { total = a.fracao * 100; etapa = a.parte * 100; k = `head_${a.etapa}`; if (a.resta && fase === 'rodando') extra = ` · ${usa('left', { t: tempo(a.resta * 1.05) })}`; }
    if (fase === 'rodando' && !a) k = 'head_start';
    if (fase === 'pronto') { total = etapa = 100; k = 'head_done'; }
    if (fase === 'erro') k = 'head_error';
    if (fase === 'parado' && a) k = 'head_stopped';
    $('meterTotal').style.width = `${total}%`; $('meterStage').style.width = `${etapa}%`; $('buildPctLabel').textContent = `${Math.floor(total)}%`;
    const h = $('buildStatusHeading'); h.dataset.i18n = k; h.textContent = t(k) + extra;
    $('buildFile').textContent = fase === 'rodando' && a ? `${a.nome || ''}   ${a.feito.toLocaleString()} / ${a.total.toLocaleString()}` : '';
    const b = fase === 'rodando' ? 'btn_stop' : a && fase !== 'pronto' ? 'btn_resume' : 'btn_run_sim'; botao.dataset.i18n = b; botao.textContent = t(b); botao.classList.toggle('is-primary', fase !== 'rodando');
    const pronto = fase === 'pronto'; document.querySelector('[data-panel="package"]').classList.toggle('is-empty', !pronto);
    $('pkgTag').hidden = !pronto; const s = $('pkgSub'); s.dataset.i18n = pronto ? 'pkg_sub' : 'pkg_none'; s.textContent = t(s.dataset.i18n);
  }
  function porque(e) {
    if (e?.arquivo) return usa('err_item', { f: e.arquivo, e: e.message });
    if (e?.name === 'NotAllowedError' || e?.name === 'SecurityError') return t('err_negado');
    if (e?.name === 'QuotaExceededError' || e?.name === 'NoModificationAllowedError' || e?.message === 'disco') return t('err_disco');
    return e?.message === 'rede' ? t('err_rede') : String(e?.message || e);
  }
  const frase = (m) => ({
    log: () => ({ processos: () => `${usa('log_proc', { n: m.n })}. ${t('aberto')}`, retoma: () => usa('log_resume', { n: m.n.toLocaleString() }), memoria: () => usa('log_mem', { n: m.n }), video: () => usa('log_video', { f: m.nome }), pak: () => usa('log_pak', { f: m.nome }) }[m.texto])(),
    fim: () => usa('log_done', { n: m.arquivos, g: gb(m.bytes), t: tempo(m.segundos) }), parou: () => t('log_stop'), falhou: () => porque(m.erro),
  }[m.tipo])();
  function escreve() { registro.textContent = linhas.length ? linhas.map(frase).join('\n') : t('log_ready'); registro.scrollTop = registro.scrollHeight; }
  const chega = (m) => { if (m.tipo === 'andamento') { andamento = m; barras(); } else { linhas.push(m); escreve(); } };
  let trava = null; const acorda = async () => { if (fase === 'rodando' && document.visibilityState === 'visible') try { trava = await navigator.wakeLock?.request('screen'); } catch { /* sem trava */ } };
  document.addEventListener('visibilitychange', acorda);
  window.addEventListener('beforeunload', (e) => { if (fase === 'rodando') e.preventDefault(); });
  botao.addEventListener('click', async () => {
    playConfirm();
    if (fase === 'rodando') { obra.parar(); return; }
    if (!steam || steam.vazio) { showToast(t('err_packA')); setTab('steam', true); return; }
    if (!steam.ok) { showToast(steam.outro ? usa('toast_steam_other', { n: steam.outro.toLocaleString() }) : usa('toast_steam_part', { n: steam.falta.toLocaleString() })); return; }
    if (!pasta && !(await escolheSaida())) return;
    const m = await motor(); linhas = []; andamento = null; fase = 'rodando'; escreve(); barras(); acorda();
    obra = new m.Conversao({ arquivos: steam.arquivos, pasta, idiomas: [...document.querySelectorAll('.lang-list input[data-lang-file]:checked')].map((i) => i.dataset.langFile), aviso: chega, obreiros: +new URLSearchParams(location.search).get('n') || 0 });
    try { const r = await obra.rodar(); fase = 'pronto'; chega({ tipo: 'fim', ...r }); playComplete(); setTimeout(() => setTab('package', true), 1200); }
    catch (e) { if (e?.message === 'parou') { fase = 'parado'; chega({ tipo: 'parou' }); } else { console.error(e); fase = 'erro'; chega({ tipo: 'falhou', erro: e }); } }
    obra = null; trava?.release?.(); trava = null; barras();
  });

  window.addEventListener('fnd:lang', () => { guarda('fnd-lang', document.documentElement.lang); campo.placeholder = t('path_placeholder'); mostraSteam(); escreve(); barras(); });
  document.body.classList.toggle('sem-patcher', !apto); if (!apto) { $('btnSelectSteam').disabled = $('btnOutput').disabled = botao.disabled = true; } else motor().then((m) => m.indice()).catch(() => 0);
  campo.placeholder = t('path_placeholder'); barras(); escreve();
  document.querySelector(`.lang-option[data-lang="${lingua}"]`)?.click();
  if (['build', 'package'].includes(location.hash.slice(1))) setTab(location.hash.slice(1), true);
})();
