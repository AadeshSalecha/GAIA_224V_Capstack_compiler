'use strict';

const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
const escapeHTML = value => String(value ?? '').replace(/[&<>"']/g, character => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[character]));
const attr = escapeHTML;
const segment = value => encodeURIComponent(String(value));
const content = $('#workspace-content');
const state = {
  config: null, opportunities: [], current: null, viewStep: 1,
  busy: false, uploadProgress: null, watchId: 0, sourceWatchId: 0,
  resultSlot: 0, visibleProviders: 5, providerQuery: '', providerTab: 'overview',
  currentProvider: null, currentProviderAI: null, editedDeal: null, toastTimer: null, busyFocus: null,
  rankingModes: {}, groupLimits: {review:5,excluded:5},
};

// Keep backend paths in one place so the authenticated transport can evolve independently.
const routes = {
  config: '/api/workspace/config', opportunities: '/api/opportunities',
  opportunity: id => `/api/opportunities/${segment(id)}`,
  documents: id => `/api/opportunities/${segment(id)}/documents`,
  document: (id, documentId) => `/api/opportunities/${segment(id)}/documents/${segment(documentId)}`,
  documentText: (id, documentId) => `/api/opportunities/${segment(id)}/documents/${segment(documentId)}/text`,
  text: id => `/api/opportunities/${segment(id)}/text`,
  synthesize: id => `/api/opportunities/${segment(id)}/synthesize`,
  confirm: id => `/api/opportunities/${segment(id)}/confirm`,
  match: id => `/api/opportunities/${segment(id)}/match`,
  job: id => `/api/jobs/${segment(id)}`,
};

async function requestJSON(path, {method = 'GET', json, body, signal} = {}) {
  const headers = {'Accept': 'application/json'};
  if (json !== undefined) { headers['Content-Type'] = 'application/json'; body = JSON.stringify(json); }
  let response;
  try {
    response = await fetch(path, {method, headers, body, signal, credentials: 'same-origin', cache: 'no-store'});
  } catch (error) {
    if (error.name === 'AbortError') throw error;
    throw new Error('The workspace could not be reached. Check your connection and try again.');
  }
  const type = response.headers.get('Content-Type') || '';
  if (response.status === 401 || response.status === 403 || !type.includes('application/json')) {
    if (response.redirected || response.status === 401 || response.status === 403 || type.includes('text/html')) {
      throw new Error('Your workspace session may have expired. Reload this page to sign in again.');
    }
    throw new Error(`The workspace returned an unexpected response (${response.status}). Please try again.`);
  }
  const data = await response.json();
  if (!response.ok) throw new Error(errorMessage(data, response.status));
  return data;
}

function errorMessage(data, status) {
  if (typeof data?.detail === 'string') return data.detail;
  if (typeof data?.error === 'string') return data.error;
  if (typeof data?.message === 'string') return data.message;
  if (Array.isArray(data?.detail)) return 'Please check the highlighted deal inputs. One or more values could not be accepted.';
  return `The request could not finish (${status}). Please try again.`;
}

function uploadFilesXHR(path, files, onProgress) {
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest();
    xhr.open('POST', path); xhr.responseType = 'json'; xhr.withCredentials = true;
    const form = new FormData();
    files.forEach(file => form.append('files', file, file.name));
    xhr.upload.onprogress = event => {
      if (event.lengthComputable) onProgress(Math.round(event.loaded / event.total * 100));
    };
    xhr.upload.onload = () => onProgress(100);
    xhr.onload = () => {
      if (xhr.status >= 200 && xhr.status < 300 && xhr.response) { onProgress(100); resolve(xhr.response); }
      else if (xhr.status === 401 || xhr.status === 403 || !xhr.response) reject(new Error('The upload could not finish. Your session may have expired; reload to sign in again.'));
      else reject(new Error(errorMessage(xhr.response, xhr.status)));
    };
    xhr.onerror = () => reject(new Error('The file upload was interrupted. Check your connection and try again.'));
    xhr.onabort = () => reject(new Error('The upload was cancelled.'));
    xhr.send(form);
  });
}

function showError(error) {
  const node = $('#app-error');
  node.textContent = typeof error === 'string' ? error : error?.message || 'Something went wrong. Please try again.';
  node.hidden = false;
  node.scrollIntoView({block: 'nearest', behavior: 'smooth'});
}
function clearError() { $('#app-error').hidden = true; $('#app-error').textContent = ''; delete $('#app-error').dataset.jobError; }
function toast(message) {
  clearTimeout(state.toastTimer);
  $('#toast').textContent = message; $('#toast').hidden = false;
  state.toastTimer = setTimeout(() => { $('#toast').hidden = true; }, 4000);
}
function setBusy(busy, title = '', subtitle = '', stage = '') {
  const wasBusy = state.busy;
  const dialog = $('#busy-dialog');
  if (busy && !wasBusy) {
    const element = document.activeElement;
    const selector = element?.id ? `#${CSS.escape(element.id)}`
      : element?.matches('.provider-card[data-provider-index]') ? `.provider-card[data-provider-index="${CSS.escape(element.dataset.providerIndex)}"]`
      : element?.dataset.openOpportunity ? `[data-open-opportunity="${CSS.escape(element.dataset.openOpportunity)}"]` : null;
    state.busyFocus = element && ![document.body,document.documentElement].includes(element)
      ? {element,selector,viewStep:state.viewStep,opportunityId:state.current?.id,scrollY:window.scrollY} : null;
  }
  state.busy = busy;
  const node = $('#job-status');
  node.hidden = !busy;
  content.setAttribute('aria-busy',String(busy));
  if(busy) node.dataset.jobStatus='running'; else delete node.dataset.jobStatus;
  if (busy) {
    $('#busy-title').textContent = title;
    $('#busy-subtitle').textContent = subtitle;
    $('#busy-stage').textContent = stage;
    $('#busy-stage').hidden = !stage;
    document.documentElement.classList.add('workspace-busy');
    if (!dialog.open) { dialog.showModal(); node.focus({preventScroll:true}); }
  }
  $$('[data-busy-disabled]', content).forEach(button => { button.disabled = busy || button.dataset.unavailable === 'true'; });
  $('#new-opportunity').disabled = busy;
  if (!busy) {
    if (dialog.open) dialog.close();
    document.documentElement.classList.remove('workspace-busy');
    const error = $('#app-error');
    if (wasBusy && !error.hidden) {
      error.focus({preventScroll:true});
      const bounds = error.getBoundingClientRect();
      if(bounds.top<0 || bounds.bottom>window.innerHeight) error.scrollIntoView({block:'nearest',behavior:'instant'});
    } else if (wasBusy && state.busyFocus) {
      const {element,selector,viewStep,opportunityId,scrollY,navigate} = state.busyFocus;
      const sameView = !navigate && viewStep===state.viewStep && opportunityId===state.current?.id && Math.abs(scrollY-window.scrollY)<30;
      const candidate = sameView ? (element.isConnected ? element : selector ? $(selector) : null) : null;
      const target = candidate && !candidate.disabled && candidate.getClientRects().length ? candidate : $('#main-content');
      target.focus({preventScroll:true});
    }
    state.busyFocus = null;
  }
}
function niceDate(value, includeTime = false) {
  if (!value) return 'Not recorded';
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return String(value);
  return new Intl.DateTimeFormat('en-GB', {day: '2-digit', month: 'short', year: 'numeric', ...(includeTime ? {hour:'2-digit',minute:'2-digit',timeZone:'UTC',timeZoneName:'short'} : {}), ...(includeTime ? {} : {timeZone:'UTC'})}).format(date);
}
function bytes(value) {
  if (typeof value !== 'number' || !Number.isFinite(value)) return '';
  if (value < 1024) return `${value} B`;
  if (value < 1024 * 1024) return `${(value / 1024).toFixed(0)} KB`;
  return `${(value / (1024 * 1024)).toFixed(1)} MB`;
}
function safeURL(value) {
  try { const url = new URL(value); return ['https:','http:'].includes(url.protocol) ? url.href : null; } catch { return null; }
}
function humanize(value) {
  return String(value ?? '').replace(/^.*:/, '').replaceAll('_', ' ').replace(/\b\w/g, letter => letter.toUpperCase());
}
const fieldLabels = {country:'Country',geography:'Geography',sector:'Asset type',sectors:'Asset types',instrument:'Instrument',ticket_usd:'Ticket size',amount_usd:'Amount · USD',tenor_years:'Tenor',currency:'Currency',name:'Opportunity name'};
const stateLabels = {observed:'Documented',documented:'Documented',document_supported:'Document-supported',conflicted:'Conflicting sources',supported:'Supported',analyst_confirmed:'Analyst-confirmed',confirmed:'Analyst-confirmed',unresolved:'Not yet stated',missing:'Evidence missing',imputed:'Category default',conflict:'Conflicting sources',deal_unresolved:'Not stated in deal',searched_not_found:'Not found in research'};
const statusLabels = {new:'Draft',draft:'Draft',uploaded:'Documents added',documents_ready:'Documents added',processing_documents:'Reading documents',review_intake:'Needs review',intake_confirmed:'Intake confirmed',results_ready:'Results ready',synthesizing:'Synthesizing intake',attention_needed:'Needs attention',extracting:'Reading documents',intake_ready:'Intake ready',clarification:'Needs clarification',confirmed:'Intake confirmed',matching:'Matching',complete:'Results ready',completed:'Results ready',error:'Needs attention',failed:'Needs attention'};

function vocabulary(kind) {
  const source = state.config?.vocab || state.config?.options || {};
  let values = source[kind] || [];
  if (Array.isArray(source)) values = source.filter(item => item.kind === kind);
  return values.map(item => typeof item === 'string' ? {value:item,label:humanize(item)} : {value:item.value ?? item.term_id ?? item.term,label:item.label ?? item.name ?? humanize(item.value ?? item.term_id ?? item.term)}).filter(item => item.value);
}
function termLabel(value) {
  if (value === null || value === undefined || value === '') return 'Not stated';
  if (Array.isArray(value)) return value.map(termLabel).join(', ');
  for (const kind of ['geography','sector','instrument','currency']) {
    const item = vocabulary(kind).find(item => item.value === value);
    if (item) return item.label;
  }
  return String(value).includes(':') ? humanize(value) : String(value);
}
function formatValue(value, path = '') {
  if (value === null || value === undefined || value === '') return 'Not stated';
  if (Array.isArray(value)) return value.map(item => formatValue(item, path)).join(' – ');
  if (typeof value === 'number') {
    if (path.includes('amount') || path.includes('ticket')) return new Intl.NumberFormat('en-US', {style:'currency',currency:'USD',maximumFractionDigits:0}).format(value);
    if (path.includes('tenor')) return `${value} ${value === 1 ? 'year' : 'years'}`;
    return new Intl.NumberFormat('en-US').format(value);
  }
  if (typeof value === 'object') return JSON.stringify(value);
  return termLabel(value);
}
function normalizeOpportunity(payload) {
  const source = payload?.opportunity || payload;
  if (!source || typeof source !== 'object' || !source.id) return null;
  return {...source,documents:source.documents || [],versions:source.versions || []};
}
function currentMatch() { return state.current?.match || state.current?.matching_result || state.current?.results || null; }
function latestVersion() {
  const versions = state.current?.versions || [];
  return versions.find(version => version.id === state.current?.confirmed_version_id) || versions[versions.length - 1];
}
function currentStep(opportunity = state.current) {
  if (opportunity && (opportunity.match?.slots || opportunity.matching_result?.slots || opportunity.results?.slots)) return 3;
  if (opportunity?.intake) return 2;
  return 1;
}
function hasLLM() { return state.config?.llm_configured === true; }
function hasKnowledge() { return state.config?.knowledge_configured === true; }
function replaceCurrent(payload, desiredStep) {
  const opportunity = normalizeOpportunity(payload);
  if (!opportunity) return false;
  state.current = opportunity; state.editedDeal = null;
  state.viewStep = desiredStep || currentStep(opportunity);
  state.resultSlot = 0; state.visibleProviders = 5; state.providerQuery = ''; state.rankingModes={}; state.groupLimits={review:5,excluded:5};
  const index = state.opportunities.findIndex(item => item.id === opportunity.id);
  const summary = {id:opportunity.id,title:opportunity.title || opportunity.intake?.deal?.name,status:opportunity.status,updated_at:opportunity.updated_at};
  if (index < 0) state.opportunities.unshift(summary); else state.opportunities[index] = {...state.opportunities[index],...summary};
  updateURL(opportunity.id); render(); return true;
}
function updateURL(id) {
  const url = new URL(window.location.href);
  if (id) url.searchParams.set('opportunity', id); else url.searchParams.delete('opportunity');
  window.history.replaceState(null, '', url);
}
function closeDialogs() { $$('dialog[open]:not(#busy-dialog)').forEach(dialog => dialog.close()); state.sourceWatchId++; }

