const MODULES = {
  clients: {
    title: 'Clients', fields: [
      ['name','Client name','text',true], ['email','Email','text'], ['phone','Phone','text'],
      ['address','Address','textarea'], ['tax_ref','Tax / company reference','text'], ['notes','Notes','textarea']
    ], columns: ['name','email','phone','tax_ref']
  },
  invoices: {
    title: 'Invoices', fields: [
      ['invoice_no','Invoice number','text',true], ['client_id','Client ID','number',true], ['issue_date','Issue date','date',true],
      ['due_date','Due date','date'], ['amount','Total amount (£)','number',true], ['description','Description','textarea'], ['notes','Notes','textarea']
    ], columns: ['invoice_no','client_name','issue_date','due_date','amount','paid','outstanding','status'],
    labels: {client_name:'Client', invoice_no:'Invoice #'}
  },
  payments: {
    title: 'Payments', fields: [
      ['invoice_id','Invoice ID','number',true], ['date','Payment date','date',true], ['amount','Amount (£)','number',true],
      ['method','Method','select',false,['Bank transfer','Cash','Card','Other']], ['notes','Notes','textarea']
    ], columns: ['invoice_id','date','amount','method','notes'], labels:{invoice_id:'Invoice ID'}
  }
};
const SUMMARY_CARDS = [
  ['clients','Clients'], ['invoices','Invoices'], ['payments','Payments recorded'],
  ['total_invoiced','Total invoiced £'], ['total_paid','Total paid £'], ['total_outstanding','Outstanding £'],
  ['invoices_outstanding','Unpaid invoices'], ['invoices_overdue','Overdue invoices']
];
let current = 'clients', editId = null, cache = {};
async function api(path, opts = {}) {
  const res = await fetch(path, {headers:{'Content-Type':'application/json'}, ...opts});
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || ('Request failed: ' + res.status));
  return data;
}
function el(tag, attrs={}, children=[]) {
  const node = document.createElement(tag);
  for (const [k,v] of Object.entries(attrs)) {
    if (v === null || v === undefined) continue;
    if (k === 'class') node.className = v;
    else if (k.startsWith('on')) node.addEventListener(k.slice(2).toLowerCase(), v);
    else node.setAttribute(k, v);
  }
  for (const c of [].concat(children)) node.append(c);
  return node;
}
async function loadSummary() {
  const s = await api('/api/summary');
  const cards = SUMMARY_CARDS.map(([k,label]) => el('div',{class:'card'},[el('div',{class:'num'},String(s[k] ?? 0)),el('div',{class:'label'},label)]));
  const box = document.getElementById('summary'); box.innerHTML = ''; box.append(el('h2',{},'Dashboard'), el('div',{class:'cards'},cards));
}
function renderTabs() {
  const nav = document.getElementById('tabs'); nav.innerHTML='';
  for (const [k,m] of Object.entries(MODULES)) nav.append(el('button',{type:'button',class:k===current?'active':'',onclick:()=>selectModule(k)},m.title));
}
function buildForm() {
  const mod=MODULES[current];
  document.getElementById('formTitle').textContent = editId ? ('Edit ' + mod.title + ' #' + editId) : ('Add ' + mod.title);
  const form=document.getElementById('recordForm'); form.innerHTML='';
  for (const [name,label,type,required,options] of mod.fields) {
    const field=el('label',{},label + (required?' *':''));
    let input;
    if (type==='textarea') input=el('textarea',{name,required:required?'':null});
    else if (type==='select'){ input=el('select',{name}); for(const o of options) input.append(el('option',{value:o},o)); }
    else input=el('input',{name,type,required:required?'':null,step:type==='number'?'any':null});
    field.append(input); form.append(field);
  }
  const actions=el('div',{class:'form-actions'});
  actions.append(el('button',{class:'btn',type:'submit'},editId?'Save changes':'Add record'));
  if(editId) actions.append(el('button',{class:'btn ghost',type:'button',onclick:()=>{editId=null;buildForm();}},'Cancel edit'));
  form.append(actions);
  if(editId && cache[current]){ const row=cache[current].find(r=>r.id===editId); if(row) for(const [name] of mod.fields){ const inp=form.elements[name]; if(inp&&row[name]!==undefined&&row[name]!==null) inp.value=row[name]; } }
}
function renderList() {
  const mod=MODULES[current]; const rows=cache[current]||[];
  const wrap=document.getElementById('list'); wrap.innerHTML='';
  const title=document.getElementById('moduleTitle'); title.innerHTML=''; title.append(el('h2',{style:'margin-top:18px'},mod.title+' ('+rows.length+')'));
  if(!rows.length){ wrap.append(el('p',{class:'empty'},'No records yet. Add one above.')); return; }
  const table=el('table'); const thead=el('thead'); const hr=el('tr');
  for(const c of mod.columns) hr.append(el('th',{},mod.labels?.[c]||c.replaceAll('_',' ')));
  hr.append(el('th',{},'Actions')); thead.append(hr); table.append(thead);
  const tbody=el('tbody');
  for(const row of rows){
    const tr=el('tr');
    for(const c of mod.columns){ let v=row[c]??''; tr.append(el('td',{},String(v).length>120?String(v).slice(0,117)+'…':String(v))); }
    const actions=el('td',{class:'actions'});
    actions.append(el('button',{class:'btn ghost',type:'button',onclick:()=>{editId=row.id;buildForm();window.scrollTo({top:document.getElementById('formWrap').offsetTop-80,behavior:'smooth'});}},'Edit'));
    actions.append(document.createTextNode(' '));
    actions.append(el('button',{class:'btn danger',type:'button',onclick:()=>deleteRow(row.id)},'Delete'));
    tr.append(actions); tbody.append(tr);
  }
  table.append(tbody); wrap.append(el('div',{class:'tableWrap'},table));
}
async function loadModule(){
  cache[current] = await api(current === 'invoices' ? '/api/invoices/enriched' : '/api/' + current);
  renderTabs(); buildForm(); renderList();
}
async function selectModule(k){ current=k; editId=null; await loadModule(); }
async function deleteRow(id){ if(!confirm('Delete record #'+id+'? This cannot be undone.')) return; try{ await api('/api/'+current+'/'+id,{method:'DELETE'}); await refresh(); }catch(err){ alert(err.message); } }
async function submitForm(e){
  e.preventDefault(); const form=e.target; const data={};
  for(const [name] of MODULES[current].fields){ const v=form.elements[name]?.value; if(v!==undefined&&v!=='') data[name]=v; }
  try{
    if(editId) await api('/api/'+current+'/'+editId,{method:'PUT',body:JSON.stringify(data)});
    else await api('/api/'+current,{method:'POST',body:JSON.stringify(data)});
    editId=null; form.reset(); await refresh();
  }catch(err){ alert(err.message); }
}
function showError(msg){ let n=document.getElementById('globalError'); if(!n){ n=el('p',{id:'globalError',class:'error'}); document.querySelector('main').prepend(n); } n.textContent=msg||''; }
async function refresh(){ try{ showError(''); await Promise.all([loadSummary(),loadModule()]); }catch(err){ showError('Error: '+err.message); } }
document.getElementById('recordForm').addEventListener('submit', submitForm);
document.getElementById('exportBtn').addEventListener('click',()=>{ window.location.href='/api/export'; });
refresh();
if('serviceWorker' in navigator) navigator.serviceWorker.register('/sw.js').catch(()=>{});
