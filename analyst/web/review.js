/* Private human-review UI. Evidence is untrusted text; no source HTML is executed. */
(() => {
  'use strict';
  const $ = (selector) => document.querySelector(selector);
  const state = {data:null, ratings:{}, saved:{}, revision:0, index:0, evidenceOpen:false, dirty:false, saving:null, timer:null, conflict:false, recovery:null, navigating:false,finalizing:false};
  const fields = ['usefulness','fully_supported','contradiction','uncertainty'];
  const blank = () => ({usefulness:null,fully_supported:null,contradiction:null,uncertainty:null,notes:'',evidence_opened:false});
  const copy = (value) => JSON.parse(JSON.stringify(value));
  const same = (a,b) => JSON.stringify(a) === JSON.stringify(b);
  const complete = (rating) => !!rating && Number.isInteger(rating.usefulness) && rating.usefulness >= 0 && rating.usefulness <= 3 && ['yes','no','not_assessable'].includes(rating.fully_supported) && ['yes','no','not_assessable'].includes(rating.contradiction) && ['clear','partial','poor','not_applicable'].includes(rating.uncertainty) && rating.evidence_opened === true;
  const current = () => state.data.items[state.index];
  const draftKey = () => 'gaia-human-review-draft:' + state.data.study.id;
  const count = (ratings) => state.data.items.filter(item => complete(ratings[item.id])).length;
  const errorText = (error) => error?.message || 'This action did not complete. Your browser draft is still available.';

  async function api(path, options={}) {
    let response;
    try { response = await fetch(path,{credentials:'same-origin',cache:'no-store',signal:AbortSignal.timeout(30000),...options,headers:{'Content-Type':'application/json',...options.headers}}); }
    catch { throw new Error('Connection interrupted. Your changes are kept in this browser. Retry saving when you are connected.'); }
    const contentType = response.headers.get('content-type') || '';
    if (response.status === 401 || response.status === 403 || (response.redirected && !contentType.includes('application/json'))) throw new Error('Your sign-in may have expired. Download your browser draft, then sign in again and return to this page.');
    let value;
    try { value = await response.json(); } catch { throw new Error('The review service returned an unexpected response. Your browser draft is still available.'); }
    if (!response.ok) {
      const message = typeof value.detail === 'string' ? value.detail : typeof value.error === 'string' ? value.error : value.error?.message || value.message;
      const error = new Error(message || 'The review service could not complete that action.');
      error.status = response.status;
      throw error;
    }
    return value;
  }

  function saveLabel(text, type='') { $('#save-state').textContent=text; $('#save-state').dataset.state=type; }
  function showError(error) {
    const conflict = error.status === 409;
    state.conflict ||= conflict;
    $('#error').hidden=false;
    $('#error-text').textContent=conflict ? 'A newer saved version exists, or this review was locked elsewhere. Your browser draft has not overwritten it. Download your draft before loading the saved version.' : errorText(error);
    $('#retry-save').hidden=conflict || !state.dirty;
    $('#conflict-reload').hidden=!conflict;
    saveLabel(conflict ? 'Saved version changed · review paused' : 'Changes need saving','error');
    if (conflict) setEditingDisabled(true);
    updateProgress();
  }
  function clearError() { $('#error').hidden=true; $('#retry-save').hidden=true; }
  function persistDraft() {
    if (!state.data || state.data.locked) return;
    try { localStorage.setItem(draftKey(),JSON.stringify({study_id:state.data.study.id,revision:state.revision,ratings:state.ratings,saved_at:new Date().toISOString()})); }
    catch { saveLabel('Browser backup unavailable · server save still active'); }
  }
  function download(value,name) {
    const url=URL.createObjectURL(new Blob([JSON.stringify(value,null,2)+'\n'],{type:'application/json'}));
    const a=document.createElement('a'); a.href=url; a.download=name; document.body.append(a); a.click(); a.remove(); setTimeout(()=>URL.revokeObjectURL(url),1000);
  }
  function downloadDraft(recovery=false) {
    if (!state.data) return;
    const draft=recovery && state.recovery ? state.recovery : {study_id:state.data.study.id,revision:state.revision,ratings:state.ratings,saved_at:new Date().toISOString()};
    download({...draft,kind:'browser_draft',locked:!!state.data.locked},'human-review-browser-draft.json');
  }
  function markDirty() {
    state.dirty=!same(state.ratings,state.saved);
    persistDraft();
    if (state.dirty) saveLabel('Saving your changes…');
    updateProgress();
    clearTimeout(state.timer);
    state.timer=setTimeout(()=>flush().catch(showError),450);
  }
  async function flush() {
    clearTimeout(state.timer);
    if (state.conflict) throw Object.assign(new Error('Load the latest saved version before continuing.'),{status:409});
    if (state.recovery) throw new Error('Choose whether to restore the browser draft or use the saved version before continuing.');
    if (state.saving) { await state.saving; if (state.dirty) return flush(); return; }
    if (!state.dirty || state.data.locked) return;
    const sent=copy(state.ratings), revision=state.revision;
    saveLabel('Saving your changes…');
    state.saving=(async()=>{
      const result=await api('/api/review',{method:'PUT',body:JSON.stringify({revision,ratings:sent})});
      if (!Number.isInteger(result.revision)) throw new Error('The save response was incomplete. Your browser draft is kept for recovery.');
      state.revision=result.revision;
      state.saved=sent;
      state.dirty=!same(state.ratings,sent);
      persistDraft();
      clearError();
      saveLabel(state.dirty ? 'Saving your latest changes…' : 'All changes saved', state.dirty?'':'saved');
    })();
    try { await state.saving; } finally { state.saving=null; updateProgress(); }
    if (state.dirty) return flush();
  }

  function updateProgress() {
    if (!state.data) return;
    const total=state.data.items.length, savedCount=count(state.saved), draftCount=count(state.ratings);
    $('#progress-text').textContent=`${savedCount} of ${total} ratings saved` + (draftCount>savedCount ? ` · ${draftCount-savedCount} ready to save` : '');
    $('#review-progress').max=total; $('#review-progress').value=savedCount;
    $('#item-counter').textContent=`Item ${state.index+1} of ${total}`;
    const canFinish=savedCount===total && !state.dirty && !state.saving && !state.conflict && !state.recovery && !state.data.locked && !state.finalizing;
    $('#finalize-review').disabled=!canFinish;
    $('#finish-status').textContent=state.finalizing ? 'Saving and locking your final ratings…' : canFinish ? 'All ratings are saved. Your review is ready to lock.' : state.data.locked ? 'This review is locked.' : `Complete and save all ${total} ratings before locking.`;
    const rating=state.ratings[current().id];
    $('#item-status').textContent=complete(rating) ? (same(rating,state.saved[current().id]) ? 'Rating saved' : 'Rating complete · saving') : 'Not yet complete';
    $('#item-status').classList.toggle('complete',complete(rating));
    $('#previous-item').disabled=state.index===0 || state.navigating;
    $('#next-item').disabled=state.index===total-1 || state.navigating;
    $('#next-unrated').disabled=state.navigating || draftCount===total;
    $('#next-item').textContent=state.index===total-1 ? 'Last item' : 'Save & next';
    document.querySelectorAll('#item-list button').forEach((button,index)=>{
      const done=complete(state.ratings[state.data.items[index].id]);
      button.classList.toggle('complete',done); button.classList.toggle('current',index===state.index);
      button.setAttribute('aria-label',`Item ${index+1}${done?', complete':', incomplete'}${index===state.index?', current':''}`);
      button.setAttribute('aria-current',index===state.index?'step':'false');
    });
  }
  function setEditingDisabled(disabled) {
    $('#usefulness-field').disabled=disabled;
    for (const name of ['support','contradiction','uncertainty']) $(`#${name}-field`).disabled=disabled || !state.evidenceOpen;
    $('#review-notes').disabled=disabled;
    $('#open-evidence').disabled=disabled || state.ratings[current().id]?.usefulness==null;
    $('#inspect-evidence-mobile').disabled=disabled || state.ratings[current().id]?.usefulness==null;
  }
  function renderEvidence(value) {
    const container=$('#evidence-content'); container.replaceChildren();
    const render=(label,body)=>{
      const section=document.createElement('section'); section.className='evidence-section';
      const heading=document.createElement('h3'); heading.textContent=label;
      const pre=document.createElement('pre'); pre.textContent=typeof body==='string'?body:JSON.stringify(body,null,2);pre.tabIndex=0;pre.setAttribute('aria-label',label);
      section.append(heading,pre);container.append(section);
    };
    if (value && typeof value==='object' && !Array.isArray(value)) {
      for (const [key,body] of Object.entries(value)) render(key.replaceAll('_',' '),body);
    } else render('Archived evidence',value==null?'No source evidence is available for this item.':value);
  }
  function renderItem() {
    const item=current(), rating=state.ratings[item.id] || blank();
    state.evidenceOpen=false;
    $('#brief-name').textContent=item.brief_name || 'Opportunity brief';
    $('#slot-name').textContent=typeof item.slot==='object'?JSON.stringify(item.slot):item.slot || 'Financing slot';
    $('#brief-text').textContent=item.brief || '';
    $('#provider-name').textContent=item.provider || 'Provider recommendation';
    $('#rationale-text').textContent=item.rationale || '';
    $('#item-id').textContent=item.id;
    $('#brief-details').open=false;
    $('#evidence-content').hidden=true;
    $('#return-to-ratings').hidden=true;
    $('#evidence-content').replaceChildren();
    $('#open-evidence').textContent='Inspect source evidence';
    $('#open-evidence').setAttribute('aria-expanded','false');
    $('#grounding-lock').hidden=false;
    $('#consistency-note').hidden=true;
    $('#evidence-hint').textContent=rating.usefulness==null ? 'Choose a usefulness rating first. Then inspect the source evidence.' : 'Open the archived deal context and source evidence before completing the claim checks.';
    for (const name of fields) document.querySelectorAll(`input[name="${name}"]`).forEach(input=>{input.checked=rating[name]!=null && String(rating[name])===input.value;});
    $('#review-notes').value=rating.notes || '';
    setEditingDisabled(state.conflict || state.data.locked || !!state.recovery);
    updateProgress();
  }
  function renderItemList() {
    const fragment=document.createDocumentFragment();
    state.data.items.forEach((item,index)=>{const button=document.createElement('button');button.type='button';button.textContent=String(index+1).padStart(2,'0');button.addEventListener('click',()=>navigate(index));fragment.append(button);});
    $('#item-list').replaceChildren(fragment);
  }
  function recordChange(name,value) {
    if (state.conflict || state.data.locked || state.recovery) return;
    const id=current().id;
    state.ratings[id]={...blank(),...state.ratings[id],[name]:value};
    $('#consistency-note').hidden=true;
    if (name==='fully_supported' && value==='yes' && state.ratings[id].contradiction==='yes') {
      state.ratings[id].contradiction=null;
      $('#consistency-note').textContent='A fully supported rationale cannot contain a contradiction. Please confirm the contradiction check again.';
      $('#consistency-note').hidden=false;
    }
    if (name==='contradiction' && value==='yes' && state.ratings[id].fully_supported==='yes') {
      state.ratings[id].fully_supported='no';
      $('#consistency-note').textContent='“Fully supported” was changed to “No” because you flagged a contradiction.';
      $('#consistency-note').hidden=false;
    }
    if (name==='fully_supported' || name==='contradiction') for (const field of ['fully_supported','contradiction']) document.querySelectorAll(`input[name="${field}"]`).forEach(input=>{input.checked=state.ratings[id][field]===input.value;});
    $('#open-evidence').disabled=state.ratings[id].usefulness==null;
    $('#inspect-evidence-mobile').disabled=state.ratings[id].usefulness==null;
    if (!state.evidenceOpen && name==='usefulness') $('#evidence-hint').textContent='Now inspect the archived deal context and source evidence to check the claims.';
    markDirty();
  }
  async function navigate(index) {
    if (state.navigating || index<0 || index>=state.data.items.length) return;
    state.navigating=true;updateProgress();
    try { await flush(); state.index=index;renderItem();$('#provider-name').focus({preventScroll:true});$('.progress-area').scrollIntoView({behavior:'smooth',block:'start'}); }
    catch(error){showError(error);}
    finally{state.navigating=false;updateProgress();}
  }
  function nextIncomplete() {
    for(let distance=1;distance<=state.data.items.length;distance++){const index=(state.index+distance)%state.data.items.length;if(!complete(state.ratings[state.data.items[index].id]))return index;}
    return state.index;
  }
  function begin() { $('#guide').hidden=true;$('#review-workspace').hidden=false;renderItem(); }

  function renderRecovery() {
    let draft;
    try {draft=JSON.parse(localStorage.getItem(draftKey()) || 'null');}catch{return;}
    if (!draft || draft.study_id!==state.data.study.id || !draft.ratings || same(draft.ratings,state.saved)) return;
    state.recovery=draft;
    const compatible=draft.revision===state.revision;
    $('#recovery').hidden=false;
    $('#recovery-description').textContent=compatible ? 'This browser has changes that were not saved to the server. Restore them to continue, or use the saved version. Downloading a draft keeps a separate backup.' : 'This browser draft was made against a different saved version. Download it for reference. Load the saved version to avoid overwriting newer work.';
    $('#restore-draft').hidden=!compatible;
    $('#start-review').disabled=true;
    setEditingDisabled(true);
  }
  function endRecovery() { state.recovery=null;$('#recovery').hidden=true;$('#start-review').disabled=false;setEditingDisabled(false);updateProgress(); }

  function metricPanel(title,methods,key,max,percent=false) {
    const section=document.createElement('section');section.className='result-panel';
    const heading=document.createElement('h3');heading.textContent=title;section.append(heading);
    for(const method of methods) {
      const row=document.createElement('div');row.className='result-row';
      const label=document.createElement('div');label.className='result-label';label.textContent=method.label || method.method || 'Method';
      const meta=document.createElement('span');meta.className='result-meta';meta.textContent=`${method.n_unique ?? '—'} unique rationales`+(percent?` · ${method.assessable_count ?? '—'} assessable`:'');label.append(meta);
      const track=document.createElement('div');track.className='result-track';track.setAttribute('aria-hidden','true');
      const value=method[key], fill=document.createElement('div');fill.className='result-fill';fill.style.width=Number.isFinite(value)?`${Math.max(0,Math.min(100,value/max*100))}%`:'0%';track.append(fill);
      for(const brief of method.briefs || []) {const number=brief[percent?'fully_supported_share':'usefulness'];if(!Number.isFinite(number))continue;const dot=document.createElement('span');dot.className='result-dot';dot.style.left=`${Math.max(0,Math.min(100,number/max*100))}%`;dot.title=`${brief.brief_name || 'Brief'}: ${percent?(number*100).toFixed(1)+'%':number.toFixed(2)}`;track.append(dot);}
      const number=document.createElement('div');number.className='result-value';number.textContent=Number.isFinite(value)?percent?`${(value*100).toFixed(1)}%`:value.toFixed(2):'N/A';
      row.append(label,track,number);section.append(row);
    }
    return section;
  }
  async function showResults() {
    $('#guide').hidden=true;$('#review-workspace').hidden=true;$('#recovery').hidden=true;$('#results-section').hidden=false;
    $('#download-draft').disabled=false;
    saveLabel('Review locked · ratings are final','saved');
    if (state.data.finalized_at) $('#locked-description').textContent=`Locked ${new Date(state.data.finalized_at).toLocaleString()}. Ratings are final; method identities are now visible.`;
    const container=$('#results-content');container.replaceChildren();
    const loading=document.createElement('p');loading.textContent='Loading your results…';container.append(loading);
    try {
      const results=await api('/api/review/results');container.replaceChildren();
      const methods=results.methods || [];
      if (methods.length) {
        const note=document.createElement('p');note.className='results-note';note.textContent='Each method is summarized by first averaging within financing slots, then within each brief, and equally across the seven briefs. White markers show brief-level values. Hidden repeats are excluded. This is descriptive single-author evidence, not an independent user study.';container.append(note);
        container.append(metricPanel('Usefulness / relevance · 0–3',methods,'mean_usefulness',3),metricPanel('Fully supported rationales · %',methods,'fully_supported_share',1,true));
        const wrap=document.createElement('div');wrap.className='results-table-wrap';const table=document.createElement('table');table.className='results-table';
        const caption=document.createElement('caption');caption.textContent='Source-check counts · not-assessable items are reported separately.';table.append(caption);
        const thead=document.createElement('thead'),head=document.createElement('tr');for(const text of ['Method','Unique','Assessable','Not assessable','Contradictions']){const th=document.createElement('th');th.scope='col';th.textContent=text;head.append(th);}thead.append(head);table.append(thead);
        const tbody=document.createElement('tbody');for(const method of methods){const tr=document.createElement('tr');for(const value of [method.label||method.method,method.n_unique,method.assessable_count,method.not_assessable_count ?? (Number.isFinite(method.n_unique)&&Number.isFinite(method.assessable_count)?method.n_unique-method.assessable_count:'—'),method.contradiction_count]){const td=document.createElement('td');td.textContent=value ?? '—';tr.append(td);}tbody.append(tr);}table.append(tbody);wrap.append(table);container.append(wrap);
      } else {const pre=document.createElement('pre');pre.className='source-text';pre.textContent=JSON.stringify(results,null,2);container.append(pre);}
      if(results.repeat_agreement){const detail=document.createElement('details');const summary=document.createElement('summary');summary.textContent='Repeat consistency';const pre=document.createElement('pre');pre.className='source-text';pre.textContent=typeof results.repeat_agreement==='string'?results.repeat_agreement:JSON.stringify(results.repeat_agreement,null,2);detail.append(summary,pre);container.append(detail);}
      if(Array.isArray(results.limitations)){const list=document.createElement('ul');list.className='results-note';for(const text of results.limitations){const li=document.createElement('li');li.textContent=String(text);list.append(li);}container.append(list);}
      const downloadButton=document.createElement('button');downloadButton.textContent='Download results JSON';downloadButton.addEventListener('click',()=>download(results,'human-review-results.json'));container.append(downloadButton);
    } catch(error){container.replaceChildren();const p=document.createElement('p');p.textContent='Your review is locked. Results could not be loaded: '+errorText(error);const button=document.createElement('button');button.textContent='Retry results';button.addEventListener('click',showResults);container.append(p,button);}
  }

  async function finalize() {
    if(state.finalizing)return;
    state.finalizing=true;updateProgress();
    try {
      await flush();
      if(count(state.saved)!==state.data.items.length) throw new Error('Complete every rating and inspect the source evidence before locking.');
      $('#confirm-lock').disabled=true;
      saveLabel('Locking your review…');
      const result=await api('/api/review/finalize',{method:'POST',body:JSON.stringify({revision:state.revision})});
      state.data.locked=true;state.data.finalized_at=result.finalized_at || new Date().toISOString();
      if(Number.isInteger(result.revision))state.revision=result.revision;
      try{localStorage.removeItem(draftKey());}catch{}
      clearError();await showResults();
    } catch(error){showError(error);}
    finally{state.finalizing=false;$('#confirm-lock').disabled=false;updateProgress();}
  }

  $('#start-review').addEventListener('click',begin);
  $('#rating-form').addEventListener('submit',event=>event.preventDefault());
  $('#rating-form').addEventListener('change',event=>{if(fields.includes(event.target.name))recordChange(event.target.name,event.target.name==='usefulness'?Number(event.target.value):event.target.value);});
  $('#review-notes').addEventListener('input',event=>recordChange('notes',event.target.value));
  $('#open-evidence').addEventListener('click',()=>{
    if(state.ratings[current().id]?.usefulness==null)return;
    if(!state.evidenceOpen){state.evidenceOpen=true;renderEvidence(current().evidence);$('#evidence-content').hidden=false;$('#open-evidence').textContent='Hide source evidence';$('#open-evidence').setAttribute('aria-expanded','true');$('#grounding-lock').hidden=true;$('#return-to-ratings').hidden=false;$('#evidence-hint').textContent='Check claims against this archived deal context and source packet. Additional details in the common opportunity brief were not necessarily available to the writer.';recordChange('evidence_opened',true);setEditingDisabled(state.conflict||state.data.locked);}
    else {$('#evidence-content').hidden=!$('#evidence-content').hidden;$('#return-to-ratings').hidden=$('#evidence-content').hidden;$('#open-evidence').textContent=$('#evidence-content').hidden?'Show source evidence':'Hide source evidence';$('#open-evidence').setAttribute('aria-expanded',String(!$('#evidence-content').hidden));}
  });
  $('#inspect-evidence-mobile').addEventListener('click',()=>{
    if(state.ratings[current().id]?.usefulness==null || state.conflict || state.data.locked)return;
    if(!state.evidenceOpen || $('#evidence-content').hidden)$('#open-evidence').click();
    $('#evidence-heading').focus({preventScroll:true});$('.evidence-panel').scrollIntoView({behavior:'smooth',block:'start'});
  });
  $('#return-to-ratings').addEventListener('click',()=>{$('#support-heading').focus({preventScroll:true});$('#support-field').scrollIntoView({behavior:'smooth',block:'start'});});
  $('#previous-item').addEventListener('click',()=>navigate(state.index-1));
  $('#next-item').addEventListener('click',()=>navigate(state.index+1));
  $('#next-unrated').addEventListener('click',()=>navigate(nextIncomplete()));
  $('#toggle-item-list').addEventListener('click',()=>{const hidden=!$('#item-list').hidden;$('#item-list').hidden=hidden;$('#toggle-item-list').setAttribute('aria-expanded',String(!hidden));});
  $('#retry-save').addEventListener('click',()=>flush().catch(showError));
  $('#conflict-reload').addEventListener('click',()=>location.reload());
  $('#download-draft').addEventListener('click',()=>downloadDraft());
  $('#error-draft').addEventListener('click',()=>downloadDraft());
  $('#download-recovery').addEventListener('click',()=>downloadDraft(true));
  $('#discard-draft').addEventListener('click',()=>{try{localStorage.removeItem(draftKey());}catch{}endRecovery();});
  $('#restore-draft').addEventListener('click',()=>{if(state.recovery.revision!==state.revision)return;const allowed=new Set(state.data.items.map(item=>item.id));state.ratings=Object.fromEntries(Object.entries(state.recovery.ratings).filter(([id])=>allowed.has(id)));endRecovery();renderItem();markDirty();begin();});
  $('#export-review').addEventListener('click',async event=>{event.preventDefault();try{await flush();const data=await api('/api/review/export');download(data,'human-review-saved-ratings.json');}catch(error){showError(error);}});
  $('#finalize-review').addEventListener('click',()=>$('#lock-dialog').showModal());
  $('#lock-dialog').addEventListener('close',()=>{if($('#lock-dialog').returnValue==='lock')finalize();});
  window.addEventListener('beforeunload',event=>{if(state.dirty){persistDraft();event.preventDefault();event.returnValue='';}});
  document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden' && state.dirty){persistDraft();flush().catch(showError);}});

  async function load() {
    try {
      const data=await api('/api/review');
      if(!data.study?.id || !Array.isArray(data.items) || !data.items.length || !Number.isInteger(data.revision))throw new Error('The review dataset is not ready. Your existing saved ratings have not been changed.');
      state.data=data;state.ratings=copy(data.ratings || {});state.saved=copy(state.ratings);state.revision=data.revision;
      state.index=Math.max(0,data.items.findIndex(item=>!complete(state.ratings[item.id])));
      $('#download-draft').disabled=false;
      $('#start-review').disabled=false;
      $('#start-review').textContent=Object.keys(state.ratings).length?'Continue review':'Start review';
      renderItemList();renderItem();
      saveLabel(data.locked?'Review locked':'All changes saved','saved');
      if(data.locked){await showResults();return;}
      renderRecovery();
      if(Object.keys(state.ratings).length && !state.recovery)begin();
    } catch(error){$('#error-draft').disabled=!state.data;$('#export-review').hidden=!state.data;showError(error);$('#error-text').textContent=errorText(error);}
  }
  load();
})();