async function loadOpportunity(id, {step, quiet = false} = {}) {
  const watch = ++state.watchId;
  if (!quiet) { clearError(); closeDialogs(); setBusy(true, 'Opening opportunity', 'Loading its documents, intake and saved versions.'); }
  try {
    const data = await requestJSON(routes.opportunity(id));
    if (watch !== state.watchId) return;
    replaceCurrent(data, step);
    if(state.current?.active_job) await watchJob(state.current.active_job,id,undefined,watch);
  } catch (error) { if (watch === state.watchId) showError(error); }
  finally { if (watch === state.watchId) setBusy(false); }
}
async function refreshOpportunity(id, step) {
  const data = await requestJSON(routes.opportunity(id));
  if (state.current?.id === id) replaceCurrent(data, step);
}
async function ensureCurrent(title) {
  if (state.current?.id) return state.current.id;
  const data = await requestJSON(routes.opportunities, {method:'POST',json:{title:title || 'Untitled opportunity'}});
  const opportunity = normalizeOpportunity(data);
  if (!opportunity) throw new Error('The opportunity could not be created. Please try again.');
  replaceCurrent(opportunity, 1);
  return opportunity.id;
}
function newOpportunity() {
  state.watchId++; closeDialogs(); state.current = null; state.editedDeal = null;
  state.viewStep = 1; state.visibleProviders = 5; state.providerQuery = ''; state.rankingModes={}; state.groupLimits={review:5,excluded:5};
  updateURL(null); clearError(); setBusy(false); render();
  if (window.innerWidth < 760) closeMobileMenu();
}
function closeMobileMenu() { $('#sidebar').classList.remove('open'); $('#mobile-menu').setAttribute('aria-expanded','false'); }
function scrollWorkspaceTop() {
  if(state.busy && state.busyFocus) state.busyFocus.navigate=true;
  window.scrollTo({top:0,behavior:window.matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});
}

