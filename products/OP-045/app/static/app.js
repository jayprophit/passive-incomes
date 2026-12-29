const MODULES = {
  workers: {
    title: 'Workers', fields: [
      ['name','Name','text',true], ['role','Role','text'], ['team','Team','text'], ['phone','Phone','text'],
      ['active','Active','select',false,['1','0']]
    ], columns: ['name','role','team','phone','active'], labels: {active:'Active'}
  },
  training: {
    title: 'Training', fields: [
      ['worker_id','Worker ID','number',true], ['course','Course / qualification','text',true], ['completed','Completed','date'],
      ['expires','Expires','date'], ['notes','Notes','textarea']
    ], columns: ['worker_id','course','completed','expires','notes'], labels:{worker_id:'Worker ID'}
  },
  assets: {
    title: 'Assets', fields: [
      ['name','Asset / equipment','text',true], ['category','Category','text'], ['serial','Serial','text'],
      ['purchase_date','Purchase date','date'], ['purchase_cost','Purchase cost','number'],
      ['status','Status','select',false,['In use','In store','In repair','Retired']], ['location','Location','text'],
      ['next_service','Next service','date'], ['notes','Notes','textarea']
    ], columns: ['name','category','serial','purchase_date','purchase_cost','status','location','next_service','notes']
  },
  mileage: {
    title: 'Mileage', fields: [
      ['date','Date','date',true], ['driver','Driver','text'], ['journey','Journey / client','text'], ['purpose','Purpose','text'],
      ['miles','Miles','number',true], ['rate','Rate (£/mile)','number'], ['notes','Notes','textarea']
    ], columns: ['date','driver','journey','purpose','miles','rate','cost','notes']
  },
  site_diary: {
    title: 'Site diary', fields: [
      ['date','Date','date',true], ['site','Site / project','text',true], ['supervisor','Supervisor','text'], ['weather','Weather','text'],
      ['workers','Workers on site','number'], ['summary','Work completed','textarea'], ['issues','Issues / instructions','textarea'],
      ['signed_off','Signed off','select',false,['0','1']]
    ], columns: ['date','site','supervisor','weather','workers','summary','issues','signed_off'], labels:{signed_off:'Signed off'}
  }
};
const SUMMARY_CARDS = [
  ['workers_active','Active workers'], ['workers','Workers total'], ['training_records','Training records'],
  ['training_expiring_soon','Training expiring (30d)'], ['training_expired','Training expired'],
  ['assets','Assets'], ['assets_due_service','Service due (30d)'], ['mileage_entries','Mileage entries'],
  ['mileage_total_miles','Business miles'], ['mileage_total_cost','Mileage cost £'], ['site_diary_entries','Diary entries'],
  ['site_diary_unsigned','Diary unsigned']
];
let current = 'workers';
let editId = null;
let cache = {};

