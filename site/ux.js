/* 질문 징검다리 — 화면·조작 기능 모듈 (기능·데이터는 index.html, 여기는 보기와 조작만)
   설정 팝업 · 기다림 타이머 · 용어 말풍선 · 둘러보기 · 질문 담기와 순서 · 발표 모드 · 인쇄용 발문 계획 · 보기 탭 · 모두 펼치기 · 글자 크기 */
(function () {
  const B = () => window.BALMUN;
  const $ = s => document.querySelector(s);
  const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const PREF = 'balmunUi:prefs';
  let prefs = {};
  try { prefs = JSON.parse(localStorage.getItem(PREF) || '{}') } catch (e) {}
  const savePrefs = () => { try { localStorage.setItem(PREF, JSON.stringify(prefs)) } catch (e) {} };
  const curSet = () => B().data().sets.find(s => s.code === B().cur());

  /* ---------- 설정 팝업 (글자 크기 · 둘러보기 · 태그 읽는 법) ---------- */
  function setPop(open, focusBack) {
    const pop = $('#setPop'), btn = $('#setBtn'); if (!pop || !btn) return;
    pop.hidden = !open; btn.setAttribute('aria-expanded', String(open));
    if (open) { const f = pop.querySelector('[aria-pressed=true]') || pop.querySelector('button'); if (f) f.focus({ preventScroll: true }) }
    else if (focusBack) btn.focus({ preventScroll: true });
  }
  document.addEventListener('click', e => {
    if (e.target.closest('#setBtn')) { setPop($('#setPop').hidden); return }
    if (e.target.closest('#tourBtn, #legendBtn, #copyNotes')) { setPop(false); return }
    if (!$('#setPop').hidden && !e.target.closest('#setPop')) setPop(false);
  });
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && $('#setPop') && !$('#setPop').hidden) { e.stopPropagation(); setPop(false, true) } }, true);

  /* ---------- 글자 크기 ---------- */
  function applyZoom(z) {
    document.documentElement.style.setProperty('--zoom', z);
    document.querySelectorAll('[data-zoom]').forEach(b => b.setAttribute('aria-pressed', String(+b.dataset.zoom === +z)));
    prefs.zoom = z; savePrefs();
  }
  document.addEventListener('click', e => { const b = e.target.closest('[data-zoom]'); if (b) applyZoom(+b.dataset.zoom) });
  applyZoom(prefs.zoom || 1);

  /* ---------- 용어 말풍선 ---------- */
  const TIPS = {
    'role:선행지식 활성화': '오수벨의 선행조직자로 학생이 이미 아는 것을 먼저 꺼내, 새 내용이 걸릴 자리를 만드는 질문입니다.',
    'role:예측·인지 갈등': '결과를 먼저 예측하게 한 뒤 예상과 어긋나는 장면을 보여 생각을 흔드는 질문입니다. 전개에서 꼭 해소합니다.',
    'role:관련성': '오늘 내용이 왜 필요한지 생활 장면과 이어 동기를 여는 질문입니다(ARCS의 관련성).',
    'role:목표 설정': '학생이 오늘의 목표나 성공 기준을 스스로 말하게 하는 질문입니다(별책 8 교수·학습 방법 (나)②).',
    'role:핵심 탐구': '이 차시에서 학생이 직접 해야 할 추론을 담은 핵심 질문입니다. 칠판의 3단 비계가 붙어 있습니다.',
    'role:점진적 분화': '오수벨: 큰 개념에서 구체적인 경우로 내려가며, 새 경우를 상위 개념 아래에 놓게 하는 질문입니다.',
    'role:점검(hinge)': '수업 중간에 넘어가기 전 꼭 확인할 개념을 묻는 선택형 질문입니다. 전원이 동시에 답합니다(Wiliam).',
    'role:통합적 조정': '오수벨: 비슷한 개념을 나란히 놓고 같은 점과 다른 점을 정리해 혼동을 푸는 질문입니다.',
    'role:일반화': '오늘 배운 것을 특정 예 없이 한 문장으로 말하게 하는 질문입니다(개념 기반 탐구).',
    'role:전이': '배운 것을 처음 보는 상황에 옮겨 써 보게 하는 질문입니다(Perkins & Salomon).',
    'role:성찰·가치': '내용 체계의 가치·태도(흥미, 유용성, 체계적 사고)를 돌아보는 질문입니다.',
    'role:큰 질문 잇기': '칠판 위 큰 질문에 오늘 배운 것이 어떤 답을 보탰는지 묻는 정리 질문입니다.',
    'kind:사실적': '정의·사실·절차를 묻는 질문(무엇?)입니다.',
    'kind:개념적': '개념 사이의 관계와 까닭을 묻는 질문(어떻게? 왜?)입니다.',
    'kind:논쟁적': '하나의 정답보다 근거를 든 여러 입장이 가능한 질문입니다.',
    'paul:명료화': '소크라테스식 질문(Paul): 무슨 뜻인지 분명히 하게 합니다.',
    'paul:가정': '소크라테스식 질문(Paul): 생각 밑에 깔린 가정을 드러내게 합니다.',
    'paul:근거': '소크라테스식 질문(Paul): 까닭과 증거를 대게 합니다.',
    'paul:관점': '소크라테스식 질문(Paul): 다른 관점이나 방법과 비교하게 합니다.',
    'paul:함의': '소크라테스식 질문(Paul): 그렇다면 어떻게 되는지 결과를 따지게 합니다.',
    'paul:목적': '소크라테스식 질문(Paul): 무엇을 위해 그렇게 하는지 묻습니다.',
    'paul:개념': '소크라테스식 질문(Paul): 개념의 뜻과 경계를 다듬게 합니다.',
    'paul:질문': '소크라테스식 질문(Paul): 질문 자체를 다시 묻게 합니다.',
    'cat:지식·이해': '2022 개정 내용 체계의 지식·이해 범주입니다.',
    'cat:과정·기능': '2022 개정 내용 체계의 과정·기능 범주입니다(문제해결·추론·의사소통·연결·정보처리).',
    'cat:가치·태도': '2022 개정 내용 체계의 가치·태도 범주입니다.',
    'wait': '눌러서 기다림 타이머를 시작합니다. 질문 뒤 학생이 생각하는 시간이며, 학생이 답한 뒤에도 3초 멈춘 다음 반응합니다.',
    'org': '오수벨의 선행조직자: 새 내용보다 먼저, 더 일반적인 틀을 짧게 제시해 학생이 이미 아는 것에 연결하게 합니다.',
    'org:설명형': '처음 배우는 내용에 쓰는 선행조직자입니다. 큰 틀을 설명으로 먼저 줍니다.',
    'org:비교형': '이미 아는 것과 비슷한 내용에 쓰는 선행조직자입니다. 같은 점과 다른 점을 비교로 줍니다.',
    'rebut': '학생이 오개념을 말하면 ‘틀렸다’고 하지 않고, 그 주장대로라면 어떻게 되는지 따라가게 해 스스로 모순을 찾게 하는 질문입니다.',
    'bridge': '이 질문 하나만 골라 써도, 학생이 답한 뒤 이 한마디를 물으면 핵심 아이디어로 모입니다.',
    'bq': '영역의 핵심 아이디어를 학생용 질문으로 바꾼 것입니다. 칠판 맨 위에 늘 두고 차시마다 답을 하나씩 보탭니다.',
    'idea': '이 질문이 향하는 핵심 아이디어 구절입니다(교육과정 내용 체계).',
    'ladder': '막힌 학생에게 1단 → 2단 → 3단 순서로 한 칸씩만 꺼냅니다. 풀리면 바로 ‘돌아가기’로 원래 질문을 다시 묻습니다.',
    'basic': '최소 성취수준(E수준) 학생을 위한 입구 질문입니다. 성취기준을 낮추지 않고 가장 단순한 경우에서 시작합니다.',
    'cons:hard': '성취기준 해설·고려 사항의 범위 제한입니다. 발문이 이 선을 넘지 않게 합니다.',
    'cons:soft': '고려 사항이 권하는 지도 방법입니다.',
    'cons:vocab': '이 영역에서 쓰는 공식 용어와 기호 목록입니다.',
    'cons:value': '가치·태도 지도에 관한 고려 사항입니다.'
  };
  const tip = document.createElement('div');
  tip.className = 'tipbox'; tip.setAttribute('role', 'tooltip'); tip.hidden = true;
  document.body.appendChild(tip);
  let tipFor = null;
  function showTip(el) {
    const t = TIPS[el.dataset.tip]; if (!t) return;
    tipFor = el; tip.textContent = t; tip.hidden = false;
    const r = el.getBoundingClientRect(), w = Math.min(300, window.innerWidth - 20);
    tip.style.width = w + 'px';
    let x = Math.min(Math.max(10, r.left), window.innerWidth - w - 10);
    let y = r.bottom + 8;
    tip.style.left = x + 'px'; tip.style.top = y + 'px';
    const th = tip.getBoundingClientRect().height;
    if (y + th > window.innerHeight - 10) tip.style.top = Math.max(10, r.top - th - 8) + 'px';
  }
  const hideTip = () => { tip.hidden = true; tipFor = null };
  document.addEventListener('mouseover', e => { const el = e.target.closest('[data-tip]'); if (el && el !== tipFor) showTip(el); else if (!el && tipFor) hideTip() });
  document.addEventListener('focusin', e => { const el = e.target.closest('[data-tip]'); if (el) showTip(el) });
  document.addEventListener('focusout', hideTip);
  window.addEventListener('scroll', () => { if (tipFor) { const r = tipFor.getBoundingClientRect(); (r.bottom < 0 || r.top > innerHeight) ? hideTip() : showTip(tipFor) } }, { passive: true });
  document.addEventListener('touchstart', e => { const el = e.target.closest('[data-tip]'); if (!el) hideTip(); else if (!el.matches('button')) { el === tipFor ? hideTip() : showTip(el) } }, { passive: true });

  /* ---------- 기다림 타이머 ---------- */
  const NEXT = { '동시 응답': '모두 함께 답을 보여 주세요', '멈춤 후 지명': '이제 한 학생을 지명하세요', '짝 후 지명': '짝과 이야기한 뒤 지명하세요', '쓰기 후 공유': '쓴 것을 나누어 보세요', '개별 응답': '이제 답해 보세요' };
  function timerHTML() {
    return `<div class="tmr"><svg viewBox="0 0 120 120" aria-hidden="true"><circle class="tbg" cx="60" cy="60" r="52"/><circle class="tfg" cx="60" cy="60" r="52"/></svg><div class="tnum"><b></b><span>초</span></div><div class="tmsg"></div><div class="tctl"><button class="btn sm tpause">멈춤</button><button class="btn sm treset">다시</button><button class="btn sm tclose">닫기</button></div></div>`;
  }
  function makeTimer(root, sec, mode) {
    root.innerHTML = timerHTML();
    const fg = root.querySelector('.tfg'), num = root.querySelector('.tnum b'), msg = root.querySelector('.tmsg');
    const C = 2 * Math.PI * 52; fg.style.strokeDasharray = C;
    let left = sec * 1000, last = performance.now(), run = true, raf = 0;
    msg.textContent = '생각하는 시간';
    function tick(now) {
      if (run) { left -= now - last } last = now;
      if (left <= 0) {
        left = 0; run = false; num.textContent = '0';
        fg.style.strokeDashoffset = C; root.querySelector('.tmr').classList.add('done');
        msg.textContent = (NEXT[mode] || '이제 답해 보세요') + ' · 답 뒤에도 3초 멈춤'; return;
      }
      num.textContent = Math.ceil(left / 1000);
      fg.style.strokeDashoffset = C * (1 - left / (sec * 1000));
      raf = requestAnimationFrame(tick);
    }
    raf = requestAnimationFrame(tick);
    root.querySelector('.tpause').onclick = e => { run = !run; e.target.textContent = run ? '멈춤' : '계속' };
    root.querySelector('.treset').onclick = () => { cancelAnimationFrame(raf); makeTimer(root, sec, mode) };
    root.querySelector('.tclose').onclick = () => { cancelAnimationFrame(raf); root.innerHTML = ''; root.hidden = true };
    root.hidden = false;
    root._stop = () => cancelAnimationFrame(raf);
  }
  const dock = document.createElement('div'); dock.className = 'tdock'; dock.hidden = true; dock.setAttribute('aria-live', 'polite');
  document.body.appendChild(dock);
  document.addEventListener('click', e => {
    const w = e.target.closest('button.wait'); if (!w) return;
    const inPres = w.closest('#pres');
    const target = inPres ? $('#pTimer') : dock;
    if (target._stop) target._stop();
    makeTimer(target, +w.dataset.wait, w.dataset.mode);
  });

  /* ---------- 오늘 쓸 질문 담기 ---------- */
  const pkKey = c => 'balmun-pick-' + c;
  const getPicks = (c = B().cur()) => { try { return JSON.parse(localStorage.getItem(pkKey(c)) || '[]') } catch (e) { return [] } };
  const setPicks = (arr, c = B().cur()) => { try { localStorage.setItem(pkKey(c), JSON.stringify(arr)) } catch (e) {} syncPicks() };
  function syncPicks() {
    const p = getPicks();
    document.querySelectorAll('.pick').forEach(b => { const on = p.includes(b.dataset.q); b.setAttribute('aria-pressed', String(on)); b.textContent = on ? '담음' : '담기' });
    const n = $('#basketN'); if (n) n.textContent = p.length;
  }
  document.addEventListener('click', e => {
    const b = e.target.closest('.pick'); if (!b) return;
    const p = getPicks(), q = b.dataset.q, i = p.indexOf(q);
    if (i >= 0) p.splice(i, 1); else p.push(q);
    setPicks(p); B().toast(i >= 0 ? '오늘 쓸 질문에서 뺐습니다' : `오늘 쓸 질문에 담았습니다 (${p.length}개)`);
  });
  function qLabel(set, id) {
    if (id === 'BASIC') return { role: '최소 성취수준 기초 질문', text: set.basic.text };
    const q = set.questions.find(x => x.id === id); return q ? { role: `${q.phase} · ${q.role}`, text: q.text } : null;
  }
  const basket = document.createElement('dialog'); basket.className = 'basket';
  document.body.appendChild(basket);
  function openBasket(undoFrom) {
    const set = curSet(); const p = getPicks().filter(id => qLabel(set, id));
    basket.innerHTML = `<h3>오늘 쓸 질문 <span class="note">[${esc(set.code)}] ${esc(set.title)}</span></h3>
      <p class="note">${p.length ? '≡ 손잡이를 끌거나 ▲▼로 수업 순서를 바꾸세요. 발표 모드와 인쇄에 이 순서가 쓰입니다.' : '아직 담은 질문이 없습니다. 질문 카드의 ‘담기’를 누르세요. 담지 않으면 발표·인쇄에 모든 질문이 단계 순서대로 쓰입니다.'}</p>
      ${undoFrom ? '<p class="undo-in">모두 뺐습니다 <button class="btn sm" id="bUndo">되돌리기</button></p>' : ''}
      <ol class="blist">${p.map(id => { const l = qLabel(set, id); return `<li data-id="${esc(id)}"><span class="handle" aria-label="끌어서 순서 바꾸기">≡</span><span class="bt"><small>${esc(l.role)}</small>${esc(l.text)}</span><span class="bud"><button class="btn sm up" aria-label="위로">▲</button><button class="btn sm dn" aria-label="아래로">▼</button><button class="btn sm rm" aria-label="빼기">빼기</button></span></li>` }).join('')}</ol>
      <div class="bact"><button class="btn pri" id="bPres">발표 모드로 보기</button><button class="btn" id="bPrint">인쇄용 발문 계획</button>${p.length ? '<button class="btn" id="bClear">모두 빼기</button>' : ''}<button class="btn" id="bClose">닫기</button></div>`;
    B().math(basket);
    const ol = basket.querySelector('.blist');
    const save = () => setPicks([...ol.children].map(li => li.dataset.id));
    ol.addEventListener('click', e => {
      const li = e.target.closest('li'); if (!li) return;
      if (e.target.closest('.up') && li.previousElementSibling) { ol.insertBefore(li, li.previousElementSibling); save() }
      if (e.target.closest('.dn') && li.nextElementSibling) { ol.insertBefore(li.nextElementSibling, li); save() }
      if (e.target.closest('.rm')) { li.remove(); save() }
    });
    // 끌어서 순서 바꾸기(마우스·터치 모두: 포인터 이벤트)
    ol.addEventListener('pointerdown', e => {
      const h = e.target.closest('.handle'); if (!h) return;
      const li = h.closest('li'); li.classList.add('drag'); e.preventDefault();
      // 목록 안에서 자리를 옮기면 포인터 잡기가 풀리므로 창 전체에서 듣는다
      const move = ev => {
        const sib = [...ol.children].filter(x => x !== li);
        const after = sib.find(x => { const r = x.getBoundingClientRect(); return ev.clientY < r.top + r.height / 2 });
        if (after) { if (li.nextElementSibling !== after) ol.insertBefore(li, after) } else if (ol.lastElementChild !== li) ol.appendChild(li);
      };
      const up = () => { li.classList.remove('drag'); removeEventListener('pointermove', move); removeEventListener('pointerup', up); removeEventListener('pointercancel', up); save() };
      addEventListener('pointermove', move); addEventListener('pointerup', up); addEventListener('pointercancel', up);
    });
    basket.querySelector('#bPres').onclick = () => { basket.close(); openPres() };
    basket.querySelector('#bPrint').onclick = () => { basket.close(); openPrint() };
    basket.querySelector('#bClose').onclick = () => basket.close();
    const cl = basket.querySelector('#bClear');
    if (cl) cl.onclick = () => { const old = getPicks(); setPicks([]); openBasket(old) };
    const ub = basket.querySelector('#bUndo'); if (ub) ub.onclick = () => { setPicks(undoFrom); openBasket() };
    if (!basket.open) basket.showModal();
  }
  document.addEventListener('click', e => { if (e.target.closest('#basketBtn')) openBasket() });

  /* 발표·인쇄에 쓸 순서: 담은 질문, 없으면 도입→전개→정리 전부 */
  function sequence(set) {
    const p = getPicks().filter(id => qLabel(set, id));
    if (p.length) return p;
    const ord = { 도입: 0, 전개: 1, 정리: 2 };
    return set.questions.slice().sort((a, b) => ord[a.phase] - ord[b.phase]).map(q => q.id);
  }

  /* ---------- 발표 모드 ---------- */
  const pres = document.createElement('div'); pres.id = 'pres'; pres.className = 'pres'; pres.hidden = true;
  pres.innerHTML = `<div class="ptop"><div class="pbq"></div><button class="btn" id="pClose">발표 끝내기</button></div>
    <div class="pmain"><div class="pinfo"></div><div class="pq"></div><div class="popts"></div><div class="pfig"></div><div class="prungs"></div><div class="pbridge"></div></div>
    <div class="pside"><div id="pTimer" hidden></div></div>
    <div class="pctl"><button class="btn" id="pPrev">이전 질문</button><span class="pwait"></span><button class="btn go" id="pStep" hidden></button><button class="btn" id="pBridgeBtn" hidden>잇기 질문</button><button class="btn go" id="pNext">다음 질문</button></div>`;
  document.body.appendChild(pres);
  let P = { seq: [], i: 0, step: 0 };
  function openPres() {
    const set = curSet(); P = { seq: sequence(set), i: 0, step: 0 };
    pres.hidden = false; document.documentElement.classList.add('presenting');
    try { pres.requestFullscreen && pres.requestFullscreen().catch(() => {}) } catch (e) {}
    drawPres();
  }
  function closePres() {
    pres.hidden = true; document.documentElement.classList.remove('presenting');
    const t = $('#pTimer'); if (t._stop) t._stop(); t.hidden = true;
    try { document.fullscreenElement && document.exitFullscreen() } catch (e) {}
  }
  document.addEventListener('fullscreenchange', () => { if (!document.fullscreenElement && !pres.hidden) { /* 전체 화면만 풀림: 발표 화면은 유지 */ } });
  function drawPres() {
    const set = curSet(), api = B(), dom = api.domOf(set.code);
    const id = P.seq[P.i], isBasic = id === 'BASIC';
    const q = isBasic ? null : set.questions.find(x => x.id === id);
    const core = q && set.ladder.target === q.id;
    pres.querySelector('.pbq').innerHTML = `<b>큰 질문</b>${esc(dom.bq)}`;
    pres.querySelector('.pinfo').textContent = `[${set.code}] ${set.title} · ${isBasic ? '최소 성취수준 기초 질문' : q.phase + ' · ' + q.role} · ${P.i + 1} / ${P.seq.length}`;
    pres.querySelector('.pq').textContent = isBasic ? set.basic.text : q.text;
    const opts = pres.querySelector('.popts');
    opts.innerHTML = q && q.options ? `<ol class="opts">${q.options.map((o, k) => `<li data-i="${k + 1}">${esc(o)}</li>`).join('')}</ol>` : '';
    const figRef = isBasic ? set.basic.fig : q.fig;
    pres.querySelector('.pfig').innerHTML = figRef ? api.figHTML(set, { id: figRef.id, open: true }, 'pres') : '';
    pres.querySelector('.prungs').innerHTML = '';
    const br = pres.querySelector('.pbridge'); br.innerHTML = ''; br.hidden = true;
    const w = isBasic ? { wait: 3, mode: '개별 응답' } : q;
    pres.querySelector('.pwait').innerHTML = api.waitChip(w);
    const st = $('#pStep');
    st.hidden = !(core || (q && q.options) || isBasic);
    st.disabled = false;
    st.textContent = core ? '막혔을 때: 1단' : q && q.options ? '정답 보이기' : '힌트 보이기';
    $('#pBridgeBtn').hidden = !(q && q.bridge);
    $('#pPrev').disabled = P.i === 0; $('#pNext').disabled = P.i >= P.seq.length - 1;
    const t = $('#pTimer'); if (t._stop) t._stop(); t.hidden = true;
    P.step = 0;
    api.math(pres); api.wireFigs(pres, set);
  }
  pres.addEventListener('click', e => {
    const set = curSet(), id = P.seq[P.i], q = set.questions.find(x => x.id === id);
    if (e.target.closest('#pClose')) closePres();
    if (e.target.closest('#pPrev') && P.i > 0) { P.i--; drawPres() }
    if (e.target.closest('#pNext') && P.i < P.seq.length - 1) { P.i++; drawPres() }
    if (e.target.closest('#pBridgeBtn') && q) { const br = pres.querySelector('.pbridge'); br.hidden = false; br.innerHTML = `<b>핵심 아이디어로 잇기</b>${esc(q.bridge)}`; B().math(br) }
    const st = e.target.closest('#pStep'); if (!st) return;
    if (id === 'BASIC') {
      const hs = set.basic.hints; if (P.step < hs.length) { const d = document.createElement('p'); d.className = 'rung'; d.innerHTML = `<b>힌트 ${P.step + 1}</b>${esc(hs[P.step])}`; pres.querySelector('.prungs').appendChild(d); B().math(d); P.step++ }
      if (P.step >= hs.length) st.disabled = true; return;
    }
    if (q.options) { const ol = pres.querySelector('.popts ol'); ol.classList.add('shown'); ol.querySelector(`li[data-i="${q.answer}"]`).classList.add('ok'); st.disabled = true; return }
    const L = set.ladder, rungs = [['1단 · 넓게 다시 묻기', L.l1], ['2단 · 범위 좁히기', L.l2], ['3단 · 구체적 단서', L.l3], ['돌아가기 · 원래 질문으로', L.back]];
    if (P.step < 4) {
      const [t, x] = rungs[P.step]; const d = document.createElement('div'); d.className = 'rung';
      d.innerHTML = `<b>${esc(t)}</b>${esc(x)}` + (P.step === 2 && L.fig ? B().figHTML(set, { id: L.fig.id, open: true }, 'pl') : '');
      pres.querySelector('.prungs').appendChild(d); B().math(d); B().wireFigs(d, set); P.step++;
      st.textContent = P.step < 3 ? `아직 막히면: ${P.step + 1}단` : P.step === 3 ? '원래 질문으로' : '사다리 끝'; st.disabled = P.step >= 4;
    }
  });

  /* ---------- 인쇄용 발문 계획 ---------- */
  const pv = document.createElement('div'); pv.id = 'printView'; pv.hidden = true; document.body.appendChild(pv);
  const canPrint = (() => { try { return window.top === window.self } catch (e) { return false } })();
  const PO = Object.assign({ expect: true, rebut: true, ladder: true, curri: true }, prefs.print || {});
  function planText(set) {
    const api = B(), dom = api.domOf(set.code), std = dom.standards.find(s => s.code === set.code), seq = sequence(set);
    const L = [`[${set.code}] ${std.text}`, `차시: ${set.title} (${dom.name} › ${set.unit})`, `큰 질문: ${dom.bq}`, `핵심 아이디어: ${dom.idea}`, `일반화: ${set.generalization}`, `학생이 직접 할 추론: ${set.problematic}`, `선행조직자(${set.organizer.type}): ${set.organizer.text}`, ''];
    seq.forEach((id, n) => {
      if (id === 'BASIC') { L.push(`${n + 1}. [최소 성취수준 기초 질문] ${set.basic.text}`, `   힌트: ${set.basic.hints.join(' / ')}`, ''); return }
      const q = set.questions.find(x => x.id === id);
      L.push(`${n + 1}. [${q.phase} · ${q.role}] ${q.text}`, `   기다림 ${q.wait}초 · ${q.mode}`);
      if (q.options) L.push('   ' + q.options.map((o, k) => `${k + 1}) ${o}${k + 1 === q.answer ? ' ✓' : ''}`).join('  '));
      if (PO.expect && q.expect) L.push(`   예상 반응: ${q.expect.join(' / ')}`);
      if (PO.rebut && q.miss && !q.options) q.miss.forEach((m, k) => L.push(`   ✕ 학생 “${m}” → 되묻기: ${(q.rebut || [])[k] || ''}`));
      if (PO.ladder && set.ladder.target === q.id) L.push(`   비계 1단: ${set.ladder.l1}`, `   비계 2단: ${set.ladder.l2}`, `   비계 3단: ${set.ladder.l3}`, `   돌아가기: ${set.ladder.back}`);
      if (q.bridge) L.push(`   잇기: ${q.bridge}`);
      L.push('');
    });
    L.push(`출처: ${api.data().curriculum.source}`, 'made by 강원고 지쌤 · 질문 징검다리');
    return L.join('\n').replace(/\$([^$]*)\$/g, '$1');
  }
  function openPrint() {
    const set = curSet(), api = B(), dom = api.domOf(set.code), std = dom.standards.find(s => s.code === set.code), seq = sequence(set);
    const picked = getPicks().length > 0;
    let h = `<div class="pvbar"><b>인쇄용 발문 계획</b><label><input type="checkbox" data-o="expect"${PO.expect ? ' checked' : ''}> 예상 반응</label><label><input type="checkbox" data-o="rebut"${PO.rebut ? ' checked' : ''}> 되묻기</label><label><input type="checkbox" data-o="ladder"${PO.ladder ? ' checked' : ''}> 비계</label><label><input type="checkbox" data-o="curri"${PO.curri ? ' checked' : ''}> 교육과정 근거</label>
      ${canPrint ? '<button class="btn pri" id="pvPrint">인쇄</button>' : ''}<button class="btn" id="pvCopy">글로 복사(한글 붙여넣기용)</button><button class="btn" id="pvClose">닫기</button>
      ${canPrint ? '' : '<p class="note">이 미리보기 창에서는 인쇄가 막혀 있습니다. 배포 주소에서 열면 인쇄 단추가 생깁니다. 지금은 ‘글로 복사’를 써 주세요.</p>'}</div>
      <article class="sheet"><header><p class="note">${esc(api.data().curriculum.subject)} › (${dom.no}) ${esc(dom.name)} › ${esc(set.unit)} ${picked ? '· 담은 질문' : '· 전체 질문'} ${seq.length}개</p><h1>${esc(set.title)}</h1>
      <p><b>[${esc(set.code)}]</b> ${esc(std.text)}</p>
      <table class="pt"><tr><th>큰 질문</th><td>${esc(dom.bq)}</td></tr><tr><th>핵심 아이디어</th><td>${esc(dom.idea)}</td></tr><tr><th>차시 일반화</th><td>${esc(set.generalization)}</td></tr><tr><th>학생이 직접 할 추론</th><td>${esc(set.problematic)}</td></tr><tr><th>선행조직자(${esc(set.organizer.type)})</th><td>${esc(set.organizer.text)}</td></tr></table></header>`;
    h += `<ol class="pq-list">${seq.map(id => {
      if (id === 'BASIC') return `<li><p class="pr">최소 성취수준 기초 질문 · 기다림 3초 · 개별 응답</p><p class="qt">${esc(set.basic.text)}</p><p class="sub">힌트: ${esc(set.basic.hints.join(' / '))}</p></li>`;
      const q = set.questions.find(x => x.id === id), core = set.ladder.target === q.id;
      let li = `<li><p class="pr">${esc(q.phase)} · ${esc(q.role)}${core ? ' · 핵심 질문' : ''} · 기다림 ${q.wait}초 · ${esc(q.mode)}</p><p class="qt">${esc(q.text)}</p>`;
      if (q.options) li += `<ol class="opts shown">${q.options.map((o, k) => `<li class="${k + 1 === q.answer ? 'ok' : ''}">${esc(o)}</li>`).join('')}</ol>`;
      if (PO.expect && q.expect) li += `<p class="sub"><b>예상 반응</b> ${esc(q.expect.join(' / '))}</p>`;
      if (PO.rebut && q.miss && !q.options) li += q.miss.map((m, k) => `<p class="sub"><b>✕ 학생</b> “${esc(m)}” <b>→ 되묻기</b> ${esc((q.rebut || [])[k] || '')}</p>`).join('');
      if (PO.ladder && core) li += `<p class="sub"><b>비계 1단</b> ${esc(set.ladder.l1)}</p><p class="sub"><b>비계 2단</b> ${esc(set.ladder.l2)}</p><p class="sub"><b>비계 3단</b> ${esc(set.ladder.l3)}</p><p class="sub"><b>돌아가기</b> ${esc(set.ladder.back)}</p>`;
      if (q.bridge) li += `<p class="sub"><b>잇기 ▶</b> ${esc(q.bridge)}</p>`;
      return li + '</li>';
    }).join('')}</ol>`;
    if (PO.curri) {
      const ex = dom.explanations.filter(e => e.codes.includes(set.code)), cons = dom.considerations.filter(c => set.guard.includes(c.id) && c.kind === 'hard');
      h += `<section class="pc"><h2>교육과정 근거 — 넘지 않을 선</h2>${ex.map(e => `<p>${esc(e.id)}: ${esc(e.text)}</p>`).join('')}${cons.map(c => `<p>${esc(c.id)}: ${esc(c.text)}</p>`).join('')}<p class="note">출처: ${esc(api.data().curriculum.source)}</p></section>`;
    }
    h += `<p class="note">made by 강원고 지쌤 · 질문 징검다리</p></article>`;
    pv.innerHTML = h; pv.hidden = false; document.documentElement.classList.add('previewing'); api.math(pv); window.scrollTo({ top: 0 });
    pv.querySelectorAll('[data-o]').forEach(c => c.onchange = () => { PO[c.dataset.o] = c.checked; prefs.print = PO; savePrefs(); openPrint() });
    pv.querySelector('#pvClose').onclick = () => { pv.hidden = true; document.documentElement.classList.remove('previewing') };
    const pp = pv.querySelector('#pvPrint'); if (pp) pp.onclick = () => { try { window.print() } catch (e) { B().toast('인쇄를 열 수 없습니다') } };
    pv.querySelector('#pvCopy').onclick = async () => {
      const text = planText(set);
      try { await navigator.clipboard.writeText(text); B().toast('발문 계획을 복사했습니다. 한글에 붙여 넣으세요') }
      catch (e) { const ta = document.createElement('textarea'); ta.value = text; ta.style.minHeight = '240px'; pv.querySelector('.pvbar').appendChild(ta); ta.select(); B().toast('아래 글을 직접 복사해 주세요') }
    };
  }

  /* ---------- 보기 탭 · 모두 펼치기 ---------- */
  function setView(v, focus) {
    const main = $('#main'); if (!main) return;
    main.dataset.view = v;
    document.querySelectorAll('#jump [role=tab]').forEach(t => {
      const on = t.dataset.view === v; t.setAttribute('aria-selected', on); t.tabIndex = on ? 0 : -1;
      if (on) { if (focus) t.focus(); try { t.scrollIntoView({ block: 'nearest', inline: 'nearest' }) } catch (e) {} }
    });
    const nav = document.querySelector('nav.crumb'), nh = nav ? nav.getBoundingClientRect().height : 0;
    const top = main.getBoundingClientRect().top + scrollY - nh - 8;
    if (scrollY > top) { try { window.scrollTo({ top: Math.max(0, top) }) } catch (e) {} }
  }
  function viewCounts() {
    const set = B().data().sets.find(s => s.code === B().cur()); if (!set) return;
    const n = { intro: '도입', dev: '전개', close: '정리' };
    for (const k in n) { const el = document.querySelector(`[data-vc="${k}"]`); if (el) el.textContent = set.questions.filter(q => q.phase === n[k]).length }
  }
  document.addEventListener('keydown', e => {
    const t = e.target.closest && e.target.closest('#jump [role=tab]'); if (!t) return;
    const tabs = [...document.querySelectorAll('#jump [role=tab]')], i = tabs.indexOf(t);
    const j = e.key === 'ArrowRight' ? (i + 1) % tabs.length : e.key === 'ArrowLeft' ? (i - 1 + tabs.length) % tabs.length : e.key === 'Home' ? 0 : e.key === 'End' ? tabs.length - 1 : -1;
    if (j >= 0) { e.preventDefault(); setView(tabs[j].dataset.view, true) }
  });
  document.addEventListener('click', e => {
    const t = e.target.closest('#jump [role=tab]'); if (t) setView(t.dataset.view);
    if (e.target.closest('#expandAll')) document.querySelectorAll('#main details').forEach(d => d.open = true);
    if (e.target.closest('#collapseAll')) document.querySelectorAll('#main details').forEach(d => d.open = false);
  });

  /* ---------- 처음 쓰는 사람 둘러보기 ---------- */
  const STEPS = [
    ['#fOpen', '단원 찾기', '과목 · 대단원 · 중단원을 고르거나 낱말로 검색해 오늘 가르칠 성취기준을 찾습니다. 옆의 ‹ 이전 · 다음 ›으로 성취기준을 차례로 넘길 수 있습니다.'],
    ['#jump .tabs', '보기 탭', '전체 · 칠판 · 설계 · 도입 · 전개 · 정리 · 기초 질문 · 근거 가운데 누른 부분만 화면에 남깁니다. 다시 모두 보려면 ‘전체’를 누릅니다.'],
    ['.board .bq', '큰 질문', '영역의 핵심 아이디어를 학생 질문으로 바꾼 것입니다. 칠판 맨 위에 늘 두고, 차시마다 정리에서 답을 하나씩 보탭니다.'],
    ['#next', '3단 비계', '핵심 질문에 막힌 학생에게 비계를 한 칸씩만 꺼냅니다. 풀리면 ‘돌아가기’로 원래 질문을 다시 묻습니다. 기다림 칩을 누르면 타이머가 켜집니다.'],
    ['.rebut', '되묻기', '학생이 오개념을 말하면 ‘틀렸다’ 대신 이 질문으로 그 주장을 따라가게 해 스스로 모순을 찾게 합니다.'],
    ['.bridge', '핵심 아이디어로 잇기', '어떤 질문을 골라 써도 학생이 답한 뒤 이 한마디를 물으면 핵심 아이디어로 모입니다.'],
    ['#basketBtn', '오늘 쓸 질문', '카드의 ‘담기’로 오늘 쓸 질문만 모아 순서를 정하고, 발표 모드(TV)와 인쇄용 발문 계획으로 씁니다.'],
    ['#setBtn', '설정', '글자 크기, 이 둘러보기, 태그 읽는 법, 사용 설명서는 오른쪽 위 설정 안에 모여 있습니다.']
  ];
  const ring = document.createElement('div'); ring.className = 'tour-ring'; ring.hidden = true;
  const bub = document.createElement('div'); bub.className = 'tour-bub'; bub.hidden = true; bub.setAttribute('role', 'dialog');
  document.body.append(ring, bub);
  let ti = -1;
  function place() {
    if (ti < 0) return; const el = document.querySelector(STEPS[ti][0]); if (!el) return;
    const r = el.getBoundingClientRect(), pad = 6;
    Object.assign(ring.style, { left: r.left - pad + 'px', top: r.top - pad + 'px', width: r.width + pad * 2 + 'px', height: r.height + pad * 2 + 'px' });
    const bw = Math.min(320, innerWidth - 20); bub.style.width = bw + 'px';
    bub.style.left = Math.min(Math.max(10, r.left), innerWidth - bw - 10) + 'px';
    const bh = bub.getBoundingClientRect().height;
    bub.style.top = (r.bottom + 12 + bh < innerHeight ? r.bottom + 12 : Math.max(10, r.top - bh - 12)) + 'px';
  }
  function showStep(i) {
    ti = i; const [sel, t, d] = STEPS[i]; const el = document.querySelector(sel);
    if (!el) { i < STEPS.length - 1 ? showStep(i + 1) : endTour(); return }
    el.scrollIntoView({ block: 'center' });
    bub.innerHTML = `<p class="note">${i + 1} / ${STEPS.length}</p><h3>${esc(t)}</h3><p>${esc(d)}</p><div class="tb"><button class="btn sm" id="tSkip">그만 보기</button>${i > 0 ? '<button class="btn sm" id="tPrev">이전</button>' : ''}<button class="btn sm pri" id="tNext">${i < STEPS.length - 1 ? '다음' : '시작하기'}</button></div>`;
    ring.hidden = false; bub.hidden = false; place();
    bub.querySelector('#tNext').onclick = () => i < STEPS.length - 1 ? showStep(i + 1) : endTour();
    bub.querySelector('#tSkip').onclick = endTour;
    const pb = bub.querySelector('#tPrev'); if (pb) pb.onclick = () => showStep(i - 1);
    bub.querySelector('#tNext').focus({ preventScroll: true });
  }
  function endTour() { ti = -1; ring.hidden = true; bub.hidden = true; prefs.tourDone = true; savePrefs(); window.scrollTo({ top: 0 }) }
  addEventListener('resize', place); addEventListener('scroll', place, { passive: true });
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && ti >= 0) endTour() });
  document.addEventListener('click', e => { if (e.target.closest('#tourBtn')) { if (!$('#finder').classList.contains('closed')) $('#fClose').click(); setView('all'); showStep(0) } });

  /* ---------- 렌더 뒤 연결 ---------- */
  let first = true;
  document.addEventListener('balmun:render', () => {
    syncPicks(); viewCounts();
    if (first) { first = false; if (!prefs.tourDone) setTimeout(() => { if (!$('#finder').classList.contains('closed')) { /* 찾기 창이 열려 있으면 그대로 두고 첫 단계로 */ } showStep(0) }, 600) }
  });
})();