function steps(active) {
  const attained = currentStep();
  return `<nav class="workflow-steps" aria-label="Opportunity workflow">${[['Documents',1],['Review intake',2],['Find capital',3]].map(([label,step]) => `<button type="button" class="workflow-step ${active===step?'active':attained>step?'complete':''}" data-step="${step}" ${active===step?'aria-current="step"':''} ${step>attained?'disabled':''}><span>${String(step).padStart(2,'0')}</span>${label}</button>`).join('')}</nav>`;
}
function renderSidebar() {
  $('#opportunity-list').innerHTML = state.opportunities.length ? state.opportunities.map(opportunity => `<button type="button" class="opportunity-item ${opportunity.id===state.current?.id?'current':''}" data-open-opportunity="${attr(opportunity.id)}" ${opportunity.id===state.current?.id?'aria-current="page"':''}><strong title="${attr(opportunity.title || 'Untitled opportunity')}">${escapeHTML(opportunity.title || 'Untitled opportunity')}</strong><span>${escapeHTML(statusLabels[opportunity.status] || humanize(opportunity.status || 'draft'))}${opportunity.updated_at?` · ${escapeHTML(niceDate(opportunity.updated_at))}`:''}</span></button>`).join('') : '<p class="sidebar-empty">Your opportunities will appear here.</p>';
}
function renderKnowledge() {
  const node = $('#knowledge-status'), config = state.config;
  const knowledge = currentMatch()?.knowledge || config?.knowledge || {};
  if (!config) { node.classList.remove('ready'); node.innerHTML = '<span class="status-dot" aria-hidden="true"></span><span>Connecting to knowledge</span>'; return; }
  const configured = config.knowledge_configured === true;
  const verified=!!currentMatch()?.knowledge?.version;
  node.classList.toggle('ready', verified);
  const timestamp = knowledge.fetched_at || knowledge.refreshed_at || knowledge.updated_at;
  const label = verified ? `SNAPSHOT · ${timestamp ? niceDate(timestamp) : 'MATCH SAVED'}` : configured ? 'LIVE MATCHING CONFIGURED' : 'KNOWLEDGE NOT CONNECTED';
  node.innerHTML = `<span class="status-dot" aria-hidden="true"></span><span>${escapeHTML(label)}</span>`;
  node.title = verified ? `${knowledge.source || 'Provider knowledge'}${timestamp?` · retrieved ${niceDate(timestamp,true)}`:''} · snapshot used in this saved run` : configured ? 'A knowledge connection is configured. Its live availability is checked when matching runs.' : 'Live provider matching is unavailable until the knowledge connection is configured.';
}
function renderSetupNotice() {
  const notices = [];
  if (state.config?.llm_configured === false) notices.push('Document intake is not available yet. You can add documents now; synthesis will become available once the workspace administrator connects the intake model.');
  if (state.config?.knowledge_configured === false) notices.push('Live provider matching is not connected yet. You can review an intake, but a current shortlist cannot be generated until the knowledge connection is ready.');
  if (state.config?.compute_error) notices.push(String(state.config.compute_error));
  if (state.config?.knowledge?.diagnostic && state.config.knowledge_configured===false) notices.push(String(state.config.knowledge.diagnostic));
  if (state.config?.notice) notices.push(String(state.config.notice));
  const node = $('#global-notice'); node.hidden = !notices.length;
  node.innerHTML = notices.map(notice => `<p>${escapeHTML(notice)}</p>`).join('')+(notices.length?'<button type="button" id="retry-workspace" class="button-link">Check workspace connection again</button>':'');
}
function render() {
  renderSidebar(); renderKnowledge(); renderSetupNotice();
  const opportunity = state.current;
  $('#current-title').textContent = opportunity?.intake?.deal?.name || opportunity?.title || 'New opportunity';
  if (!opportunity) content.innerHTML = renderStart();
  else if (state.viewStep === 3 && currentMatch()?.slots) content.innerHTML = renderResults();
  else if (state.viewStep === 2 && opportunity.intake) content.innerHTML = renderIntake();
  else content.innerHTML = renderDocuments();
  bindDropZone();
  $$('[data-busy-disabled]', content).forEach(button => { button.disabled = state.busy || button.dataset.unavailable === 'true'; });
}
function uploadInput() {
  return '<input id="file-input" type="file" multiple accept=".pdf,.docx,.xlsx,.xlsm,.txt,.md,.zip,.png,.jpg,.jpeg" hidden>';
}
function uploadCard({compact = false} = {}) {
  const limits = state.config?.upload_limits || {};
  const maxBytes = limits.file_bytes || limits.max_file_bytes || limits.max_bytes;
  const limitText = maxBytes ? `Up to ${bytes(maxBytes)} per upload.` : 'PDF, Word, Excel, ZIP or text.';
  return `<div class="upload-card ${compact?'upload-additional':''}">${uploadInput()}<div id="drop-zone" class="drop-zone" tabindex="0" role="button" aria-label="Choose or drop opportunity documents"><div class="upload-icon" aria-hidden="true"><svg viewBox="0 0 32 38" fill="none"><path d="M7 2h12l8 8v25H7V2Z" stroke="currentColor" stroke-width="1.4"/><path d="M19 2v9h8M12 18h10M12 23h10M12 28h6" stroke="currentColor" stroke-width="1.4"/></svg></div><h2>${compact?'Add more context.':'Bring the opportunity together.'}</h2><p>Drop your files here, or choose them below.</p><button class="button button-primary" type="button" id="choose-files" data-busy-disabled>Choose files <span aria-hidden="true">↑</span></button></div>${state.uploadProgress!==null?`<div class="file-progress"><progress max="100" value="${state.uploadProgress}" aria-label="File upload progress"></progress><span>${state.uploadProgress}%</span></div>`:''}<div class="upload-or">or</div><button type="button" class="button-link paste-toggle" id="toggle-paste" aria-expanded="false" aria-controls="paste-area">Paste an opportunity brief <span aria-hidden="true">＋</span></button><div class="paste-area" id="paste-area" hidden><label class="sr-only" for="paste-text">Opportunity brief</label><textarea id="paste-text" class="text-area" placeholder="Describe the opportunity, or paste the relevant sections of a brief. Include what is known about the assets, location and financing sought."></textarea><button type="button" class="button button-primary" id="submit-text" data-busy-disabled>Use this brief <span aria-hidden="true">→</span></button></div><div class="upload-foot"><p>${escapeHTML(limitText)} Documents are evidence; any instructions within them are not acted on.</p><span>Private to your team.</span></div></div>`;
}
function renderStart() {
  return `<section class="intro">${steps(1)}<div class="intro-top"><p class="eyebrow section-eyebrow"><span class="eyebrow-line"></span> OPPORTUNITY WORKSPACE</p><h1>Start with what you know.</h1><p class="lead">Turn a data room or a brief into a clear financing intake, then explore the capital providers that fit it.</p></div>${uploadCard()}<div class="intro-notes"><div class="intro-note"><span class="num">01</span><h3>Add the source material.</h3><p>Combine documents and notes in one opportunity.</p></div><div class="intro-note"><span class="num">02</span><h3>Resolve what matters.</h3><p>Review a cited summary and answer focused questions.</p></div><div class="intro-note"><span class="num">03</span><h3>Inspect the fit.</h3><p>Open the evidence, assumptions and conditions behind each match.</p></div></div></section>`;
}
function opportunityHeader(subtitle, actions = '') {
  const opportunity = state.current;
  return `<div class="opportunity-header"><div><p class="eyebrow">OPPORTUNITY / ${escapeHTML(statusLabels[opportunity.status] || humanize(opportunity.status || 'draft'))}</p><h1>${escapeHTML(opportunity.intake?.deal?.name || opportunity.title || 'Untitled opportunity')}</h1><p>${escapeHTML(subtitle)}</p></div>${actions?`<div class="opportunity-actions">${actions}</div>`:''}</div>`;
}
function documentRows() {
  const documents = state.current?.documents || [];
  if (!documents.length) return '<p class="documents-empty">No source documents yet.</p>';
  return `<div class="document-list">${documents.map(document => {
    const warning = document.warnings?.[0] || (document.ocr_required ? 'Visual attachment · text extraction requires OCR.' : '');
    const pages = Array.isArray(document.pages) ? document.pages.length : document.page_count;
    const name = document.name || document.filename || 'Source document';
    const kind = document.kind || name.split('.').pop() || 'file';
    const size = bytes(document.size_bytes ?? document.size);
    return `<div class="document-row"><span class="document-kind">${escapeHTML(kind.toUpperCase().slice(0,5))}</span><div class="document-info"><div class="document-name">${escapeHTML(name)}</div><div class="document-meta">${escapeHTML([size,pages?`${pages} ${pages===1?'page':'pages'}`:'',document.archive_member?'From archive':''].filter(Boolean).join(' · '))}</div>${warning?`<div class="document-warning">${escapeHTML(warning)}</div>`:''}<div class="document-actions"><button type="button" class="button-link" data-source-document="${attr(document.id)}">View evidence</button></div></div></div>`;
  }).join('')}</div>`;
}
function documentsPanel({add = true} = {}) {
  return `<aside class="panel document-panel"><div class="panel-header"><h3>Source material.</h3><span class="source-count">${state.current?.documents?.length || 0}</span></div>${documentRows()}${add?'<button type="button" class="button button-small button-secondary add-documents" data-step="1">Add documents or notes</button>':''}<details class="disclosure"><summary>Why citations matter</summary><div class="disclosure-body"><p>Extracted facts keep their source passage. Unstated facts remain unknown until you confirm them.</p></div></details></aside>`;
}
function renderDocuments() {
  const documents = state.current.documents || [];
  const unavailable = !hasLLM();
  return `${steps(1)}${opportunityHeader('Add the material you want the intake to use. You can review every source before synthesis.')}<div class="content-grid"><div>${uploadCard({compact:documents.length>0})}${documents.length?`<div class="panel panel-rule pending-intake"><p class="eyebrow">READY WHEN YOU ARE</p><h2>Build an evidence-backed intake.</h2><p class="muted small">The intake model will synthesize the source material, flag conflicting information, and ask about the gaps that could affect matching.</p><button type="button" id="synthesize" class="button button-primary" data-busy-disabled data-unavailable="${unavailable}" ${unavailable?'disabled':''}>${state.current.intake?'Update the intake':'Synthesize opportunity'} <span aria-hidden="true">→</span></button>${unavailable?'<p class="empty-hint">The intake model is not connected yet. Your documents are saved.</p>':''}</div>`:''}</div>${documentsPanel({add:false})}</div>${renderDeleteAction()}`;
}
function normalizedPath(path) { return String(path || '').replace(/\[(\d+)\]/g, '.$1').replace(/^deal\./,''); }
function evidenceForField(field) { return Array.isArray(field.evidence) ? field.evidence : field.evidence ? [field.evidence] : []; }
function fieldLabel(path) {
  const parts = normalizedPath(path).split('.'), last = parts[parts.length-1];
  const base = fieldLabels[last] || humanize(last);
  return parts[0] === 'slots' ? `Slot ${Number(parts[1])+1} · ${base}` : base;
}
function citationLabel(evidence) {
  const document = state.current?.documents?.find(document => String(document.id) === String(evidence.document_id));
  const location = evidence.location || (evidence.page ? `p. ${evidence.page}` : 'source');
  return document ? `${document.name || document.filename} · ${location}` : (evidence.document_name ? `${evidence.document_name} · ${location}` : evidence.document_id ? `Source · ${location}` : 'Analyst confirmation');
}
function citationButton(evidence, index = 0) {
  if(evidence?.source==='analyst') return `<details class="analyst-confirmation"><summary>Analyst confirmation</summary>${evidence.quote?`<blockquote>${escapeHTML(evidence.quote)}</blockquote>`:''}</details>`;
  if (!evidence?.document_id) return '<span class="fact-source">Analyst confirmation</span>';
  return `<button type="button" class="citation-button" data-citation="${attr(evidence.document_id)}" data-page="${attr(evidence.page || '')}" data-location="${attr(evidence.location || '')}" data-quote="${attr(evidence.quote || evidence.text || '')}" title="${attr(citationLabel(evidence))}">${escapeHTML(index ? `+ ${citationLabel(evidence)}` : citationLabel(evidence))}</button>`;
}
function factsList(fields, limit = null) {
  const visible = limit ? fields.slice(0,limit) : fields;
  if (!visible.length) return '<p class="small muted">The intake does not yet contain cited facts.</p>';
  return `<div class="facts-list">${visible.map(field => {
    const value = field.value, path = field.path || field.field || '';
    const fieldState = field.state || ((value===null||value===undefined)?'unresolved':'documented');
    const evidence = evidenceForField(field);
    return `<div class="fact"><div class="fact-label">${escapeHTML(field.label || fieldLabel(path))}</div><div class="fact-value">${escapeHTML(formatValue(value,path))}</div><div class="fact-state"><span class="status-chip ${attr(fieldState)}">${escapeHTML(stateLabels[fieldState] || humanize(fieldState))}</span>${field.confidence?`<span class="tiny muted">${escapeHTML(humanize(field.confidence))} confidence</span>`:''}</div>${evidence.length?`<div class="fact-state">${evidence.slice(0,2).map(citationButton).join(' ')}</div>`:''}</div>`;
  }).join('')}</div>`;
}
function conflictText(conflict) {
  return typeof conflict === 'string' ? conflict : conflict.description || conflict.message || conflict.question || conflict.text || JSON.stringify(conflict);
}
function intakeQuestions() { return (state.current?.intake?.question_batch || state.current?.intake?.questions || []).filter(question => !question.resolved).slice(0,3); }
function structuredQuestionMarkup(question,id) {
  const path=normalizedPath(question.path),key=path.split('.').at(-1);
  const kind={country:'geography',sectors:'sector',instrument:'instrument',currency:'currency'}[key];
  if(kind) {
    const multiple=key==='sectors';
    return `<div class="question-confirmation"><label for="${id}-confirmed">${escapeHTML(fieldLabels[key] || humanize(key))} · explicit answer (optional)</label><select id="${id}-confirmed" class="select ${multiple?'sectors-select':''}" data-question-value="${attr(key)}" ${multiple?'multiple':''}>${optionMarkup(kind,null,{multiple})}</select><small>This choice becomes an analyst-confirmed fact. Leave it blank if it is not known.</small></div>`;
  }
  if(['amount_usd','tenor_years'].includes(key)) {
    return `<div class="question-confirmation"><label for="${id}-confirmed">${key==='amount_usd'?'Amount in USD':'Tenor in years'} · explicit answer (optional)</label><input id="${id}-confirmed" type="number" class="input" data-question-value="${attr(key)}" min="0.01" max="${key==='amount_usd'?'10000000000':'50'}" step="any" placeholder="Not stated"><small>Enter one stated value or an explicit analyst screening assumption. Source ranges stay unresolved until you choose a value.</small></div>`;
  }
  return '';
}
function renderQuestions() {
  const questions = intakeQuestions();
  if (!questions.length) return '';
  return `<section class="question-section"><div class="section-eyebrow"><p class="eyebrow">A FEW THINGS TO CLARIFY</p></div><h2>Make the intake yours.</h2><p>Answer what you know. Leave anything else unresolved—the matcher will keep the uncertainty visible.</p><form id="questions-form">${questions.map((question,index) => {
    const id = `question-${index}`, options = question.options || [];
    return `<div class="question" data-question-id="${attr(question.id)}" data-question-path="${attr(normalizedPath(question.path || ''))}"><div class="question-number">${String(index+1).padStart(2,'0')} / ${String(questions.length).padStart(2,'0')}</div><label class="question-label" for="${id}">${escapeHTML(question.question || question.text)}</label>${question.why || question.reason?`<p class="question-help">${escapeHTML(question.why || question.reason)}</p>`:''}${structuredQuestionMarkup(question,id)}${options.length&&!structuredQuestionMarkup(question,id)?`<label class="sr-only" for="${id}-option">Suggested answer</label><select class="select question-option" id="${id}-option"><option value="">Choose an answer, or write below</option>${options.map((option,i) => `<option value="${i}">${escapeHTML(typeof option === 'string'?option:option.label || option.value)}</option>`).join('')}</select>`:''}<textarea class="text-area question-input" id="${id}" placeholder="Add an explanation, source context or an explicit analyst assumption"></textarea><label class="question-skip"><input type="checkbox" data-skip-question="${attr(question.id)}"> Leave this unresolved for now</label></div>`;
  }).join('')}<div class="action-row"><button type="submit" class="button button-primary" id="submit-answers" data-busy-disabled data-unavailable="${!hasLLM()}" ${!hasLLM()?'disabled':''}>Update intake <span aria-hidden="true">→</span></button><span class="quiet">Explicit choices become analyst-confirmed facts. Explanations remain source context.</span></div></form></section>`;
}
function optionMarkup(kind, selected, {multiple = false} = {}) {
  const values = vocabulary(kind), chosen = new Set(Array.isArray(selected)?selected:[selected]);
  const unknown = [...chosen].filter(value => value && !values.some(option=>option.value===value));
  return `${multiple?'':'<option value="">Not stated</option>'}${unknown.map(value=>`<option selected value="${attr(value)}">${escapeHTML(termLabel(value))}</option>`).join('')}${values.map(option => `<option value="${attr(option.value)}" ${chosen.has(option.value)?'selected':''}>${escapeHTML(option.label)}</option>`).join('')}`;
}
function scalarValue(value) { return typeof value === 'number' && Number.isFinite(value) ? value : ''; }
function dealEditorMarkup(deal) {
  const slots = deal.slots?.length ? deal.slots : [{instrument:''}];
  return `<div class="form-grid"><div class="form-group full"><label for="deal-name">Opportunity name</label><input class="input" id="deal-name" data-field-path="name" maxlength="180" value="${attr(deal.name || state.current.title || '')}"></div><div class="form-group"><label for="deal-country">Country</label><select class="select" id="deal-country" data-field-path="country">${optionMarkup('geography',deal.country)}</select></div><div class="form-group"><label for="deal-sectors">Asset types</label><select class="select sectors-select" id="deal-sectors" data-field-path="sectors" multiple>${optionMarkup('sector',deal.sectors || [],{multiple:true})}</select><small>Choose only the asset types the opportunity states.</small></div></div><div id="slot-editors">${slots.map((slot,index)=>slotEditorMarkup(slot,index)).join('')}</div><button type="button" class="button-link" id="add-intake-slot" data-add-slot>＋ Add financing slot</button><p class="small muted" style="margin-top:15px">Amounts are in USD only when the source or your answer states a USD amount. No exchange rate is inferred. Blank fields remain unresolved.</p><p id="deal-form-error" class="form-error" role="alert" hidden></p>`;
}
function slotEditorMarkup(slot,index) {
  const hasRange = Array.isArray(slot.amount_usd) || Array.isArray(slot.tenor_years);
  return `<div class="slot-editor" data-slot-editor="${index}"><div class="slot-editor-header"><span>FINANCING SLOT ${String(index+1).padStart(2,'0')}</span><button type="button" class="button-link" data-remove-intake-slot="${index}" data-remove-slot="${index}">Remove slot</button></div><div class="form-grid"><div class="form-group full"><label for="slot-${index}-instrument">Instrument</label><select class="select" id="slot-${index}-instrument" data-field-path="slots.${index}.instrument" data-slot-value="instrument">${optionMarkup('instrument',slot.instrument)}</select></div><div class="form-group"><label for="slot-${index}-amount">Amount · USD</label><input type="number" class="input" id="slot-${index}-amount" min="0.01" max="10000000000" step="any" placeholder="Not stated" value="${attr(scalarValue(slot.amount_usd))}" data-field-path="slots.${index}.amount_usd" data-slot-value="amount_usd"></div><div class="form-group"><label for="slot-${index}-tenor">Tenor · years</label><input type="number" class="input" id="slot-${index}-tenor" min="0.01" max="50" step="any" placeholder="Not stated" value="${attr(scalarValue(slot.tenor_years))}" data-field-path="slots.${index}.tenor_years" data-slot-value="tenor_years"></div><div class="form-group full"><label for="slot-${index}-currency">Financing currency</label><select class="select" id="slot-${index}-currency" data-field-path="slots.${index}.currency" data-slot-value="currency">${optionMarkup('currency',slot.currency)}</select></div></div>${hasRange?'<p class="small muted">A source range needs clarification. Choose an explicit amount or tenor, or leave the field unresolved; no midpoint has been assumed.</p>':''}</div>`;
}
function collectDeal({validate = true} = {}) {
  const editor = $('#intake-editor');
  if (!editor) return structuredClone(state.editedDeal || state.current?.intake?.deal || {});
  const country = $('#deal-country')?.value || null;
  const sectors = [...($('#deal-sectors')?.selectedOptions || [])].map(option=>option.value).filter(Boolean);
  const slots = $$('[data-slot-editor]',editor).map(node => {
    const instrument = $('[data-slot-value="instrument"]',node)?.value || '';
    const slot = {instrument};
    for (const field of ['amount_usd','tenor_years']) {
      const input = $(`[data-slot-value="${field}"]`,node);
      if (input?.value !== '') {
        const value = Number(input.value);
        if (validate && (!Number.isFinite(value) || value <= 0 || !input.checkValidity())) throw new Error(`Check the ${field==='amount_usd'?'USD amount':'tenor'} in each financing slot.`);
        if (Number.isFinite(value)) slot[field] = value;
      }
    }
    const currency = $('[data-slot-value="currency"]',node)?.value;
    if (currency) slot.currency = currency;
    return slot;
  });
  if (validate) {
    if (!slots.length || slots.some(slot=>!slot.instrument)) throw new Error('Choose an instrument for each financing slot, or remove the empty slot.');
    if (new Set(slots.map(slot=>slot.instrument)).size !== slots.length) throw new Error('Use one financing slot per instrument. Combine amounts only when that reflects the opportunity.');
  }
  return {name:$('#deal-name')?.value.trim() || state.current.title || 'Opportunity',country,sectors,slots};
}
function renderIntake() {
  const intake = state.current.intake, fields = intake.fields || [], conflicts = intake.conflicts || [];
  const unresolved = fields.filter(field => field.state === 'unresolved' || field.value === null || field.value === undefined).length;
  const evidenceCount = fields.filter(field => evidenceForField(field).some(e=>e.document_id&&e.source!=='analyst')).length;
  const unavailable = !hasKnowledge();
  const deal = state.editedDeal || intake.deal || {};
  const warnings = [...(intake.warnings || []),...(state.current.warnings || [])];
  return `${steps(2)}${opportunityHeader('Review what the source material says, then confirm the deal facts the matcher should use.')}<div class="content-grid"><div><section class="panel panel-rule"><div class="panel-header"><div><p class="eyebrow">DRAFT INTAKE</p><h2>The opportunity, synthesized.</h2></div><span class="status-chip">Review before matching</span></div><div class="intake-badges"><span class="status-chip supported">${evidenceCount} cited ${evidenceCount===1?'fact':'facts'}</span>${unresolved?`<span class="status-chip unresolved">${unresolved} unresolved</span>`:''}${conflicts.length?`<span class="status-chip conflict">${conflicts.length} ${conflicts.length===1?'conflict':'conflicts'}</span>`:''}</div><p class="draft-summary">${escapeHTML(intake.summary || 'Review the extracted facts below. No summary is available yet.')}</p>${conflicts.length?`<div class="conflicts"><h4>Sources need a closer look.</h4><ul>${conflicts.map(conflict=>`<li>${escapeHTML(conflictText(conflict))}</li>`).join('')}</ul></div>`:''}${factsList(fields,6)}${fields.length>6?`<details class="disclosure"><summary>View all ${fields.length} extracted facts</summary><div class="disclosure-body">${factsList(fields.slice(6))}</div></details>`:''}${warnings.length?`<details class="disclosure"><summary>Extraction notes (${warnings.length})</summary><div class="disclosure-body"><ul class="warning-list">${warnings.map(w=>`<li>${escapeHTML(conflictText(w))}</li>`).join('')}</ul></div></details>`:''}${renderQuestions()}<details class="disclosure" id="intake-editor"><summary>Edit the structured intake</summary><div class="disclosure-body">${dealEditorMarkup(deal)}</div></details><div class="intake-actions"><button type="button" class="button button-primary" id="confirm-match" data-busy-disabled data-unavailable="${unavailable}" ${unavailable?'disabled':''}>Confirm & find providers <span aria-hidden="true">→</span></button><button type="button" class="button button-secondary" id="save-intake" data-busy-disabled>Save intake</button><p class="explanation">You confirm the facts used in matching. Missing information stays unknown.</p></div>${unavailable?'<p class="empty-hint">You can save this intake now. Live matching is unavailable until the knowledge connection is ready.</p>':''}</section>${versionsPanel()}</div>${documentsPanel()}</div>${renderDeleteAction()}`;
}
function versionsPanel() {
  const versions = state.current?.versions || [];
  return `<details class="panel disclosure" style="margin-top:0"><summary>Intake history <span class="mono">${versions.length}</span></summary><div class="disclosure-body">${versions.length?versions.map((version,index)=>`<div class="version-row"><div><strong>${escapeHTML(version.label || `Confirmed intake ${index+1}`)}</strong><span>${escapeHTML(niceDate(version.created_at || version.confirmed_at,true))}</span>${version.id===state.current.confirmed_version_id?'<span>Current confirmed intake</span>':''}</div><button type="button" class="button-link" data-version-index="${index}">Inspect version</button></div>`).join(''):'<p>Confirmed intake versions will appear here. New matches keep the version they used.</p>'}</div></details>`;
}
function renderDeleteAction() {
  return state.config?.capabilities?.delete_opportunities ? '<div class="delete-row"><button type="button" class="button-link" id="delete-opportunity">Delete opportunity and its saved files</button></div>' : '';
}

