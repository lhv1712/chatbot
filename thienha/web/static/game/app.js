(function () {
  const logEl = document.getElementById('story-log');
  const connEl = document.getElementById('conn');
  const aiBtn = document.getElementById('ai-toggle');
  const cmdEl = document.getElementById('command');
  let ws = null;
  let retries = 0;
  let aiLocalReady = false;

  function cuid() {
    return Math.random().toString(36).substring(2) + Math.random().toString(36).substring(2);
  }

  function csrfToken() {
    const m = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
    return m ? decodeURIComponent(m[1]) : '';
  }

  const ATTR_LABELS = {
    hp: ['Sinh Lực', 'Máu tối đa; về 0 thì gục ngã.'],
    atk: ['Tấn Công', 'Sức mạnh đòn đánh, tăng sát thương.'],
    def: ['Phòng Thủ', 'Giảm sát thương khi bị đánh.'],
    speed: ['Tốc Độ', 'Độ nhanh nhẹn, né tránh và ra đòn trước.'],
    intelligence: ['Trí Tuệ', 'Ảnh hưởng kỹ năng và tương tác AI.'],
    leadership: ['Uy Nghi', 'Khả năng lãnh đạo, ảnh hưởng đồng đội và quest.']
  };

  function convertNode(node) {
    if (node.nodeType === Node.TEXT_NODE) {
      return document.createTextNode(node.nodeValue);
    }
    if (node.nodeType === Node.ELEMENT_NODE) {
      const tag = node.tagName.toLowerCase();
      if (tag === 'br') return document.createElement('br');
      if (tag === 'span') {
        const m = (node.className || '').match(/color-(\d+)/);
        if (m) {
          const s = document.createElement('span');
          s.className = 'c-' + parseInt(m[1], 10);
          s.textContent = node.textContent;
          return s;
        }
        return document.createTextNode(node.textContent);
      }
      const frag = document.createDocumentFragment();
      node.childNodes.forEach(ch => frag.appendChild(convertNode(ch)));
      return frag;
    }
    return document.createTextNode('');
  }

  function renderNodes(raw) {
    const tpl = document.createElement('template');
    tpl.innerHTML = String(raw == null ? '' : raw);
    const frag = document.createDocumentFragment();
    tpl.content.childNodes.forEach(node => frag.appendChild(convertNode(node)));
    return frag;
  }

  function append(raw) {
    const div = document.createElement('div');
    div.className = 'line';
    div.appendChild(renderNodes(raw));
    logEl.appendChild(div);
    logEl.scrollTop = logEl.scrollHeight;
  }

  function connect() {
    const base = window.wsurl || ('ws://' + location.hostname + ':4002');
    const url = base + '?' + (window.csessid || '') + '&' + cuid() + '&browser';
    ws = new WebSocket(url, ['v1.evennia.com']);
    ws.onopen = () => {
      retries = 0;
      connEl.textContent = 'Đã kết nối';
      connEl.className = 'badge ok';
      refresh();
    };
    ws.onmessage = (ev) => {
      try {
        const data = JSON.parse(ev.data);
        if (data[0] === 'text' && data[1] && data[1][0]) append(data[1][0]);
      } catch (e) {}
    };
    ws.onclose = () => {
      connEl.textContent = 'Mất kết nối';
      connEl.className = 'badge bad';
      if (retries < 5) {
        retries++;
        setTimeout(connect, 3000);
      }
    };
  }

  function send(text) {
    if (!text.trim()) return;
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify(['cmd', [text], {}]));
    } else {
      append('(chưa kết nối)');
    }
  }

  async function refresh() {
    try {
      const r = await fetch('/game/api/state', { credentials: 'include' });
      if (!r.ok) return;
      render(await r.json());
    } catch (e) {}
  }

  function render(s) {
    const pct = s.char.exp_to_next ? Math.min(100, (s.char.exp / s.char.exp_to_next) * 100) : 0;
    document.getElementById('status').innerHTML =
      `<div class="card-head"><span class="char-name">${s.char.name}</span><span class="realm">${s.char.realm}</span></div>` +
      `<div class="expbar"><i style="width:${pct}%"></i></div>` +
      `<div class="stat-grid">` +
        Object.keys(ATTR_LABELS).map(k => `<div class="stat" title="${ATTR_LABELS[k][1]}"><span>${ATTR_LABELS[k][0]}</span><b>${s.char.stats[k]}</b></div>`).join('') +
      `</div>` +
      `<div class="stat" style="margin-top:6px"><span>Exp</span><b>${s.char.exp}/${s.char.exp_to_next}</b></div>` +
      `<div class="stat"><span>Vàng</span><b class="gold-line">${s.char.gold}</b></div>`;
    document.getElementById('map').innerHTML =
      `<h3>${s.room.name || s.room.key || '?'}</h3><p>${s.room.description || ''}</p>` +
      `<div class="chips">` + (s.exits.length
        ? s.exits.map(e => `<span class="chip">${e.direction} → ${e.to || '?'}</span>`).join('')
        : '<span class="chip">(không)</span>') + `</div>`;
    document.getElementById('inventory').innerHTML =
      `<h3>Túi đồ</h3><div class="chips">` + (s.inventory.length
        ? s.inventory.map(i => `<span class="chip" data-item="${i.id}">${i.name}</span>`).join('')
        : '<span class="chip">(trống)</span>') + `</div>`;
    document.getElementById('quests').innerHTML =
      `<h3>Quest</h3>` + (s.quests.length
        ? s.quests.map(q => {
            const cls = q.status === 'done' ? 'ok' : (q.status === 'failed' ? 'bad' : 'gold');
            return `<div class="quest-row"><span>${q.title || q.id}</span><span class="pill ${cls}">${q.status || ''} · ${q.stage}</span></div>`;
          }).join('')
        : '<p class="realm">(không)</p>');
    const npcRow = (n) => `<div class="npc-row">` +
      `<span class="npc-name">${n.name}</span>` +
      `<span class="npc-loc">${n.location}</span>` +
      `<button class="btn tiny" data-talk="${n.id}" ${n.here ? '' : 'disabled'} title="${n.here ? 'Nói chuyện' : 'Hãy tới ' + n.location}">Nói</button>` +
      ((n.quests && n.quests.length) ? `<button class="btn tiny primary" data-accept="${n.quests[0].id}" title="${n.quests[0].title}">Nhận</button>` : '') +
    `</div>`;
    const hereNpcs = (s.npcs || []).filter(n => n.here);
    const otherNpcs = (s.npcs || []).filter(n => !n.here);
    document.getElementById('npcs').innerHTML =
      `<h3>Nhân vật</h3>` +
      (hereNpcs.length ? hereNpcs.map(npcRow).join('') : '<p class="realm">(không có NPC cùng phòng)</p>') +
      (otherNpcs.length ? `<details class="npc-more"><summary>NPC khác (${otherNpcs.length})</summary>${otherNpcs.map(npcRow).join('')}</details>` : '');
    aiBtn.textContent = 'AI local: ' + (s.ai_local_ready ? 'sẵn sàng' : 'không sẵn sàng');
    aiBtn.classList.toggle('ready', !!s.ai_local_ready);
    aiBtn.classList.toggle('bad', !s.ai_local_ready);
    aiLocalReady = !!s.ai_local_ready;
    fitLog();
  }

  document.getElementById('input-form').addEventListener('submit', (e) => {
    e.preventDefault();
    send(cmdEl.value);
    cmdEl.value = '';
  });
  aiBtn.addEventListener('click', () => {
    if (!aiLocalReady) { document.getElementById('local-model-file').click(); }
    else { send('ai status'); }
  });
  document.getElementById('local-model-file').addEventListener('change', uploadLocalModel);
  document.getElementById('npcs').addEventListener('click', async (ev) => {
    const talkBtn = ev.target.closest('[data-talk]');
    const acceptBtn = ev.target.closest('[data-accept]');
    try {
      if (talkBtn) {
        await talkNpc(talkBtn.dataset.talk);
      } else if (acceptBtn) {
        const r = await fetch('/game/api/quest/accept', { method:'POST', credentials:'include', headers:{'Content-Type':'application/json','X-CSRFToken':csrfToken()}, body: JSON.stringify({ quest_id: acceptBtn.dataset.accept }) });
        let d = {}; try { d = await r.json(); } catch (e) {}
        append(d.message || ('Lỗi ' + r.status));
        refresh();
      }
    } catch (e) { append('Lỗi: ' + e); }
  });
  document.getElementById('narrative').addEventListener('click', () => send('narrative'));

  let attrPoints = 5;
  let origins = [];

  async function loadChars() {
    try {
      const r = await fetch('/game/api/characters', { credentials: 'include' });
      if (!r.ok) return;
      const data = await r.json();
      attrPoints = data.attribute_points || 5;
      origins = data.origins || [];
      const sel = document.getElementById('char-select');
      sel.innerHTML = data.characters.map(c =>
        `<option value="${c.id}" ${c.active ? 'selected' : ''}>${c.name}</option>`).join('');
      const os = document.getElementById('c-origin');
      os.innerHTML = origins.map(o => `<option value="${o.id}">${o.name}</option>`).join('');
      updatePoints();
    } catch (e) {}
  }

  function updatePoints() {
    const used = ['atk','def','spd','int','ldr'].reduce((s,id) => s + (parseInt(document.getElementById('c-'+id).value)||0), 0);
    document.getElementById('c-points').textContent = Math.max(0, attrPoints - used);
  }

  function openCharModal() {
    document.getElementById('char-modal').classList.remove('hidden');
    const err = document.getElementById('c-error');
    if (err) err.classList.add('hidden');
    updatePoints();
  }

  async function submitChar() {
    const errEl = document.getElementById('c-error');
    const showErr = (msg) => {
      if (errEl) { errEl.textContent = msg; errEl.classList.remove('hidden'); }
      append('Lỗi: ' + msg);
    };
    if (errEl) errEl.classList.add('hidden');
    const body = {
      name: document.getElementById('c-name').value,
      origin: document.getElementById('c-origin').value,
      attrs: {
        atk: parseInt(document.getElementById('c-atk').value)||0,
        def: parseInt(document.getElementById('c-def').value)||0,
        speed: parseInt(document.getElementById('c-spd').value)||0,
        intelligence: parseInt(document.getElementById('c-int').value)||0,
        leadership: parseInt(document.getElementById('c-ldr').value)||0
      }
    };
    try {
      const r = await fetch('/game/api/create', { method:'POST', credentials:'include', headers:{'Content-Type':'application/json','X-CSRFToken':csrfToken()}, body: JSON.stringify(body) });
      let data = {};
      try { data = await r.json(); } catch (e) { data = {}; }
      if (!r.ok) { showErr(data.error || ('Lỗi ' + r.status)); return; }
      document.getElementById('char-modal').classList.add('hidden');
      await loadChars();
      refresh();
      // Reconnect so the WS session puppets the new active character.
      if (ws) { try { ws.close(); } catch (e) {} }
      connect();
    } catch (e) {
      showErr('Lỗi kết nối: ' + e);
    }
  }

  async function exportChar() {
    try {
      const r = await fetch('/game/api/export', { credentials: 'include' });
      if (!r.ok) { append('Lỗi: không xuất được nhân vật'); return; }
      const blob = await r.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'thienha-character.json';
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
      append('Đã xuất nhân vật.');
    } catch (e) { append('Lỗi: ' + e); }
  }

  async function importChar(e) {
    const file = e.target.files && e.target.files[0];
    e.target.value = '';
    if (!file) return;
    try {
      const text = await file.text();
      const r = await fetch('/game/api/import', { method:'POST', credentials:'include', headers:{'Content-Type':'application/json','X-CSRFToken':csrfToken()}, body: text });
      let data = {};
      try { data = await r.json(); } catch (err) { data = {}; }
      if (!r.ok) { append('Lỗi: ' + (data.error || ('Lỗi ' + r.status))); return; }
      append('Đã nhập nhân vật: ' + (data.name || ''));
      await loadChars();
      refresh();
      if (ws) { try { ws.close(); } catch (err) {} }
      connect();
    } catch (err) { append('Lỗi: ' + err); }
  }

  function fillSelect(sel, items, selected) {
    sel.innerHTML = items.map(it => {
      const val = typeof it === 'string' ? it : it.id;
      const label = typeof it === 'string' ? it : it.name;
      return `<option value="${val}" ${val === selected ? 'selected' : ''}>${label}</option>`;
    }).join('');
  }

  async function fetchAiModels(provider) {
    const sel = document.getElementById('ai-model');
    const keep = sel.value;
    const key = document.getElementById('ai-key').value;
    const base = document.getElementById('ai-base-url').value;
    try {
      const r = await fetch('/game/api/ai/models?provider=' + encodeURIComponent(provider) + '&key=' + encodeURIComponent(key) + '&base_url=' + encodeURIComponent(base), { credentials: 'include' });
      const data = await r.json();
      fillSelect(sel, data.models || [], keep);
    } catch (e) { fillSelect(sel, [], keep); }
  }

  let aiModelsTimer = null;
  function scheduleAiModels() {
    clearTimeout(aiModelsTimer);
    aiModelsTimer = setTimeout(() => fetchAiModels(document.getElementById('ai-provider').value), 500);
  }

  function onAiProviderChange() {
    const provider = document.getElementById('ai-provider').value;
    document.getElementById('ai-base-url-row').classList.toggle('hidden', provider !== 'custom');
    fetchAiModels(provider);
  }

  async function openAiConfig() {
    const err = document.getElementById('ai-error');
    if (err) err.classList.add('hidden');
    try {
      const r = await fetch('/game/api/ai/config', { credentials: 'include' });
      const cfg = await r.json();
      fillSelect(document.getElementById('ai-provider'), cfg.providers || [], cfg.provider);
      document.getElementById('ai-mode').value = cfg.mode || 'local';
      document.getElementById('ai-base-url').value = cfg.base_url || '';
      const keyEl = document.getElementById('ai-key');
      keyEl.value = '';
      keyEl.placeholder = cfg.has_key ? 'Đã có key (bỏ trống để giữ)' : 'Nhập API key';
      onAiProviderChange();
      await fetchAiModels(cfg.provider);
      if (cfg.model) document.getElementById('ai-model').value = cfg.model;
      document.getElementById('ai-modal').classList.remove('hidden');
    } catch (e) { append('Lỗi: ' + e); }
  }

  async function saveAiConfig() {
    const err = document.getElementById('ai-error');
    if (err) err.classList.add('hidden');
    const body = {
      mode: document.getElementById('ai-mode').value,
      provider: document.getElementById('ai-provider').value,
      base_url: document.getElementById('ai-base-url').value,
      api_key: document.getElementById('ai-key').value,
      model: document.getElementById('ai-model').value
    };
    try {
      const r = await fetch('/game/api/ai/config', { method:'POST', credentials:'include', headers:{'Content-Type':'application/json','X-CSRFToken':csrfToken()}, body: JSON.stringify(body) });
      let data = {}; try { data = await r.json(); } catch (e) {}
      if (!r.ok) { if (err) { err.textContent = data.error || ('Lỗi ' + r.status); err.classList.remove('hidden'); } return; }
      document.getElementById('ai-modal').classList.add('hidden');
      append('Đã lưu cấu hình AI.');
      refresh();
    } catch (e) { if (err) { err.textContent = 'Lỗi: ' + e; err.classList.remove('hidden'); } }
  }

  async function uploadLocalModel(e) {
    const file = e.target.files && e.target.files[0];
    e.target.value = '';
    if (!file) return;
    append('Đang tải model ' + file.name + '…');
    const fd = new FormData();
    fd.append('file', file);
    try {
      const r = await fetch('/game/api/ai/local_model', { method:'POST', credentials:'include', headers:{'X-CSRFToken':csrfToken()}, body: fd });
      let data = {}; try { data = await r.json(); } catch (err) {}
      if (!r.ok) { append('Lỗi: ' + (data.error || r.status)); return; }
      append('Đã tải model. Llama ' + (data.started ? 'đã khởi động.' : 'sẽ chạy khi mở launcher.'));
      setTimeout(refresh, 1500);
    } catch (err) { append('Lỗi: ' + err); }
  }

  let currentItem = null;

  function showTopicButtons(npcId, topics) {
    const div = document.createElement('div');
    div.className = 'line';
    topics.forEach(t => {
      const b = document.createElement('button');
      b.className = 'btn tiny';
      b.textContent = t.text;
      b.addEventListener('click', () => talkNpc(npcId, t.text));
      div.appendChild(b);
    });
    logEl.appendChild(div);
    logEl.scrollTop = logEl.scrollHeight;
  }

  async function talkNpc(npcId, text) {
    try {
      const body = { npc_id: parseInt(npcId) };
      if (text) body.text = text;
      const r = await fetch('/game/api/talk', { method:'POST', credentials:'include', headers:{'Content-Type':'application/json','X-CSRFToken':csrfToken()}, body: JSON.stringify(body) });
      let d = {}; try { d = await r.json(); } catch (e) {}
      if (!r.ok) { append('Lỗi: ' + (d.error || r.status)); return; }
      if (d.reply) append(d.reply);
      if (d.offers && d.offers.length) append('Có nhiệm vụ: ' + d.offers.map(o => o.title).join(', '));
      if (d.topics && d.topics.length) showTopicButtons(npcId, d.topics);
      if (d.relationship && Object.keys(d.relationship).length) append('Quan hệ: ' + JSON.stringify(d.relationship));
      refresh();
    } catch (e) { append('Lỗi: ' + e); }
  }

  async function openItem(itemId) {
    try {
      const s = await fetch('/game/api/state', { credentials:'include' }).then(r => r.json());
      const it = (s.inventory || []).find(x => x.id === itemId);
      if (!it) return;
      currentItem = it;
      document.getElementById('item-title').textContent = it.name;
      document.getElementById('item-desc').textContent = it.description || '';
      document.getElementById('item-stats').textContent = 'Chỉ số: ' + (Object.entries(it.stats || {}).map(([k, v]) => `${k} +${v}`).join(', ') || '(không)');
      document.getElementById('item-price').textContent = 'Giá: ' + it.price + ' vàng';
      document.getElementById('item-modal').classList.remove('hidden');
    } catch (e) { append('Lỗi: ' + e); }
  }

  async function doItem(action) {
    if (!currentItem) return;
    try {
      const r = await fetch('/game/api/item/action', { method:'POST', credentials:'include', headers:{'Content-Type':'application/json','X-CSRFToken':csrfToken()}, body: JSON.stringify({ item_id: currentItem.id, action }) });
      let d = {}; try { d = await r.json(); } catch (e) {}
      append(d.message || ('Lỗi ' + r.status));
      document.getElementById('item-modal').classList.add('hidden');
      refresh();
    } catch (e) { append('Lỗi: ' + e); }
  }

  async function openMap() {
    try {
      const d = await fetch('/game/api/map', { credentials:'include' }).then(r => r.json());
      const regions = {};
      (d.rooms || []).forEach(rm => { (regions[rm.region || '?'] = regions[rm.region || '?'] || []).push(rm); });
      document.getElementById('map-list').innerHTML = Object.keys(regions).map(reg =>
        `<div class="map-region">${reg}</div>` + regions[reg].map(rm =>
          `<button class="btn tiny" data-room="${rm.key}" ${rm.key === d.current.key ? 'disabled' : ''}>${rm.name}</button>`).join(' ')).join('');
      document.getElementById('map-modal').classList.remove('hidden');
    } catch (e) { append('Lỗi: ' + e); }
  }

  async function travelTo(roomKey) {
    try {
      const r = await fetch('/game/api/travel', { method:'POST', credentials:'include', headers:{'Content-Type':'application/json','X-CSRFToken':csrfToken()}, body: JSON.stringify({ room_key: roomKey }) });
      let d = {}; try { d = await r.json(); } catch (e) {}
      if (!r.ok) { append('Lỗi: ' + (d.error || r.status)); return; }
      append('Đã tới ' + roomKey + '.');
      document.getElementById('map-modal').classList.add('hidden');
      refresh();
    } catch (e) { append('Lỗi: ' + e); }
  }

  async function openSlots() {
    try {
      const d = await fetch('/game/api/slots', { credentials:'include' }).then(r => r.json());
      document.getElementById('slot-list').innerHTML = (d.slots || []).map(s =>
        `<div class="slot-row"><span>${s.name} — ${s.char_name || ''}</span>` +
        `<button class="btn tiny" data-restore="${s.name}">Phục hồi</button>` +
        `<button class="btn tiny" data-slotdel="${s.name}">Xóa</button></div>`).join('') || '<p class="realm">(chưa có slot)</p>';
      document.getElementById('slots-modal').classList.remove('hidden');
    } catch (e) { append('Lỗi: ' + e); }
  }

  async function saveSlot() {
    const name = document.getElementById('slot-name').value.trim();
    if (!name) { append('Nhập tên slot.'); return; }
    try {
      const r = await fetch('/game/api/slots/save', { method:'POST', credentials:'include', headers:{'Content-Type':'application/json','X-CSRFToken':csrfToken()}, body: JSON.stringify({ name }) });
      let d = {}; try { d = await r.json(); } catch (e) {}
      append(d.ok ? ('Đã lưu slot ' + name) : ('Lỗi: ' + (d.error || r.status)));
      openSlots();
    } catch (e) { append('Lỗi: ' + e); }
  }

  async function restoreSlot(name) {
    try {
      const r = await fetch('/game/api/slots/restore', { method:'POST', credentials:'include', headers:{'Content-Type':'application/json','X-CSRFToken':csrfToken()}, body: JSON.stringify({ name }) });
      let d = {}; try { d = await r.json(); } catch (e) {}
      if (!r.ok) { append('Lỗi: ' + (d.error || r.status)); return; }
      append('Đã phục hồi: ' + d.name);
      document.getElementById('slots-modal').classList.add('hidden');
      await loadChars(); refresh();
      if (ws) { try { ws.close(); } catch (e) {} } connect();
    } catch (e) { append('Lỗi: ' + e); }
  }

  async function deleteSlot(name) {
    try {
      await fetch('/game/api/slots/delete', { method:'POST', credentials:'include', headers:{'Content-Type':'application/json','X-CSRFToken':csrfToken()}, body: JSON.stringify({ name }) });
      openSlots();
    } catch (e) { append('Lỗi: ' + e); }
  }

  async function deleteChar() {
    const id = document.getElementById('char-select').value;
    if (!id) return;
    try {
      const r = await fetch('/game/api/char/delete', { method:'POST', credentials:'include', headers:{'Content-Type':'application/json','X-CSRFToken':csrfToken()}, body: JSON.stringify({ char_id: parseInt(id) }) });
      let d = {}; try { d = await r.json(); } catch (e) {}
      append(d.ok ? 'Đã xóa nhân vật.' : ('Lỗi: ' + (d.error || r.status)));
      document.getElementById('slots-modal').classList.add('hidden');
      await loadChars(); refresh();
      if (ws) { try { ws.close(); } catch (e) {} } connect();
    } catch (e) { append('Lỗi: ' + e); }
  }

  async function loadEvents() {
    try {
      const d = await fetch('/game/api/events', { credentials:'include' }).then(r => r.json());
      const evs = (d.events || []).slice(-8).reverse();
      document.getElementById('events').innerHTML = '<h3>Sự kiện</h3>' +
        (evs.length ? evs.map(e => `<div class="line">「${e.title || ''}」${e.message || ''}</div>`).join('') : '<p class="realm">(chưa có)</p>') +
        '<button class="btn tiny" id="story-ai">Sự kiện AI</button>';
    } catch (e) {}
  }

  async function storyAI() {
    try {
      const r = await fetch('/game/api/story/director', { method:'POST', credentials:'include', headers:{'Content-Type':'application/json','X-CSRFToken':csrfToken()}, body: '{}' });
      let d = {}; try { d = await r.json(); } catch (e) {}
      if (d.event) append('Sự kiện: ' + d.event.title + ' — ' + d.event.message);
      loadEvents(); refresh();
    } catch (e) { append('Lỗi: ' + e); }
  }

  const COMMANDS = ['look','status','inventory','map','quest','quest accept','quest abandon','equip','unequip','use','sell','buy','attack','skill','talk','narrative','ai','world time','world advance','world log','help'];
  document.getElementById('cmd-list').innerHTML = COMMANDS.map(c => `<option value="${c}">`).join('');
  let cmdHistory = [];
  try { cmdHistory = JSON.parse(localStorage.getItem('cmd-history') || '[]'); } catch (e) { cmdHistory = []; }
  cmdEl.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowUp') { e.preventDefault(); if (cmdHistory.length) { cmdEl.value = cmdHistory[cmdHistory.length - 1]; } }
    else if (e.key === 'ArrowDown') { e.preventDefault(); cmdEl.value = ''; }
  });

  document.getElementById('new-char').addEventListener('click', openCharModal);
  document.getElementById('export-char').addEventListener('click', exportChar);
  document.getElementById('import-char').addEventListener('click', () => document.getElementById('import-file').click());
  document.getElementById('import-file').addEventListener('change', importChar);
  document.getElementById('ai-config').addEventListener('click', openAiConfig);
  document.getElementById('ai-cancel').addEventListener('click', () => document.getElementById('ai-modal').classList.add('hidden'));
  document.getElementById('ai-save').addEventListener('click', saveAiConfig);
  document.getElementById('ai-provider').addEventListener('change', onAiProviderChange);
  document.getElementById('ai-mode').addEventListener('change', onAiProviderChange);
  document.getElementById('ai-key').addEventListener('input', scheduleAiModels);
  document.getElementById('ai-base-url').addEventListener('input', scheduleAiModels);
  document.getElementById('c-cancel').addEventListener('click', () => document.getElementById('char-modal').classList.add('hidden'));
  document.getElementById('c-submit').addEventListener('click', submitChar);
  ['atk','def','spd','int','ldr'].forEach(id => document.getElementById('c-'+id).addEventListener('input', updatePoints));
  document.querySelectorAll('.stepper button[data-step]').forEach(btn => {
    btn.addEventListener('click', () => {
      const input = document.getElementById(btn.dataset.target);
      const step = parseInt(btn.dataset.step, 10) || 0;
      let v = (parseInt(input.value, 10) || 0) + step;
      if (v < 0) v = 0;
      input.value = v;
      input.dispatchEvent(new Event('input', { bubbles: true }));
    });
  });
  document.getElementById('char-select').addEventListener('change', async (e) => {
    await fetch('/game/api/activate', { method:'POST', credentials:'include', headers:{'Content-Type':'application/json','X-CSRFToken':csrfToken()}, body: JSON.stringify({char_id: parseInt(e.target.value)}) });
    refresh();
    if (ws) { try { ws.close(); } catch (err) {} }
    connect();
  });

  document.getElementById('inventory').addEventListener('click', (e) => {
    const chip = e.target.closest('[data-item]');
    if (chip) openItem(chip.dataset.item);
  });
  ['item-equip','item-use','item-sell','item-drop'].forEach(id => {
    document.getElementById(id).addEventListener('click', () => doItem(id.replace('item-', '')));
  });
  document.getElementById('item-close').addEventListener('click', () => document.getElementById('item-modal').classList.add('hidden'));
  document.getElementById('open-map').addEventListener('click', openMap);
  document.getElementById('map-close').addEventListener('click', () => document.getElementById('map-modal').classList.add('hidden'));
  document.getElementById('map-list').addEventListener('click', (e) => { const b = e.target.closest('[data-room]'); if (b && !b.disabled) travelTo(b.dataset.room); });
  document.getElementById('open-slots').addEventListener('click', openSlots);
  document.getElementById('slots-close').addEventListener('click', () => document.getElementById('slots-modal').classList.add('hidden'));
  document.getElementById('slot-save').addEventListener('click', saveSlot);
  document.getElementById('char-delete').addEventListener('click', deleteChar);
  document.getElementById('slot-list').addEventListener('click', (e) => {
    const r = e.target.closest('[data-restore]');
    const d = e.target.closest('[data-slotdel]');
    if (r) restoreSlot(r.dataset.restore);
    else if (d) deleteSlot(d.dataset.slotdel);
  });
  document.getElementById('events').addEventListener('click', (e) => { if (e.target.closest('#story-ai')) storyAI(); });
  document.getElementById('input-form').addEventListener('submit', () => {
    const v = cmdEl.value.trim();
    if (v) { cmdHistory.push(v); if (cmdHistory.length > 50) cmdHistory.shift(); localStorage.setItem('cmd-history', JSON.stringify(cmdHistory)); }
  });
  if ('serviceWorker' in navigator) navigator.serviceWorker.register('/sw.js').catch(() => {});

  function fitLog() {
    const log = document.getElementById('story-log');
    if (!log) return;
    const story = log.closest('.story');
    if (!story) return;
    const title = story.querySelector('.panel-title');
    const input = story.querySelector('.input');
    const h = story.clientHeight - (title ? title.offsetHeight : 0) - (input ? input.offsetHeight : 0) - 22;
    log.style.minHeight = Math.max(140, h) + 'px';
    log.style.height = Math.max(140, h) + 'px';
  }
  window.addEventListener('resize', fitLog);
  setTimeout(fitLog, 60);

  connect();
  loadChars();
  loadEvents();
})();