// Conversor e inspetor de progresso (PC Steam, Mac Apple Arcade SQLite, Nintendo Switch GameData0..30) -> PS Vita (root.json)
// Roda 100% no navegador: aceita pasta inteira ou arquivos, verifica integridade AES-128-CBC e exibe tempo de jogo, G, grupo, mapa e data.
(() => {
  const S = window.FND;
  if (!S) return;
  const { t, showToast, playConfirm, playPageTurn, playComplete } = S;

  const $ = (id) => document.getElementById(id);
  const section = $('saves');
  if (!section) return;

  const platformBtns = section.querySelectorAll('.save-plat-btn[data-plat]');
  const pathHintEl = $('savePathHint');
  const dropZone = $('saveDropZone');
  const folderInput = $('saveFolderInput');
  const fileInput = $('saveFileInput');
  const btnPickFolder = $('btnPickSaveFolder');
  const btnPick = $('btnPickSave');
  const resultBox = $('saveResultBox');
  const resultTitle = $('saveResultTitle');
  const resultMeta = $('saveResultMeta');
  const svFormat = $('svFormat');
  const svCrypto = $('svCrypto');
  const svReady = $('svReady');
  const slotListEl = $('saveSlotList');
  const btnDownload = $('btnDownloadSave');

  let activePlat = 'pc';
  let readyJsonText = null;
  let readyFileName = 'root.json';

  const CHAR_NAMES = {
    PC001: 'Leo',
    PC002: 'Kina',
    PC003: 'Cheryl',
    PC004: 'Zinikr',
    PC005: 'Prickle',
    PC006: 'Clicker',
    PC007: 'Ez',
    PC008: 'Valrika',
    PC009: 'Tan',
  };

  function prettyMapName(id) {
    if (!id) return '';
    return String(id)
      .replace(/_/g, ' ')
      .replace(/([a-z])([A-Z])/g, '$1 $2')
      .trim();
  }

  const PLAT_HINTS = {
    pc: 'save_hint_pc',
    mac: 'save_hint_mac',
    switch: 'save_hint_switch',
  };

  function updatePlatHint() {
    if (!pathHintEl) return;
    const key = PLAT_HINTS[activePlat] || 'save_hint_pc';
    pathHintEl.dataset.i18n = key;
    pathHintEl.textContent = t(key);
  }

  platformBtns.forEach((btn) => {
    btn.addEventListener('click', () => {
      activePlat = btn.dataset.plat;
      platformBtns.forEach((b) => {
        const on = b.dataset.plat === activePlat;
        b.classList.toggle('is-active', on);
        b.setAttribute('aria-pressed', String(on));
      });
      updatePlatHint();
      playPageTurn?.();
    });
  });

  // ---- Zlib decompression via native browser DecompressionStream('deflate') ----
  async function inflateZlib(u8) {
    if (typeof DecompressionStream === 'undefined') {
      throw new Error(t('save_err_browser'));
    }
    const ds = new DecompressionStream('deflate');
    const writer = ds.writable.getWriter();
    writer.write(u8).catch(() => {});
    writer.close().catch(() => {});
    const reader = ds.readable.getReader();
    const chunks = [];
    let total = 0;
    for (;;) {
      const { value, done } = await reader.read();
      if (done) break;
      chunks.push(value);
      total += value.byteLength;
    }
    const out = new Uint8Array(total);
    let off = 0;
    for (const c of chunks) {
      out.set(c, off);
      off += c.byteLength;
    }
    return out;
  }

  // ---- Parse Nintendo Switch GameDataN binary (4-byte BE uint32 length + UTF-8 JSON + zero padding) ----
  function tryParseSwitchGameData(bytes) {
    if (bytes.length < 16) return null;
    const dv = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
    const len = dv.getUint32(0, false);
    if (len < 10 || 4 + len > bytes.length) return null;
    if (bytes[4] !== 0x7b) return null;
    try {
      const txt = new TextDecoder('utf-8').decode(bytes.subarray(4, 4 + len));
      const outer = JSON.parse(txt);
      if (!outer || !Array.isArray(outer.keys) || !Array.isArray(outer.values)) return null;
      const map = {};
      for (let i = 0; i < outer.keys.length; i += 1) map[outer.keys[i]] = outer.values[i];
      if (typeof map.dataString !== 'string') return { isSystemData: true };
      const rec = JSON.parse(map.dataString);
      if (rec && rec.path && typeof rec.encryptedString === 'string') {
        return {
          record: {
            path: rec.path,
            dataString: rec.dataString || '',
            encryptedString: rec.encryptedString,
          },
          utc: Number(map.utc || 0),
        };
      }
    } catch {
      return null;
    }
    return null;
  }

  // ---- Scan SQLite binary (SaveDataEntity.sqlite) for zlib-compressed FANTASIAN save payload ----
  async function extractFromSqlite(bytes) {
    const candidates = [];
    for (let i = 0; i < bytes.length - 16; i += 1) {
      if (bytes[i] === 0x78 && (bytes[i + 1] === 0x9c || bytes[i + 1] === 0xda || bytes[i + 1] === 0x01)) {
        candidates.push(i);
      }
    }
    let bestText = null;
    for (const start of candidates) {
      try {
        const slice = bytes.subarray(start, Math.min(bytes.length, start + 4 * 1024 * 1024));
        const inflated = await inflateZlib(slice);
        const text = new TextDecoder('utf-8', { fatal: false }).decode(inflated).trim();
        if (text.startsWith('{') && (text.includes('encryptedString') || text.includes('records') || text.includes('dataString'))) {
          if (!bestText || text.length > bestText.length) bestText = text;
        }
      } catch {
        // Ignore false-positive 0x78 headers
      }
    }
    if (!bestText) throw new Error(t('save_err_sqlite'));
    return bestText;
  }

  // ---- AES-128-CBC slot inspection: extracts Playtime, Gold (G), Active Party, Map, Battles & Date! ----
  async function inspectSlots(dataString) {
    const slots = [];
    let verifiedCount = 0;
    try {
      const inner = JSON.parse(dataString);
      const records = Array.isArray(inner)
        ? inner
        : Array.isArray(inner.records)
          ? inner.records
          : Array.isArray(inner.list)
            ? inner.list
            : [];

      const enc = new TextEncoder();
      const key = await crypto.subtle.importKey(
        'raw',
        enc.encode('yrhWj8EiU83kXupm'),
        { name: 'AES-CBC' },
        false,
        ['decrypt']
      );
      const iv = enc.encode('Nq4G3pTQFLTCeiB7');

      for (let i = 0; i < records.length; i += 1) {
        const rec = records[i];
        if (!rec || !rec.encryptedString) continue;
        const mNum = /GameData(\d+)/i.exec(rec.path || '');
        const slotLabel = mNum ? (Number(mNum[1]) === 30 ? 'Autosave' : `Slot #${mNum[1]}`) : `Slot #${i}`;
        try {
          const raw = Uint8Array.from(atob(rec.encryptedString), (c) => c.charCodeAt(0));
          const plainBuf = await crypto.subtle.decrypt({ name: 'AES-CBC', iv }, key, raw);
          const plain = JSON.parse(new TextDecoder().decode(plainBuf));
          const map = {};
          if (Array.isArray(plain.keys) && Array.isArray(plain.values)) {
            for (let k = 0; k < plain.keys.length; k += 1) map[plain.keys[k]] = plain.values[k];
          }

          let playSec = 0;
          let money = null;
          let mapId = '';
          let party = [];
          const saveDate = typeof map.Date === 'string' ? map.Date : '';

          if (typeof map.GameSystemInfo === 'string') {
            try {
              const gsi = JSON.parse(map.GameSystemInfo);
              playSec = Number(gsi._playTimeSec || 0);
              if (typeof gsi._money === 'number') money = gsi._money;
              if (gsi._mapId) mapId = prettyMapName(gsi._mapId);
            } catch {}
          }
          if (typeof map.PlayerParty === 'string') {
            try {
              const pp = JSON.parse(map.PlayerParty);
              const activeUnits = (pp._units || [])
                .filter((u) => u && u.active)
                .sort((a, b) => (a.order ?? 99) - (b.order ?? 99));
              party = activeUnits.map((u) => CHAR_NAMES[u.characterId] || u.characterId);
            } catch {}
          }

          const hrs = Math.floor(playSec / 3600);
          const mins = Math.floor((playSec % 3600) / 60);
          verifiedCount += 1;
          slots.push({
            slot: slotLabel,
            playtime: playSec > 0 ? `${hrs}h ${String(mins).padStart(2, '0')}m` : '',
            money: money !== null ? `${money.toLocaleString()} G` : '',
            mapId,
            party: party.join(' · '),
            date: saveDate,
            ok: true,
          });
        } catch {
          slots.push({ slot: slotLabel, playtime: '', money: '', mapId: '', party: '', date: '', ok: false });
        }
      }
    } catch {
      // Non-standard inner structure; still valid
    }
    return { slots, verifiedCount };
  }

  function wrapAsRootJson(parsedOrString, sourceLabel) {
    const nowTicks = BigInt(Date.now()) * 10000n + 621355968000000000n;
    if (typeof parsedOrString === 'object' && parsedOrString !== null && typeof parsedOrString.dataString === 'string') {
      return {
        path: parsedOrString.path || 'root.json',
        utcTick: parsedOrString.utcTick || Number(nowTicks),
        uuid: parsedOrString.uuid || 'psvita-transfer',
        deviceName: parsedOrString.deviceName || 'PSVita',
        localPlayerName: parsedOrString.localPlayerName || 'localPlayer',
        dataString: parsedOrString.dataString,
      };
    }
    const ds = typeof parsedOrString === 'string' ? parsedOrString : JSON.stringify(parsedOrString);
    return {
      path: 'root.json',
      utcTick: Number(nowTicks),
      uuid: `psvita-${sourceLabel}`,
      deviceName: 'PSVita',
      localPlayerName: 'localPlayer',
      dataString: ds,
    };
  }

  async function processSaveFiles(fileList) {
    const files = [...(fileList || [])].filter(Boolean);
    if (!files.length) return;
    readyJsonText = null;
    if (resultBox) resultBox.hidden = true;

    try {
      // 1. Check if folder/selection contains root.json, SaveDataEntity.sqlite, or Nintendo Switch GameData* files
      const switchRecords = [];
      let rootCandidate = null;
      let sqliteCandidate = null;
      let zlibCandidate = null;

      for (const f of files) {
        const lower = (f.name || '').toLowerCase();
        if (lower === 'root.json') {
          rootCandidate = f;
          continue;
        }
        if (lower.endsWith('.sqlite') || lower.endsWith('.db')) {
          sqliteCandidate = f;
          continue;
        }
        const bytes = new Uint8Array(await f.arrayBuffer());
        const headerStr = new TextDecoder('ascii', { fatal: false }).decode(bytes.subarray(0, 16));
        if (headerStr.startsWith('SQLite format 3')) {
          sqliteCandidate = f;
          continue;
        }
        const sw = tryParseSwitchGameData(bytes);
        if (sw) {
          if (sw.record) switchRecords.push(sw.record);
          continue;
        }
        if (!zlibCandidate && bytes.length > 4 && bytes[0] === 0x78 && (bytes[1] === 0x9c || bytes[1] === 0xda || bytes[1] === 0x01)) {
          zlibCandidate = f;
        }
      }

      let rootObj = null;
      let detectedSource = activePlat.toUpperCase();
      let displayInput = files.length === 1 ? files[0].name : `${files.length} files`;

      if (switchRecords.length > 0) {
        switchRecords.sort((a, b) => {
          const na = Number((/GameData(\d+)/i.exec(a.path) || [0, 999])[1]);
          const nb = Number((/GameData(\d+)/i.exec(b.path) || [0, 999])[1]);
          return na - nb;
        });
        detectedSource = 'Nintendo Switch';
        displayInput = `${switchRecords.length} GameData`;
        rootObj = wrapAsRootJson({ records: switchRecords }, 'switch');
      } else if (sqliteCandidate) {
        detectedSource = 'Mac (SQLite)';
        displayInput = sqliteCandidate.name;
        const bytes = new Uint8Array(await sqliteCandidate.arrayBuffer());
        const jsonText = await extractFromSqlite(bytes);
        rootObj = wrapAsRootJson(JSON.parse(jsonText), 'mac');
      } else if (rootCandidate || zlibCandidate || files.length === 1) {
        const file = rootCandidate || zlibCandidate || files[0];
        displayInput = file.name;
        const bytes = new Uint8Array(await file.arrayBuffer());
        let jsonText = '';
        if (bytes.length > 4 && bytes[0] === 0x78 && (bytes[1] === 0x9c || bytes[1] === 0xda || bytes[1] === 0x01)) {
          detectedSource = activePlat === 'switch' ? 'Nintendo Switch (zlib)' : 'Compressed (zlib)';
          const inflated = await inflateZlib(bytes);
          jsonText = new TextDecoder('utf-8').decode(inflated).trim();
        } else {
          jsonText = new TextDecoder('utf-8').decode(bytes).replace(/^\uFEFF/, '').trim();
          detectedSource = activePlat === 'switch' ? 'Nintendo Switch (JSON)' : activePlat === 'mac' ? 'Mac (JSON)' : 'PC Steam (JSON)';
        }
        rootObj = wrapAsRootJson(JSON.parse(jsonText), activePlat);
      } else {
        throw new Error(t('save_err_invalid'));
      }

      readyJsonText = JSON.stringify(rootObj, null, 4);
      readyFileName = 'root.json';

      const { slots, verifiedCount } = await inspectSlots(rootObj.dataString);

      if (resultTitle) {
        resultTitle.textContent = `${displayInput}  →  root.json`;
      }
      if (resultMeta) {
        const kb = (readyJsonText.length / 1024).toFixed(1);
        resultMeta.textContent = `${detectedSource} · ${kb} KB · ${slots.length > 0 ? `${slots.length} slot(s)` : t('save_valid_ready')}`;
      }
      if (svFormat) svFormat.textContent = `✓ ${detectedSource}`;
      if (svCrypto) svCrypto.textContent = slots.length > 0 ? `✓ AES-128 (${verifiedCount}/${slots.length})` : '✓ JSON OK';
      if (svReady) svReady.textContent = `✓ PS Vita root.json`;

      if (slotListEl) {
        slotListEl.innerHTML = '';
        slots.forEach((sl) => {
          const card = document.createElement('div');
          card.className = 'save-slot-card';
          card.innerHTML = `
            <div class="save-slot-top">
              <strong>${sl.slot}</strong>
              <span class="save-slot-time">${sl.playtime || 'OK'}</span>
            </div>
            ${sl.party ? `<div class="save-slot-party">${sl.party}</div>` : ''}
            <div class="save-slot-row">
              <span>${sl.mapId || ''}</span>
              <span>${sl.money || ''}</span>
            </div>
            ${sl.date ? `<div class="save-slot-date">${sl.date}</div>` : ''}
          `;
          slotListEl.appendChild(card);
        });
      }
      if (resultBox) resultBox.hidden = false;
      playComplete?.();
      showToast(t('save_toast_ok'));
    } catch (err) {
      console.error('Save transfer error:', err);
      showToast(err?.message || t('save_err_invalid'));
    }
  }

  async function collectDroppedFiles(dataTransfer) {
    const entries = [...(dataTransfer.items || [])].map((i) => i.webkitGetAsEntry?.()).filter(Boolean);
    if (!entries.length) return [...(dataTransfer.files || [])];
    const out = [];
    async function walk(entry) {
      if (entry.isFile) {
        const f = await new Promise((ok, no) => entry.file(ok, no));
        out.push(f);
      } else if (entry.isDirectory) {
        const r = entry.createReader();
        for (;;) {
          const batch = await new Promise((ok, no) => r.readEntries(ok, no));
          if (!batch.length) break;
          for (const child of batch) await walk(child);
        }
      }
    }
    for (const e of entries) await walk(e);
    return out;
  }

  btnPickFolder?.addEventListener('click', () => {
    playConfirm?.();
    if (folderInput) {
      folderInput.value = '';
      folderInput.click();
    }
  });

  folderInput?.addEventListener('change', () => {
    if (folderInput.files && folderInput.files.length) {
      processSaveFiles(folderInput.files);
    }
  });

  btnPick?.addEventListener('click', () => {
    playConfirm?.();
    if (fileInput) {
      fileInput.value = '';
      fileInput.click();
    }
  });

  fileInput?.addEventListener('change', () => {
    if (fileInput.files && fileInput.files.length) {
      processSaveFiles(fileInput.files);
    }
  });

  if (dropZone) {
    ['dragenter', 'dragover'].forEach((ev) => {
      dropZone.addEventListener(ev, (e) => {
        e.preventDefault();
        dropZone.classList.add('is-drop');
      });
    });
    ['dragleave', 'drop'].forEach((ev) => {
      dropZone.addEventListener(ev, (e) => {
        e.preventDefault();
        dropZone.classList.remove('is-drop');
      });
    });
    dropZone.addEventListener('drop', async (e) => {
      e.preventDefault();
      const files = await collectDroppedFiles(e.dataTransfer);
      if (files.length) processSaveFiles(files);
    });
  }

  btnDownload?.addEventListener('click', () => {
    if (!readyJsonText) return;
    playConfirm?.();
    const blob = new Blob([readyJsonText], { type: 'application/json;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = readyFileName;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 4000);
    showToast(t('save_toast_dl'));
  });

  window.addEventListener('fnd:lang', updatePlatHint);
  updatePlatHint();
})();