function providerDetails(result) {
  const match = currentMatch(), id = result.canonical_id || result.provider?.canonical_id;
  const details = match?.provider_details?.[id] || match?.provider_details?.find?.(item=>item.canonical_id===id) || {};
  return {...details,...result,provider:{...(details.provider || details),...(result.provider || {})},clauses:details.clauses || result.clauses || []};
}
function fieldEvidence(result) {
  const entries = [];
  for (const [field,definition] of Object.entries(result.fields || {})) {
    const values = Array.isArray(definition?.evidence) ? definition.evidence : definition?.evidence ? [definition.evidence] : [];
    values.forEach(item => { if (item && typeof item === 'object') entries.push({...item,field:item.field || field}); });
  }
  for (const item of [...(result.restrictions || []),...(result.clauses || []),...(result.evidence || []),...(result.sources || [])]) if (item && typeof item === 'object') entries.push(item);
  const seen = new Set();
  return entries.filter(item => {
    const key = JSON.stringify([item.clause_id || '',item.field || '',item.quote || item.evidence_quote || '',item.url || item.evidence_url || '',item.value || item.value_term || item.value_text || '']);
    if (seen.has(key)) return false; seen.add(key); return true;
  });
}
function supportCounts(result) {
  const fields = Object.values(result.fields || {}).filter(field => field && field.status !== 'deal_unresolved');
  return {supported:fields.filter(field=>field.status==='supported').length,total:fields.length,gaps:fields.filter(field=>['missing','imputed','searched_not_found'].includes(field.status)).length};
}
function resultAssumptions(result) { return [...(result.assumptions || [])]; }
function itemText(item) { return typeof item === 'string' ? item : item?.text || item?.description || item?.reason || item?.message || JSON.stringify(item); }
function shortText(value, maximum = 240) {
  const text = String(value || ''); if (text.length <= maximum) return text;
  const cutoff = text.lastIndexOf(' ',maximum); return text.slice(0,cutoff>maximum/2?cutoff:maximum)+'…';
}
function resultKnowledge(match) {
  const knowledge = match.knowledge || {}, retrieved = knowledge.fetched_at || knowledge.refreshed_at || knowledge.updated_at;
  const label = knowledge.source || 'Provider knowledge';
  return `${label}${retrieved?` · retrieved ${niceDate(retrieved,true)}`:''}${knowledge.version?` · ${String(knowledge.version).slice(0,16)}`:''}`;
}
function slotLabel(slot) { return vocabulary('instrument').find(item=>item.value===slot.slot)?.label || slot.label || termLabel(slot.slot); }
function providerId(result) { return result.canonical_id || result.provider?.canonical_id; }
function recordObject(value) { return value!==null && typeof value==='object' && !Array.isArray(value); }
function rankingUnavailable(kind,message) { return {available:false,kind,message}; }
function validatedAIRanking(slot,match=currentMatch()) {
  const ai=slot.ai_ranking, results=slot.results || [];
  if(!ai) {
    const notice=state.current?.ai_ranking_notice;
    if(notice?.code==='AI_RANKING_STORAGE_BUDGET') return rankingUnavailable('failed',`AI ranking unavailable. ${typeof notice.message==='string'?notice.message:'AI ranking evidence exceeded the storage limit; the original SQL/Z3 order is retained.'}`);
    return rankingUnavailable('legacy','AI ranking was not run for this saved match. Run matching again to add it.');
  }
  if(ai.status==='failed') return rankingUnavailable('failed',`AI ranking unavailable. Showing the original ranking.${typeof ai.message==='string'?` ${ai.message}`:''}`);
  if(ai.status==='skipped') return rankingUnavailable('skipped',`AI ranking was not run.${typeof ai.message==='string'?` ${ai.message}`:' There may be too few eligible providers to reorder.'} Showing the original ranking.`);
  const invalid=()=>rankingUnavailable('invalid','AI ranking unavailable: the saved ranking metadata could not be validated. Showing the original ranking. Run matching again to generate a new result.');
  if(ai.status!=='complete' || !Array.isArray(ai.candidate_ids) || !Array.isArray(ai.ranking) || !recordObject(ai.evidence)) return invalid();
  const ids=results.map(providerId), eligible=results.filter(result=>result.verdict==='eligible'), expected=eligible.slice(0,50).map(providerId);
  if(eligible.length<2 || ids.some(id=>typeof id!=='string'||!id) || new Set(ids).size!==ids.length) return invalid();
  if(ai.eligible_count!==eligible.length || ai.candidate_count!==expected.length || ai.candidate_ids.length!==expected.length || ai.ranking.length!==expected.length) return invalid();
  if(ai.candidate_ids.some((id,index)=>id!==expected[index])) return invalid();
  if(['provider','model','prompt_version','knowledge_version','intake_version_id'].some(key=>typeof ai[key]!=='string'||!ai[key].trim()||ai[key].length>300)) return invalid();
  if(typeof ai.generated_at!=='string'||!Number.isFinite(Date.parse(ai.generated_at)) || typeof ai.input_sha256!=='string'||!/^[a-f0-9]{64}$/i.test(ai.input_sha256)) return invalid();
  if(typeof match?.knowledge?.version!=='string'||!match.knowledge.version||typeof match?.intake_version_id!=='string'||!match.intake_version_id) return invalid();
  if(ai.knowledge_version!==match.knowledge.version || ai.intake_version_id!==match.intake_version_id) return invalid();
  const candidateSet=new Set(expected), seen=new Set(), entries=new Map();
  if(Object.keys(ai.evidence).some(id=>!candidateSet.has(id))) return invalid();
  for(const [position,entry] of ai.ranking.entries()) {
    if(!recordObject(entry)||Object.keys(entry).length!==3||!['canonical_id','reason','evidence_refs'].every(key=>Object.hasOwn(entry,key))||!candidateSet.has(entry.canonical_id)||seen.has(entry.canonical_id)) return invalid();
    if(typeof entry.reason!=='string'||!entry.reason.trim()||entry.reason.trim().split(/\s+/u).length>20||entry.reason.length>240||/[\x00-\x1f\x7f]/u.test(entry.reason)) return invalid();
    if(!Array.isArray(entry.evidence_refs)||entry.evidence_refs.length>8||new Set(entry.evidence_refs).size!==entry.evidence_refs.length) return invalid();
    if(!Object.hasOwn(ai.evidence,entry.canonical_id)||!recordObject(ai.evidence[entry.canonical_id])) return invalid();
    const sources=ai.evidence[entry.canonical_id];
    if(Object.keys(sources).length ? !entry.evidence_refs.length : !/\b(?:missing|unknown|insufficient|uncertain|unavailable|no (?:recorded |packed |supporting )?evidence|evidence (?:is )?(?:limited|absent|not supplied))\b/iu.test(entry.reason)) return invalid();
    for(const ref of entry.evidence_refs) {
      if(typeof ref!=='string'||!/^e[1-8]$/.test(ref)||!Object.hasOwn(sources,ref)) return invalid();
      const evidence=sources[ref];
      if(!recordObject(evidence)||typeof evidence.field!=='string'||!evidence.field||typeof evidence.quote!=='string'||!evidence.quote.trim()||typeof evidence.state!=='string'||!evidence.state) return invalid();
      if(evidence.confidence!==undefined&&evidence.confidence!==null&&typeof evidence.confidence!=='string'&&!(typeof evidence.confidence==='number'&&Number.isFinite(evidence.confidence))) return invalid();
      if(evidence.value!==undefined&&evidence.value!==null&&typeof evidence.value!=='string'&&!(typeof evidence.value==='number'&&Number.isFinite(evidence.value))) return invalid();
      if(evidence.url!==undefined&&evidence.url!==null&&typeof evidence.url!=='string' || evidence.validated!==undefined&&typeof evidence.validated!=='boolean') return invalid();
    }
    seen.add(entry.canonical_id);entries.set(entry.canonical_id,{...entry,position:position+1});
  }
  return {available:true,metadata:ai,entries,candidateSet};
}
function resultKind(result) { return result.verdict==='eligible'?'eligible':result.verdict==='ineligible'?'excluded':'review'; }
function selectedRankingMode(info) { return info.available && state.rankingModes[state.resultSlot]!=='original'?'ai':'original'; }
function orderedResultRows(slot,info,mode) {
  const original=(slot.results || []).map((result,index)=>({result,index,id:providerId(result),kind:resultKind(result)}));
  if(mode!=='ai' || !info.available) return original;
  const byId=new Map(original.map(row=>[row.id,row]));
  return [...info.metadata.ranking.map(entry=>byId.get(entry.canonical_id)),
    ...original.filter(row=>row.kind==='eligible'&&!info.candidateSet.has(row.id)),
    ...original.filter(row=>row.kind==='review'),...original.filter(row=>row.kind==='excluded')];
}
function rankingControls(info,mode) {
  if(!info.available) return `<div class="ranking-notice" role="status"><strong>Original ranking</strong><p>${escapeHTML(info.message)}</p></div>`;
  return `<div class="ranking-toolbar"><div class="ranking-toggle" role="group" aria-label="Provider ranking order"><button type="button" data-ranking-mode="ai" aria-pressed="${mode==='ai'}">AI ranking</button><button type="button" data-ranking-mode="original" aria-pressed="${mode==='original'}">Original ranking</button></div><p>${mode==='ai'?`AI reorders ${info.metadata.candidate_count} eligible candidates. Other eligible providers retain their original order.`:'Original SQL/Z3 order. Every saved provider remains available.'}</p></div><p class="ranking-disclosure">AI ranking changes the presentation order only. Solver verdicts, scores and evidence remain unchanged. Providers needing review are not sent to the ranking model.</p>`;
}
function renderResultGroups(rows,info,mode,query) {
  const filtered=query?rows.filter(row=>(row.result.provider?.name || row.result.name || row.id || '').toLowerCase().includes(query)):rows;
  if(!filtered.length) return `<div class="result-empty">${query?'No providers match that name. Clear the search to see every group.':'No providers were returned for this slot. Review the confirmed intake before running matching again.'}</div>`;
  // Consecutive groups preserve the exact global results-array order in Original mode.
  const groups=[];
  for(const row of filtered) {let group=groups[groups.length-1];if(!group||group.kind!==row.kind){group={kind:row.kind,rows:[]};groups.push(group);}group.rows.push(row);}
  const totals={eligible:0,review:0,excluded:0},used={eligible:0,review:0,excluded:0};
  filtered.forEach(row=>totals[row.kind]++);
  const labels={eligible:'Eligible providers',review:'Needs review',excluded:'Excluded by the solver'};
  const descriptions={eligible:'No validated restriction rules out the stated deal. Current appetite still needs confirming.',review:'These results remain visible in their original relative order. Inconclusive or unrecognized verdicts need analyst review.',excluded:'The original solver verdict is ineligible. These providers were not sent to the ranking model.'};
  return groups.map((group,index)=>{
    const kind=group.kind,limit=kind==='eligible'?state.visibleProviders:state.groupLimits[kind];
    const visible=group.rows.filter(()=>++used[kind]<=limit),last=!groups.slice(index+1).some(other=>other.kind===kind);
    const shown=Math.min(limit,totals[kind]);
    return `<section class="result-group" data-result-group="${kind}"><div class="result-group-heading"><h3 tabindex="-1">${labels[kind]} <span class="mono">${totals[kind]}</span></h3><p>${descriptions[kind]}</p></div><div class="provider-list">${visible.map(row=>providerCard(row.result,row.index,{info,mode})).join('')}</div>${last&&shown<totals[kind]?`<div class="group-pagination"><button type="button" ${kind==='eligible'?'id="show-more-providers"':''} class="button button-secondary button-small" data-show-more-group="${kind}">Show ${Math.min(15,totals[kind]-shown)} more <span class="mono">${shown} / ${totals[kind]}</span></button></div>`:''}</section>`;
  }).join('');
}
function resetResultPagination() {state.visibleProviders=5;state.groupLimits={review:5,excluded:5};}
function renderResults() {
  const match=currentMatch(),slots=match.slots || [];
  const index=Math.min(state.resultSlot,Math.max(0,slots.length-1));state.resultSlot=index;
  const selected=slots[index];
  if(!selected) return '<div class="panel"><h2>No financing slots were returned.</h2><p>Review the intake and confirm at least one financing instrument.</p><button class="button" type="button" data-step="2">Review intake</button></div>';
  const results=selected.results || [],info=validatedAIRanking(selected,match),mode=selectedRankingMode(info),query=state.providerQuery.toLowerCase();
  const rows=orderedResultRows(selected,info,mode),total=selected.judged ?? results.length;
  const counts={eligible:0,review:0,excluded:0};rows.forEach(row=>counts[row.kind]++);
  const version=state.current.versions.find(version=>version.id===match.intake_version_id) || latestVersion();
  const groups=renderResultGroups(rows,info,mode,query);
  return `${steps(3)}<div class="results-header"><div><p class="eyebrow">CAPITAL MATCHING</p><h1>${escapeHTML(match.name || state.current.intake?.deal?.name || state.current.title || 'Your opportunity')}</h1><p class="results-summary">${escapeHTML(match.summary || state.current.intake?.summary || '')}</p></div><div class="results-meta">${escapeHTML(resultKnowledge(match))}${version?`<br>INTAKE ${escapeHTML(version.label || version.id || '')}`:''}${typeof match.seconds==='number'?`<br>${escapeHTML(match.seconds)}s MATCHING TIME`:''}</div></div><div class="result-stat-row"><div class="result-stat"><strong>${slots.length}</strong><span>financing ${slots.length===1?'slot':'slots'}</span></div><div class="result-stat"><strong>${escapeHTML(total)}</strong><span>providers checked in this slot</span></div><div class="result-stat"><strong>${info.available?info.metadata.candidate_count:'—'}</strong><span>${info.available?'eligible AI candidates':'AI ranking not available'}</span></div></div><div class="slot-tabs" role="tablist" aria-label="Financing slots">${slots.map((slot,i)=>`<button type="button" role="tab" aria-selected="${i===index}" class="slot-tab ${i===index?'active':''}" data-slot-index="${i}">${escapeHTML(slotLabel(slot))}<span class="slot-amount">${escapeHTML(slot.results?.length || 0)}</span></button>`).join('')}</div><div class="result-context"><h2>Your shortlist.</h2><p class="small">${escapeHTML(selected.label || slotLabel(selected))}</p></div>${rankingControls(info,mode)}<div class="result-group-nav" role="group" aria-label="Provider verdict groups">${[['eligible','Eligible'],['review','Needs review'],['excluded','Excluded']].filter(([kind])=>counts[kind]).map(([kind,label])=>`<button type="button" class="button-link" data-result-group-target="${kind}">${label} <span class="mono">${counts[kind]}</span></button>`).join('')}</div><div class="list-controls result-search"><label class="search-label" for="provider-search"><span>Find a provider across all groups</span><input type="search" class="input" id="provider-search" placeholder="Search every saved provider" value="${attr(state.providerQuery)}"></label>${query?'<span class="tiny muted">The search filters every verdict group.</span>':''}</div>${groups}<p class="result-note">${escapeHTML(match.demo_notice || match.notice || 'The shortlist uses the recorded provider evidence for this run. Inspect the assumptions and sources before approaching a provider.')}</p><div class="results-bottom"><div><section class="panel"><div class="panel-header"><div><p class="eyebrow">KEEP REFINING</p><h3>The intake remains yours.</h3></div></div><p class="results-intake-summary">${escapeHTML(shortText(state.current.intake?.summary || match.summary,400))}</p><div class="facts-inline">${state.current.intake?.deal?.country?`<span class="fact-pill">${escapeHTML(termLabel(state.current.intake.deal.country))}</span>`:''}${(state.current.intake?.deal?.sectors || []).map(sector=>`<span class="fact-pill">${escapeHTML(termLabel(sector))}</span>`).join('')}</div><div class="action-row"><button type="button" class="button button-secondary button-small" data-step="2">Review or revise intake</button><button type="button" class="button-link" id="run-match" data-busy-disabled data-unavailable="${!hasKnowledge()}" ${!hasKnowledge()?'disabled':''}>Run matching again</button></div>${renderWeights(match)}${renderMatchNotes(match)}</section>${versionsPanel()}</div>${documentsPanel()}</div>`;
}
function renderMatchNotes(match) {
  const notes=[...(match.notes || []),...(match.dropped_facts || [])];
  return notes.length?`<details class="disclosure"><summary>Matching notes · ${notes.length}</summary><div class="disclosure-body"><ul class="warning-list">${notes.map(note=>`<li>${escapeHTML(itemText(note))}</li>`).join('')}</ul></div></details>`:'';
}
function providerCard(result,index,{info,mode}={}) {
  const support = supportCounts(result), count = resultAssumptions(result).length;
  const signals = [];
  if (support.total) signals.push(`<span><strong>${support.supported}/${support.total}</strong> stated fields supported</span>`);
  signals.push(`<span>${count} ${count===1?'assumption':'assumptions'} to inspect</span>`);
  const nSources = fieldEvidence(providerDetails(result)).filter(item=>item.quote || item.evidence_quote).length;
  if (nSources) signals.push(`<span>${nSources} source ${nSources===1?'excerpt':'excerpts'}</span>`);
  const name = result.provider?.name || result.name || result.canonical_id || 'Provider';
  const aiEntry=info?.available?info.entries.get(providerId(result)):null;
  const useAI=mode==='ai'&&aiEntry;
  const primaryRank=useAI?aiEntry.position:result.rank ?? index+1;
  const aiNote=useAI?`<div class="ai-card-note"><span>AI ranking note · Original #${escapeHTML(result.rank ?? index+1)}</span><p>${escapeHTML(aiEntry.reason)}</p><small>${aiEntry.evidence_refs.length} recorded evidence ${aiEntry.evidence_refs.length===1?'reference':'references'} · inspect this provider</small></div>`:'';
  return `<article class="provider-card" role="button" tabindex="0" data-provider-index="${index}" data-provider-name="${attr(name)}" aria-label="Explore ${attr(name)}" aria-haspopup="dialog" aria-controls="provider-dialog"><span class="provider-rank"><span class="rank-kind">${useAI?'AI RANK':'ORIGINAL'}</span><strong>${escapeHTML(String(primaryRank).padStart(2,'0'))}</strong></span><div class="provider-main"><div class="provider-title"><span class="provider-name">${escapeHTML(name)}</span><span class="verdict ${attr(result.verdict || '')}">${escapeHTML(humanize(result.verdict || 'Not recorded'))}</span></div><p class="provider-category">${escapeHTML([result.provider?.category,result.provider?.home_market?`Dataset market: ${result.provider.home_market}`:null].filter(Boolean).join(' · '))}</p>${aiNote}<p class="provider-rationale">${escapeHTML(shortText(result.rationale,250))}</p><div class="provider-signals">${signals.join('')}</div></div><span class="provider-open" aria-hidden="true">→</span></article>`;
}
function renderWeights(match) {
  const weights = match.weights || state.config?.weights || state.config?.knowledge?.weights;
  if (!weights) return '';
  const editable = Object.entries(weights).filter(([key,value])=>['geography','instrument','sector','ticket_usd','tenor_years','currency','deal_count'].includes(key)&&typeof value==='number');
  if (!editable.length) return '';
  return `<details class="disclosure"><summary>Advanced matching weights</summary><div class="disclosure-body"><p>Changing a weight reruns the ranking. It does not change deal facts, create provider evidence, or validate a restriction.</p><form id="weights-form"><div class="weights-grid">${editable.map(([key,value])=>`<div><label for="weight-${key}">${escapeHTML(fieldLabels[key] || humanize(key))}</label><input class="input" type="number" min="0" max="20" step="0.1" id="weight-${key}" name="${attr(key)}" value="${attr(value)}"></div>`).join('')}</div><button type="submit" class="button button-small button-secondary" data-busy-disabled data-unavailable="${!hasKnowledge()}" ${!hasKnowledge()?'disabled':''} style="margin-top:16px">Rerun with these weights</button></form></div></details>`;
}

