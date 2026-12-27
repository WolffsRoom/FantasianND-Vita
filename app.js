(() => {
  const TAB_ORDER = ['install', 'steam', 'options', 'build', 'package'];

  const HERO_DIORAMAS = [
    'Diorama · En — New Town',
    'Diorama · Southern Forest',
    'Diorama · Ancient Hill',
    'Diorama · Ancient Mountain Path',
    'Diorama · Thaumatech Factory',
    'Diorama · Thaumatech Factory — Battle',
  ];

  // =========================================================
  // I18N (All 7 in-game languages — default: English)
  // =========================================================
  const I18N = {
    en: {
      nav_about: 'ABOUT',
      nav_builder: 'DATA BUILDER',
      nav_saves: 'TRANSFER SAVE',
      saves_title: 'TRANSFER PROGRESS',
      saves_lead: 'Bring your existing <strong>FANTASIAN Neo Dimension</strong> save file from <strong>PC (Steam)</strong>, <strong>Mac (Apple Arcade)</strong> or <strong>Nintendo Switch</strong> directly to your PS Vita. Everything runs locally in your browser.',
      save_hint_pc: 'Windows: Documents\\My Games\\FANTASIAN Neo Dimension\\Steam\\<SteamID>\\_data\\root.json',
      save_hint_mac: 'Mac: ~/Library/Containers/com.mistwalkercorp.fantasian/Data/Library/Application Support/FANTASIAN/SaveDataEntity.sqlite',
      save_hint_switch: 'Switch (JKSV / Checkpoint): select the exported root.json or zlib-compressed save file.',
      save_drop_title: 'Drop your save file here',
      save_drop_sub: 'Accepts root.json (PC / Switch), SaveDataEntity.sqlite (Mac), or zlib-compressed Switch dumps.',
      save_btn_folder: 'Select folder',
      save_btn_pick: 'Select file',
      save_btn_dl: '↓ Download root.json',
      save_valid_ready: 'Ready for PS Vita',
      save_vita_dest: 'Copy the downloaded <code>root.json</code> to <code>ux0:data/FANTASIAN/FANTASIAN Neo Dimension/_data/root.json</code> on your PS Vita via VitaShell.',
      saves_guide_kicker: 'HOW IT WORKS',
      saves_guide_title: 'Platform Notes',
      save_note_pc: '<strong>PC (Steam):</strong> Uses <code>root.json</code> directly inside <code>Documents\\My Games\\FANTASIAN Neo Dimension\\Steam\\&lt;id&gt;\\_data\\</code>.',
      save_note_mac: '<strong>Mac:</strong> Extracts and decompresses zlib save data straight from <code>SaveDataEntity.sqlite</code> (same logic as FantasianSGE).',
      save_note_switch: '<strong>Switch (JKSV):</strong> Supports both plain <code>root.json</code> and zlib-compressed dumps, automatically converting to PS Vita format.',
      save_note_vita: '<strong>PS Vita:</strong> Start the game once to create the save folder, then place <code>root.json</code> in <code>ux0:data/FANTASIAN/FANTASIAN Neo Dimension/_data/</code>.',
      save_toast_ok: 'Save file converted and ready for PS Vita!',
      save_toast_dl: 'root.json downloaded.',
      save_err_browser: 'Use Chrome or Edge to decompress save files in the browser.',
      save_err_sqlite: 'Could not find a compressed FANTASIAN save inside this SQLite file.',
      save_err_invalid: 'Invalid save file. Select root.json, SaveDataEntity.sqlite, or a Switch dump.',
      nav_gameplay: 'GAMEPLAY',
      nav_screenshots: 'SCREENSHOTS',
      gp_title: 'GAMEPLAY ON VITA',
      gp_hint_off: 'PS Vita powered off. Click the console to insert the Game Card and start gameplay.',
      gp_hint_inserting: 'Inserting FANTASIAN Neo Dimension Game Card (FNDV-00001)...',
      gp_hint_front: 'Front touchscreen: tap commands and drag across the OLED screen to curve battle skills.',
      gp_hint_back: 'Rear touchpad: tap the left half (L2) or right half (R2) for shortcuts and status actions.',
      gp_btn_front: 'FRONT TOUCHSCREEN',
      gp_btn_back: 'REAR TOUCHPAD (L2 / R2)',
      nav_releases: 'RELEASES',
      about_title: 'ABOUT THE PORT',
      about_credit: "Made by WOLFF'S ROOM",
      about_strip: 'A native PlayStation Vita backport of Mistwalker\'s handcrafted diorama RPG.',
      about_p1: '<strong>FANTASIAN Neo Dimension for PS Vita</strong> brings the PC (Steam) version to the handheld as a native application, meaning it is neither streaming nor emulation. The game was ported back from <strong>Unity 2022.3</strong> to <strong>Unity 2018.2.19f1</strong> and compiled with <strong>IL2CPP for PSP2</strong>.',
      about_p2: 'The goal is a faithful conversion: the same story, battles, Nobuo Uematsu soundtrack, voices and menus, with dioramas, shaders, memory management and touch/rear-touchpad controls adapted for the PlayStation Vita.',
      spec_engine_t: 'Engine and Build',
      spec_render_t: 'Rendering',
      spec_render_v: 'Rewritten GXM shaders and SGX543 textures',
      spec_media_t: 'Audio and Video',
      spec_media_v: 'OGG Vorbis / HEVAG audio · 25 H.264 movies',
      spec_lang_t: 'Languages',
      spec_lang_v: 'Original EN and JA + 5 fan translations',
      rel_kicker: 'CURRENT RELEASE',
      rel_status: 'BETA',
      rel_n1: 'Fixed out-of-memory crash when opening menus in town.',
      rel_n2: 'Background NPC loading in towns and smoother menu/UI rendering.',
      rel_n3: 'Data files (~6 GB) stay in <code>ux0:data/FANTASIAN/</code>; saves are preserved.',
      rel_btn_gh: 'Releases ↗',
      rel_btn_build: 'Instructions ↓',
      sound_on: 'SOUND ON',
      sound_off: 'SOUND OFF',
      hero_strip: 'Build PlayStation Vita game data files locally from your original Steam copy.',
      hero_cta: 'OPEN DATA BUILDER',
      hero_teaser: 'Watch Announcement Teaser ↗',
      scroll_hint: 'Scroll to menu ↓',
      visitors_online: 'online',
      visitors_total: 'total',
      tab_install: 'INSTALL',
      tab_steam: 'STEAM FILES',
      tab_options: 'LANGUAGES',
      tab_build: 'BUILD DATA',
      tab_package: 'PACKAGE',
      hint_install: 'Follow the steps below to build the PS Vita data files from your Steam copy.',
      hint_steam: 'Select your Steam installation folder to verify the original game files.',
      hint_options: 'Choose optional fan translations to include in the in-game language menu.',
      hint_build: 'Convert bundles, dioramas, audio and cutscenes locally for PlayStation Vita.',
      hint_package: 'Your package is ready to copy into ux0:data/FANTASIAN/ via VitaShell.',
      inst_1_title: '1. Select your Steam installation',
      inst_1_desc: 'Point the builder to your legal PC copy of FANTASIAN Neo Dimension. Everything runs locally in your browser.',
      inst_2_title: '2. Pick optional fan translations and build',
      inst_2_desc: 'Dioramas (960×544), OGG Vorbis audio, H.264 movies and bundles are converted automatically into dadosN.pak + dados.idx.',
      inst_3_title: '3. Copy to Vita and install the VPK',
      inst_3_desc: 'Transfer the generated folder to ux0:data/FANTASIAN/ via USB or FTP, install the lightweight .vpk, and launch from LiveArea.',
      btn_start_install: 'START INSTALLATION',
      steam_waiting: 'WAITING FOR FOLDER',
      steam_verified: '4 / 4 VERIFIED',
      btn_select_steam: 'Select Folder (Demo)',
      state_pending: 'Pending',
      chk_exe: 'PC Executable · Unity 2022.3.30f1',
      chk_bundles: 'Dioramas, stages, battles and fonts',
      chk_audio_title: 'Music and Voices (FMOD)',
      chk_audio: 'Nobuo Uematsu soundtrack · EN / JP voices',
      chk_movies_title: 'Cutscenes (25 videos)',
      chk_movies: 'Converted to native H.264 in Movie/',
      btn_back: '← Back',
      btn_next_langs: 'Continue to Languages →',
      langs_sub: 'Optional fan translations (Original English and Japanese are always included)',
      tag_included: 'INCLUDED',
      tag_optional: 'OPTIONAL',
      auto_media_note: 'PS Vita adaptations (960×544 diorama compression for SGX543, OGG Vorbis streaming audio, and H.264 cutscenes) are always applied automatically.',
      btn_next_build: 'Continue to Build Data →',
      build_ready: 'Ready to build PS Vita data',
      meter_total: 'TOTAL',
      meter_stage: 'STAGE',
      log_title: 'Conversion log (visual preview)',
      btn_run_sim: '▶ Run Simulation',
      btn_view_pkg: 'View Package →',
      tag_ready: 'READY',
      pkg_sub: 'Package ready for VitaShell (USB / FTP)',
      btn_download_pkg: 'Download Data Package (Demo)',
      tree_idx: '· Converted bundle index',
      tree_pak: '· Dioramas, maps, battles and audio',
      tree_movie: '· 25 native H.264 cutscenes',
      tree_langs: '· Selected fan translations',
      btn_restart: '↺ Back to Start',
      btn_vpk: 'Download VPK on GitHub ↗',
      meta_target: 'Target',
      glyph_nav: 'Navigate',
      glyph_sel: 'Select',
      glyph_tab: 'Switch Step',
      show_desc: 'Development captures at 960 × 544. Native Unity 2018.2 (PSP2) port, with no streaming or emulation.',
      footer_note: '<strong>FANTASIAN Neo Dimension for PS Vita</strong><br />Unofficial fan port by <strong>Wolff\'s Room</strong>. Requires the original PC (Steam) version. FANTASIAN is property of Mistwalker and Square Enix.',
      footer_disc_1: 'This is an unofficial, non-commercial fan project and is not affiliated with Square Enix, Mistwalker, Valve, or Sony Interactive Entertainment. No commercial game files are distributed; a legitimate Steam copy of FANTASIAN Neo Dimension is required.',
      footer_disc_2: '© SQUARE ENIX, FANTASIAN Neo Dimension. All rights reserved.',
      footer_disc_3: 'PlayStation is a trademark of Sony Interactive Entertainment LLC.',
      toast_audio_on: 'Music and UI sounds enabled.',
      toast_audio_off: 'Audio muted.',
      toast_steam_ok: 'Steam files verified (visual preview).',
    },
    ja: {
      nav_about: '移植について',
      nav_builder: 'データビルダー',
      nav_saves: 'セーブ移行',
      saves_title: 'セーブデータ移行',
      saves_lead: '<strong>PC (Steam)</strong>、<strong>Mac (Apple Arcade)</strong>、<strong>Nintendo Switch</strong> のセーブデータをブラウザ内で PS Vita 用 <code>root.json</code> に変換できます。',
      save_hint_pc: 'Windows: Documents\\My Games\\FANTASIAN Neo Dimension\\Steam\\<SteamID>\\_data\\root.json',
      save_hint_mac: 'Mac: ~/Library/Containers/com.mistwalkercorp.fantasian/Data/Library/Application Support/FANTASIAN/SaveDataEntity.sqlite',
      save_hint_switch: 'Switch (JKSV / Checkpoint): 抽出した root.json または zlib 圧縮ファイルを選択してください。',
      save_drop_title: 'セーブファイルをここにドロップ',
      save_drop_sub: 'root.json (PC / Switch)、SaveDataEntity.sqlite (Mac)、zlib 圧縮ダンプに対応しています。',
      save_btn_folder: 'フォルダを選択',
      save_btn_pick: 'ファイルを選択',
      save_btn_dl: '↓ root.json を保存',
      save_valid_ready: 'PS Vita 用に変換完了',
      save_vita_dest: '保存した <code>root.json</code> を VitaShell で <code>ux0:data/FANTASIAN/FANTASIAN Neo Dimension/_data/root.json</code> にコピーしてください。',
      saves_guide_kicker: '仕組み',
      saves_guide_title: '対応プラットフォーム',
      save_note_pc: '<strong>PC (Steam):</strong> <code>Documents\\My Games\\FANTASIAN Neo Dimension\\Steam\\&lt;id&gt;\\_data\\root.json</code> をそのまま検証・変換します。',
      save_note_mac: '<strong>Mac:</strong> <code>SaveDataEntity.sqlite</code> 内の zlib 圧縮データを展開して <code>root.json</code> を生成します。',
      save_note_switch: '<strong>Switch (JKSV):</strong> 非圧縮 <code>root.json</code> と zlib 圧縮ダンプの両方に対応します。',
      save_note_vita: '<strong>PS Vita:</strong> 一度ゲームを起動してフォルダを作成した後、<code>ux0:data/FANTASIAN/FANTASIAN Neo Dimension/_data/</code> に配置してください。',
      save_toast_ok: 'PS Vita 用にセーブを変換しました！',
      save_toast_dl: 'root.json をダウンロードしました。',
      save_err_browser: 'ブラウザでの展開には Chrome または Edge をご利用ください。',
      save_err_sqlite: 'SQLite 内に FANTASIAN のセーブデータが見つかりませんでした。',
      save_err_invalid: '無効なセーブファイルです。root.json または SaveDataEntity.sqlite を選択してください。',
      nav_gameplay: 'ゲームプレイ',
      nav_screenshots: 'スクリーンショット',
      gp_title: 'PS VITA ゲームプレイ',
      gp_hint_off: 'PS Vita の電源はオフです。本体をクリックしてゲームカードを挿入し、起動してください。',
      gp_hint_inserting: 'FANTASIAN Neo Dimension ゲームカード (FNDV-00001) を挿入中...',
      gp_hint_front: '前面タッチスクリーン：コマンド選択やドラッグでスキルの軌道をカーブできます。',
      gp_hint_back: '背面タッチパッド：左半分（L2）・右半分（R2）でステータスや各種操作に対応します。',
      gp_btn_front: '前面タッチスクリーン',
      gp_btn_back: '背面タッチパッド (L2 / R2)',
      nav_releases: 'リリース',
      about_title: 'ABOUT THE PORT',
      about_credit: "制作：WOLFF'S ROOM",
      about_strip: 'ミストウォーカーの手作りジオラマRPGをPS Vitaへネイティブ移植。',
      about_p1: '<strong>FANTASIAN Neo Dimension for PS Vita</strong> は、PC（Steam）版をストリーミングやエミュレーションなしでネイティブ動作させる非公式移植です。<strong>Unity 2022.3</strong> から <strong>Unity 2018.2.19f1</strong> へバックポートし、<strong>PSP2向けIL2CPP</strong>でビルドしています。',
      about_p2: '物語・戦闘・植松伸夫の楽曲・ボイス・メニューを忠実に再現しつつ、960×544解像度・GXMシェーダー・メモリ管理・タッチ/背面タッチ操作をPS Vita向けに最適化しています。',
      spec_engine_t: 'エンジン・ビルド',
      spec_render_t: 'レンダリング',
      spec_render_v: 'GXMシェーダー再構築・SGX543テクスチャ',
      spec_media_t: '音声・映像',
      spec_media_v: 'OGG Vorbis / HEVAG音声・H.264ムービー25本',
      spec_lang_t: '対応言語',
      spec_lang_v: 'オリジナル日英 + 有志翻訳5言語',
      rel_kicker: '最新リリース',
      rel_status: 'ベータ',
      rel_n1: '街でメニューを開いた際のメモリ不足クラッシュを修正。',
      rel_n2: '街のNPCをバックグラウンド読み込み化し、UI描画を軽量化。',
      rel_n3: 'データ（約6GB）は <code>ux0:data/FANTASIAN/</code> に配置。セーブは保持されます。',
      rel_btn_gh: 'リリース ↗',
      rel_btn_build: '手順 ↓',
      sound_on: 'サウンド ON',
      sound_off: 'サウンド OFF',
      hero_strip: 'お持ちのSteam版からPlayStation Vita用データファイルをローカルで生成します。',
      hero_cta: 'データビルダーを開く',
      hero_teaser: 'ティザー映像を見る ↗',
      scroll_hint: 'メニューへスクロール ↓',
      visitors_online: 'オンライン',
      visitors_total: '累計',
      tab_install: 'インストール',
      tab_steam: 'STEAMファイル',
      tab_options: '言語設定',
      tab_build: 'データ生成',
      tab_package: 'パッケージ',
      hint_install: 'Steam版からPS Vita用データを作成する手順を確認し、インストールを開始します。',
      hint_steam: 'Steamのインストールフォルダを選択して元のゲームファイルを確認します。',
      hint_options: 'ゲーム内の言語メニューに追加する有志翻訳を選択できます。',
      hint_build: 'バンドル・ジオラマ・音声・ムービーをPS Vita向けにローカル変換します。',
      hint_package: 'VitaShellで ux0:data/FANTASIAN/ にコピーする準備が整いました。',
      inst_1_title: '1. Steamフォルダを選択',
      inst_1_desc: '正規のPC（Steam）版 FANTASIAN Neo Dimension のフォルダを指定します。処理はすべてブラウザ内で完結します。',
      inst_2_title: '2. 翻訳を選んでデータを生成',
      inst_2_desc: '960×544ジオラマ圧縮、OGG Vorbis音声、H.264ムービーは自動的に dadosN.pak + dados.idx へ変換されます。',
      inst_3_title: '3. Vitaへ転送してVPKをインストール',
      inst_3_desc: '生成したフォルダをUSBまたはFTPで ux0:data/FANTASIAN/ にコピーし、軽量VPKをインストールして起動します。',
      btn_start_install: 'インストールを開始',
      steam_waiting: 'フォルダ待機中',
      steam_verified: '4 / 4 確認済み',
      btn_select_steam: 'フォルダを選択 (デモ)',
      state_pending: '未確認',
      chk_exe: 'PC実行ファイル · Unity 2022.3.30f1',
      chk_bundles: 'ジオラマ・ステージ・バトル・フォント',
      chk_audio_title: '音楽・ボイス (FMOD)',
      chk_audio: '植松伸夫サウンドトラック · 日英ボイス',
      chk_movies_title: 'カットシーン (25本)',
      chk_movies: 'Movie/ 用のネイティブH.264へ変換',
      btn_back: '← 戻る',
      btn_next_langs: '言語設定へ進む →',
      langs_sub: '任意の有志翻訳（オリジナルの英語・日本語は常に含まれます）',
      tag_included: '含む',
      tag_optional: '任意',
      auto_media_note: 'PS Vita向け最適化（960×544ジオラマ圧縮・OGG Vorbisストリーミング・H.264ムービー変換）は常に自動で適用されます。',
      btn_next_build: 'データ生成へ進む →',
      build_ready: 'PS Vitaデータの生成準備完了',
      meter_total: '全体',
      meter_stage: '工程',
      log_title: '変換ログ（ビジュアルプレビュー）',
      btn_run_sim: '▶ シミュレーション実行',
      btn_view_pkg: 'パッケージを見る →',
      tag_ready: '完了',
      pkg_sub: 'VitaShell（USB / FTP）転送用パッケージ',
      btn_download_pkg: 'データパッケージを保存 (デモ)',
      tree_idx: '・変換済みバンドル索引',
      tree_pak: '・ジオラマ・マップ・バトル・音声',
      tree_movie: '・ネイティブH.264ムービー25本',
      tree_langs: '・選択した追加言語',
      btn_restart: '↺ 最初に戻る',
      btn_vpk: 'GitHubでVPKを取得 ↗',
      meta_target: 'ターゲット',
      glyph_nav: '移動',
      glyph_sel: '決定',
      glyph_tab: 'タブ切替',
      show_desc: '960 × 544 の開発中キャプチャ。Unity 2018.2 (PSP2) によるネイティブ移植です。',
      footer_note: '<strong>FANTASIAN Neo Dimension for PS Vita</strong><br /><strong>Wolff\'s Room</strong> による非公式ファン移植。Steam版が必要です。権利はMistwalkerおよびSquare Enixに帰属します。',
      footer_disc_1: '本プロジェクトは非公式かつ非営利のファンプロジェクトであり、Square Enix、Mistwalker、Valve、Sony Interactive Entertainment とは一切関係ありません。商用ゲームファイルは配布しておらず、正規の Steam 版 FANTASIAN Neo Dimension が必要です。',
      footer_disc_2: '© SQUARE ENIX, FANTASIAN Neo Dimension. All rights reserved.',
      footer_disc_3: 'PlayStation は株式会社ソニー・インタラクティブエンタテインメントの登録商標または商標です。',
      toast_audio_on: 'BGMとUI効果音をオンにしました。',
      toast_audio_off: '音声をミュートしました。',
      toast_steam_ok: 'Steamファイルを確認しました（デモ）。',
    },
    'pt-BR': {
      nav_about: 'SOBRE O PORT',
      nav_builder: 'DATA BUILDER',
      nav_saves: 'TRANSFERIR PROGRESSO',
      saves_title: 'TRANSFERIR PROGRESSO',
      saves_lead: 'Traga seu save de <strong>FANTASIAN Neo Dimension</strong> do <strong>PC (Steam)</strong>, <strong>Mac (Apple Arcade)</strong> ou <strong>Nintendo Switch</strong> direto para o PS Vita. Tudo roda localmente no navegador.',
      save_hint_pc: 'Windows: Documents\\My Games\\FANTASIAN Neo Dimension\\Steam\\<SteamID>\\_data\\root.json',
      save_hint_mac: 'Mac: ~/Library/Containers/com.mistwalkercorp.fantasian/Data/Library/Application Support/FANTASIAN/SaveDataEntity.sqlite',
      save_hint_switch: 'Switch (JKSV / Checkpoint): selecione o root.json exportado ou o arquivo comprimido em zlib.',
      save_drop_title: 'Solte seu arquivo de save aqui',
      save_drop_sub: 'Aceita root.json (PC / Switch), SaveDataEntity.sqlite (Mac) ou dumps zlib do Switch.',
      save_btn_folder: 'Selecionar pasta',
      save_btn_pick: 'Selecionar arquivo',
      save_btn_dl: '↓ Baixar root.json',
      save_valid_ready: 'Pronto para o PS Vita',
      save_vita_dest: 'Copie o <code>root.json</code> baixado para <code>ux0:data/FANTASIAN/FANTASIAN Neo Dimension/_data/root.json</code> no PS Vita pelo VitaShell.',
      saves_guide_kicker: 'COMO FUNCIONA',
      saves_guide_title: 'Notas por plataforma',
      save_note_pc: '<strong>PC (Steam):</strong> Usa o <code>root.json</code> direto em <code>Documents\\My Games\\FANTASIAN Neo Dimension\\Steam\\&lt;id&gt;\\_data\\</code>.',
      save_note_mac: '<strong>Mac:</strong> Extrai e descomprime os dados zlib direto do <code>SaveDataEntity.sqlite</code> (mesma lógica do FantasianSGE).',
      save_note_switch: '<strong>Switch (JKSV):</strong> Suporta tanto <code>root.json</code> puro quanto dumps comprimidos em zlib, convertendo automaticamente para o Vita.',
      save_note_vita: '<strong>PS Vita:</strong> Abra o jogo uma vez para criar a pasta de saves e depois coloque o <code>root.json</code> em <code>ux0:data/FANTASIAN/FANTASIAN Neo Dimension/_data/</code>.',
      save_toast_ok: 'Save convertido e pronto para o PS Vita!',
      save_toast_dl: 'root.json baixado.',
      save_err_browser: 'Use Chrome ou Edge para descomprimir saves no navegador.',
      save_err_sqlite: 'Não foi possível encontrar um save do FANTASIAN dentro deste SQLite.',
      save_err_invalid: 'Arquivo inválido. Selecione root.json, SaveDataEntity.sqlite ou um dump do Switch.',
      nav_gameplay: 'GAMEPLAY',
      nav_screenshots: 'CAPTURAS DE TELA',
      gp_title: 'GAMEPLAY NO VITA',
      gp_hint_off: 'PS Vita desligado. Clique no console para inserir o Game Card e iniciar a gameplay.',
      gp_hint_inserting: 'Inserindo o Game Card de FANTASIAN Neo Dimension (FNDV-00001)...',
      gp_hint_front: 'Touchscreen frontal: toque nos comandos e arraste na tela OLED para curvar habilidades.',
      gp_hint_back: 'Painel traseiro: toque na metade esquerda (L2) ou direita (R2) para status e atalhos.',
      gp_btn_front: 'TOUCHSCREEN FRONTAL',
      gp_btn_back: 'PAINEL TRASEIRO (L2 / R2)',
      nav_releases: 'RELEASES',
      about_title: 'SOBRE O PORT',
      about_credit: "Feito por WOLFF'S ROOM",
      about_strip: 'Um backport nativo para PlayStation Vita do RPG de dioramas da Mistwalker.',
      about_p1: '<strong>FANTASIAN Neo Dimension for PS Vita</strong> traz a versão de PC (Steam) para o portátil como aplicativo nativo, ou seja, não é streaming, nem uma emulação. O jogo foi portado da <strong>Unity 2022.3</strong> para a <strong>Unity 2018.2.19f1</strong> e compilado com <strong>IL2CPP para PSP2</strong>.',
      about_p2: 'O objetivo é uma conversão fiel: mesma história, batalhas, trilha de Nobuo Uematsu, vozes e menus, com dioramas, shaders, memória e controles de toque/touchpad traseiro adaptados para o PS Vita.',
      spec_engine_t: 'Engine e Build',
      spec_render_t: 'Renderização',
      spec_render_v: 'Shaders GXM reescritos e texturas SGX543',
      spec_media_t: 'Áudio e Vídeo',
      spec_media_v: 'Áudio OGG Vorbis / HEVAG · 25 vídeos H.264',
      spec_lang_t: 'Idiomas',
      spec_lang_v: 'EN e JA originais + 5 traduções de fãs',
      rel_kicker: 'RELEASE ATUAL',
      rel_status: 'BETA',
      rel_n1: 'Corrigido crash por falta de memória ao abrir o menu na cidade.',
      rel_n2: 'Carregamento de NPCs em segundo plano e otimizações de menu/UI.',
      rel_n3: 'Os dados (~6 GB) ficam em <code>ux0:data/FANTASIAN/</code>; seus saves são preservados.',
      rel_btn_gh: 'Releases ↗',
      rel_btn_build: 'Instruções ↓',
      sound_on: 'SOM ON',
      sound_off: 'SOM OFF',
      hero_strip: 'Gere os arquivos de dados do PlayStation Vita localmente a partir da sua cópia da Steam.',
      hero_cta: 'ABRIR GERADOR DE DADOS',
      hero_teaser: 'Assistir Teaser ↗',
      scroll_hint: 'Rolar para o menu ↓',
      visitors_online: 'ativos',
      visitors_total: 'totais',
      tab_install: 'INSTALAÇÃO',
      tab_steam: 'ARQUIVOS STEAM',
      tab_options: 'IDIOMAS',
      tab_build: 'GERAR DADOS',
      tab_package: 'PACOTE',
      hint_install: 'Veja o passo a passo e clique em Iniciar Instalação para gerar os arquivos do PS Vita.',
      hint_steam: 'Selecione a pasta de instalação da Steam para verificar os arquivos originais.',
      hint_options: 'Escolha traduções opcionais da comunidade para incluir no menu de idiomas do jogo.',
      hint_build: 'Converta bundles, dioramas, áudio e cutscenes localmente para o formato do PS Vita.',
      hint_package: 'Pacote pronto para copiar em ux0:data/FANTASIAN/ via VitaShell.',
      inst_1_title: '1. Selecione sua instalação da Steam',
      inst_1_desc: 'Aponte o gerador para sua cópia legítima de PC de FANTASIAN Neo Dimension. Tudo roda localmente no navegador.',
      inst_2_title: '2. Escolha traduções opcionais e gere os dados',
      inst_2_desc: 'Dioramas (960×544), áudio OGG Vorbis, vídeos H.264 e bundles são convertidos automaticamente em dadosN.pak + dados.idx.',
      inst_3_title: '3. Copie para o Vita e instale o VPK',
      inst_3_desc: 'Envie a pasta gerada para ux0:data/FANTASIAN/ via USB ou FTP, instale o .vpk leve e abra pela LiveArea.',
      btn_start_install: 'INICIAR INSTALAÇÃO',
      steam_waiting: 'AGUARDANDO PASTA',
      steam_verified: '4 / 4 VERIFICADOS',
      btn_select_steam: 'Selecionar Pasta (Demo)',
      state_pending: 'Pendente',
      chk_exe: 'Executável PC · Unity 2022.3.30f1',
      chk_bundles: 'Dioramas, cenários, batalhas e fontes',
      chk_audio_title: 'Músicas e Vozes (FMOD)',
      chk_audio: 'Trilha de Nobuo Uematsu · Dublagem EN / JP',
      chk_movies_title: 'Cutscenes (25 vídeos)',
      chk_movies: 'Convertidos para H.264 nativo em Movie/',
      btn_back: '← Voltar',
      btn_next_langs: 'Continuar para Idiomas →',
      langs_sub: 'Traduções de fãs opcionais (Inglês e Japonês originais sempre inclusos)',
      tag_included: 'INCLUÍDO',
      tag_optional: 'OPCIONAL',
      auto_media_note: 'As adaptações para PS Vita (compressão de dioramas 960×544 para SGX543, streaming OGG Vorbis e cutscenes H.264) são sempre aplicadas automaticamente.',
      btn_next_build: 'Ir para Conversão →',
      build_ready: 'Pronto para gerar dados do PS Vita',
      meter_total: 'TOTAL',
      meter_stage: 'ETAPA',
      log_title: 'Registro de conversão (prévia visual)',
      btn_run_sim: '▶ Simular conversão',
      btn_view_pkg: 'Ver Pacote →',
      tag_ready: 'PRONTO',
      pkg_sub: 'Pacote pronto para VitaShell (USB / FTP)',
      btn_download_pkg: 'Baixar Pacote de Dados (Demo)',
      tree_idx: '· Índice dos bundles convertidos',
      tree_pak: '· Dioramas, mapas, batalhas e áudio',
      tree_movie: '· 25 cutscenes H.264 nativas',
      tree_langs: '· Traduções selecionadas',
      btn_restart: '↺ Voltar ao início',
      btn_vpk: 'Baixar VPK no GitHub ↗',
      meta_target: 'Destino',
      glyph_nav: 'Navegar',
      glyph_sel: 'Selecionar',
      glyph_tab: 'Trocar etapa',
      show_desc: 'Capturas de desenvolvimento em 960 × 544. Port nativo em Unity 2018.2 (PSP2), sem streaming ou emulação.',
      footer_note: '<strong>FANTASIAN Neo Dimension for PS Vita</strong><br />Port não oficial por <strong>Wolff\'s Room</strong>. Requer a versão original de PC (Steam). FANTASIAN é propriedade da Mistwalker e Square Enix.',
      footer_disc_1: 'Este é um projeto de fãs não oficial e sem fins lucrativos, não afiliado à Square Enix, Mistwalker, Valve ou Sony Interactive Entertainment. Nenhum arquivo comercial do jogo é distribuído; é necessária uma cópia legítima de FANTASIAN Neo Dimension na Steam.',
      footer_disc_2: '© SQUARE ENIX, FANTASIAN Neo Dimension. Todos os direitos reservados.',
      footer_disc_3: 'PlayStation é uma marca registrada da Sony Interactive Entertainment LLC.',
      toast_audio_on: 'Música e sons da interface ativados.',
      toast_audio_off: 'Áudio silenciado.',
      toast_steam_ok: 'Arquivos da Steam verificados (simulação).',
    },
    es: {
      nav_about: 'ACERCA DEL PORT',
      nav_builder: 'DATA BUILDER',
      nav_saves: 'TRANSFERIR PROGRESO',
      saves_title: 'TRANSFERIR PROGRESO',
      saves_lead: 'Convierte tu partida de <strong>FANTASIAN Neo Dimension</strong> desde <strong>PC (Steam)</strong>, <strong>Mac (Apple Arcade)</strong> o <strong>Nintendo Switch</strong> a PS Vita localmente en el navegador.',
      save_hint_pc: 'Windows: Documents\\My Games\\FANTASIAN Neo Dimension\\Steam\\<SteamID>\\_data\\root.json',
      save_hint_mac: 'Mac: ~/Library/Containers/com.mistwalkercorp.fantasian/Data/Library/Application Support/FANTASIAN/SaveDataEntity.sqlite',
      save_hint_switch: 'Switch (JKSV / Checkpoint): selecciona el root.json exportado o el archivo comprimido en zlib.',
      save_drop_title: 'Suelta tu archivo de guardado aquí',
      save_drop_sub: 'Acepta root.json (PC / Switch), SaveDataEntity.sqlite (Mac) o volcados zlib de Switch.',
      save_btn_folder: 'Seleccionar carpeta',
      save_btn_pick: 'Seleccionar archivo',
      save_btn_dl: '↓ Descargar root.json',
      save_valid_ready: 'Listo para PS Vita',
      save_vita_dest: 'Copia el <code>root.json</code> descargado a <code>ux0:data/FANTASIAN/FANTASIAN Neo Dimension/_data/root.json</code> en tu PS Vita con VitaShell.',
      saves_guide_kicker: 'CÓMO FUNCIONA',
      saves_guide_title: 'Notas por plataforma',
      save_note_pc: '<strong>PC (Steam):</strong> Usa <code>root.json</code> directamente desde <code>Documents\\My Games\\FANTASIAN Neo Dimension\\Steam\\&lt;id&gt;\\_data\\</code>.',
      save_note_mac: '<strong>Mac:</strong> Extrae y descomprime el bloque zlib desde <code>SaveDataEntity.sqlite</code> (como FantasianSGE).',
      save_note_switch: '<strong>Switch (JKSV):</strong> Compatible con <code>root.json</code> directo y volcados comprimidos en zlib.',
      save_note_vita: '<strong>PS Vita:</strong> Abre el juego una vez para crear la carpeta y copia <code>root.json</code> en <code>ux0:data/FANTASIAN/FANTASIAN Neo Dimension/_data/</code>.',
      save_toast_ok: '¡Guardado convertido y listo para PS Vita!',
      save_toast_dl: 'root.json descargado.',
      save_err_browser: 'Usa Chrome o Edge para descomprimir archivos en el navegador.',
      save_err_sqlite: 'No se encontró una partida de FANTASIAN dentro de este SQLite.',
      save_err_invalid: 'Archivo no válido. Selecciona root.json, SaveDataEntity.sqlite o un volcado de Switch.',
      nav_gameplay: 'GAMEPLAY',
      nav_screenshots: 'CAPTURAS',
      gp_title: 'GAMEPLAY EN VITA',
      gp_hint_off: 'PS Vita apagada. Haz clic en la consola para insertar la tarjeta y comenzar.',
      gp_hint_inserting: 'Insertando tarjeta de FANTASIAN Neo Dimension (FNDV-00001)...',
      gp_hint_front: 'Pantalla táctil frontal: toca comandos y arrastra para curvar habilidades en combate.',
      gp_hint_back: 'Panel táctil trasero: toca la mitad izquierda (L2) o derecha (R2) para atajos y estado.',
      gp_btn_front: 'PANTALLA TÁCTIL',
      gp_btn_back: 'PANEL TRASERO (L2 / R2)',
      nav_releases: 'RELEASES',
      about_title: 'ACERCA DEL PORT',
      about_credit: "Hecho por WOLFF'S ROOM",
      about_strip: 'Un backport nativo para PlayStation Vita del RPG de dioramas de Mistwalker.',
      about_p1: '<strong>FANTASIAN Neo Dimension for PS Vita</strong> lleva la versión de PC (Steam) a la portátil de forma nativa, sin streaming ni emulación. Portado de <strong>Unity 2022.3</strong> a <strong>Unity 2018.2.19f1</strong> con <strong>IL2CPP para PSP2</strong>.',
      about_p2: 'Misma historia, batallas, banda sonora de Nobuo Uematsu, voces y menús, con dioramas, shaders, memoria y controles táctiles adaptados a PS Vita.',
      spec_engine_t: 'Motor y Build',
      spec_render_t: 'Renderizado',
      spec_render_v: 'Shaders GXM reescritos y texturas SGX543',
      spec_media_t: 'Audio y Vídeo',
      spec_media_v: 'Audio OGG Vorbis / HEVAG · 25 vídeos H.264',
      spec_lang_t: 'Idiomas',
      spec_lang_v: 'EN y JA originales + 5 traducciones de fans',
      rel_kicker: 'VERSIÓN ACTUAL',
      rel_status: 'BETA',
      rel_n1: 'Corregido el cierre por falta de memoria al abrir el menú en ciudad.',
      rel_n2: 'Carga de NPCs en segundo plano y mejoras de rendimiento en menús.',
      rel_n3: 'Los datos (~6 GB) van en <code>ux0:data/FANTASIAN/</code>; las partidas se conservan.',
      rel_btn_gh: 'Releases ↗',
      rel_btn_build: 'Instrucciones ↓',
      sound_on: 'SONIDO ON',
      sound_off: 'SONIDO OFF',
      hero_strip: 'Genera los archivos de datos para PlayStation Vita localmente desde tu copia original de Steam.',
      hero_cta: 'ABRIR GENERADOR DE DATOS',
      hero_teaser: 'Ver Teaser ↗',
      scroll_hint: 'Ir al menú ↓',
      visitors_online: 'activos',
      visitors_total: 'totales',
      tab_install: 'INSTALAR',
      tab_steam: 'ARCHIVOS STEAM',
      tab_options: 'IDIOMAS',
      tab_build: 'GENERAR DATOS',
      tab_package: 'PAQUETE',
      hint_install: 'Sigue los pasos para generar los archivos de PS Vita desde tu copia de Steam.',
      hint_steam: 'Selecciona tu carpeta de instalación de Steam para verificar los archivos originales.',
      hint_options: 'Elige traducciones opcionales de la comunidad para el menú de idiomas del juego.',
      hint_build: 'Convierte bundles, dioramas, audio y cinemáticas localmente para PS Vita.',
      hint_package: 'Tu paquete está listo para copiar en ux0:data/FANTASIAN/ con VitaShell.',
      inst_1_title: '1. Selecciona tu instalación de Steam',
      inst_1_desc: 'Apunta a tu copia legítima de PC de FANTASIAN Neo Dimension. Todo se ejecuta localmente en tu navegador.',
      inst_2_title: '2. Elige traducciones opcionales y genera',
      inst_2_desc: 'Dioramas (960×544), audio OGG Vorbis, vídeos H.264 y bundles se convierten automáticamente en dadosN.pak + dados.idx.',
      inst_3_title: '3. Copia a Vita e instala el VPK',
      inst_3_desc: 'Transfiere la carpeta generada a ux0:data/FANTASIAN/ por USB o FTP, instala el .vpk ligero y ábrelo desde LiveArea.',
      btn_start_install: 'INICIAR INSTALACIÓN',
      steam_waiting: 'ESPERANDO CARPETA',
      steam_verified: '4 / 4 VERIFICADOS',
      btn_select_steam: 'Seleccionar carpeta (Demo)',
      state_pending: 'Pendiente',
      chk_exe: 'Ejecutable PC · Unity 2022.3.30f1',
      chk_bundles: 'Dioramas, escenarios, batallas y fuentes',
      chk_audio_title: 'Música y Voces (FMOD)',
      chk_audio: 'Banda sonora de Nobuo Uematsu · Voces EN / JP',
      chk_movies_title: 'Cinemáticas (25 vídeos)',
      chk_movies: 'Convertidos a H.264 nativo en Movie/',
      btn_back: '← Volver',
      btn_next_langs: 'Continuar a Idiomas →',
      langs_sub: 'Traducciones de fans opcionales (Inglés y Japonés originales siempre incluidos)',
      tag_included: 'INCLUIDO',
      tag_optional: 'OPCIONAL',
      auto_media_note: 'Las adaptaciones para PS Vita (compresión de dioramas 960×544 para SGX543, audio OGG Vorbis y vídeos H.264) se aplican siempre automáticamente.',
      btn_next_build: 'Continuar a Generar Datos →',
      build_ready: 'Listo para generar datos de PS Vita',
      meter_total: 'TOTAL',
      meter_stage: 'FASE',
      log_title: 'Registro de conversión (vista previa)',
      btn_run_sim: '▶ Ejecutar simulación',
      btn_view_pkg: 'Ver Paquete →',
      tag_ready: 'LISTO',
      pkg_sub: 'Paquete listo para VitaShell (USB / FTP)',
      btn_download_pkg: 'Descargar Paquete (Demo)',
      tree_idx: '· Índice de bundles convertidos',
      tree_pak: '· Dioramas, mapas, batallas y audio',
      tree_movie: '· 25 cinemáticas H.264 nativas',
      tree_langs: '· Traducciones seleccionadas',
      btn_restart: '↺ Volver al inicio',
      btn_vpk: 'Descargar VPK en GitHub ↗',
      meta_target: 'Destino',
      glyph_nav: 'Navegar',
      glyph_sel: 'Seleccionar',
      glyph_tab: 'Cambiar paso',
      show_desc: 'Capturas de desarrollo a 960 × 544. Port nativo en Unity 2018.2 (PSP2), sin streaming ni emulación.',
      footer_note: '<strong>FANTASIAN Neo Dimension for PS Vita</strong><br />Port no oficial por <strong>Wolff\'s Room</strong>. Requiere la versión original de PC (Steam). Propiedad de Mistwalker y Square Enix.',
      footer_disc_1: 'Este es un proyecto de fans no oficial y sin fines comerciales, no afiliado a Square Enix, Mistwalker, Valve ni Sony Interactive Entertainment. No se distribuyen archivos comerciales del juego; se requiere una copia legítima de FANTASIAN Neo Dimension en Steam.',
      footer_disc_2: '© SQUARE ENIX, FANTASIAN Neo Dimension. Todos os derechos reservados.',
      footer_disc_3: 'PlayStation es una marca comercial de Sony Interactive Entertainment LLC.',
      toast_audio_on: 'Música y sonidos de interfaz activados.',
      toast_audio_off: 'Audio silenciado.',
      toast_steam_ok: 'Archivos de Steam verificados (demo).',
    },
    de: {
      nav_about: 'ÜBER DEN PORT',
      nav_builder: 'DATA BUILDER',
      nav_saves: 'SPIELSTAND',
      saves_title: 'SPIELSTAND ÜBERTRAGEN',
      saves_lead: 'Übertrage deinen Spielstand von <strong>PC (Steam)</strong>, <strong>Mac (Apple Arcade)</strong> oder <strong>Nintendo Switch</strong> lokal im Browser auf die PS Vita.',
      save_hint_pc: 'Windows: Documents\\My Games\\FANTASIAN Neo Dimension\\Steam\\<SteamID>\\_data\\root.json',
      save_hint_mac: 'Mac: ~/Library/Containers/com.mistwalkercorp.fantasian/Data/Library/Application Support/FANTASIAN/SaveDataEntity.sqlite',
      save_hint_switch: 'Switch (JKSV / Checkpoint): exportierte root.json oder zlib-komprimierte Datei wählen.',
      save_drop_title: 'Spielstand hier ablegen',
      save_drop_sub: 'Unterstützt root.json (PC / Switch), SaveDataEntity.sqlite (Mac) und zlib-komprimierte Switch-Dumps.',
      save_btn_folder: 'Ordner wählen',
      save_btn_pick: 'Datei wählen',
      save_btn_dl: '↓ root.json laden',
      save_valid_ready: 'Bereit für PS Vita',
      save_vita_dest: 'Kopiere die heruntergeladene <code>root.json</code> per VitaShell nach <code>ux0:data/FANTASIAN/FANTASIAN Neo Dimension/_data/root.json</code>.',
      saves_guide_kicker: 'SO FUNKTIONIERT ES',
      saves_guide_title: 'Plattform-Hinweise',
      save_note_pc: '<strong>PC (Steam):</strong> Nutzt <code>root.json</code> direkt aus <code>Documents\\My Games\\FANTASIAN Neo Dimension\\Steam\\&lt;id&gt;\\_data\\</code>.',
      save_note_mac: '<strong>Mac:</strong> Extrahiert und entpackt zlib-Daten direkt aus <code>SaveDataEntity.sqlite</code> (wie FantasianSGE).',
      save_note_switch: '<strong>Switch (JKSV):</strong> Unterstützt sowohl unkomprimierte <code>root.json</code> als auch zlib-komprimierte Dumps.',
      save_note_vita: '<strong>PS Vita:</strong> Spiel einmal starten, dann <code>root.json</code> in <code>ux0:data/FANTASIAN/FANTASIAN Neo Dimension/_data/</code> ablegen.',
      save_toast_ok: 'Spielstand für PS Vita konvertiert!',
      save_toast_dl: 'root.json heruntergeladen.',
      save_err_browser: 'Bitte Chrome oder Edge zum Entpacken im Browser verwenden.',
      save_err_sqlite: 'Kein FANTASIAN-Spielstand in dieser SQLite-Datei gefunden.',
      save_err_invalid: 'Ungültige Datei. Bitte root.json, SaveDataEntity.sqlite oder einen Switch-Dump wählen.',
      nav_gameplay: 'GAMEPLAY',
      nav_screenshots: 'SCREENSHOTS',
      gp_title: 'GAMEPLAY AUF VITA',
      gp_hint_off: 'PS Vita ist ausgeschaltet. Klicke auf die Konsole, um die Game Card einzulegen.',
      gp_hint_inserting: 'FANTASIAN Neo Dimension Game Card (FNDV-00001) wird eingelegt...',
      gp_hint_front: 'Touchscreen vorne: Befehle antippen und ziehen, um Fähigkeiten im Kampf zu krümmen.',
      gp_hint_back: 'Rückseiten-Touchpad: linke Hälfte (L2) oder rechte Hälfte (R2) für Status und Aktionen.',
      gp_btn_front: 'TOUCHSCREEN VORNE',
      gp_btn_back: 'TOUCHPAD HINTEN (L2 / R2)',
      nav_releases: 'RELEASES',
      about_title: 'ÜBER DEN PORT',
      about_credit: "Erstellt von WOLFF'S ROOM",
      about_strip: 'Ein nativer PlayStation Vita-Backport von Mistwalkers Diorama-RPG.',
      about_p1: '<strong>FANTASIAN Neo Dimension for PS Vita</strong> bringt die PC-(Steam)-Version nativ auf den Handheld, ohne Streaming oder Emulation. Rückportiert von <strong>Unity 2022.3</strong> auf <strong>Unity 2018.2.19f1</strong> mit <strong>IL2CPP für PSP2</strong>.',
      about_p2: 'Gleiche Story, Kämpfe, Musik von Nobuo Uematsu, Stimmen und Menüs, angepasst an 960×544, GXM-Shader und die Steuerung der PS Vita.',
      spec_engine_t: 'Engine und Build',
      spec_render_t: 'Rendering',
      spec_render_v: 'Angepasste GXM-Shader und SGX543-Texturen',
      spec_media_t: 'Audio und Video',
      spec_media_v: 'OGG Vorbis / HEVAG · 25 H.264-Videos',
      spec_lang_t: 'Sprachen',
      spec_lang_v: 'Original EN und JA + 5 Fan-Übersetzungen',
      rel_kicker: 'AKTUELLE VERSION',
      rel_status: 'BETA',
      rel_n1: 'Speicher-Absturz beim Öffnen des Stadtmenüs behoben.',
      rel_n2: 'NPC-Laden im Hintergrund und flüssigere Menüs/UI.',
      rel_n3: 'Spieldaten (~6 GB) in <code>ux0:data/FANTASIAN/</code>; Spielstände bleiben erhalten.',
      rel_btn_gh: 'Releases ↗',
      rel_btn_build: 'Anleitung ↓',
      sound_on: 'TON AN',
      sound_off: 'TON AUS',
      hero_strip: 'Erstelle PlayStation Vita-Spieldaten lokal aus deiner originalen Steam-Version.',
      hero_cta: 'DATA BUILDER ÖFFNEN',
      hero_teaser: 'Teaser ansehen ↗',
      scroll_hint: 'Zum Menü scrollen ↓',
      visitors_online: 'aktiv',
      visitors_total: 'gesamt',
      tab_install: 'INSTALLATION',
      tab_steam: 'STEAM-DATEIEN',
      tab_options: 'SPRACHEN',
      tab_build: 'DATEN BAUEN',
      tab_package: 'PAKET',
      hint_install: 'Folge den Schritten, um die PS Vita-Daten aus deiner Steam-Kopie zu erstellen.',
      hint_steam: 'Wähle deinen Steam-Installationsordner aus, um die Originaldateien zu prüfen.',
      hint_options: 'Wähle optionale Fan-Übersetzungen für das Sprachmenü im Spiel.',
      hint_build: 'Konvertiere Bundles, Dioramen, Audio und Videos lokal für die PS Vita.',
      hint_package: 'Dein Paket ist bereit zum Kopieren nach ux0:data/FANTASIAN/ via VitaShell.',
      inst_1_title: '1. Steam-Installation auswählen',
      inst_1_desc: 'Wähle deine legale PC-Version von FANTASIAN Neo Dimension. Alles läuft lokal im Browser.',
      inst_2_title: '2. Fan-Übersetzungen wählen und konvertieren',
      inst_2_desc: 'Dioramen (960×544), OGG-Vorbis-Audio, H.264-Videos und Bundles werden automatisch in dadosN.pak + dados.idx umgewandelt.',
      inst_3_title: '3. Auf die Vita kopieren und VPK installieren',
      inst_3_desc: 'Kopiere den Ordner per USB/FTP nach ux0:data/FANTASIAN/, installiere die leichte .vpk und starte über die LiveArea.',
      btn_start_install: 'INSTALLATION STARTEN',
      steam_waiting: 'WARTE AUF ORDNER',
      steam_verified: '4 / 4 GEPRÜFT',
      btn_select_steam: 'Ordner wählen (Demo)',
      state_pending: 'Ausstehend',
      chk_exe: 'PC-Programmdatei · Unity 2022.3.30f1',
      chk_bundles: 'Dioramen, Karten, Kämpfe und Schriften',
      chk_audio_title: 'Musik und Stimmen (FMOD)',
      chk_audio: 'Nobuo Uematsu Soundtrack · EN / JP Stimmen',
      chk_movies_title: 'Zwischensequenzen (25 Videos)',
      chk_movies: 'Konvertiert zu nativem H.264 in Movie/',
      btn_back: '← Zurück',
      btn_next_langs: 'Weiter zu Sprachen →',
      langs_sub: 'Optionale Fan-Übersetzungen (Original Englisch und Japanisch immer enthalten)',
      tag_included: 'ENTHALTEN',
      tag_optional: 'OPTIONAL',
      auto_media_note: 'PS Vita-Anpassungen (960×544 Diorama-Kompression für SGX543, OGG-Vorbis-Streaming und H.264-Videos) werden immer automatisch angewendet.',
      btn_next_build: 'Weiter zu Daten bauen →',
      build_ready: 'Bereit zum Erstellen der PS Vita-Daten',
      meter_total: 'GESAMT',
      meter_stage: 'SCHRITT',
      log_title: 'Konvertierungsprotokoll (Vorschau)',
      btn_run_sim: '▶ Simulation starten',
      btn_view_pkg: 'Paket ansehen →',
      tag_ready: 'FERTIG',
      pkg_sub: 'Paket bereit für VitaShell (USB / FTP)',
      btn_download_pkg: 'Datenpaket laden (Demo)',
      tree_idx: '· Konvertierter Bundle-Index',
      tree_pak: '· Dioramen, Karten, Kämpfe und Audio',
      tree_movie: '· 25 native H.264-Videos',
      tree_langs: '· Ausgewählte Fan-Übersetzungen',
      btn_restart: '↺ Zum Anfang',
      btn_vpk: 'VPK auf GitHub laden ↗',
      meta_target: 'Ziel',
      glyph_nav: 'Navigieren',
      glyph_sel: 'Auswählen',
      glyph_tab: 'Schritt wechseln',
      show_desc: 'Entwicklungs-Screenshots in 960 × 544. Nativer Unity-2018.2-(PSP2)-Port, ohne Streaming oder Emulation.',
      footer_note: '<strong>FANTASIAN Neo Dimension for PS Vita</strong><br />Inoffizieller Fan-Port von <strong>Wolff\'s Room</strong>. Erfordert die originale PC-Version (Steam).',
      footer_disc_1: 'Dies ist ein inoffizielles, nicht-kommerzielles Fan-Projekt und steht in keiner Verbindung zu Square Enix, Mistwalker, Valve oder Sony Interactive Entertainment. Es werden keine kommerziellen Spieldateien verbreitet; eine legale Steam-Kopie von FANTASIAN Neo Dimension ist erforderlich.',
      footer_disc_2: '© SQUARE ENIX, FANTASIAN Neo Dimension. Alle Rechte vorbehalten.',
      footer_disc_3: 'PlayStation ist eine Marke von Sony Interactive Entertainment LLC.',
      toast_audio_on: 'Musik und UI-Sounds aktiviert.',
      toast_audio_off: 'Ton stummgeschaltet.',
      toast_steam_ok: 'Steam-Dateien geprüft (Demo).',
    },
    it: {
      nav_about: 'INFO SUL PORT',
      nav_builder: 'DATA BUILDER',
      nav_saves: 'TRASFERISCI SAVE',
      saves_title: 'TRASFERISCI PROGRESSI',
      saves_lead: 'Porta il tuo salvataggio di <strong>FANTASIAN Neo Dimension</strong> da <strong>PC (Steam)</strong>, <strong>Mac (Apple Arcade)</strong> o <strong>Nintendo Switch</strong> su PS Vita direttamente nel browser.',
      save_hint_pc: 'Windows: Documents\\My Games\\FANTASIAN Neo Dimension\\Steam\\<SteamID>\\_data\\root.json',
      save_hint_mac: 'Mac: ~/Library/Containers/com.mistwalkercorp.fantasian/Data/Library/Application Support/FANTASIAN/SaveDataEntity.sqlite',
      save_hint_switch: 'Switch (JKSV / Checkpoint): seleziona root.json esportato o il file compresso zlib.',
      save_drop_title: 'Trascina qui il file di salvataggio',
      save_drop_sub: 'Accetta root.json (PC / Switch), SaveDataEntity.sqlite (Mac) o dump zlib di Switch.',
      save_btn_folder: 'Seleziona cartella',
      save_btn_pick: 'Seleziona file',
      save_btn_dl: '↓ Scarica root.json',
      save_valid_ready: 'Pronto per PS Vita',
      save_vita_dest: 'Copia il file <code>root.json</code> scaricato in <code>ux0:data/FANTASIAN/FANTASIAN Neo Dimension/_data/root.json</code> su PS Vita tramite VitaShell.',
      saves_guide_kicker: 'COME FUNZIONA',
      saves_guide_title: 'Note per piattaforma',
      save_note_pc: '<strong>PC (Steam):</strong> Usa <code>root.json</code> direttamente da <code>Documents\\My Games\\FANTASIAN Neo Dimension\\Steam\\&lt;id&gt;\\_data\\</code>.',
      save_note_mac: '<strong>Mac:</strong> Estrae e decomprime i dati zlib da <code>SaveDataEntity.sqlite</code> (stessa logica di FantasianSGE).',
      save_note_switch: '<strong>Switch (JKSV):</strong> Supporta sia <code>root.json</code> che dump compressi zlib.',
      save_note_vita: '<strong>PS Vita:</strong> Avvia il gioco una volta e copia <code>root.json</code> in <code>ux0:data/FANTASIAN/FANTASIAN Neo Dimension/_data/</code>.',
      save_toast_ok: 'Salvataggio convertito e pronto per PS Vita!',
      save_toast_dl: 'root.json scaricato.',
      save_err_browser: 'Usa Chrome o Edge per decomprimere i file nel browser.',
      save_err_sqlite: 'Nessun salvataggio FANTASIAN trovato in questo file SQLite.',
      save_err_invalid: 'File non valido. Seleziona root.json, SaveDataEntity.sqlite o un dump Switch.',
      nav_gameplay: 'GAMEPLAY',
      nav_screenshots: 'SCREENSHOT',
      gp_title: 'GAMEPLAY SU VITA',
      gp_hint_off: 'PS Vita spenta. Fai clic sulla console per inserire la Game Card e avviare il gioco.',
      gp_hint_inserting: 'Inserimento Game Card FANTASIAN Neo Dimension (FNDV-00001)...',
      gp_hint_front: 'Touchscreen frontale: tocca i comandi e trascina sullo schermo OLED per curvare le abilità.',
      gp_hint_back: 'Touchpad posteriore: tocca la metà sinistra (L2) o destra (R2) per stato e scorciatoie.',
      gp_btn_front: 'TOUCHSCREEN FRONTALE',
      gp_btn_back: 'TOUCHPAD POSTERIORE (L2 / R2)',
      nav_releases: 'RELEASES',
      about_title: 'INFO SUL PORT',
      about_credit: "Realizzato da WOLFF'S ROOM",
      about_strip: 'Un backport nativo per PlayStation Vita del GDR con diorami di Mistwalker.',
      about_p1: '<strong>FANTASIAN Neo Dimension for PS Vita</strong> porta la versione PC (Steam) sulla console in modo nativo, senza streaming né emulazione. Portato da <strong>Unity 2022.3</strong> a <strong>Unity 2018.2.19f1</strong> con <strong>IL2CPP per PSP2</strong>.',
      about_p2: 'Stessa storia, battaglie, colonna sonora di Nobuo Uematsu, voci e menu, con diorami, shader e comandi adattati per PS Vita.',
      spec_engine_t: 'Engine e Build',
      spec_render_t: 'Rendering',
      spec_render_v: 'Shader GXM riscritti e texture SGX543',
      spec_media_t: 'Audio e Video',
      spec_media_v: 'Audio OGG Vorbis / HEVAG · 25 video H.264',
      spec_lang_t: 'Lingue',
      spec_lang_v: 'EN e JA originali + 5 traduzioni amatoriali',
      rel_kicker: 'RELEASE ATTUALE',
      rel_status: 'BETA',
      rel_n1: 'Risolto crash di memoria aprendo il menu in città.',
      rel_n2: 'Caricamento NPC in background e menu/UI più fluidi.',
      rel_n3: 'I dati (~6 GB) restano in <code>ux0:data/FANTASIAN/</code>; i salvataggi sono preservati.',
      rel_btn_gh: 'Releases ↗',
      rel_btn_build: 'Istruzioni ↓',
      sound_on: 'AUDIO ON',
      sound_off: 'AUDIO OFF',
      hero_strip: 'Genera localmente i file di gioco per PlayStation Vita dalla tua copia originale Steam.',
      hero_cta: 'APRI DATA BUILDER',
      hero_teaser: 'Guarda il Teaser ↗',
      scroll_hint: 'Scorri al menu ↓',
      visitors_online: 'attivi',
      visitors_total: 'totali',
      tab_install: 'INSTALLA',
      tab_steam: 'FILE STEAM',
      tab_options: 'LINGUE',
      tab_build: 'CREA DATI',
      tab_package: 'PACCHETTO',
      hint_install: 'Segui i passaggi per generare i file PS Vita dalla tua copia Steam.',
      hint_steam: 'Seleziona la cartella di installazione Steam per verificare i file originali.',
      hint_options: 'Scegli le traduzioni amatoriali opzionali da aggiungere al menu lingue.',
      hint_build: 'Converti bundle, diorami, audio e filmati localmente per PlayStation Vita.',
      hint_package: 'Il pacchetto è pronto per essere copiato in ux0:data/FANTASIAN/ con VitaShell.',
      inst_1_title: '1. Seleziona la cartella Steam',
      inst_1_desc: 'Indica la tua copia PC originale di FANTASIAN Neo Dimension. Tutto avviene localmente nel browser.',
      inst_2_title: '2. Scegli traduzioni opzionali e converti',
      inst_2_desc: 'Diorami (960×544), audio OGG Vorbis, video H.264 e bundle vengono convertiti automaticamente in dadosN.pak + dados.idx.',
      inst_3_title: '3. Copia su Vita e installa il VPK',
      inst_3_desc: 'Trasferisci la cartella in ux0:data/FANTASIAN/ via USB o FTP, installa il .vpk leggero e avvia dalla LiveArea.',
      btn_start_install: 'AVVIA INSTALLAZIONE',
      steam_waiting: 'IN ATTESA DI CARTELLA',
      steam_verified: '4 / 4 VERIFICATI',
      btn_select_steam: 'Seleziona cartella (Demo)',
      state_pending: 'In attesa',
      chk_exe: 'Eseguibile PC · Unity 2022.3.30f1',
      chk_bundles: 'Diorami, scenari, battaglie e font',
      chk_audio_title: 'Musica e Voci (FMOD)',
      chk_audio: 'Colonna sonora di Nobuo Uematsu · Voci EN / JP',
      chk_movies_title: 'Filmati (25 video)',
      chk_movies: 'Convertiti in H.264 nativo in Movie/',
      btn_back: '← Indietro',
      btn_next_langs: 'Continua alle Lingue →',
      langs_sub: 'Traduzioni amatoriali opzionali (Inglese e Giapponese originali sempre inclusi)',
      tag_included: 'INCLUSO',
      tag_optional: 'OPZIONALE',
      auto_media_note: 'Gli adattamenti per PS Vita (compressione diorami 960×544 per SGX543, audio OGG Vorbis e filmati H.264) vengono sempre applicati automaticamente.',
      btn_next_build: 'Continua a Crea Dati →',
      build_ready: 'Pronto a generare i dati PS Vita',
      meter_total: 'TOTALE',
      meter_stage: 'FASE',
      log_title: 'Log di conversione (anteprima)',
      btn_run_sim: '▶ Avvia simulazione',
      btn_view_pkg: 'Vedi Pacchetto →',
      tag_ready: 'PRONTO',
      pkg_sub: 'Pacchetto pronto per VitaShell (USB / FTP)',
      btn_download_pkg: 'Scarica Pacchetto (Demo)',
      tree_idx: '· Indice dei bundle convertiti',
      tree_pak: '· Diorami, mappe, battaglie e audio',
      tree_movie: '· 25 filmati H.264 nativi',
      tree_langs: '· Traduzioni selezionate',
      btn_restart: '↺ Torna all\'inizio',
      btn_vpk: 'Scarica VPK su GitHub ↗',
      meta_target: 'Destinazione',
      glyph_nav: 'Naviga',
      glyph_sel: 'Seleziona',
      glyph_tab: 'Cambia fase',
      show_desc: 'Catture di sviluppo a 960 × 544. Port nativo Unity 2018.2 (PSP2), senza streaming né emulazione.',
      footer_note: '<strong>FANTASIAN Neo Dimension for PS Vita</strong><br />Port non ufficiale di <strong>Wolff\'s Room</strong>. Richiede la copia originale PC (Steam).',
      footer_disc_1: 'Questo è un progetto amatoriale non ufficiale e senza scopo di lucro, non affiliato a Square Enix, Mistwalker, Valve o Sony Interactive Entertainment. Non vengono distribuiti file commerciali del gioco; è richiesta una copia legittima di FANTASIAN Neo Dimension su Steam.',
      footer_disc_2: '© SQUARE ENIX, FANTASIAN Neo Dimension. Tutti i diritti riservati.',
      footer_disc_3: 'PlayStation è un marchio registrato di Sony Interactive Entertainment LLC.',
      toast_audio_on: 'Musica e suoni interfaccia attivati.',
      toast_audio_off: 'Audio disattivato.',
      toast_steam_ok: 'File Steam verificati (demo).',
    },
    ru: {
      nav_about: 'О ПОРТЕ',
      nav_builder: 'СБОРЩИК',
      nav_saves: 'ПЕРЕНОС СЕЙВА',
      saves_title: 'ПЕРЕНОС ПРОГРЕССА',
      saves_lead: 'Перенесите сохранение <strong>FANTASIAN Neo Dimension</strong> с <strong>PC (Steam)</strong>, <strong>Mac (Apple Arcade)</strong> или <strong>Nintendo Switch</strong> на PS Vita прямо в браузере.',
      save_hint_pc: 'Windows: Documents\\My Games\\FANTASIAN Neo Dimension\\Steam\\<SteamID>\\_data\\root.json',
      save_hint_mac: 'Mac: ~/Library/Containers/com.mistwalkercorp.fantasian/Data/Library/Application Support/FANTASIAN/SaveDataEntity.sqlite',
      save_hint_switch: 'Switch (JKSV / Checkpoint): выберите экспортированный root.json или zlib-файл.',
      save_drop_title: 'Перетащите файл сохранения сюда',
      save_drop_sub: 'Поддерживаются root.json (PC / Switch), SaveDataEntity.sqlite (Mac) и zlib-дампы Switch.',
      save_btn_folder: 'Выбрать папку',
      save_btn_pick: 'Выбрать файл',
      save_btn_dl: '↓ Скачать root.json',
      save_valid_ready: 'Готово для PS Vita',
      save_vita_dest: 'Скопируйте <code>root.json</code> в <code>ux0:data/FANTASIAN/FANTASIAN Neo Dimension/_data/root.json</code> через VitaShell.',
      saves_guide_kicker: 'КАК ЭТО РАБОТАЕТ',
      saves_guide_title: 'Платформы',
      save_note_pc: '<strong>PC (Steam):</strong> Использует <code>root.json</code> напрямую из <code>Documents\\My Games\\FANTASIAN Neo Dimension\\Steam\\&lt;id&gt;\\_data\\</code>.',
      save_note_mac: '<strong>Mac:</strong> Извлекает и распаковывает zlib-данные из <code>SaveDataEntity.sqlite</code> (как в FantasianSGE).',
      save_note_switch: '<strong>Switch (JKSV):</strong> Поддерживает обычный <code>root.json</code> и сжатые zlib-дампы.',
      save_note_vita: '<strong>PS Vita:</strong> Запустите игру один раз, затем поместите <code>root.json</code> в <code>ux0:data/FANTASIAN/FANTASIAN Neo Dimension/_data/</code>.',
      save_toast_ok: 'Сохранение готово для PS Vita!',
      save_toast_dl: 'root.json скачан.',
      save_err_browser: 'Используйте Chrome или Edge для распаковки в браузере.',
      save_err_sqlite: 'Сохранение FANTASIAN не найдено в этом файле SQLite.',
      save_err_invalid: 'Неверный файл. Выберите root.json, SaveDataEntity.sqlite или дамп Switch.',
      nav_gameplay: 'ГЕЙМПЛЕЙ',
      nav_screenshots: 'СКРИНШОТЫ',
      gp_title: 'ГЕЙМПЛЕЙ НА VITA',
      gp_hint_off: 'PS Vita выключена. Нажмите на консоль, чтобы вставить картридж и включить игру.',
      gp_hint_inserting: 'Установка картриджа FANTASIAN Neo Dimension (FNDV-00001)...',
      gp_hint_front: 'Передний экран: нажимайте команды и проводите пальцем для искривления траектории атак.',
      gp_hint_back: 'Задняя сенсорная панель: левая (L2) и правая (R2) половины для статуса и действий.',
      gp_btn_front: 'ПЕРЕДНИЙ ЭКРАН',
      gp_btn_back: 'ЗАДНЯЯ ПАНЕЛЬ (L2 / R2)',
      nav_releases: 'РЕЛИЗЫ',
      about_title: 'О ПОРТЕ',
      about_credit: "Сделано WOLFF'S ROOM",
      about_strip: 'Нативный бэкпорт RPG с диорамами от Mistwalker для PlayStation Vita.',
      about_p1: '<strong>FANTASIAN Neo Dimension for PS Vita</strong> переносит ПК-версию (Steam) на портативную консоль нативно, без стриминга и эмуляции. Перенесено с <strong>Unity 2022.3</strong> на <strong>Unity 2018.2.19f1</strong> (<strong>IL2CPP PSP2</strong>).',
      about_p2: 'Тот же сюжет, бои, музыка Нобуо Уэмацу, озвучка и меню, с адаптацией диорам, шейдеров, памяти и управления под PS Vita.',
      spec_engine_t: 'Движок и сборка',
      spec_render_t: 'Рендеринг',
      spec_render_v: 'Переписанные GXM-шейдеры и текстуры SGX543',
      spec_media_t: 'Аудио и видео',
      spec_media_v: 'OGG Vorbis / HEVAG · 25 роликов H.264',
      spec_lang_t: 'Языки',
      spec_lang_v: 'EN и JA + 5 фанатских переводов',
      rel_kicker: 'ТЕКУЩИЙ РЕЛИЗ',
      rel_status: 'БЕТА',
      rel_n1: 'Исправлен вылет по памяти при открытии меню в городе.',
      rel_n2: 'Фоновая загрузка NPC в городах и ускорение интерфейса.',
      rel_n3: 'Данные (~6 ГБ) в <code>ux0:data/FANTASIAN/</code>; сохранения не затрагиваются.',
      rel_btn_gh: 'Релизы ↗',
      rel_btn_build: 'Инструкция ↓',
      sound_on: 'ЗВУК ВКЛ',
      sound_off: 'ЗВУК ВЫКЛ',
      hero_strip: 'Соберите файлы данных для PlayStation Vita локально из вашей лицензионной копии Steam.',
      hero_cta: 'ОТКРЫТЬ СБОРЩИК',
      hero_teaser: 'Смотреть тизер ↗',
      scroll_hint: 'Перейти к меню ↓',
      visitors_online: 'онлайн',
      visitors_total: 'всего',
      tab_install: 'УСТАНОВКА',
      tab_steam: 'ФАЙЛЫ STEAM',
      tab_options: 'ЯЗЫКИ',
      tab_build: 'СБОРКА',
      tab_package: 'ПАКЕТ',
      hint_install: 'Ознакомьтесь с шагами и нажмите «Начать установку», чтобы собрать данные для PS Vita.',
      hint_steam: 'Выберите папку установки Steam для проверки оригинальных файлов игры.',
      hint_options: 'Выберите дополнительные фанатские переводы для меню языков в игре.',
      hint_build: 'Локальная конвертация бандлов, диорам, звука и видео для PlayStation Vita.',
      hint_package: 'Пакет готов к копированию в ux0:data/FANTASIAN/ через VitaShell.',
      inst_1_title: '1. Выберите папку Steam',
      inst_1_desc: 'Укажите путь к вашей копии FANTASIAN Neo Dimension для ПК. Все операции выполняются локально в браузере.',
      inst_2_title: '2. Выберите переводы и соберите данные',
      inst_2_desc: 'Диорамы (960×544), звук OGG Vorbis, видео H.264 и бандлы автоматически конвертируются в dadosN.pak + dados.idx.',
      inst_3_title: '3. Скопируйте на Vita и установите VPK',
      inst_3_desc: 'Перенесите папку в ux0:data/FANTASIAN/ по USB или FTP, установите лёгкий .vpk и запустите игру из LiveArea.',
      btn_start_install: 'НАЧАТЬ УСТАНОВКУ',
      steam_waiting: 'ОЖИДАНИЕ ПАПКИ',
      steam_verified: '4 / 4 ПРОВЕРЕНО',
      btn_select_steam: 'Выбрать папку (Демо)',
      state_pending: 'Ожидание',
      chk_exe: 'Исполняемый файл ПК · Unity 2022.3.30f1',
      chk_bundles: 'Диорамы, локации, бои и шрифты',
      chk_audio_title: 'Музыка и озвучка (FMOD)',
      chk_audio: 'Саундтрек Нобуо Уэмацу · Голоса EN / JP',
      chk_movies_title: 'Видеоролики (25 файлов)',
      chk_movies: 'Конвертация в нативный H.264 в Movie/',
      btn_back: '← Назад',
      btn_next_langs: 'Перейти к языкам →',
      langs_sub: 'Дополнительные фанатские переводы (английский и японский включены всегда)',
      tag_included: 'ВКЛЮЧЁН',
      tag_optional: 'ОПЦИОНАЛЬНО',
      auto_media_note: 'Адаптации для PS Vita (сжатие диорам 960×544 для SGX543, потоковое аудио OGG Vorbis и ролики H.264) всегда применяются автоматически.',
      btn_next_build: 'Перейти к сборке →',
      build_ready: 'Готово к сборке данных PS Vita',
      meter_total: 'ВСЕГО',
      meter_stage: 'ЭТАП',
      log_title: 'Журнал конвертации (превью)',
      btn_run_sim: '▶ Запустить симуляцию',
      btn_view_pkg: 'Открыть пакет →',
      tag_ready: 'ГОТОВО',
      pkg_sub: 'Пакет готов для VitaShell (USB / FTP)',
      btn_download_pkg: 'Скачать пакет (Демо)',
      tree_idx: '· Индекс конвертированных бандлов',
      tree_pak: '· Диорамы, карты, бои и звук',
      tree_movie: '· 25 нативных роликов H.264',
      tree_langs: '· Выбранные переводы',
      btn_restart: '↺ В начало',
      btn_vpk: 'Скачать VPK на GitHub ↗',
      meta_target: 'Цель',
      glyph_nav: 'Навигация',
      glyph_sel: 'Выбор',
      glyph_tab: 'Сменить шаг',
      show_desc: 'Скриншоты разработки в 960 × 544. Нативный порт на Unity 2018.2 (PSP2), без стриминга и эмуляции.',
      footer_note: '<strong>FANTASIAN Neo Dimension for PS Vita</strong><br />Неофициальный фанатский порт от <strong>Wolff\'s Room</strong>. Требуется копия игры в Steam.',
      footer_disc_1: 'Это неофициальный некоммерческий фанатский проект, не связанный со Square Enix, Mistwalker, Valve или Sony Interactive Entertainment. Коммерческие файлы игры не распространяются; требуется лицензионная копия FANTASIAN Neo Dimension в Steam.',
      footer_disc_2: '© SQUARE ENIX, FANTASIAN Neo Dimension. Все права защищены.',
      footer_disc_3: 'PlayStation является товарным знаком Sony Interactive Entertainment LLC.',
      toast_audio_on: 'Музыка и звуки интерфейса включены.',
      toast_audio_off: 'Звук отключён.',
      toast_steam_ok: 'Файлы Steam проверены (демо).',
    },
  };

  let currentLang = 'en';
  let activeTab = 'install';
  let dioramaIdx = 0;
  let dioramaCycleTimer = null;

  function t(key) {
    return (I18N[currentLang] && I18N[currentLang][key]) || I18N.en[key] || key;
  }

  function applyLanguage(lang) {
    currentLang = I18N[lang] ? lang : 'en';
    document.documentElement.lang = currentLang;

    document.querySelectorAll('[data-i18n]').forEach((el) => {
      const key = el.dataset.i18n;
      const val = t(key);
      if (
        key === 'footer_note' ||
        key === 'about_p1' ||
        key === 'rel_n3' ||
        key === 'saves_lead' ||
        key === 'save_vita_dest' ||
        key === 'save_note_pc' ||
        key === 'save_note_mac' ||
        key === 'save_note_switch' ||
        key === 'save_note_vita'
      ) {
        el.innerHTML = val;
      } else {
        el.textContent = val;
      }
    });

    // Atualiza título, marca d'água e dica da aba ativa
    updateHeaderAndHint();
    updateAudioButton();
    window.dispatchEvent(new Event('fnd:lang'));
  }

  const langDropdown = document.getElementById('langDropdown');
  const langTrigger = document.getElementById('langTrigger');
  const langTriggerCode = document.getElementById('langTriggerCode');
  const langOptions = document.querySelectorAll('.lang-option[data-lang]');

  function closeLangMenu() {
    langDropdown?.classList.remove('is-open');
    langTrigger?.setAttribute('aria-expanded', 'false');
  }

  langTrigger?.addEventListener('click', (e) => {
    e.stopPropagation();
    const isOpen = langDropdown.classList.toggle('is-open');
    langTrigger.setAttribute('aria-expanded', String(isOpen));
    playHover();
  });

  langOptions.forEach((opt) => {
    opt.addEventListener('mouseenter', playHover);
    opt.addEventListener('click', () => {
      const lang = opt.dataset.lang;
      applyLanguage(lang);
      if (langTriggerCode) {
        langTriggerCode.textContent = lang.toUpperCase();
      }
      langOptions.forEach((o) => {
        const active = o.dataset.lang === lang;
        o.classList.toggle('is-active', active);
        o.setAttribute('aria-selected', String(active));
      });
      closeLangMenu();
      playPageTurn();
    });
  });

  document.addEventListener('click', (e) => {
    if (langDropdown && !langDropdown.contains(e.target)) {
      closeLangMenu();
    }
  });

  // =========================================================
  // 1. AUDIO ENGINE (Main Theme BGM + JRPG UI SFX)
  // =========================================================
  const bgmAudio = document.getElementById('bgmAudio');
  const audioToggle = document.getElementById('audioToggle');
  const audioToggleLabel = document.getElementById('audioToggleLabel');

  let audioEnabled = false;
  let audioCtx = null;
  let lastHoverAt = 0;

  function ensureAudioCtx() {
    if (!audioCtx) {
      const Ctx = window.AudioContext || window.webkitAudioContext;
      if (Ctx) audioCtx = new Ctx();
    }
    if (audioCtx && audioCtx.state === 'suspended') {
      audioCtx.resume().catch(() => {});
    }
    return audioCtx;
  }

  function updateAudioButton() {
    if (!audioToggle) return;
    audioToggle.setAttribute('aria-pressed', String(audioEnabled));
    if (audioToggleLabel) {
      audioToggleLabel.textContent = audioEnabled ? t('sound_on') : t('sound_off');
    }
  }

  function enableAudio(silentToast = false) {
    audioEnabled = true;
    ensureAudioCtx();
    if (bgmAudio) {
      bgmAudio.volume = 0.34;
      bgmAudio.play().catch(() => {});
    }
    updateAudioButton();
    if (!silentToast) showToast(t('toast_audio_on'));
  }

  function disableAudio() {
    audioEnabled = false;
    if (bgmAudio) bgmAudio.pause();
    updateAudioButton();
    showToast(t('toast_audio_off'));
  }

  audioToggle?.addEventListener('click', (e) => {
    e.stopPropagation();
    if (audioEnabled) {
      disableAudio();
    } else {
      enableAudio(false);
      playConfirm();
    }
  });

  let userTouched = false;
  function unlockOnFirstGesture(e) {
    if (userTouched) return;
    if (e.target && e.target.closest && e.target.closest('#audioToggle')) {
      userTouched = true;
      return;
    }
    userTouched = true;
    enableAudio(true);
    document.removeEventListener('pointerdown', unlockOnFirstGesture);
  }
  document.addEventListener('pointerdown', unlockOnFirstGesture, { passive: true });

  function playHover() {
    if (!audioEnabled) return;
    const nowMs = performance.now();
    if (nowMs - lastHoverAt < 65) return;
    lastHoverAt = nowMs;

    const ctx = ensureAudioCtx();
    if (!ctx) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'triangle';
    osc.frequency.setValueAtTime(640, now);
    osc.frequency.exponentialRampToValueAtTime(860, now + 0.035);

    gain.gain.setValueAtTime(0.0001, now);
    gain.gain.linearRampToValueAtTime(0.045, now + 0.006);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.045);

    osc.connect(gain).connect(ctx.destination);
    osc.start(now);
    osc.stop(now + 0.05);
  }

  function playConfirm() {
    if (!audioEnabled) return;
    const ctx = ensureAudioCtx();
    if (!ctx) return;
    const now = ctx.currentTime;

    [784, 1174.66].forEach((freq, idx) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(freq, now + idx * 0.045);

      gain.gain.setValueAtTime(0.0001, now + idx * 0.045);
      gain.gain.linearRampToValueAtTime(0.075, now + idx * 0.045 + 0.01);
      gain.gain.exponentialRampToValueAtTime(0.0001, now + idx * 0.045 + 0.2);

      osc.connect(gain).connect(ctx.destination);
      osc.start(now + idx * 0.045);
      osc.stop(now + idx * 0.045 + 0.22);
    });
  }

  function playPageTurn() {
    if (!audioEnabled) return;
    const ctx = ensureAudioCtx();
    if (!ctx) return;
    const now = ctx.currentTime;

    const bufferSize = Math.floor(ctx.sampleRate * 0.07);
    const buffer = ctx.createBuffer(1, bufferSize, ctx.sampleRate);
    const data = buffer.getChannelData(0);
    for (let i = 0; i < bufferSize; i += 1) {
      data[i] = (Math.random() * 2 - 1) * (1 - i / bufferSize);
    }

    const noise = ctx.createBufferSource();
    noise.buffer = buffer;

    const filter = ctx.createBiquadFilter();
    filter.type = 'bandpass';
    filter.frequency.setValueAtTime(1600, now);
    filter.Q.setValueAtTime(1.4, now);

    const nGain = ctx.createGain();
    nGain.gain.setValueAtTime(0.06, now);
    nGain.gain.exponentialRampToValueAtTime(0.001, now + 0.07);

    noise.connect(filter).connect(nGain).connect(ctx.destination);
    noise.start(now);

    const osc = ctx.createOscillator();
    const oGain = ctx.createGain();
    osc.type = 'sine';
    osc.frequency.setValueAtTime(523.25, now);
    osc.frequency.exponentialRampToValueAtTime(659.25, now + 0.09);
    oGain.gain.setValueAtTime(0.045, now);
    oGain.gain.exponentialRampToValueAtTime(0.0001, now + 0.12);
    osc.connect(oGain).connect(ctx.destination);
    osc.start(now);
    osc.stop(now + 0.13);
  }

  function playToggle(isOn) {
    if (!audioEnabled) return;
    const ctx = ensureAudioCtx();
    if (!ctx) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'sine';
    osc.frequency.setValueAtTime(isOn ? 620 : 480, now);
    osc.frequency.exponentialRampToValueAtTime(isOn ? 880 : 340, now + 0.07);
    gain.gain.setValueAtTime(0.06, now);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.09);
    osc.connect(gain).connect(ctx.destination);
    osc.start(now);
    osc.stop(now + 0.1);
  }

  function playComplete() {
    if (!audioEnabled) return;
    const ctx = ensureAudioCtx();
    if (!ctx) return;
    const now = ctx.currentTime;
    [523.25, 659.25, 783.99, 1046.5].forEach((freq, i) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'triangle';
      const start = now + i * 0.075;
      osc.frequency.setValueAtTime(freq, start);
      gain.gain.setValueAtTime(0.0001, start);
      gain.gain.linearRampToValueAtTime(0.07, start + 0.015);
      gain.gain.exponentialRampToValueAtTime(0.0001, start + 0.34);
      osc.connect(gain).connect(ctx.destination);
      osc.start(start);
      osc.stop(start + 0.36);
    });
  }

  document.querySelectorAll('.camp-btn, .diamond-slot, .game-pill-btn, .mini-pill-btn, .shoulder-btn, .d-dot, .shot-frame').forEach((el) => {
    el.addEventListener('mouseenter', playHover);
  });

  // =========================================================
  // 2. AMBIENT DUST PARTICLES OVER 3D WEBGL DIORAMA
  // (A câmera 3D e as transições entre câmeras ficam em diorama3d.js)
  // =========================================================
  const particleCanvas = document.getElementById('dioramaParticles');
  if (particleCanvas) {
    const pCtx = particleCanvas.getContext('2d');
    let w = 0;
    let h = 0;
    const motes = [];

    function resizeCanvas() {
      w = particleCanvas.width = particleCanvas.offsetWidth || window.innerWidth;
      h = particleCanvas.height = particleCanvas.offsetHeight || window.innerHeight;
    }

    function initMotes() {
      motes.length = 0;
      for (let i = 0; i < 36; i += 1) {
        motes.push({
          x: Math.random() * w,
          y: Math.random() * h,
          r: 1 + Math.random() * 2.0,
          vx: 0.14 + Math.random() * 0.24,
          vy: -0.16 - Math.random() * 0.2,
          alpha: 0.16 + Math.random() * 0.36,
          phase: Math.random() * Math.PI * 2,
        });
      }
    }

    resizeCanvas();
    initMotes();
    window.addEventListener('resize', resizeCanvas);

    function drawMotes(ts) {
      pCtx.clearRect(0, 0, w, h);
      for (let i = 0; i < motes.length; i += 1) {
        const m = motes[i];
        m.x += m.vx + Math.sin(ts * 0.0008 + m.phase) * 0.16;
        m.y += m.vy;
        if (m.x > w + 10) m.x = -10;
        if (m.y < -10) {
          m.y = h + 10;
          m.x = Math.random() * w;
        }
        const flicker = 0.65 + 0.35 * Math.sin(ts * 0.002 + m.phase);
        pCtx.beginPath();
        pCtx.arc(m.x, m.y, m.r, 0, Math.PI * 2);
        pCtx.fillStyle = `rgba(255, 236, 198, ${(m.alpha * flicker).toFixed(3)})`;
        pCtx.fill();
      }
      requestAnimationFrame(drawMotes);
    }
    requestAnimationFrame(drawMotes);
  }

  document.querySelectorAll('.d-dot[data-diorama-idx]').forEach((dot) => {
    dot.addEventListener('click', () => playPageTurn());
  });

  // =========================================================
  // 3. TAB NAVIGATION (01 INSTALL -> 05 PACKAGE)
  // =========================================================
  const headerTitle = document.getElementById('headerTitle');
  const headerWatermark = document.getElementById('headerWatermark');
  const stageHint = document.getElementById('stageHint');
  const campBtns = document.querySelectorAll('.camp-btn[data-tab]');
  const diamonds = document.querySelectorAll('.diamond-slot[data-tab]');
  const panels = document.querySelectorAll('.tab-panel[data-panel]');

  function updateHeaderAndHint() {
    const title = t(`tab_${activeTab}`);
    headerTitle.textContent = title;
    headerWatermark.textContent = title;
    stageHint.textContent = t(`hint_${activeTab}`);
  }

  function triggerSwapAnim(el) {
    if (!el) return;
    el.classList.remove('is-swapping');
    void el.offsetWidth;
    el.classList.add('is-swapping');
  }

  function setTab(tabId, silent = false) {
    if (!TAB_ORDER.includes(tabId)) return;
    const prevIdx = TAB_ORDER.indexOf(activeTab);
    const nextIdx = TAB_ORDER.indexOf(tabId);
    const goingForward = nextIdx >= prevIdx;

    if (!silent && tabId !== activeTab) playPageTurn();
    activeTab = tabId;

    updateHeaderAndHint();
    triggerSwapAnim(headerTitle);
    triggerSwapAnim(headerWatermark);
    triggerSwapAnim(stageHint);

    campBtns.forEach((btn) => {
      const on = btn.dataset.tab === tabId;
      btn.classList.toggle('is-active', on);
      btn.setAttribute('aria-selected', String(on));
    });

    diamonds.forEach((d) => {
      d.classList.toggle('is-active', d.dataset.tab === tabId);
    });

    panels.forEach((p) => {
      const on = p.dataset.panel === tabId;
      p.classList.remove('enter-from-right', 'enter-from-left');
      p.classList.toggle('is-active', on);
      if (on) {
        void p.offsetWidth;
        p.classList.add(goingForward ? 'enter-from-right' : 'enter-from-left');
      }
    });
  }

  campBtns.forEach((btn) => btn.addEventListener('click', () => setTab(btn.dataset.tab)));
  diamonds.forEach((d) => d.addEventListener('click', () => setTab(d.dataset.tab)));
  document.querySelectorAll('[data-goto-tab]').forEach((el) => {
    el.addEventListener('click', () => {
      if (el.id === 'btnStartInstall') playConfirm();
      setTab(el.dataset.gotoTab, el.id === 'btnStartInstall');
    });
  });

  document.getElementById('btnPrevTab')?.addEventListener('click', () => {
    const idx = (TAB_ORDER.indexOf(activeTab) - 1 + TAB_ORDER.length) % TAB_ORDER.length;
    setTab(TAB_ORDER[idx]);
  });

  document.getElementById('btnNextTab')?.addEventListener('click', () => {
    const idx = (TAB_ORDER.indexOf(activeTab) + 1) % TAB_ORDER.length;
    setTab(TAB_ORDER[idx]);
  });

  // 5. Optional fan translations selection
  document.querySelectorAll('.lang-list .equip-card.compact').forEach((card) => {
    const input = card.querySelector('input');
    const top = card.querySelector('.equip-top');
    const tag = card.querySelector('.equip-tag');
    if (!input) return;

    card.addEventListener('click', () => {
      setTimeout(() => {
        const checked = input.checked;
        playToggle(checked);
        card.classList.toggle('is-focused', checked);
        if (top) {
          top.classList.toggle('tone-teal', checked);
          top.classList.toggle('tone-plum', !checked);
        }
        if (tag) {
          tag.dataset.i18n = checked ? 'tag_included' : 'tag_optional';
          tag.textContent = checked ? t('tag_included') : t('tag_optional');
        }

        if (checked && !card.querySelector('.corner')) {
          ['tl', 'tr', 'bl', 'br'].forEach((pos) => {
            const c = document.createElement('span');
            c.className = `corner ${pos}`;
            card.appendChild(c);
          });
        }
      }, 0);
    });
  });

  // 7. Lightbox (o modelo 3D real do PS Vita fica em vita3d.js)
  const lightbox = document.getElementById('lightbox');
  const lightboxImg = document.getElementById('lightboxImg');
  const lightboxCaption = document.getElementById('lightboxCaption');

  function closeLightbox() {
    lightbox?.classList.remove('is-open');
    lightbox?.setAttribute('aria-hidden', 'true');
  }

  document.querySelectorAll('.shot-frame').forEach((card) => {
    card.addEventListener('click', () => {
      playConfirm();
      lightboxImg.src = card.dataset.lightbox;
      lightboxCaption.textContent = card.dataset.caption;
      lightbox.classList.add('is-open');
      lightbox.setAttribute('aria-hidden', 'false');
    });
  });

  document.getElementById('lightboxClose')?.addEventListener('click', closeLightbox);
  lightbox?.addEventListener('click', (e) => {
    if (e.target === lightbox) closeLightbox();
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      closeLightbox();
      closeLangMenu();
    }
  });

  // 8. Toast
  const toastEl = document.getElementById('toast');
  let toastTimer = null;
  function showToast(msg) {
    if (!toastEl) return;
    toastEl.textContent = msg;
    toastEl.classList.add('is-visible');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toastEl.classList.remove('is-visible'), 2500);
  }

  // O conversor (patcher.js) usa estas funcoes
  window.FND = { I18N, t, applyLanguage, setTab, showToast, playConfirm, playToggle, playComplete };

  // 9. Scroll Assembly / Disassembly (monta ao entrar, desmonta ao sair)
  function setupScrollAssembly() {
    const groups = [
      { sel: '.game-header-wrap', cls: 'from-ribbon', step: 0 },
      { sel: '.about-section .stage-hint, .paper-shell .stage-hint, .showcase-strip', cls: 'from-strip', step: 0 },
      { sel: '.about-lead, .about-body', cls: '', step: 70 },
      { sel: '.about-specs .status-card', cls: '', step: 75 },
      { sel: '.vertical-dots', cls: 'from-dots', step: 0 },
      { sel: '.release-box', cls: 'from-right', step: 0 },
      { sel: '.menu-stage', cls: 'from-left', step: 0 },
      { sel: '.camp-menu-box', cls: 'from-right', step: 0 },
      { sel: '.camp-menu-list .camp-btn', cls: 'from-right', step: 55 },
      { sel: '.vita-prompt-pill', cls: '', step: 0 },
      { sel: '.vita-reveal-wrap', cls: 'from-vita', step: 0 },
      { sel: '.shot-frame', cls: '', step: 65 },
    ];

    const targets = [];
    groups.forEach(({ sel, cls, step }) => {
      document.querySelectorAll(sel).forEach((el, idx) => {
        el.classList.add('reveal-item');
        if (cls) el.classList.add(cls);
        if (step > 0) el.style.setProperty('--reveal-delay', `${idx * step}ms`);
        targets.push(el);
      });
    });

    if (!('IntersectionObserver' in window)) {
      targets.forEach((el) => el.classList.add('is-in-view'));
      return;
    }

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add('is-in-view');
          } else {
            // Desmonta suavemente ao sair da tela para remontar no próximo scroll
            entry.target.classList.remove('is-in-view');
          }
        });
      },
      {
        threshold: 0.04,
        rootMargin: '0px 0px -2% 0px',
      }
    );

    targets.forEach((el) => observer.observe(el));
  }

  // 10. Visitor stats (active in 5-min rolling window + total visits)
  function initVisitorStats() {
    const elOnline = document.getElementById('visitorsOnline');
    const elTotal = document.getElementById('visitorsTotal');
    if (!elOnline || !elTotal) return;

    const NS = 'wolffsroom-fantasiannd-vita';
    const BASE = 'https://abacus.jasoncameron.dev';
    const fmt = (n) => Number(n).toLocaleString();

    async function fetchCount(mode, key) {
      const res = await fetch(`${BASE}/${mode}/${NS}/${key}`, { cache: 'no-store' });
      if (!res.ok) throw new Error('counter');
      const data = await res.json();
      return typeof data.value === 'number' ? data.value : 0;
    }

    async function updateTotal() {
      try {
        let counted = false;
        try { counted = sessionStorage.getItem('fnd_visit_counted') === '1'; } catch {}
        const val = await fetchCount(counted ? 'get' : 'hit', 'visits');
        if (!counted) {
          try { sessionStorage.setItem('fnd_visit_counted', '1'); } catch {}
        }
        elTotal.textContent = fmt(Math.max(1, val));
      } catch {
        // mantem fallback silencioso
      }
    }

    async function updateActive() {
      if (document.visibilityState === 'hidden') return;
      try {
        const bucket = String(Math.floor(Date.now() / 300000));
        let lastBucket = '';
        try { lastBucket = sessionStorage.getItem('fnd_active_bucket') || ''; } catch {}
        const mode = lastBucket === bucket ? 'get' : 'hit';
        const val = await fetchCount(mode, `active-${bucket}`);
        if (mode === 'hit') {
          try { sessionStorage.setItem('fnd_active_bucket', bucket); } catch {}
        }
        elOnline.textContent = fmt(Math.max(1, val));
      } catch {
        elOnline.textContent = '1';
      }
    }

    updateTotal();
    updateActive();
    setInterval(updateActive, 60000);
    document.addEventListener('visibilitychange', () => {
      if (document.visibilityState === 'visible') updateActive();
    });
  }

  setupScrollAssembly();
  initVisitorStats();

  // Init default language (English)
  applyLanguage('en');
})();