async function api(path, opts = {}) {
  const res = await fetch(path, { headers: { 'Content-Type': 'application/json' }, ...opts });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || ('Request failed: ' + res.status));
  return data;
}
function el(tag, attrs = {}, children = []) {
  const node = document.createElement(tag);
  for (const [k,v] of Object.entries(attrs)) {
    if (k === 'class') node.className = v;
    else if (k.startsWith('on')) node.addEventListener(k.slice(2).toLowerCase(), v);
    else node.setAttribute(k, v);
  }
  for (const c of [].concat(children)) node.append(c);
  return node;
}
async function loadSummary() {
  const s = await api('/api/summary');
  const cards = SUMMARY_CARDS.map(([key,label]) => el('div',{class:'card'},[el('div',{class:'num'},String(s[key] ?? 0)),el('div',{class:'label'},label)]));
  const box = document.getElementById('summary');
  box.innerHTML = '';
  box.append(el('h2',{},'Dashboard'), el('div',{class:'cards'},cards));
}
function renderTabs() {
  const nav = document.getElementById('tabs'); nav.innerHTML = '';
  for (const [key, mod] of Object.entries(MODULES)) {
    nav.append(el('button', {type:'button', class: key === current ? 'active' : '', onclick: () => selectModule(key)}, mod.title));
  }
}
function buildForm() {
  const mod = MODULES[current];
  document.getElementById('formTitle').textContent = editId ? ('Edit ' + mod.title + ' #' + editId) : ('Add ' + mod.title);
  const form = document.getElementById('recordForm'); form.innerHTML = '';
  for (const [name,label,type,required,options] of mod.fields) {
    const field = el('label',{},label + (required ? ' *' : ''));
    let input;
    if (type === 'textarea') input = el('textarea',{name, required: required ? '' : null});
    else if (type === 'select') {
      input = el('select',{name});
      for (const opt of options) input.append(el('option',{value:opt}, opt === '1' ? 'Yes' : opt === '0' ? 'No' : opt));
    } else input = el('input',{name, type, required: required ? '' : null, step: type === 'number' ? 'any' : null});
    field.append(input); form.append(field);
  }
  const actions = el('div',{class:'form-actions'});
  actions.append(el('button',{class:'btn',type:'submit'}, editId ? 'Save changes' : 'Add record'));
  if (editId) actions.append(el('button',{class:'btn ghost',type:'button',onclick: () => { editId = null; buildForm(); }},'Cancel edit'));
  form.append(actions);
  if (editId && cache[current]) {
    const row = cache[current].find(r => r.id === editId);
    if (row) for (const [name,,,,] of mod.fields) { const inp = form.elements[name]; if (inp && row[name] !== undefined && row[name] !== null) inp.value = row[name]; }
  }
}
function renderList() {
  const mod = MODULES[current]; const rows = cache[current] || [];
  const wrap = document.getElementById('list'); wrap.innerHTML = '';
  document.getElementById('moduleTitle').innerHTML = '';
  document.getElementById('moduleTitle').append(el('h2',{style:'margin-top:18px'}, mod.title + ' (' + rows.length + ')'));
  if (!rows.length) { wrap.append(el('p',{class:'empty'},'No records yet. Add one above.')); return; }
  const table = el('table');
  const thead = el('thead'); const hr = el('tr');
  for (const c of mod.columns) hr.append(el('th',{}, (mod.labels?.[c] || c.replaceAll('_',' '))));
  hr.append(el('th',{},'Actions')); thead.append(hr); table.append(thead);
  const tbody = el('tbody');
  for (const row of rows) {
    const tr = el('tr');
    for (const c of mod.columns) {
      let val = row[c] ?? '';
      if (['active','signed_off'].includes(c)) val = String(val) === '1' ? 'Yes' : 'No';
      tr.append(el('td',{}, String(val).length > 120 ? String(val).slice(0,117)+'…' : String(val)));
    }
    const actions = el('td',{class:'actions'});
    actions.append(el('button',{class:'btn ghost',type:'button',onclick: () => { editId = row.id; buildForm(); window.scrollTo({top: document.getElementById('formWrap').offsetTop - 80, behavior:'smooth'}); }},'Edit'));
    actions.append(document.createTextNode(' '));
    actions.append(el('button',{class:'btn danger',type:'button',onclick: () => deleteRow(row.id)},'Delete'));
    tr.append(actions); tbody.append(tr);
  }
  table.append(tbody); wrap.append(el('div',{class:'tableWrap'},table));
}
async function loadModule() {
  cache[current] = await api('/api/' + current);
  renderTabs(); buildForm(); renderList();
}
async function selectModule(key) { current = key; editId = null; await loadModule(); }
async function deleteRow(id) {
  if (!confirm('Delete record #' + id + '? This cannot be undone.')) return;
  try { await api('/api/' + current + '/' + id, {method:'DELETE'}); await refresh(); }
  catch (err) { alert(err.message); }
}
async function submitForm(e) {
  e.preventDefault();
  const form = e.target;
  const data = {};
  for (const [name] of MODULES[current].fields) { const v = form.elements[name]?.value; if (v !== undefined && v !== '') data[name] = v; }
  try {
    if (editId) await api('/api/' + current + '/' + editId, {method:'PUT', body: JSON.stringify(data)});
    else await api('/api/' + current, {method:'POST', body: JSON.stringify(data)});
    editId = null;
    form.reset();
    await refresh();
  } catch (err) { alert(err.message); }
}
function showError(msg) {
  let node = document.getElementById('globalError');
  if (!node) { node = el('p',{id:'globalError',class:'error'}); document.querySelector('main').prepend(node); }
  node.textContent = msg || '';
}
async function refresh() {
  try { showError(''); await Promise.all([loadSummary(), loadModule()]); }
  catch (err) { showError('Error: ' + err.message); }
}
document.getElementById('recordForm').addEventListener('submit', submitForm);
document.getElementById('exportBtn').addEventListener('click', () => { window.location.href = '/api/export'; });
refresh();
if ('serviceWorker' in navigator) navigator.serviceWorker.register('/sw.js').catch(() => {});