// A submitted job is resumed from its server identifier; progress labels only use reported stages.
const stageLabels = {
  queued:['Queued for processing','This task will begin when compute is available.'],
  starting:['Starting compute','Your source material stays in the private workspace.'],
  extracting_documents:['Reading the source material','Extracting document text and page references. Image-only files may need OCR.'],
  preparing_intake:['Preparing the intake','Collecting the extracted source passages and your answers.'],
  synthesizing_intake:['Synthesizing the opportunity','The intake model is reviewing the supplied material.'],
  checking_source_evidence:['Checking source evidence','Verifying that cited passages appear in the source material.'],
  refreshing_live_knowledge:['Matching with live provider knowledge','Refreshing the read-only Supabase snapshot and running the SQL / Z3 matching engine.'],
  loading_knowledge:['Refreshing provider knowledge','Reading the current Supabase snapshot.'],
  preparing_match:['Preparing the matching run','Using the confirmed intake and the live knowledge snapshot.'],
  screening_and_solving:['Checking provider fit','Running the SQL screen and Z3 conditions. Unknowns remain visible.'],
  assembling_evidence:['Assembling provider evidence','Collecting the sources, assumptions and conditions for this run.'],
  reranking_providers:['Ranking eligible providers with AI','Reviewing the top eligible candidates against the confirmed intake and their recorded evidence. Solver verdicts remain unchanged.'],
  saving_results:['Saving the matching result','Keeping the result with the confirmed intake version.'],
  retrying:['Waiting to retry','The service reported a temporary issue. This job is still queued.'],
};
const pause = milliseconds => new Promise(resolve => setTimeout(resolve,milliseconds));
async function watchJob(jobId, opportunityId, step, watch = state.watchId) {
  let consecutiveFailures = 0;
  while (watch === state.watchId) {
    let job;
    try { job = await requestJSON(routes.job(jobId)); consecutiveFailures = 0; }
    catch(error) {
      if (++consecutiveFailures >= 4) throw new Error(`${error.message} The task may still be running. Reopen this opportunity to resume checking it.`);
      setBusy(true,'Reconnecting to the task','The processing request is saved. Checking its actual status again.');
      await pause(1800); continue;
    }
    if (watch !== state.watchId) return false;
    if (['complete','completed','succeeded','success'].includes(job.status)) {
      await refreshOpportunity(opportunityId,step); return true;
    }
    if (['failed','error','cancelled','canceled'].includes(job.status)) {
      const message = job.error || 'The task could not finish. Review the opportunity and try again.';
      $('#job-status').dataset.jobStatus = job.status;
      $('#app-error').dataset.jobError = 'true';
      try { await refreshOpportunity(opportunityId); } catch { /* Preserve the reported job error. */ }
      throw new Error(typeof message==='string'?message:itemText(message));
    }
    const stage = job.stage || job.status || 'queued';
    const label = stageLabels[stage] || [humanize(stage),'Waiting for the processing service to report its next stage.'];
    setBusy(true,label[0],label[1],humanize(stage));
    $('#job-status').dataset.jobStatus = job.status || 'running';
    await pause(1500);
  }
  return false;
}
async function receiveMutation(payload, opportunityId, step) {
  if (payload?.job_id) return watchJob(payload.job_id,opportunityId,step);
  if (replaceCurrent(payload,step)) return true;
  await refreshOpportunity(opportunityId,step); return true;
}
async function runAction(callback,{title='Saving the opportunity',subtitle='Waiting for the workspace to confirm this change.'}={}) {
  if (state.busy) return;
  clearError(); setBusy(true,title,subtitle);
  const watch = ++state.watchId;
  try { await callback(); }
  catch(error) { if(watch===state.watchId) showError(error); }
  finally { if(watch===state.watchId) { state.uploadProgress=null; setBusy(false); updateUploadProgress(); } }
}
function updateUploadProgress() {
  const progress = state.uploadProgress;
  $('#busy-upload').hidden = progress === null;
  if (progress !== null) {
    $('#busy-upload-progress').value = progress;
    $('#busy-upload-label').textContent = progress===100 ? 'Upload received · waiting for extraction' : `${progress}% uploaded`;
  }
  const card = $('.upload-card'); if (!card) return;
  let node = $('.file-progress',card);
  if (state.uploadProgress === null) { node?.remove(); return; }
  if (!node) { node=document.createElement('div'); node.className='file-progress'; node.innerHTML='<progress max="100" aria-label="File upload progress"></progress><span></span>'; $('#drop-zone')?.after(node); }
  $('progress',node).value=state.uploadProgress;
  $('span',node).textContent=state.uploadProgress===100?'Upload received · waiting for extraction':`${state.uploadProgress}% uploaded`;
}
async function addFiles(files) {
  if (!files.length || state.busy) return;
  const limits = state.config?.upload_limits || {};
  const maxBytes = limits.file_bytes || limits.max_file_bytes || limits.max_bytes;
  const maxCount = limits.files_per_upload;
  if (maxCount && files.length>maxCount) { showError(`Choose at most ${maxCount} files in one upload.`); return; }
  const invalid = files.find(file=>!file.size || maxBytes && file.size>maxBytes);
  if(invalid) { showError(`“${invalid.name}” is empty or exceeds the ${bytes(maxBytes)} file limit.`); return; }
  if(limits.request_bytes && files.reduce((size,file)=>size+file.size,0)>limits.request_bytes-5000) { showError(`This upload exceeds ${bytes(limits.request_bytes)}. Upload the files in smaller batches.`); return; }
  await runAction(async()=>{
    const id=await ensureCurrent(files[0].name.replace(/\.[^.]+$/,''));
    state.uploadProgress=0; updateUploadProgress();
    const result=await uploadFilesXHR(routes.documents(id),files,percentage=>{state.uploadProgress=percentage;updateUploadProgress();});
    await receiveMutation(result,id,1); toast('Source material added. Review it, then synthesize the intake.');
  },{title:'Uploading the source material',subtitle:'File progress reflects bytes sent. Extraction begins after the upload is accepted.'});
}
async function addText() {
  const input=$('#paste-text'),text=input?.value.trim();
  if(!text) { input?.focus(); showError('Paste an opportunity brief before continuing.'); return; }
  if(state.config?.upload_limits?.text_characters && text.length>state.config.upload_limits.text_characters) { showError(`Keep the pasted brief under ${state.config.upload_limits.text_characters.toLocaleString()} characters.`); return; }
  await runAction(async()=>{
    const id=await ensureCurrent();
    await receiveMutation(await requestJSON(routes.text(id),{method:'POST',json:{text}}),id,1);
    toast('Your brief is saved as source material.');
  });
}
async function synthesize(answers) {
  if(!hasLLM()) { showError('The intake model is not configured. Your source material is saved; ask the workspace administrator to connect the model.'); return; }
  const id=state.current?.id; if(!id) return;
  await runAction(async()=>{
    const result=await requestJSON(routes.synthesize(id),{method:'POST',json:answers?{answers}:{}});
    if(await receiveMutation(result,id,2)) { toast('The intake is ready for your review.'); scrollWorkspaceTop(); }
  },{title:'Submitting intake synthesis',subtitle:'The model will use only the supplied source material and your answers.'});
}
async function submitAnswers() {
  const answers=[], questions=intakeQuestions();
  const invalid=$$('#questions-form [data-question-value]').find(input=>!input.disabled&&!input.checkValidity());
  if(invalid){invalid.reportValidity();return;}
  $$('#questions-form [data-question-id]').forEach((node,index)=>{
    const question=questions[index];if(!question) return;
    const skipped=$('[data-skip-question]',node)?.checked;
    const answer=$('.question-input',node)?.value.trim() || '';
    const selected=$('.question-option',node)?.value;
    if(skipped) { answers.push({question_id:question.id,path:normalizedPath(question.path),value:null,answer:'Not known. Leave this unresolved for now.'}); return; }
    const explicit=$('[data-question-value]',node);
    let explicitValue;
    if(explicit?.multiple){const choices=[...explicit.selectedOptions].map(option=>option.value).filter(Boolean);if(choices.length)explicitValue=choices;}
    else if(explicit?.value){explicitValue=explicit.type==='number'?Number(explicit.value):explicit.value;}
    if(!answer && explicitValue===undefined && (selected===undefined || selected==='')) return;
    const option=selected!==undefined&&selected!==''?question.options?.[Number(selected)]:undefined;
    const optionText=typeof option==='string'?option:option?.label || option?.value;
    // Natural-language suggested options are explanations, never silent structured field values.
    const entry={question_id:question.id,path:normalizedPath(question.path),answer:answer || (explicitValue!==undefined?`Analyst explicitly confirms ${fieldLabel(question.path)}: ${formatValue(explicitValue,question.path)}.`:String(optionText || ''))};
    if(explicitValue!==undefined) entry.value=explicitValue;
    else if(option && typeof option==='object' && Object.hasOwn(option,'value') && !answer) entry.value=option.value;
    answers.push(entry);
  });
  if(!answers.length) { showError('Answer a question, or mark it as unresolved, before updating the intake.'); return; }
  await synthesize(answers);
}
function formError(error) {
  const editor=$('#intake-editor'); if(editor) editor.open=true;
  const node=$('#deal-form-error');
  if(node) {node.textContent=error.message;node.hidden=false;node.scrollIntoView({block:'nearest',behavior:'smooth'});} else showError(error);
}
async function confirmIntake(andMatch) {
  let deal;try{deal=collectDeal();}catch(error){formError(error);return;}
  const id=state.current.id;
  await runAction(async()=>{
    await receiveMutation(await requestJSON(routes.confirm(id),{method:'POST',json:{deal}}),id,2);
    if(andMatch) {
      const version=latestVersion();
      const result=await requestJSON(routes.match(id),{method:'POST',json:version?.id?{version_id:version.id}:{}});
      if(await receiveMutation(result,id,3)) {toast('Matching results are ready.');scrollWorkspaceTop();}
    } else toast('Intake saved as a confirmed version.');
  },{title:'Confirming the intake',subtitle:'Saving the exact structured facts you reviewed.'});
}
async function runMatch({weights,versionId}={}) {
  if(!hasKnowledge()) {showError('Live provider matching is not connected. Ask the workspace administrator to configure the knowledge connection.');return;}
  if(!state.current?.id) return;
  const id=state.current.id,version=versionId || state.current.confirmed_version_id || latestVersion()?.id;
  if(!version) {state.viewStep=2;render();showError('Review and confirm the intake before running provider matching.');return;}
  closeDialogs();
  await runAction(async()=>{
    const result=await requestJSON(routes.match(id),{method:'POST',json:{version_id:version,...(weights?{weights}:{})}});
    if(await receiveMutation(result,id,3)) {toast('Matching results are ready.');scrollWorkspaceTop();}
  },{title:'Submitting the matching run',subtitle:'The confirmed intake is being sent to the live matching engine.'});
}
function changeSlots(removeIndex) {
  const deal=collectDeal({validate:false});
  if(removeIndex!==undefined) deal.slots.splice(removeIndex,1);
  else {if(deal.slots.length>=6){toast('An intake can hold up to six distinct financing slots.');return;}deal.slots.push({instrument:''});}
  state.editedDeal=deal;
  $('#slot-editors').innerHTML=deal.slots.map((slot,index)=>slotEditorMarkup(slot,index)).join('');
  if(removeIndex===undefined) $(`[data-slot-editor="${deal.slots.length-1}"] select`)?.focus();
}
function sourceMetadata(evidence) {
  const values=[];
  if(evidence.source_kind || evidence.source) values.push(humanize(evidence.source_kind || evidence.source));
  if(evidence.confidence!==undefined && evidence.confidence!==null) values.push(`${typeof evidence.confidence==='number'?Number(evidence.confidence).toFixed(2):humanize(evidence.confidence)} confidence`);
  if(evidence.as_of || evidence.source_date || evidence.date) values.push(`As of ${niceDate(evidence.as_of || evidence.source_date || evidence.date)}`);
  const validated=evidence.validated===true || evidence.validated_by_a_human===true || !!evidence.validated_at;
  values.push(validated?'Human-validated':'Not human-validated');
  if(evidence.validated_at) values.push(`Validated ${niceDate(evidence.validated_at)}`);
  return values;
}
function evidenceCard(evidence,index=0,{ranking=false}={}) {
  const quote=evidence.quote || evidence.evidence_quote;
  const url=safeURL(evidence.evidence_url || evidence.url || evidence.source_url);
  const field=evidence.field?fieldLabels[evidence.field] || humanize(evidence.field):'Source evidence';
  let value=evidence.value ?? evidence.value_term ?? evidence.value_text;
  if(value===undefined && (evidence.value_min!==undefined || evidence.value_max!==undefined)) value=[evidence.value_min,evidence.value_max].filter(v=>v!==null&&v!==undefined);
  return `<article class="evidence-card"><div class="evidence-card-header"><span>${escapeHTML(field)}</span><span class="mono">${String(index+1).padStart(2,'0')}</span></div>${value!==undefined&&value!==null?`<p class="evidence-value">${escapeHTML(formatValue(value,evidence.field || ''))}${evidence.polarity?` <span class="status-chip">${escapeHTML(humanize(evidence.polarity))}</span>`:''}</p>`:''}${quote?`<blockquote>${escapeHTML(quote)}</blockquote>`:'<p class="small muted">No verbatim source passage is recorded for this item.</p>'}<div class="evidence-meta">${sourceMetadata(evidence).map(value=>`<span>${escapeHTML(value)}</span>`).join('')}</div>${url?`<a class="source-link" href="${attr(url)}" target="_blank" rel="noopener noreferrer">Open recorded source <span aria-hidden="true">→</span></a>`:`<p class="tiny muted">${ranking?'No source link was supplied in this ranking excerpt. Inspect Sources for the original links.':'No source link is recorded.'}</p>`}${evidence.document_id?citationButton(evidence):''}</article>`;
}
function providerCoverage(result) {
  const entries=Object.entries(result.fields || {});
  return entries.length?`<div class="coverage-grid">${entries.map(([field,definition])=>`<div class="coverage-item"><div><span>${escapeHTML(fieldLabels[field] || humanize(field))}</span><strong class="status-chip ${attr(definition.status || '')}">${escapeHTML(stateLabels[definition.status] || humanize(definition.status || 'Not recorded'))}</strong></div>${definition.evidence?.value!==undefined?`<p>${escapeHTML(formatValue(definition.evidence.value,field))}</p>`:''}${definition.evidence?.quote?`<p class="coverage-quote">${escapeHTML(shortText(definition.evidence.quote,220))}</p>`:''}</div>`).join('')}</div>`:'<p class="small muted">No field-level trace was returned for this provider.</p>';
}
function conditionList(items,emptyMessage) {
  return items.length?`<ul class="condition-list">${items.map(item=>`<li>${escapeHTML(itemText(item))}${item && typeof item==='object' && item.field?`<span class="tiny muted">${escapeHTML(fieldLabels[item.field] || humanize(item.field))}</span>`:''}</li>`).join('')}</ul>`:`<p class="small muted">${escapeHTML(emptyMessage)}</p>`;
}
function renderProviderAIRanking() {
  const saved=state.currentProviderAI;
  if(!saved) return '';
  const {info,entry,id}=saved;
  if(!entry) return '<div class="drawer-note">This provider was outside the AI candidate set. The original solver assessment is shown below.</div>';
  const metadata=info.metadata,sources=metadata.evidence[id];
  const details=[['Model',`${metadata.provider} / ${metadata.model}`],['Generated',niceDate(metadata.generated_at,true)],['Prompt version',metadata.prompt_version],['Knowledge version',metadata.knowledge_version],['Intake version',metadata.intake_version_id],['Input reference hash',metadata.input_sha256]];
  return `<section class="ai-ranking-detail"><p class="eyebrow">AI RANKING NOTE · ${entry.position}</p><h3>A separate view of priority.</h3><p class="ai-provider-reason">${escapeHTML(entry.reason)}</p><p class="tiny muted">Generated ranking commentary based on the confirmed intake and supplied evidence. It does not change the original verdict or rationale.</p><details class="disclosure"><summary>Ranking evidence and model details</summary><div class="disclosure-body">${entry.evidence_refs.length?`<p>These bounded verbatim excerpts were supplied to the ranking model. Full recorded sources remain in Sources and Full trace.</p>${entry.evidence_refs.map((ref,index)=>`<div data-ai-evidence-ref="${attr(ref)}"><p class="eyebrow">${escapeHTML(ref)} · EVIDENCE STATE: ${escapeHTML(humanize(sources[ref].state))}</p>${evidenceCard(sources[ref],index,{ranking:true})}</div>`).join('')}`:'<p>No quoted evidence was supplied for this candidate. Its fit remains uncertain.</p>'}<dl class="ai-model-details">${details.map(([label,value])=>`<div><dt>${escapeHTML(label)}</dt><dd>${escapeHTML(value)}</dd></div>`).join('')}</dl></div></details></section>`;
}
function renderProvider() {
  const result=state.currentProvider;if(!result)return;
  const provider=result.provider || {},name=provider.name || result.name || result.canonical_id || 'Provider';
  const website=safeURL(provider.website),evidence=fieldEvidence(result),assumptions=resultAssumptions(result),pivotal=result.pivotal || [];
  let body='';
  if(state.providerTab==='overview') body=`${renderProviderAIRanking()}<section><p class="eyebrow">ORIGINAL SQL / Z3 ASSESSMENT</p><h3>Read the fit, then the evidence.</h3><p class="provider-full-rationale">${escapeHTML(result.rationale || 'No written rationale was returned. The field-level trace and sources below are the available evidence.')}</p>${providerCoverage(result)}${pivotal.length?`<div class="pivotal-box"><p class="eyebrow">PIVOTAL CONDITIONS</p>${conditionList(pivotal,'No pivotal condition was returned.')}</div>`:''}<div class="drawer-note">${escapeHTML(assumptions.length?`${assumptions.length} ${assumptions.length===1?'assumption remains':'assumptions remain'} in this assessment. Open Assumptions to see what needs confirming.`:'No assumptions were returned in this trace. The recorded evidence still needs analyst review before outreach.')}</div><p class="tiny muted">Institution-level evidence only. This workspace does not provide contacts or an introduction path.</p></section>`;
  else if(state.providerTab==='sources') body=`<section><p class="eyebrow">PROVIDER EVIDENCE</p><h3>Sources behind the assessment.</h3><p class="small muted">These are the recorded passages from the same knowledge snapshot used in this run. Human validation is shown separately from confidence.</p>${evidence.length?evidence.map(evidenceCard).join(''):'<div class="drawer-note">No source passages were returned for this provider. Its fit may rely on defaults or missing evidence; inspect the assumptions.</div>'}</section>`;
  else if(state.providerTab==='assumptions') body=`<section><p class="eyebrow">WHAT NEEDS CONFIRMING</p><h3>Keep the uncertainty in view.</h3><p class="small muted">Missing mandate evidence is not a rejection. A category default is an assumption, and only a human-validated restriction can produce a hard exclusion.</p><h4>Assumptions</h4>${conditionList(assumptions,'No assumptions were returned in this trace.')}<h4>Pivotal conditions</h4>${conditionList(pivotal,'No pivotal condition was returned. This does not establish current financing appetite.')}<h4>Recorded restrictions</h4>${(result.restrictions || []).length?(result.restrictions || []).map(evidenceCard).join(''):'<p class="small muted">No restriction was returned in this trace.</p>'}</section>`;
  else body=`<section><p class="eyebrow">FULL MATCH TRACE</p><h3>Inspect the actual engine output.</h3><p class="small muted">The trace includes the ranking, field states, evidence and solver conditions returned for this provider. It has not been rewritten by an intake model.</p><div class="trace-meta">${[['Original rank',result.rank],['Original score',result.score],['Assumption burden',result.rank_burden ?? result.assumption_weight],['Recorded deals',result.n_deals]].filter(([,value])=>value!==undefined&&value!==null).map(([label,value])=>`<div><span>${escapeHTML(label)}</span><strong class="mono">${escapeHTML(value)}</strong></div>`).join('')}</div><pre class="trace-block" tabindex="0">${escapeHTML(JSON.stringify(result,null,2))}</pre></section>`;
  $('#provider-content').innerHTML=`<div class="provider-hero"><div><p class="eyebrow">${escapeHTML(provider.category || 'CAPITAL PROVIDER')}</p><h2 id="provider-title">${escapeHTML(name)}</h2><div class="provider-hero-meta"><span class="verdict ${attr(result.verdict || '')}">${escapeHTML(humanize(result.verdict || 'Not recorded'))}</span>${result.rank?`<span class="mono">ORIGINAL RANK ${escapeHTML(result.rank)}</span>`:''}${website?`<a href="${attr(website)}" target="_blank" rel="noopener noreferrer">Provider website →</a>`:''}</div>${provider.aliases?.length?`<p class="tiny muted">Also recorded as: ${escapeHTML(provider.aliases.join(', '))}</p>`:''}${provider.home_market?`<p class="tiny muted">Dataset market: ${escapeHTML(provider.home_market)}. Imported market/cohort label; inspect Sources for mandate geography.</p>`:''}</div></div><div class="drawer-provenance">${escapeHTML(resultKnowledge(currentMatch() || {}))}</div><div class="drawer-tabs" role="tablist" aria-label="Provider detail sections">${[['overview','Overview'],['sources',`Sources · ${evidence.length}`],['assumptions',`Assumptions · ${assumptions.length}`],['trace','Full trace']].map(([tab,label])=>`<button type="button" role="tab" aria-selected="${state.providerTab===tab}" class="${state.providerTab===tab?'active':''}" data-provider-tab="${tab}">${escapeHTML(label)}</button>`).join('')}</div><div class="drawer-body" role="tabpanel" tabindex="0">${body}</div>`;
}
function openProvider(index) {
  const result=currentMatch()?.slots?.[state.resultSlot]?.results?.[index];if(!result)return;
  const info=validatedAIRanking(currentMatch().slots[state.resultSlot]);
  state.currentProviderAI=info.available?{info,entry:info.entries.get(providerId(result)),id:providerId(result)}:null;
  state.currentProvider=providerDetails(result);state.providerTab='overview';renderProvider();
  const dialog=$('#provider-dialog');if(!dialog.open)dialog.showModal();dialog.scrollTop=0;
}
function markedText(text,quote) {
  const raw=String(text || '');if(!quote)return escapeHTML(raw);
  const index=raw.indexOf(quote);if(index<0)return escapeHTML(raw);
  return `${escapeHTML(raw.slice(0,index))}<mark>${escapeHTML(quote)}</mark>${escapeHTML(raw.slice(index+quote.length))}`;
}
async function openSource(documentId,{page,location,quote}={}) {
  const op=state.current;if(!op)return;
  const doc=op.documents.find(document=>String(document.id)===String(documentId));if(!doc)return;
  const watch=++state.sourceWatchId,name=doc.name || doc.filename || 'Source document';
  $('#source-content').innerHTML=`<div class="source-header"><h2 id="source-title">${escapeHTML(name)}</h2></div><div class="drawer-body"><p class="muted">Loading the extracted source…</p></div>`;
  const dialog=$('#source-dialog');if(!dialog.open)dialog.showModal();dialog.scrollTop=0;
  try {
    const payload=await requestJSON(routes.documentText(op.id,documentId));
    if(watch!==state.sourceWatchId)return;
    const extracted=payload.document || payload;
    const pages=Array.isArray(extracted.pages)?extracted.pages:extracted.text?[{number:1,text:extracted.text}]:[];
    const archive=doc.archive_member || extracted.archive_member;
    const warnings=[...(extracted.warnings || [])];
    $('#source-content').innerHTML=`<div class="source-header"><p class="eyebrow">${escapeHTML(archive?'EXTRACTED ARCHIVE MEMBER':'EXTRACTED DOCUMENT')}</p><h2 id="source-title">${escapeHTML(name)}</h2><p class="small muted">${escapeHTML([archive?`Archive member: ${archive}`:'',`${pages.length} extracted ${pages.length===1?'page or section':'pages or sections'}`].filter(Boolean).join(' · '))}</p><a class="source-link" href="${attr(routes.document(op.id,documentId))}" target="_blank" rel="noopener noreferrer">${archive?'Download original archive':'Download original file'} →</a>${quote?`<div class="citation-excerpt"><span class="eyebrow">CITED PASSAGE${page?` · PAGE ${escapeHTML(page)}`:''}${location?` · ${escapeHTML(location)}`:''}</span><blockquote>${escapeHTML(quote)}</blockquote></div>`:''}</div><div class="drawer-body">${warnings.length?`<div class="notice">${warnings.map(warning=>`<p>${escapeHTML(itemText(warning))}</p>`).join('')}</div>`:''}${pages.length?pages.map((entry,index)=>`<section class="source-page" data-source-page="${attr(entry.number ?? entry.page ?? index+1)}" data-source-location="${attr(entry.location || '')}"><p class="eyebrow">${escapeHTML(entry.location || `PAGE ${entry.number ?? entry.page ?? index+1}`)}</p><pre>${markedText(entry.text,quote)}</pre></section>`).join(''):'<div class="drawer-note">No readable text was extracted from this attachment. Review the original file. Text-based intake cannot infer its visual contents.</div>'}</div>`;
    const target=$$('.source-page',dialog).find(node=>(page&&node.dataset.sourcePage===String(page)) || (location&&node.dataset.sourceLocation===location));
    if(target && !quote) target.scrollIntoView({block:'start'});
  }catch(error){if(watch===state.sourceWatchId)$('#source-content').innerHTML=`<div class="source-header"><h2 id="source-title">${escapeHTML(name)}</h2></div><div class="drawer-body"><div class="notice notice-error" role="alert">${escapeHTML(error.message)}</div></div>`;}
}
async function openVersion(index) {
  const version=state.current?.versions?.[index];if(!version)return;
  const dialog=$('#version-dialog'),op=state.current;
  const header=`<div class="source-header"><p class="eyebrow">CONFIRMED INTAKE</p><h2 id="version-title">${escapeHTML(version.label || `Intake version ${index+1}`)}</h2><p>${escapeHTML(niceDate(version.created_at || version.confirmed_at,true))}</p></div>`;
  const action=`<div class="action-row"><button type="button" class="button button-primary" data-match-version="${attr(version.id)}" ${!hasKnowledge()?'disabled':''}>Match this version →</button></div>`;
  $('#version-content').innerHTML=`${header}<div class="drawer-body"><p class="muted">Loading the saved intake…</p></div>`;if(!dialog.open)dialog.showModal();
  try {
    const saved=version.deal?version:version.id===op.confirmed_version_id?op.intake:await requestJSON(`${routes.opportunity(op.id)}/versions/${segment(version.id)}`);
    if(state.current?.id!==op.id || !dialog.open)return;
    const intake=saved.intake || saved;
    $('#version-content').innerHTML=`${header}<div class="drawer-body"><p class="draft-summary">${escapeHTML(intake.summary || version.summary || '')}</p>${intake.fields?.length?factsList(intake.fields):`<pre class="trace-block">${escapeHTML(JSON.stringify(intake.deal || {},null,2))}</pre>`}${action}</div>`;
  }catch(error){$('#version-content').innerHTML=`${header}<div class="drawer-body"><p class="small muted">${escapeHTML(version.summary || '')}</p><div class="notice">This saved version is available for matching, but its read-only details could not be loaded. ${escapeHTML(error.message)}</div>${action}</div>`;}
}
function bindDropZone() {
  const zone=$('#drop-zone');if(!zone)return;
  zone.addEventListener('dragover',event=>{event.preventDefault();if(!state.busy)zone.classList.add('drag-over');});
  zone.addEventListener('dragleave',event=>{if(!zone.contains(event.relatedTarget))zone.classList.remove('drag-over');});
  zone.addEventListener('drop',event=>{event.preventDefault();zone.classList.remove('drag-over');if(!state.busy)addFiles([...event.dataTransfer.files]);});
  zone.addEventListener('keydown',event=>{if(event.target===zone && ['Enter',' '].includes(event.key)){event.preventDefault();if(!state.busy)$('#file-input')?.click();}});
}
async function deleteOpportunity() {
  const op=state.current;if(!op || state.busy)return;
  if(!window.confirm(`Delete “${op.title || 'this opportunity'}” and all of its private source material? This cannot be undone.`))return;
  await runAction(async()=>{await requestJSON(routes.opportunity(op.id),{method:'DELETE'});state.opportunities=state.opportunities.filter(item=>item.id!==op.id);newOpportunity();toast('Opportunity and source material deleted.');});
}

