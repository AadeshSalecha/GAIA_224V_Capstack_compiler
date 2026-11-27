/* Private preference review. Original explanation text is never interpreted as HTML. */
(() => {
  'use strict';
  const $ = selector => document.querySelector(selector);
  const OPTIONS = ['A','B','C'];
  const PROTOCOL_VERSION = '3.0';
  const MODES = ['strict','top_tie','bottom_tie','all_tied'];
  const state = {data:null,ratings:{},saved:{},revision:0,index:0,dirty:false,saving:null,timer:null,conflict:false,recovery:null,navigating:false,finalizing:false};
  const copy = value => JSON.parse(JSON.stringify(value));
  const same = (a,b) => JSON.stringify(a) === JSON.stringify(b);
  const blankSelection = () => ({mode:'strict',best:null,worst:null});
  const blank = () => ({ranking:null,skipped:false,none_useful:false,notes:'',selection:blankSelection()});
  const current = () => state.data.items[state.index];
  const currentRating = () => state.ratings[current().id] || blank();
  const studyBinding = () => ({study_id:state.data.study.id,protocol_version:PROTOCOL_VERSION});
  const draftKey = () => 'gaia-human-review-draft:' + state.data.study.id;
  function validRanking(ranking) {
    if (!Array.isArray(ranking) || !ranking.length || ranking.length>3 || ranking.some(tier=>!Array.isArray(tier)||!tier.length)) return false;
    const flat=ranking.flat();
    return flat.length===3 && new Set(flat).size===3 && flat.every(option=>OPTIONS.includes(option));
  }
  const complete = rating => !!rating && (rating.skipped===true ? rating.ranking===null && rating.none_useful===false : rating.skipped===false && validRanking(rating.ranking));
  const count = ratings => state.data.items.filter(item=>complete(ratings[item.id])).length;
  const errorText = error => error?.message || 'This action did not complete. Your browser draft is still available.';
  function selectionFor(rating) {
    const selection=rating.selection;
    if(selection && MODES.includes(selection.mode) && (selection.best===null||OPTIONS.includes(selection.best)) && (selection.worst===null||OPTIONS.includes(selection.worst))) return copy(selection);
    if(!validRanking(rating.ranking))return blankSelection();
    const rank=rating.ranking;
    if(rank.length===1)return {mode:'all_tied',best:null,worst:null};
    if(rank[0].length===2)return {mode:'top_tie',best:null,worst:rank[1][0]};
    if(rank[1].length===2)return {mode:'bottom_tie',best:rank[0][0],worst:null};
    return {mode:'strict',best:rank[0][0],worst:rank[2][0]};
  }
  const editingBlocked = () => state.conflict || state.data.locked || !!state.recovery || state.finalizing;

  async function api(path,options={}) {
    let response;
    try { response=await fetch(path,{credentials:'same-origin',cache:'no-store',signal:AbortSignal.timeout(30000),...options,headers:{'Content-Type':'application/json',...options.headers}}); }
    catch { throw new Error('Connection interrupted. Your changes are kept in this browser. Retry saving when you are connected.'); }
    const contentType=response.headers.get('content-type') || '';
    if(response.status===401 || response.status===403 || (response.redirected&&!contentType.includes('application/json')))throw new Error('Your sign-in may have expired. Download your browser draft, then sign in again and return to this page.');
    let value;
    try { value=await response.json(); } catch {throw new Error('The review service returned an unexpected response. Your browser draft is still available.');}
    if(!response.ok){const error=new Error(typeof value.detail==='string'?value.detail:typeof value.error==='string'?value.error:value.error?.message||value.message||'The review service could not complete that action.');error.status=response.status;throw error;}
    return value;
  }
  function saveLabel(text,type=''){$('#save-state').textContent=text;$('#save-state').dataset.state=type;}
  function showError(error){
    const conflict=error.status===409;state.conflict ||= conflict;
    $('#error').hidden=false;
    $('#error-text').textContent=conflict?'The saved review or study version has changed, or this review was locked elsewhere. Your browser draft has not overwritten it. Download your draft before loading the saved version.':errorText(error);
    $('#retry-save').hidden=conflict||!state.dirty;$('#conflict-reload').hidden=!conflict;
    saveLabel(conflict?'Saved version changed · review paused':'Changes need saving','error');
    if(state.data)setEditingDisabled();updateProgress();
  }
  function clearError(){$('#error').hidden=true;$('#retry-save').hidden=true;}
  function persistDraft(){
    if(!state.data || state.data.locked)return;
    try{localStorage.setItem(draftKey(),JSON.stringify({...studyBinding(),revision:state.revision,ratings:state.ratings,saved_at:new Date().toISOString()}));}
    catch{saveLabel('Browser backup unavailable · server save still active');}
  }
  function download(value,name){const url=URL.createObjectURL(new Blob([JSON.stringify(value,null,2)+'\n'],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);}
  function downloadDraft(recovery=false){
    if(!state.data)return;
    const draft=recovery&&state.recovery?state.recovery:{...studyBinding(),revision:state.revision,ratings:state.ratings,saved_at:new Date().toISOString()};
    download({...draft,kind:'browser_draft',locked:!!state.data.locked},'human-preference-browser-draft.json');
  }
  function markDirty(){state.dirty=!same(state.ratings,state.saved);persistDraft();if(state.dirty)saveLabel('Saving your choices…');renderChoiceState();updateProgress();clearTimeout(state.timer);state.timer=setTimeout(()=>flush().catch(showError),450);}
  async function flush(){
    clearTimeout(state.timer);
    if(state.conflict)throw Object.assign(new Error('Load the latest saved version before continuing.'),{status:409});
    if(state.recovery)throw new Error('Choose whether to restore the browser draft or use the saved version before continuing.');
    if(state.saving){await state.saving;if(state.dirty)return flush();return;}
    if(!state.dirty || state.data.locked)return;
    const sent=copy(state.ratings),revision=state.revision;
    saveLabel('Saving your choices…');
    state.saving=(async()=>{
      const result=await api('/api/review',{method:'PUT',body:JSON.stringify({...studyBinding(),revision,ratings:sent})});
      if(!Number.isInteger(result.revision))throw new Error('The save response was incomplete. Your browser draft is kept for recovery.');
      state.revision=result.revision;state.saved=sent;state.dirty=!same(state.ratings,sent);persistDraft();clearError();
      saveLabel(state.dirty?'Saving your latest choices…':'All changes saved',state.dirty?'':'saved');
    })();
    try{await state.saving;}finally{state.saving=null;updateProgress();}
    if(state.dirty)return flush();
  }

  function updateProgress(){
    if(!state.data)return;
    const total=state.data.items.length,savedCount=count(state.saved),draftCount=count(state.ratings);
    $('#progress-text').textContent=`${savedCount} of ${total} comparisons saved`+(draftCount>savedCount?` · ${draftCount-savedCount} ready to save`:'');
    $('#review-progress').max=total;$('#review-progress').value=savedCount;$('#item-counter').textContent=`Comparison ${state.index+1} of ${total}`;
    const canFinish=savedCount===total&&!state.dirty&&!state.saving&&!state.conflict&&!state.recovery&&!state.data.locked&&!state.finalizing;
    $('#finalize-review').disabled=!canFinish;
    $('#finish-status').textContent=state.finalizing?'Saving and locking your final choices…':canFinish?'Every comparison is saved. Your review is ready to lock.':state.data.locked?'This review is locked.':`Rank, tie, or skip all ${total} comparisons before locking.`;
    const rating=currentRating();
    $('#item-status').textContent=complete(rating)?same(rating,state.saved[current().id])?'Comparison saved':'Complete · saving':'Not yet complete';
    $('#item-status').classList.toggle('complete',complete(rating));
    $('#previous-item').disabled=state.index===0||state.navigating;
    $('#next-item').disabled=state.index===total-1||state.navigating;
    $('#next-unrated').disabled=state.navigating||draftCount===total;
    $('#next-item').textContent=state.index===total-1?'Last comparison':'Save & next';
    document.querySelectorAll('#item-list button').forEach((button,index)=>{const done=complete(state.ratings[state.data.items[index].id]);button.classList.toggle('complete',done);button.classList.toggle('current',index===state.index);button.setAttribute('aria-label',`Comparison ${index+1}${done?', complete':', incomplete'}${index===state.index?', current':''}`);button.setAttribute('aria-current',index===state.index?'step':'false');});
  }
  function setEditingDisabled(){
    if(!state.data)return;
    const disabled=editingBlocked();
    for(const element of document.querySelectorAll('#explanation-cards button,#tie-options button,#clear-order,#review-notes'))element.disabled=disabled;
    const rating=currentRating();$('#none-useful').disabled=disabled||rating.skipped||!validRanking(rating.ranking);
  }
  function rankText(ranking){return ranking.map((tier,index)=>`${index===0?'First':index===ranking.length-1?'Last':'Middle'}: ${tier.join(' + ')}${tier.length>1?' (tied)':''}`).join(' · ');}
  function renderChoiceState(){
    if(!state.data)return;
    const rating=currentRating(),selection=selectionFor(rating),mode=selection.mode;
    $('#choice-instruction').textContent=rating.skipped?'This comparison is skipped. Choose an explanation to start ranking instead.':mode==='top_tie'?'Top two tied: choose the least useful explanation.':mode==='bottom_tie'?'Bottom two tied: choose the best explanation.':mode==='all_tied'?'All three are tied. You can change the mode below if needed.':'Choose the best, then the least useful. The third goes in the middle.';
    let preview='No choices yet. Choose the best and least useful.';
    if(rating.skipped)preview='Skipped · no preference recorded.';
    else if(validRanking(rating.ranking))preview=rankText(rating.ranking);
    else if(selection.best)preview=`${selection.best} selected best. Choose the least useful explanation.`;
    else if(selection.worst)preview=`${selection.worst} selected least useful. Choose the best explanation.`;
    else if(mode==='top_tie')preview='Choose the least useful; the other two will tie for first.';
    else if(mode==='bottom_tie')preview='Choose the best; the other two will tie for last.';
    $('#order-preview').textContent=preview;
    $('#none-useful').checked=rating.none_useful===true;
    document.querySelectorAll('#tie-options [data-mode]').forEach(button=>{button.setAttribute('aria-pressed',String(!rating.skipped&&button.dataset.mode===mode));});
    document.querySelectorAll('#explanation-cards [data-choice]').forEach(button=>{
      const kind=button.dataset.choice,option=button.dataset.option;
      const selected=!rating.skipped&&(kind==='best'?selection.best===option:selection.worst===option);
      button.setAttribute('aria-pressed',String(selected));
      button.hidden=!rating.skipped&&(mode==='all_tied'||(mode==='top_tie'&&kind==='best')||(mode==='bottom_tie'&&kind==='worst'));
      button.closest('.explanation-card').classList.toggle('is-best',!rating.skipped&&selection.best===option);
      button.closest('.explanation-card').classList.toggle('is-worst',!rating.skipped&&selection.worst===option);
    });
    $('#skip-comparison').textContent=rating.skipped?'Skipped · rank instead':'Skip comparison';
    setEditingDisabled();
  }
  function renderCards(){
    const fragment=document.createDocumentFragment();
    for(const option of current().options){
      const card=document.createElement('article');card.className='explanation-card';card.dataset.option=option.id;
      const heading=document.createElement('h3');heading.textContent='Explanation '+option.id;
      const text=document.createElement('div');text.className='explanation-text';text.textContent=option.rationale;
      const actions=document.createElement('div');actions.className='explanation-actions';
      for(const [kind,label] of [['best','Best'],['worst','Least useful']]){const button=document.createElement('button');button.type='button';button.textContent=label;button.dataset.choice=kind;button.dataset.option=option.id;button.setAttribute('aria-label',`${label}: explanation ${option.id}`);button.setAttribute('aria-pressed','false');button.addEventListener('click',()=>choose(kind,option.id));actions.append(button);}
      card.append(heading,text,actions);fragment.append(card);
    }
    $('#explanation-cards').replaceChildren(fragment);
  }
  function renderItem(){
    const item=current(),rating=currentRating();
    $('#provider-name').textContent=item.provider||'Provider comparison';$('#brief-name').textContent=item.brief_name||'Opportunity';$('#slot-name').textContent=typeof item.slot==='object'?JSON.stringify(item.slot):item.slot||'Financing slot';$('#brief-text').textContent=item.brief||'';$('#brief-details').open=false;$('#item-id').textContent=item.id;
    $('#review-notes').value=rating.notes||'';$('.notes-details').open=false;
    $('#tie-options').open=rating.skipped||selectionFor(rating).mode!=='strict';
    renderCards();renderChoiceState();updateProgress();
  }
  function commitSelection(selection){
    const previous=currentRating();
    const rating={...blank(),...previous,selection,ranking:null,skipped:false,none_useful:false};
    if(selection.mode==='all_tied')rating.ranking=[OPTIONS.slice()];
    else if(selection.mode==='top_tie'&&selection.worst)rating.ranking=[OPTIONS.filter(option=>option!==selection.worst),[selection.worst]];
    else if(selection.mode==='bottom_tie'&&selection.best)rating.ranking=[[selection.best],OPTIONS.filter(option=>option!==selection.best)];
    else if(selection.mode==='strict'&&selection.best&&selection.worst&&selection.best!==selection.worst)rating.ranking=[[selection.best],OPTIONS.filter(option=>option!==selection.best&&option!==selection.worst),[selection.worst]];
    if(validRanking(rating.ranking))rating.none_useful=previous.none_useful===true;
    state.ratings[current().id]=rating;markDirty();
  }
  function choose(kind,option){
    if(editingBlocked())return;
    let selection=selectionFor(currentRating());
    if(currentRating().skipped||selection.mode==='all_tied')selection=blankSelection();
    selection[kind]=option;
    if(selection.best===selection.worst)selection[kind==='best'?'worst':'best']=null;
    commitSelection(selection);
  }
  function changeMode(mode){if(editingBlocked())return;commitSelection({...blankSelection(),mode});}
  function skip(){
    if(editingBlocked())return;
    const previous=currentRating();
    state.ratings[current().id]={...blank(),notes:previous.notes||'',skipped:!previous.skipped,selection:previous.skipped?blankSelection():null};markDirty();
  }
  function renderItemList(){const fragment=document.createDocumentFragment();state.data.items.forEach((item,index)=>{const button=document.createElement('button');button.type='button';button.textContent=String(index+1).padStart(2,'0');button.addEventListener('click',()=>navigate(index));fragment.append(button);});$('#item-list').replaceChildren(fragment);}
  async function navigate(index){
    if(state.navigating||index<0||index>=state.data.items.length)return;
    state.navigating=true;updateProgress();
    try{await flush();state.index=index;renderItem();$('#provider-name').focus({preventScroll:true});$('.progress-area').scrollIntoView({behavior:'smooth',block:'start'});}
    catch(error){showError(error);}finally{state.navigating=false;updateProgress();}
  }
  function nextIncomplete(){for(let distance=1;distance<=state.data.items.length;distance++){const index=(state.index+distance)%state.data.items.length;if(!complete(state.ratings[state.data.items[index].id]))return index;}return state.index;}
  function begin(){$('#guide').hidden=true;$('#review-workspace').hidden=false;renderItem();}
  function renderRecovery(){
    let draft;try{draft=JSON.parse(localStorage.getItem(draftKey())||'null');}catch{return;}
    if(!draft||draft.study_id!==state.data.study.id||!draft.ratings||same(draft.ratings,state.saved))return;
    state.recovery=draft;const compatible=draft.revision===state.revision&&draft.protocol_version===PROTOCOL_VERSION;
    $('#recovery').hidden=false;$('#recovery-description').textContent=compatible?'This browser has choices that were not saved to the server. Restore them to continue, or use the saved version. Downloading a draft keeps a separate backup.':'This browser draft was made against a different saved version. Download it for reference, then load the saved version to avoid overwriting newer work.';
    $('#restore-draft').hidden=!compatible;$('#start-review').disabled=true;setEditingDisabled();
  }
  function endRecovery(){state.recovery=null;$('#recovery').hidden=true;$('#start-review').disabled=false;setEditingDisabled();updateProgress();}

  function metricPanel(title,methods,key,rank=false){
    const section=document.createElement('section');section.className='result-panel';const heading=document.createElement('h3');heading.textContent=title;section.append(heading);
    for(const method of methods){
      const row=document.createElement('div');row.className='result-row';const label=document.createElement('div');label.className='result-label';label.textContent=method.label||method.method||'Method';const meta=document.createElement('span');meta.className='result-meta';meta.textContent=`${method.n_comparisons??'—'} ranked comparisons`;label.append(meta);
      const track=document.createElement('div');track.className='result-track';track.setAttribute('aria-hidden','true');const value=method[key];const position=n=>Math.max(0,Math.min(100,rank?(n-1)/2*100:n*100));
      if(!rank){const fill=document.createElement('div');fill.className='result-fill';fill.style.width=Number.isFinite(value)?position(value)+'%':'0%';track.append(fill);}
      for(const brief of method.briefs||[]){const n=brief[key];if(!Number.isFinite(n))continue;const dot=document.createElement('span');dot.className='result-dot';dot.style.left=position(n)+'%';dot.title=`${brief.brief_name||'Brief'}: ${rank?n.toFixed(2):(n*100).toFixed(1)+'%'}`;track.append(dot);}
      if(rank&&Number.isFinite(value)){const dot=document.createElement('span');dot.className='result-mean';dot.style.left=position(value)+'%';track.append(dot);}
      const number=document.createElement('div');number.className='result-value';number.textContent=Number.isFinite(value)?rank?value.toFixed(2):(value*100).toFixed(1)+'%':'N/A';row.append(label,track,number);section.append(row);
    }
    const scale=document.createElement('p');scale.className='metric-scale';scale.textContent=rank?'1 = first · 2 = middle · 3 = last. Lower is better.':'0–100%. Tied first choices split credit equally.';section.append(scale);return section;
  }
  async function showResults(){
    $('#guide').hidden=true;$('#review-workspace').hidden=true;$('#recovery').hidden=true;$('#results-section').hidden=false;$('#download-draft').disabled=false;saveLabel('Review locked · choices are final','saved');
    if(state.data.finalized_at)$('#locked-description').textContent=`Locked ${new Date(state.data.finalized_at).toLocaleString()}. Choices are final; method identities are now visible.`;
    const container=$('#results-content');container.replaceChildren();const loading=document.createElement('p');loading.textContent='Loading your results…';container.append(loading);
    try{
      const results=await api('/api/review/results');container.replaceChildren();
      const counts=results.counts||{};const summary=document.createElement('p');summary.className='results-counts';summary.textContent=`${counts.ranked??0} ranked · ${counts.skipped??0} skipped · ${counts.tied??0} with ties · ${counts.none_useful??0} marked none useful`;container.append(summary);
      const note=document.createElement('p');note.className='results-note';note.textContent='This is an exploratory, single-author explanation preference review. Methods are averaged within provider, slot, and brief, then equally across briefs. White markers show available brief-level values. Skips are excluded; ties receive shared first-choice credit and average ranks. These choices do not establish factual accuracy or provider eligibility.';container.append(note);
      const methods=results.methods||[];
      if(methods.length)container.append(metricPanel('First-choice share · higher is better',methods,'first_choice_share'),metricPanel('Mean rank · lower is better',methods,'mean_rank',true));
      if(Array.isArray(results.limitations)){const list=document.createElement('ul');list.className='results-note';for(const text of results.limitations){const item=document.createElement('li');item.textContent=String(text);list.append(item);}container.append(list);}
      const button=document.createElement('button');button.type='button';button.textContent='Download results JSON';button.addEventListener('click',()=>download(results,'human-preference-results.json'));container.append(button);
    }catch(error){container.replaceChildren();const p=document.createElement('p');p.textContent='Your review is locked. Results could not be loaded: '+errorText(error);const button=document.createElement('button');button.textContent='Retry results';button.addEventListener('click',showResults);container.append(p,button);}
  }
  async function finalize(){
    if(state.finalizing)return;state.finalizing=true;setEditingDisabled();updateProgress();
    try{await flush();if(count(state.saved)!==state.data.items.length)throw new Error('Rank, tie, or explicitly skip every comparison before locking.');$('#confirm-lock').disabled=true;saveLabel('Locking your review…');const result=await api('/api/review/finalize',{method:'POST',body:JSON.stringify({...studyBinding(),revision:state.revision})});state.data.locked=true;state.data.finalized_at=result.finalized_at||new Date().toISOString();if(Number.isInteger(result.revision))state.revision=result.revision;try{localStorage.removeItem(draftKey());}catch{}clearError();await showResults();}
    catch(error){showError(error);}finally{state.finalizing=false;$('#confirm-lock').disabled=false;setEditingDisabled();updateProgress();}
  }

  $('#start-review').addEventListener('click',begin);
  $('#rating-form').addEventListener('submit',event=>event.preventDefault());
  document.querySelectorAll('#tie-options [data-mode]').forEach(button=>button.addEventListener('click',()=>changeMode(button.dataset.mode)));
  $('#skip-comparison').addEventListener('click',skip);
  $('#clear-order').addEventListener('click',()=>changeMode('strict'));
  $('#none-useful').addEventListener('change',event=>{if(editingBlocked()||!validRanking(currentRating().ranking)||currentRating().skipped)return;state.ratings[current().id]={...currentRating(),none_useful:event.target.checked};markDirty();});
  $('#review-notes').addEventListener('input',event=>{if(editingBlocked())return;state.ratings[current().id]={...blank(),...currentRating(),notes:event.target.value};markDirty();});
  $('#previous-item').addEventListener('click',()=>navigate(state.index-1));$('#next-item').addEventListener('click',()=>navigate(state.index+1));$('#next-unrated').addEventListener('click',()=>navigate(nextIncomplete()));
  $('#toggle-item-list').addEventListener('click',()=>{const hidden=!$('#item-list').hidden;$('#item-list').hidden=hidden;$('#toggle-item-list').setAttribute('aria-expanded',String(!hidden));});
  $('#retry-save').addEventListener('click',()=>flush().catch(showError));$('#conflict-reload').addEventListener('click',()=>location.reload());
  $('#download-draft').addEventListener('click',()=>downloadDraft());$('#error-draft').addEventListener('click',()=>downloadDraft());$('#download-recovery').addEventListener('click',()=>downloadDraft(true));
  $('#discard-draft').addEventListener('click',()=>{try{localStorage.removeItem(draftKey());}catch{}endRecovery();});
  $('#restore-draft').addEventListener('click',()=>{if(state.recovery.revision!==state.revision||state.recovery.protocol_version!==PROTOCOL_VERSION)return;const allowed=new Set(state.data.items.map(item=>item.id));state.ratings=Object.fromEntries(Object.entries(state.recovery.ratings).filter(([id])=>allowed.has(id)));endRecovery();renderItem();markDirty();begin();});
  $('#export-review').addEventListener('click',async event=>{event.preventDefault();try{await flush();const data=await api('/api/review/export');download(data,'human-preference-saved-choices.json');}catch(error){showError(error);}});
  $('#finalize-review').addEventListener('click',()=>$('#lock-dialog').showModal());$('#lock-dialog').addEventListener('close',()=>{if($('#lock-dialog').returnValue==='lock')finalize();});
  window.addEventListener('beforeunload',event=>{if(state.dirty){persistDraft();event.preventDefault();event.returnValue='';}});
  document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden'&&state.dirty){persistDraft();flush().catch(showError);}});
  async function load(){
    try{
      const data=await api('/api/review');
      if(!data.study?.id||!Array.isArray(data.items)||!data.items.length||!Number.isInteger(data.revision))throw new Error('The comparison dataset is not ready. Your earlier reviews have not been changed.');
      if(data.study.protocol_version!==PROTOCOL_VERSION)throw new Error('The comparison review is not ready yet. Reload this page shortly. Your earlier reviews and browser drafts have not been changed.');
      if(data.items.some(item=>!Array.isArray(item.options)||item.options.length!==3||new Set(item.options.map(option=>option.id)).size!==3||item.options.some(option=>!OPTIONS.includes(option.id)||typeof option.rationale!=='string')))throw new Error('The comparison options are incomplete. No choices have been changed.');
      state.data=data;state.ratings=copy(data.ratings||{});state.saved=copy(state.ratings);state.revision=data.revision;
      state.index=Math.max(0,data.items.findIndex(item=>!complete(state.ratings[item.id])));
      $('#study-scope').textContent=`${data.items.length} comparisons · choose best and least useful`;$('#download-draft').disabled=false;$('#start-review').disabled=false;$('#start-review').textContent=Object.keys(state.ratings).length?'Continue comparisons':'Start comparisons';
      renderItemList();renderItem();saveLabel(data.locked?'Review locked':'All changes saved','saved');
      if(data.locked){await showResults();return;}renderRecovery();if(Object.keys(state.ratings).length&&!state.recovery)begin();
    }catch(error){$('#error-draft').disabled=!state.data;$('#export-review').hidden=!state.data;showError(error);$('#error-text').textContent=errorText(error);}
  }
  load();
})();
