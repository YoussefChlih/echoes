const state = { data: null, selectedId: null, selectedEcho: null };

async function api(path, opts = {}) {
  const res = await fetch(path, { headers: { 'Content-Type': 'application/json' }, ...opts });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || 'Request failed');
  return data;
}

let toastTimer;

function toast(msg) {
  const el = document.getElementById('toast');
  clearTimeout(toastTimer);
  el.textContent = msg;
  el.classList.add('show');
  toastTimer = setTimeout(() => {
    el.classList.remove('show');
    el.textContent = '';
  }, 1800);
}

function badge(status) {
  const labels = { available: 'Available', unlocked: 'Unlocked', completed: 'Done', locked_time: 'Locked', locked_paywall: 'Paywall' };
  return `<span class="badge ${status}">${labels[status] || status}</span>`;
}

function renderStats() {
  const s = state.data.state;
  document.getElementById('stats').innerHTML = `
    <div class="stat"><div class="label">Completed</div><div class="value">${s.completed}</div></div>
    <div class="stat"><div class="label">Tokens</div><div class="value">${s.tokens}</div></div>
    <div class="stat"><div class="label">Ending</div><div class="value" style="font-size:14px;line-height:1.2;margin-top:8px">${s.ending}</div></div>`;
}

function renderList() {
  const root = document.getElementById('echoList');
  root.innerHTML = state.data.echoes.map(e => `
    <button class="echo-item ${state.selectedId === e.id ? 'active' : ''}" data-id="${e.id}">
      <div class="row"><div class="meta">Day ${String(e.day_index).padStart(2,'0')} · ${e.district}</div>${badge(e.status)}</div>
      <div class="title">${e.title}</div>
      <div class="meta">${e.preview}</div>
    </button>`).join('');
  root.querySelectorAll('.echo-item').forEach(btn => btn.addEventListener('click', async () => {
    try {
      await selectEcho(btn.dataset.id);
      document.getElementById('echoDetailTitle').focus();
    } catch (error) { toast(error.message); }
  }));
}

function renderPhoneHome() {
  document.getElementById('screenTitle').textContent = 'Inbox';
  document.getElementById('screenContent').innerHTML = `
    <div class="empty">
      <div class="eyebrow">INBOX</div>
      <h2>One echo at a time</h2>
      <p class="muted">Select an echo from the left. Visit unlock gives a token. Deduction unlock gives the standard memory but no token.</p>
      <div style="margin-top:20px; padding:14px; border:1px solid #4a4038; border-radius:12px; background:#221e1b;">
        <div class="eyebrow">ENDING TENDENCY</div>
        <div style="margin-top:8px; color:#ebe1d2;">${state.data.state.ending}</div>
        <div class="muted" style="margin-top:8px; line-height:1.5;">${state.data.state.ending_summary}</div>
      </div>
    </div>`;
  document.getElementById('detailContent').innerHTML = `<p class="muted">Select an echo to see details, unlock it, and respond.</p>`;
}

