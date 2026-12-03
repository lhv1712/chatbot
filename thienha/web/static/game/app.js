(function () {
  const logEl = document.getElementById('story-log');
  const connEl = document.getElementById('conn');
  const aiBtn = document.getElementById('ai-toggle');
  const cmdEl = document.getElementById('command');
  let ws = null;
  let retries = 0;

  function cuid() {
    return Math.random().toString(36).substring(2) + Math.random().toString(36).substring(2);
  }

  function csrfToken() {
    const m = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
    return m ? decodeURIComponent(m[1]) : '';
  }

  function append(text) {
    const div = document.createElement('div');
    div.className = 'line';
    div.textContent = text;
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
    document.getElementById('status').innerHTML =
      `<h3>${s.char.name}</h3><p>${s.char.realm}<br>Exp ${s.char.exp}/${s.char.exp_to_next} · Vàng ${s.char.gold}</p>` +
      `<p>HP ${s.char.stats.hp} · ATK ${s.char.stats.atk} · DEF ${s.char.stats.def} · SPD ${s.char.stats.speed}</p>`;
    document.getElementById('map').innerHTML =
      `<h3>${s.room.key || '?'}</h3><p>${s.room.description || ''}</p>` +
      `<p>Lối ra: ${s.exits.map(e => e.direction + '->' + e.to).join(', ') || '(không)'}</p>`;
    document.getElementById('inventory').innerHTML =
      `<h3>Túi đồ</h3><p>${s.inventory.join(', ') || '(trống)'}</p>`;
    document.getElementById('quests').innerHTML =
      `<h3>Quest</h3>` + (s.quests.length ? s.quests.map(q => `<p>${q.id}: ${q.status} (stage ${q.stage})</p>`).join('') : '<p>(không)</p>');
    aiBtn.textContent = 'AI: ' + (s.ai_enabled ? 'bật' : 'tắt');
  }

  document.getElementById('input-form').addEventListener('submit', (e) => {
    e.preventDefault();
    send(cmdEl.value);
    cmdEl.value = '';
  });
  aiBtn.addEventListener('click', () => send('ai ' + (aiBtn.textContent.includes('bật') ? 'off' : 'on')));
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
    updatePoints();
  }

  async function submitChar() {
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
    const r = await fetch('/game/api/create', { method:'POST', credentials:'include', headers:{'Content-Type':'application/json','X-CSRFToken':csrfToken()}, body: JSON.stringify(body) });
    const data = await r.json();
    if (!r.ok) { append('Lỗi: ' + (data.error||'không tạo được')); return; }
    document.getElementById('char-modal').classList.add('hidden');
    await loadChars();
    refresh();
  }

  document.getElementById('new-char').addEventListener('click', openCharModal);
  document.getElementById('c-cancel').addEventListener('click', () => document.getElementById('char-modal').classList.add('hidden'));
  document.getElementById('c-submit').addEventListener('click', submitChar);
  ['atk','def','spd','int','ldr'].forEach(id => document.getElementById('c-'+id).addEventListener('input', updatePoints));
  document.getElementById('char-select').addEventListener('change', async (e) => {
    await fetch('/game/api/activate', { method:'POST', credentials:'include', headers:{'Content-Type':'application/json','X-CSRFToken':csrfToken()}, body: JSON.stringify({char_id: parseInt(e.target.value)}) });
    refresh();
  });

  connect();
  loadChars();
})();