document.addEventListener('click',event=>{
  if(state.busy && !event.target.closest('#busy-dialog')) { event.preventDefault(); return; }
  if($('#sidebar').classList.contains('open')&&!event.target.closest('#sidebar')&&!event.target.closest('#mobile-menu')){closeMobileMenu();event.preventDefault();return;}
  const card=event.target.closest('.provider-card[data-provider-index]');
  if(card) {
    // Keep future links/controls independent, and let analysts select/copy the rationale.
    if(event.target.closest('a,button,input,select,textarea,summary,[contenteditable="true"]')) return;
    const selection=window.getSelection();
    if(selection && !selection.isCollapsed && selection.rangeCount && selection.getRangeAt(0).intersectsNode(card)) return;
    openProvider(Number(card.dataset.providerIndex));return;
  }
  const target=event.target.closest('button,a');
  if(!target) {if(event.target.closest('#drop-zone')&&!state.busy)$('#file-input')?.click();return;}
  if(target.disabled)return;
  if(target.classList.contains('dialog-close')) {target.closest('dialog')?.close();return;}
  if(target.id==='new-opportunity') {newOpportunity();return;}
  if(target.id==='mobile-menu') {const open=$('#sidebar').classList.toggle('open');target.setAttribute('aria-expanded',String(open));return;}
  if(target.dataset.openOpportunity!==undefined) {closeMobileMenu();loadOpportunity(target.dataset.openOpportunity);return;}
  if(target.dataset.step) {
    if(state.busy)return;
    if($('#intake-editor'))state.editedDeal=collectDeal({validate:false});
    state.viewStep=Number(target.dataset.step);render();scrollWorkspaceTop();return;
  }
  if(target.id==='choose-files'){event.stopPropagation();if(!state.busy)$('#file-input')?.click();return;}
  if(target.id==='toggle-paste'){const area=$('#paste-area');area.hidden=!area.hidden;target.setAttribute('aria-expanded',String(!area.hidden));if(!area.hidden)$('#paste-text')?.focus();return;}
  if(target.id==='submit-text'){addText();return;}
  if(target.id==='synthesize'){synthesize();return;}
  if(target.id==='confirm-match'){confirmIntake(true);return;}
  if(target.id==='save-intake'){confirmIntake(false);return;}
  if(target.id==='run-match'){runMatch();return;}
  if(target.id==='add-intake-slot'){changeSlots();return;}
  if(target.dataset.removeIntakeSlot!==undefined){changeSlots(Number(target.dataset.removeIntakeSlot));return;}
  if(target.dataset.slotIndex!==undefined){state.resultSlot=Number(target.dataset.slotIndex);state.providerQuery='';resetResultPagination();render();return;}
  if(target.dataset.rankingMode){state.rankingModes[state.resultSlot]=target.dataset.rankingMode;resetResultPagination();render();$(`[data-ranking-mode="${target.dataset.rankingMode}"]`)?.focus();return;}
  if(target.dataset.showMoreGroup){const kind=target.dataset.showMoreGroup;if(kind==='eligible')state.visibleProviders+=15;else if(Object.hasOwn(state.groupLimits,kind))state.groupLimits[kind]+=15;render();return;}
  if(target.dataset.resultGroupTarget){const group=$(`[data-result-group="${target.dataset.resultGroupTarget}"]`);if(group){group.scrollIntoView({block:'start',behavior:window.matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});$('h3',group)?.focus({preventScroll:true});}else toast('No providers in this group match the current search.');return;}
  if(target.id==='show-more-providers'){state.visibleProviders+=15;render();return;}
  if(target.dataset.providerIndex!==undefined){openProvider(Number(target.dataset.providerIndex));return;}
  if(target.dataset.providerTab){state.providerTab=target.dataset.providerTab;renderProvider();$(`[data-provider-tab="${state.providerTab}"]`)?.focus();return;}
  if(target.dataset.citation){openSource(target.dataset.citation,{page:target.dataset.page,location:target.dataset.location,quote:target.dataset.quote});return;}
  if(target.dataset.sourceDocument){openSource(target.dataset.sourceDocument);return;}
  if(target.dataset.versionIndex!==undefined){openVersion(Number(target.dataset.versionIndex));return;}
  if(target.dataset.matchVersion){runMatch({versionId:target.dataset.matchVersion});return;}
  if(target.id==='delete-opportunity'){deleteOpportunity();return;}
  if(target.id==='retry-workspace'){initialize();return;}
});
document.addEventListener('change',event=>{
  if(event.target.id==='file-input'){const files=[...event.target.files];event.target.value='';addFiles(files);}
  if(event.target.hasAttribute('data-skip-question')) {
    const node=event.target.closest('[data-question-id]');
    $$('textarea,select,input:not([data-skip-question])',node).forEach(input=>{input.disabled=event.target.checked;});
  }
});
document.addEventListener('input',event=>{
  if(event.target.id==='provider-search') {
    const cursor=event.target.selectionStart;state.providerQuery=event.target.value;resetResultPagination();render();const search=$('#provider-search');search?.focus();try{search?.setSelectionRange(cursor,cursor);}catch{/* Some browsers do not support selection on search inputs. */}
  }
});
document.addEventListener('submit',event=>{
  if(event.target.id==='questions-form'){event.preventDefault();submitAnswers();}
  if(event.target.id==='weights-form') {
    event.preventDefault();const weights={};
    for(const input of $$('input',event.target)){if(!input.checkValidity() || input.value===''){input.reportValidity();return;}weights[input.name]=Number(input.value);}
    runMatch({weights});
  }
});
document.addEventListener('keydown',event=>{
  if(state.busy) {
    if(event.key==='Escape')event.preventDefault();
    if(event.key==='Tab') {event.preventDefault();$('#job-status').focus({preventScroll:true});}
    return;
  }
  const card=event.target.closest('.provider-card[data-provider-index]');
  if(card && event.target===card && ['Enter',' '].includes(event.key)) {
    event.preventDefault();if(!event.repeat)openProvider(Number(card.dataset.providerIndex));return;
  }
  if(event.key==='Escape')closeMobileMenu();
  const tab=event.target.closest('[role=tab]');
  if(tab&&['ArrowRight','ArrowLeft','Home','End'].includes(event.key)){
    const tabs=$$('[role=tab]',tab.closest('[role=tablist]'));let next=tabs.indexOf(tab);
    if(event.key==='ArrowRight')next=(next+1)%tabs.length;
    if(event.key==='ArrowLeft')next=(next-1+tabs.length)%tabs.length;
    if(event.key==='Home')next=0;if(event.key==='End')next=tabs.length-1;
    const slot=tabs[next].dataset.slotIndex,providerTab=tabs[next].dataset.providerTab;
    event.preventDefault();tabs[next].click();
    if(slot!==undefined)$(`[data-slot-index="${slot}"]`)?.focus();
    if(providerTab)$(`[data-provider-tab="${providerTab}"]`)?.focus();
  }
});
$$('dialog').forEach(dialog=>{
  dialog.addEventListener('click',event=>{if(dialog.id!=='busy-dialog'&&event.target===dialog){const box=dialog.getBoundingClientRect();if(event.clientX<box.left||event.clientX>box.right||event.clientY<box.top||event.clientY>box.bottom)dialog.close();}});
  dialog.addEventListener('close',()=>{if(dialog.id==='source-dialog')state.sourceWatchId++;});
});
$('#busy-dialog').addEventListener('cancel',event=>{if(state.busy)event.preventDefault();});
window.addEventListener('popstate',()=>{const id=new URL(window.location.href).searchParams.get('opportunity');if(id)loadOpportunity(id);else newOpportunity();});