function renderEcho() {
  const e = state.selectedEcho;
  if (!e) return renderPhoneHome();
  document.getElementById('screenTitle').textContent = e.title;
  const canUnlock = !e.unlocked_mode && !e.completed;
  const canRespond = !!e.unlocked_mode && !e.completed;
  const memory = e.unlocked_mode === 'visit' ? e.full_memory : e.unlocked_mode === 'deduction' ? e.standard_memory : e.preview;
  document.getElementById('screenContent').innerHTML = `
    <div class="eyebrow">ECHO ${e.id.replace('echo_','')}</div>
    <h2 style="margin:6px 0 8px;color:#d6a04a;font-size:30px;line-height:1.1">${e.title}</h2>
    <div class="muted" style="margin-bottom:14px;">${e.location.name}</div>
    <div class="memory">${escapeHtml(memory)}</div>
    <div class="muted" style="font-size:13px;">${e.unlocked_mode ? `Unlocked by ${e.unlocked_mode}.` : 'Locked. Unlock by visit (simulated GPS) or deduction.'}</div>`;

  document.getElementById('detailContent').innerHTML = `
    <div class="eyebrow">ECHO DETAIL</div>
    <h2 id="echoDetailTitle" tabindex="-1">${e.title}</h2>
    <div class="meta muted">${e.location.name} · lat ${e.location.lat}, lng ${e.location.lng} · radius ${e.location.radius_m}m</div>
    <div class="kv"><div class="muted">Status</div><div>${e.completed ? 'Completed' : e.unlocked_mode ? 'Unlocked ('+e.unlocked_mode+')' : 'Locked'}</div></div>
    <div class="kv"><div class="muted">Unlock rule</div><div>Visit = full memory + token. Deduction = standard memory, no token.</div></div>
    <div class="actions">
      <button class="btn" id="visitBtn" ${canUnlock ? '' : 'disabled'}>Simulate visit unlock</button>
      <button class="btn secondary" id="deductionBtn" ${canUnlock ? '' : 'disabled'}>Unlock by deduction</button>
    </div>
    <div class="section-title">Respond</div>
    <div class="muted" style="margin-bottom:10px;">Choose a tone. Response is saved immediately and affects ending tendency.</div>
    <div class="choices">
      ${e.choices.map(c => `
        <button class="choice" data-tone="${c.tone}" ${canRespond ? '' : 'disabled'}>
          <div class="tone">${c.tone}</div>
          <div>${escapeHtml(c.text)}</div>
        </button>`).join('')}
    </div>`;

  const visitBtn = document.getElementById('visitBtn');
  const deductionBtn = document.getElementById('deductionBtn');
  if (visitBtn) visitBtn.addEventListener('click', unlockVisit);
  if (deductionBtn) deductionBtn.addEventListener('click', unlockDeduction);
  document.querySelectorAll('.choice').forEach(btn => btn.addEventListener('click', () => respond(btn.dataset.tone)));
}

function escapeHtml(s) {
  return String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
}

async function refresh(selectId = state.selectedId) {
  state.data = await api('/api/state');
  renderStats();
  renderList();
  if (selectId) await selectEcho(selectId, false);
  else renderPhoneHome();
}

async function selectEcho(id, rerenderList = true) {
  state.selectedId = id;
  state.selectedEcho = await api(`/api/echo/${id}`);
  if (rerenderList) renderList();
  renderEcho();
}

async function unlockVisit() {
  if (!state.selectedId) return;
  try {
    const r = await api('/api/unlock/visit', { method: 'POST', body: JSON.stringify({ echo_id: state.selectedId }) });
    toast(`Unlocked by visit (${r.distance_m.toFixed(1)}m)`);
    await refresh(state.selectedId);
    document.querySelector('.choice:not(:disabled)')?.focus();
  } catch (e) { toast(e.message); }
}

async function unlockDeduction() {
  if (!state.selectedId) return;
  try {
    await api('/api/unlock/deduction', { method: 'POST', body: JSON.stringify({ echo_id: state.selectedId }) });
    toast('Unlocked by deduction');
    await refresh(state.selectedId);
    document.querySelector('.choice:not(:disabled)')?.focus();
  } catch (e) { toast(e.message); }
}

async function respond(tone) {
  if (!state.selectedId) return;
  try {
    const r = await api('/api/respond', { method: 'POST', body: JSON.stringify({ echo_id: state.selectedId, tone }) });
    toast(`Saved response. Ending: ${r.ending}`);
    await refresh(state.selectedId);
    document.getElementById('echoDetailTitle').focus();
  } catch (e) { toast(e.message); }
}

async function resetSave() {
  if (!confirm('Reset local save?')) return;
  await api('/api/reset', { method: 'POST', body: '{}' });
  state.selectedId = null;
  state.selectedEcho = null;
  await refresh(null);
  toast('Local save reset');
}

document.getElementById('resetBtn').addEventListener('click', resetSave);
document.querySelectorAll('.nav-btn').forEach(btn => btn.addEventListener('click', () => {
  document.querySelectorAll('.nav-btn').forEach(b => b.classList.toggle('active', b === btn));
  if (btn.dataset.screen !== 'inbox') toast(`${btn.dataset.screen} view is represented in this prototype detail panel.`);
}));

refresh().catch(err => {
  document.getElementById('detailContent').textContent = err.message;
});