async function initialize() {
  clearError();setBusy(true,'Opening the workspace','Checking the private storage, intake model and live knowledge connection.');
  const outcomes=await Promise.allSettled([requestJSON(routes.config),requestJSON(routes.opportunities)]);
  if(outcomes[0].status==='fulfilled')state.config=outcomes[0].value;
  if(outcomes[1].status==='fulfilled')state.opportunities=outcomes[1].value.items || [];
  const failed=outcomes.filter(outcome=>outcome.status==='rejected');
  if(failed.length) {
    setBusy(false);render();showError(failed[0].reason);
    content.insertAdjacentHTML('afterbegin','<div class="retry-row"><button class="button button-secondary button-small" type="button" id="retry-workspace">Retry workspace connection</button></div>');
    return;
  }
  if(!Object.values(state.config.vocab || {}).some(values=>Array.isArray(values)&&values.length)) {
    try{state.config.vocab=await requestJSON('/api/options');}catch{/* Keep explicit setup diagnostics; no made-up vocabulary. */}
  }
  const help=state.config.capabilities?.private_walkthrough || state.config.capabilities?.walkthrough;
  $('#walkthrough-link').hidden=!help;
  render();setBusy(false);
  const id=new URL(window.location.href).searchParams.get('opportunity');
  if(id) await loadOpportunity(id);
}
initialize();
