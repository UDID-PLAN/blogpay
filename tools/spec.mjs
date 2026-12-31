// 화면정의서(spec.json) → 단일 HTML 조각 렌더러. 데이터만 있으면 같은 틀로 모든 요청 건을 만든다.
//
// spec.json
//   title / version / date           : 기획서 자체 제목·버전·작성일 (요청 건 제목이 아님)
//   revisions[]                      : { version, date, reason, changes: string|string[], author, reviewer } — 최신이 위
//   chapters[]: { id, title, sheets[], policyHtml?, flow? }   // policyHtml·flow는 챕터 안 화면 시트가 자기 blocks에 없을 때만 쓰는 기본값 (하단 탭은 항상 2차 탭=화면 시트 기준)
//   sheets[] type=document           : { id, type, title, tab?, kind: "revisions" | "html", htmlFile? }
//   sheets[] (화면)                  : { id, tab, title, menuPath, kind: "new"|"extend", intro: string[],
//                                        devices: { pc: {states:[state]}, mobile: null|{…} },
//                                        annotations[]: { n, title, lines: (string | {t, ref?:true, sub?:[…]})[], opens?, showCase?: '번호:케이스순번'(설명 클릭 시 해당 케이스 화면으로 전환), cases?: [{label, image?, marks?, imageMobile?, marksMobile?}] },   // cases: 첫 항목=현재 화면, 이후 image로 화면 전체를 바꿔 보여줌. 해당 번호 마커만 표시(marks로 위치 지정)
//                                        blocks: { policy[], policyHtml, flow, questions[] } }   // 비어 있으면 해당 탭은 비활성
//   state.request = true             : 이 상태에서 설명 패널 제목을 "확인요청사항"(연한 빨강)으로 표시. annotations가 있는 상태에만 적용
//   state.caseOf / cases[].state     : HTML 화면의 작은 차이를 상태 칩 없이 디스크립션 케이스 버튼으로 전환
//   state.fit(px)                    : HTML 화면을 이 폭으로 그린 뒤 화면 영역에 맞춰 축소
//   state                            : { id, label, image, group?, marks[{n,x,y,w,h,opens?}], annotations?[], overlays?[{id,label,image,box:{x,y,w}}] }
//                                      group = 같은 값끼리 상태 칩 하나(드롭다운)로 묶임 / annotations = 이 상태에서만 보이는 설명
//                                      html = image 대신 화면 영역에 넣는 HTML 파일(버전 폴더 기준 경로, 글·표 중심 화면). css? = 그 HTML에만 쓰는 CSS 파일(문자열|배열).
//                                             내용은 shadow DOM에 격리되어 이 문서의 스타일과 서로 섞이지 않는다. 마크는 파일 안에 class="mark in" data-n="N" + <span class="n">N</span>로 적는다
//                                      overlays = 상태 전환 없이 화면 위에 띄우는 팝업(box는 캔버스 대비 %)
//   opens                            : 설명을 누르면 열 overlay id (같은 화면 안의 팝업). 다른 상태 화면으로는 이동하지 않으며 화면 이동은 lines의 go 링크로 연결
//   flow[]                           : { label, sheet, state?, n?, open? } 또는 행 배열 — 누르면 해당 시트·상태·번호(·팝업)로 이동
//   marks x,y,w,h: 이미지 가로·세로 대비 % (번호 배지는 박스 좌상단)
import fs from 'node:fs';
import path from 'node:path';

import { icon as ico } from './icons.mjs';
const esc = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const MIME = { '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp' };
const IMG_WARN = 800 * 1024;

export function renderSpec(spec, { dir, fail, warn }) {
  const imgData = (rel, label) => {
    const f = path.resolve(dir, rel);
    if (!fs.existsSync(f)) fail(`화면 이미지가 없습니다: ${rel} (${label})`);
    const mime = MIME[path.extname(f).toLowerCase()];
    if (!mime) fail(`지원하지 않는 이미지 형식입니다: ${rel}`);
    const buf = fs.readFileSync(f);
    if (buf.length > IMG_WARN) warn(`이미지가 ${(buf.length / 1024).toFixed(0)}KB입니다: ${rel} (webp 변환 권장)`);
    return `data:${mime};base64,${buf.toString('base64')}`;
  };
  const icon = (n) => ico(n, fail);
  const ids = new Set();
  const uniq = (id) => { if (ids.has(id)) fail(`spec.json에 중복 id가 있습니다: ${id}`); ids.add(id); return id; };
  const badge = (b) => `<span class="tag ${b.tone ? 'tone-' + esc(b.tone) : ''}">${esc(b.label ?? b)}</span>`;
  // 버전 변경 표시: 이번 버전(spec.version)에서 바뀐 문구만 형광펜으로 칠하고, 디스크립션 제목·정책 항목·아코디언·정책 탭에 버전 태그를 자동으로 붙인다.
  // spec.json 문구는 [[1.8|바뀐 문구]], HTML 본문은 <mark data-rev="1.8">바뀐 문구</mark>. 다른 버전 번호는 일반 글자로 나온다(버전을 복사해 올리면 이전 표시는 사라진다)
  const VER = String(spec.version ?? '').replace(/^v/i, '');
  const revTag = `<span class="tag tone-amber rev-tag">v${esc(VER)}</span>`;
  const hasRev = (html) => /<mark class="rev">|class="tag tone-amber rev-tag"/.test(html);
  const revHtml = (html) => html.replace(/<mark data-rev="v?([\d.]+)">([^]*?)<\/mark>/g, (m, v, x) => (v === VER ? `<mark class="rev">${x}</mark>` : x))
    .replace(/(<span class="plist-k">)([^]*?)(<\/span>)(\s*<div class="plist-v">[^]*?)(?=<div class="plist-row"|$)/g, (m, a, k, c, v) => (hasRev(v) ? `${a}${k} ${revTag}${c}${v}` : m));
  const revText = (s) => s.replace(/\[\[v?([\d.]+)\|(.+?)\]\]/g, (m, v, x) => (v === VER ? `<mark class="rev">${x}</mark>` : x));
  const revStrip = (s) => String(s).replace(/\[\[v?[\d.]+\|(.+?)\]\]/g, '$1');
  const isRev = (v) => v != null && String(v).replace(/^v/i, '') === VER;
  const inline = (t) => revText(esc(t)).replace(/\{\{(.+?)\}\}/g, '<span class="ref">$1</span>').replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>').replace(/\n/g, '<br>');
  // {t, copy:"문구"}: 안내 배너·알림처럼 긴 문구는 본문 대신 [복사] 버튼만 표시. 누르면 토스트 알림({{}} 강조는 복사 시 제거)
  const copyBox = (l) => `${l.t ? inline(l.t) : ''}<button type="button" class="fchip copy-btn" data-copy="${esc(revStrip(l.copy).replace(/\{\{(.+?)\}\}/g, '$1').replace(/\*\*(.+?)\*\*/g, '$1'))}">${ico('copy')}복사</button>`;
  // {t, link:"URL", label?}: 이동할 페이지가 있을 때 [이동] 버튼 표시. 새 탭으로 연다
  const linkBox = (l) => `${l.t ? inline(l.t) : ''}<a class="fchip copy-btn link-btn" href="${esc(l.link)}" target="_blank" rel="noopener noreferrer">${icon('external')}${esc(l.label || '이동')}</a>`;
  // {t, go:{label?, sheet, state?, n?}}: 문구 뒤에 밑줄 링크. 누르면 해당 화면으로 이동 (다른 챕터 가능)
  const goText = (l) => {
    if (!(spec.chapters || []).some((c) => (c.sheets || []).some((y) => y.id === l.go.sheet))) fail(`이동 대상 시트가 없습니다: ${l.go.sheet}`);
    return `${inline(l.t)}<a href="javascript:;" class="go-link" data-no-flow="1" data-go-sheet="${esc(l.go.sheet)}"${l.go.state ? ` data-go-state="${esc(l.go.state)}"` : ''}${l.go.n ? ` data-go-n="${l.go.n}"` : ''}${l.go.case ? ` data-go-case="${esc(l.go.case)}"` : ''}>${esc(l.go.label || '링크')}</a>`;
  };
  const line = (l) => (typeof l === 'string' ? inline(l) : l.copy ? copyBox(l) : l.go ? goText(l) : l.link ? linkBox(l) : l.ref ? `<span class="ref">${esc(l.t)}</span>` : inline(l.t));
  const li = (x) => `<li>${line(x)}${x && x.sub && x.sub.length ? `<ul>${x.sub.map(li).join('')}</ul>` : ''}</li>`;
  const list = (arr) => (arr && arr.length ? `<ul>${arr.map(li).join('')}</ul>` : '<p class="mute">해당 없음</p>');

  const revisions = () => {
    const rows = (spec.revisions || []).map((r) => {
      const ch = Array.isArray(r.changes) ? `<ul>${r.changes.map((c) => `<li>${esc(c)}</li>`).join('')}</ul>` : esc(r.changes ?? '-');
      return `<tr><td>${esc(r.version)}</td><td>${esc(r.date)}</td><td>${esc(r.reason ?? '-')}</td><td>${ch}</td><td>${esc(r.author ?? '-')}</td><td>${esc(r.reviewer ?? '-')}</td></tr>`;
    }).join('\n');
    return `<div class="table-wrap"><table class="rev-table"><colgroup><col class="c-ver"><col class="c-date"><col class="c-why"><col class="c-what"><col class="c-who"><col class="c-who"></colgroup>
<thead><tr><th>버전</th><th>변경일자</th><th>변경 사유</th><th>변경 내용</th><th>작성자</th><th>검토자</th></tr></thead><tbody>${rows}</tbody></table></div>`;
  };

  const sectionBody = (s) => {
    if (s.kind === 'revisions') return revisions();
    const f = path.resolve(dir, s.htmlFile || '');
    if (!s.htmlFile || !fs.existsSync(f)) fail(`문서 시트 본문 파일이 없습니다: ${s.htmlFile}`);
    // 본문 안의 상대경로 <img src="screens/..."> 는 빌드 시 내장(data URI)한다
    return revHtml(fs.readFileSync(f, 'utf8')).replace(/(<img\b[^>]*?\ssrc=")(?!data:|https?:|\/\/)([^"]+)"/g, (m, pre, rel) => `${pre}${imgData(rel, `${s.title} 본문`)}"`);
  };
  const docSheet = (sh, first) => {
    uniq(sh.id);
    const secs = sh.sections || [{ title: sh.title, kind: sh.kind, htmlFile: sh.htmlFile, open: true }];
    // plain:true 섹션은 아코디언 없이 본문만 펼쳐 둔다 (예: 이용매뉴얼 STEP 카드)
    const body = secs.map((s) => (s.plain ? `<div class="doc-plain">${sectionBody(s)}</div>` : `<details class="acc"${s.open === false ? '' : ' open'}><summary>${esc(s.title)}@@REV@@</summary><div class="acc-body">${sectionBody(s)}</div></details>`)).map((h) => h.replace('@@REV@@', hasRev(h) ? ` ${revTag}` : '')).join('\n');
    return `<section class="spec-sheet${first ? ' on' : ''}" data-sheet="${esc(sh.id)}"><div class="spec-doc">${body}</div></section>`;
  };

  // 화면 HTML은 shadow DOM 안에 둔다: 이 문서(doc.css)의 스타일이 들어가지 않고, 안의 CSS도 밖으로 나가지 않는다.
  // 안에서는 doc.css의 마커 블록(@mark:begin ~ @mark:end)만 그대로 복사해 쓴다. 토큰(var(--…))은 shadow 경계를 넘어 상속된다.
  // state.fit(px): HTML을 이 폭으로 그린 뒤 화면 영역 폭에 맞춰 축소한다. 최상위 요소에 class="fit"을 준다. 번호 배지는 축소하지 않는다
  const FIT_CSS = (w) => `.fit{width:${w}px;zoom:var(--fit,1)}.fit .mark .n{zoom:calc(1 / var(--fit,1))}\n`;
  const MARK_CSS = (() => { try { const t = fs.readFileSync(new URL('../src/doc.css', import.meta.url), 'utf8'); const m = /\/\* @mark:begin[^]*?\*\/([^]*?)\/\* @mark:end \*\//.exec(t); return m ? m[1].trim() : ''; } catch { return ''; } })();
  const cssOf = (st, label) => [].concat(st.css || []).map((c) => { const f = path.resolve(dir, c); if (!fs.existsSync(f)) fail(`화면 CSS 파일이 없습니다: ${c} (${label})`); return fs.readFileSync(f, 'utf8').replace(/url\((['"]?)(?!data:|https?:|\/\/)([^)'"]+)\1\)/g, (m, q, rel) => `url("${imgData(rel, label)}")`); }).join('\n');
  // state.html: 화면 캡처 대신 실제 페이지의 HTML 구조를 그대로 재현해 넣는다(약관·방침처럼 글이 중심인 화면).
  // 마크는 HTML 안에 class="mark in" data-n="N" 요소와 <span class="n">N</span> 배지로 직접 적는다.
  const htmlOf = (st, label) => {
    const f = path.resolve(dir, st.html);
    if (!fs.existsSync(f)) fail(`화면 HTML 파일이 없습니다: ${st.html} (${label})`);
    return fs.readFileSync(f, 'utf8').replace(/(<img\b[^>]*?\ssrc=")(?!data:|https?:|\/\/)([^"]+)"/g, (m, pre, rel) => `${pre}${imgData(rel, label)}"`);
  };
  const stMarks = (st) => (st.html
    ? [...new Set([...htmlOf(st, st.id).matchAll(/<[^>]*\bclass="[^"]*\bmark\b[^"]*"[^>]*>/g)].map((m) => (/data-n="(\d+)"/.exec(m[0]) || [])[1]).filter(Boolean).map(Number))].map((n) => ({ n }))
    : (st.marks || []));

  const ovlHtml = (st, sid, dev) => (st.overlays || []).map((o) => `<div class="ovl" data-ovl="${esc(o.id)}" hidden><img alt="${esc(o.label || o.id)}" style="left:${o.box.x}%;top:${o.box.y}%;width:${o.box.w}%" src="${imgData(o.image, `${sid} ${dev} ${o.id}`)}"><span class="ovl-close">닫기 ✕</span></div>`).join('');
  const view = (sid, dev, st, first) => {
    if (st.html) return `<div class="spec-view${first ? ' on' : ''}" data-dev="${dev}" data-state="${esc(st.id)}"><div class="canvas is-html"><div class="page-html"${st.fit ? ` data-fit="${Number(st.fit)}"` : ''}><template shadowrootmode="open"><style>${MARK_CSS}\n${st.fit ? FIT_CSS(Number(st.fit)) : ''}${cssOf(st, `${sid} ${dev} ${st.id}`)}</style>${htmlOf(st, `${sid} ${dev} ${st.id}`)}</template></div>${ovlHtml(st, sid, dev)}</div></div>`;
    // 이미지 대체 텍스트: state.alt(없으면 상태 이름)
    const marks = (st.marks || []).map((m) => `<div class="mark${m.pin === 'right' ? ' pin-r' : ''}" data-n="${m.n}"${m.opens ? ` data-opens="${esc(m.opens)}"` : ''} style="left:${m.x}%;top:${m.y}%;width:${m.w}%;height:${m.h}%"><span class="n">${m.n}</span></div>`).join('');
    const ovls = ovlHtml(st, sid, dev);
    return `<div class="spec-view${first ? ' on' : ''}" data-dev="${dev}" data-state="${esc(st.id)}"><div class="canvas"><img alt="${esc(st.alt || st.label)}" src="${imgData(st.image, `${sid} ${dev} ${st.id}`)}">${marks}${ovls}</div></div>`;
  };

  // 화면 도구: 원본 보기(현재 이미지를 새 탭) + 배율(50~200%, 10% 단위). 배율은 문서 전체에 적용된다
  const ZOOMS = Array.from({ length: 16 }, (_, i) => 50 + i * 10);
  const magnify = () => `<div class="magnify" role="group" aria-label="배율"><button type="button" data-change="-10" aria-label="축소">${icon('minus')}</button><span class="zoom-picker"><select aria-label="배율 선택">${ZOOMS.map((z) => `<option value="${z}"${z === 100 ? ' selected' : ''}>${z}%</option>`).join('')}</select></span><button type="button" data-change="10" aria-label="확대">${icon('plus')}</button></div>`;
  const zoomTools = (orig) => `${orig ? `<button type="button" class="original-view">${icon('external')}원본 보기</button>` : ''}${magnify()}`;

  const screenSheet = (sh, first, ch = {}) => {
    uniq(sh.id);
    const devs = sh.devices || {};
    const keys = ['pc', 'mobile'];
    const d0 = keys.find((k) => devs[k]);
    const info = esc(sh.menuPath || '');
    const KIND = { new: { label: '신설', tone: 'blue' }, extend: { label: '확장', tone: 'violet' } };
    if (sh.kind && !KIND[sh.kind]) fail(`sheet.kind는 new(신설) 또는 extend(확장)만 가능합니다: ${sh.kind}`);
    const kindTag = sh.kind ? badge(KIND[sh.kind]) : '';
    const stateChips = (states) => {
      const chip = (x, i) => `<button type="button" class="fchip${i === 0 ? ' active' : ''}" data-state-btn="${esc(x.id)}" data-state-devs="${(x.devs || []).join(' ')}">${icon(x.icon)}${esc(x.label)}${isRev(x.rev) ? revTag : ''}</button>`;
      const out = [];
      for (let i = 0; i < states.length; i++) {
        const g = states[i].group;
        if (!g) { out.push(chip(states[i], i)); continue; }
        const idx = [];
        while (i < states.length && states[i].group === g) { idx.push(i); i++; }
        i--;
        out.push(`<span class="menu" data-menu="${esc(g)}"><button type="button" class="fchip menu-btn" data-menu-btn="${esc(g)}" aria-haspopup="true">${icon('bell')}<span class="menu-label">${esc(g)} ▾</span>${idx.some((k) => isRev(states[k].rev)) ? revTag : ''}</button><span class="menu-list" hidden>${idx.map((k) => `<button type="button" class="fchip" data-state-btn="${esc(states[k].id)}" data-state-devs="${(states[k].devs || []).join(' ')}" data-menu-label="${esc(states[k].label)}">${esc(states[k].label)}${isRev(states[k].rev) ? revTag : ''}</button>`).join('')}</span></span>`);
      }
      return out.join('');
    };
    // 상태 칩은 PC·모바일 상태를 id 기준으로 합쳐 한 줄로 보여 준다(칩을 누르면 해당 상태가 있는 기기로 전환)
    const merged = [];
    keys.filter((k) => devs[k]).forEach((k) => (devs[k].states || []).filter((x) => !x.caseOf).forEach((x) => { const m = merged.find((y) => y.id === x.id); if (m) m.devs.push(k); else merged.push({ ...x, devs: [k] }); }));
    const tools = `<div class="stage-tools">
<div class="seg" role="group" aria-label="화면 상태">${stateChips(merged)}</div>
<div class="seg dev" role="group" aria-label="디바이스">${keys.map((k) => `<button type="button" class="fchip${k === d0 ? ' active' : ''}" data-dev-btn="${k}"${devs[k] ? '' : ` disabled title="${k === 'pc' ? 'PC' : '모바일'} 화면 없음"`}>${icon(k === 'pc' ? 'monitor' : 'phone')}${k === 'pc' ? 'PC 화면' : '모바일 화면'}</button>`).join('')}</div></div>`;
    const allStates = keys.filter((k) => devs[k]).flatMap((k) => devs[k].states);
    const targets = new Set(allStates.flatMap((x) => [x.id, ...(x.overlays || []).map((o) => o.id)]));
    [...allStates.flatMap((x) => x.marks || []), ...(sh.annotations || [])].forEach((x) => { if (x.opens && !targets.has(x.opens)) fail(`${sh.id}: opens가 가리키는 상태·팝업이 없습니다: ${x.opens}`); if (x.opens && !allStates.some((y) => (y.overlays || []).some((o) => o.id === x.opens))) console.warn(`⚠ ${sh.id}: opens는 더 이상 다른 화면으로 이동하지 않습니다(${x.opens}). 화면 이동은 lines의 go 링크로 연결하세요.`); });
    allStates.forEach((x) => { const src = x.caseOf ? allStates.find((y) => y.id === x.caseOf) : x; if (!src) fail(`${sh.id}/${x.id}: caseOf 상태가 없습니다: ${x.caseOf}`); const own = new Set((src.annotations || sh.annotations || []).map((a) => a.n)); stMarks(x).forEach((m) => { if (!own.has(m.n)) fail(`${sh.id}/${x.id}: 마크 ${m.n}번에 대응하는 설명이 없습니다`); }); });
    const views = keys.filter((k) => devs[k]).flatMap((k) => devs[k].states.map((s, i) => view(sh.id, k, s, k === d0 && i === 0))).join('');
    // intro 항목: 문자열 또는 {t, tryHtml} — tryHtml은 직접 입력해 볼 수 있는 예시 HTML(같은 폴더 파일)을 새 탭으로 연다
    const tryHtml = (x) => { const f = path.resolve(dir, x.tryHtml); if (!fs.existsSync(f)) fail(`예시 HTML 파일이 없습니다: ${x.tryHtml}`); return `<button type="button" class="fchip try-link" data-try-html="${Buffer.from(fs.readFileSync(f)).toString('base64')}">${icon('external')}${esc(String(x.t).replace(/\s*↗\s*$/, ''))}</button>`; };
    // {t, warn:true}: 주의 안내는 노란 배너로 표시
    const plainIntro = (sh.intro || []).filter((x) => !(x && (x.tryHtml || x.warn)));
    const warnIntro = (sh.intro || []).filter((x) => x && x.warn).map((x) => `<div class="callout warn">${inline(x.t)}</div>`).join('');
    const intro = (sh.intro || []).length ? `<div class="side-note">${plainIntro.map((x) => inline(typeof x === 'string' ? x : x.t)).join('<br>')}${warnIntro}${sh.intro.filter((x) => x && x.tryHtml).map(tryHtml).join('')}</div>` : '';
    // 케이스 전환: 같은 화면에서 조건에 따라 달라지는 모습(예: 사용함/사용안함, 사업자/개인)을 디스크립션 버튼으로 전환. 첫 번째 케이스는 현재 화면(image 생략)
    // 케이스 전환 시 해당 번호 마커만 남긴다. case.marks로 케이스 이미지의 위치를 지정(생략하면 기본 위치)
    const caseBtns = (a) => ((a.cases || []).forEach((c) => { if (c.state && !allStates.some((y) => y.id === c.state && y.caseOf)) fail(`${sh.id}: cases의 state는 caseOf가 있는 상태여야 합니다: ${c.state}`); }), a.cases && a.cases.length ? `<div class="cases">${a.cases.map((c, i) => `<button type="button" class="fchip${i === 0 ? ' active' : ''}" data-case="${c.image ? imgData(c.image, `${sh.id} case ${c.label}`) : ''}"${c.state ? ` data-case-state="${esc(c.state)}"` : ''} data-case-n="${a.n}"${c.marks ? ` data-case-marks="${esc(JSON.stringify(c.marks))}"` : ''}${c.imageMobile ? ` data-case-m="${imgData(c.imageMobile, `${sh.id} case ${c.label} mobile`)}"` : ''}${c.marksMobile ? ` data-case-marks-m="${esc(JSON.stringify(c.marksMobile))}"` : ''}>${esc(c.label)}</button>`).join('')}</div>` : '');
    // go: 다른 화면으로 이동하는 버튼 {label, sheet, state?, n?} (문서 안의 어느 챕터 시트든 가능). 예: 동의 후 '추가 회원정보 입력' 화면으로
    const goBtns = (a) => [].concat(a.go || []).map((g) => {
      if (!(spec.chapters || []).some((c) => (c.sheets || []).some((y) => y.id === g.sheet))) fail(`${sh.id}: 디스크립션 ${a.n}번 이동 대상 시트가 없습니다: ${g.sheet}`);
      return `<button type="button" class="fchip go-btn" data-go-sheet="${esc(g.sheet)}"${g.state ? ` data-go-state="${esc(g.state)}"` : ''}${g.n ? ` data-go-n="${g.n}"` : ''} data-flow-key="${esc(g.label)}">${esc(g.label)}</button>`;
    }).join('');
    // note:true → 마커와 연결하지 않는 공통 확인 행(연한 빨강 배경, 호버·클릭 없음). 디스크립션 맨 위에 둔다
    const annoLi = (a) => a.note ? `<li class="note"><span class="n">${esc(a.n)}</span><div><strong>${esc(a.title)}</strong>${a.lines && a.lines.length ? list(a.lines) : ''}</div></li>` : `<li${a.check || /\[ISMS\]/.test(a.title) ? ' class="isms"' : ''} data-n="${a.n}"${a.opens ? ` data-opens="${esc(a.opens)}"` : ''}${a.showCase ? ` data-showcase="${esc(a.showCase)}"` : ''}><span class="n">${a.n}</span><div><strong>${esc(a.title)}${isRev(a.rev) || hasRev(list(a.lines || [])) ? ` ${revTag}` : ''}</strong>${a.lines && a.lines.length ? list(a.lines) : ''}${caseBtns(a)}${a.go ? `<div class="cases">${goBtns(a)}</div>` : ''}</div></li>`;
    const firstState = devs[d0]?.states?.[0]?.id;
    const ownLists = keys.filter((k) => devs[k]).flatMap((k) => devs[k].states).filter((s, i, a) => s.annotations && a.findIndex((x) => x.id === s.id) === i);
    const annos = `<ol class="annos${ownLists.some((s) => s.id === firstState) ? '' : ' on'}" data-for="*">${(sh.annotations || []).map(annoLi).join('')}</ol>`
      + ownLists.map((s) => `<ol class="annos${s.request ? ' req' : ''}${s.id === firstState ? ' on' : ''}" data-for="${esc(s.id)}">${s.annotations.map(annoLi).join('')}</ol>`).join('');
    const b = sh.blocks || {};
    const policyFile = b.policyHtml ?? ch.policyHtml;
    const policyBody = policyFile ? (() => { const f = path.resolve(dir, policyFile); if (!fs.existsSync(f)) fail(`정책 본문 파일이 없습니다: ${policyFile}`); return revHtml(fs.readFileSync(f, 'utf8')); })() : (b.policy && b.policy.length ? list(b.policy) : '');
    const rowsIn = b.flow ?? ch.flow ?? [];
    // 흐름은 단계 배열 하나, 단계 배열의 배열, 또는 이름 있는 흐름 [{ name, steps }] 모두 가능
    const flows = !rowsIn.length ? [] : (rowsIn[0] && rowsIn[0].steps ? rowsIn : (Array.isArray(rowsIn[0]) ? rowsIn : [rowsIn]).map((r) => ({ steps: r })));
    const rows = flows.map((f) => f.steps);
    // 이동 대상은 같은 챕터뿐 아니라 문서 안 어느 챕터의 시트든 가능(1차 탭·2차 탭·상태 칩을 넘나드는 전체 흐름)
    const allSheets = (spec.chapters || []).flatMap((c) => c.sheets || []);
    const sheetIds = new Set(allSheets.map((x) => x.id));
    // 사용자 흐름: 정책·확인 필요와 같은 2열 표(N단계 | 동작). 행을 누르면 해당 화면·상태·번호로 이동
    const flowBody = rows.length ? `<div class="plist flow-list">${rows.map((r, gi) => { const inner = r.map((x, xi) => {
      if (x.sheet && !sheetIds.has(x.sheet)) fail(`사용자 흐름의 이동 대상 시트가 없습니다: ${x.sheet}`);
      if (x.sheet && sheetIds.has(x.sheet)) {
        const tg = allSheets.find((y) => y.id === x.sheet);
        const sts = Object.values(tg.devices || {}).filter(Boolean).flatMap((v) => v.states || []);
        const ok = new Set(sts.flatMap((y) => [y.id, ...(y.overlays || []).map((o) => o.id)]));
        if (x.state && !ok.has(x.state)) fail(`사용자 흐름의 상태가 없습니다: ${x.sheet}/${x.state}`);
        if (x.open && !ok.has(x.open)) fail(`사용자 흐름의 팝업이 없습니다: ${x.sheet}/${x.open}`);
        const st0 = sts.find((y) => y.id === (x.state || sts[0]?.id));
        if (x.n && st0 && !stMarks(st0).some((m) => m.n === x.n)) fail(`사용자 흐름의 번호 ${x.n}에 해당하는 마크가 없습니다: ${x.sheet}/${st0.id}`);
      }
      const go = x.sheet ? ` data-go-sheet="${esc(x.sheet)}"${x.state ? ` data-go-state="${esc(x.state)}"` : ''}${x.n ? ` data-go-n="${x.n}"` : ''}${x.open ? ` data-go-open="${esc(x.open)}"` : ''}` : ' disabled title="화면 시트 추가 예정"';
      return `<button type="button" class="plist-row flow-row"${go} data-flow-key="${esc(x.label)}"><span class="plist-k">${xi + 1}단계</span><span class="plist-v">${esc(x.label)}</span></button>`;
    }).join(''); return rows.length > 1 ? `<details class="flow-group"><summary class="flow-sum"><span class="plist-k">${esc(flows[gi].name || `흐름 ${gi + 1}`)}</span><span class="plist-v">${r.length}단계</span></summary>${inner}</details>` : inner; }).join('')}</div>` : '';
    // 확인 필요: 정책 탭과 같은 2열(항목 | 내용) 형식. 항목은 {k, v} 또는 문자열(항목명 없이 내용만)
    const qRow = (q, i) => (typeof q === 'string'
      ? `<div class="plist-row"><span class="plist-k">확인 ${i + 1}</span><div class="plist-v">${inline(q)}</div></div>`
      : `<div class="plist-row"><span class="plist-k">${esc(q.k)}</span><div class="plist-v">${Array.isArray(q.v) ? list(q.v) : inline(q.v)}</div></div>`);
    const qBody = b.questions && b.questions.length ? `<div class="plist">${b.questions.map(qRow).join('')}</div>` : '';
    // 하단 독: 정책·사용자 흐름·확인 필요 — 아이콘·개수(정책·확인 필요 = 행 수, 흐름 = 단계 수)를 함께 보여준다
    const count = (html, re) => (html.match(re) || []).length;
    const panels = [['policy', '정책', policyBody, 'policy', count(policyBody, /class="plist-row"/g) || count(policyBody, /<li>/g), '개'], ['flow', '사용자 흐름', flowBody, 'flow', count(flowBody, /class="plist-row/g), '단계'], ['questions', '확인 필요', qBody, 'help', count(qBody, /class="plist-row"/g), '개']];
    const bar = `<div class="tabs bar">${panels.map(([k, l, body, ic, n, u]) => `<button type="button" class="tab" data-panel-btn="${k}" aria-expanded="false"${body ? '' : ' disabled'}>${icon(ic)}<span class="dock-label">${l}</span>${body && hasRev(body) ? revTag : ''}${body ? `<span class="dock-count">${n}<span class="dock-unit">${u}</span></span>` : ''}</button>`).join('')}</div>`;
    const drawers = panels.filter(([, , body]) => body).map(([k, , body]) => `<div class="spec-drawer" data-panel="${k}">${body}</div>`).join('');
    const zoom = zoomTools(allStates.some((x) => !x.html));
    return `<section class="spec-sheet${first ? ' on' : ''}" data-sheet="${esc(sh.id)}">
<div class="stage-row"><div class="stage-head"><div class="stage-caption"><h2>${esc(sh.title)}</h2>${kindTag}<span class="stage-info">${info}</span></div>${tools.replace(/<\/div>$/, `<div class="stage-zoom">${zoom}</div></div>`)}</div></div>
<div class="spec-body"><div class="stage"><div class="viewport">${views}</div></div>
<aside class="side" aria-label="화면 설명"><div class="side-head"><span class="t-desc">화면 설명</span>${ownLists.some((s) => s.request) ? '<span class="t-req">확인요청사항</span>' : ''}</div><div class="side-scroll">${intro}${annos}</div></aside></div>
${drawers}${bar}</section>`;
  };

  // 단계형 시트(type:"step"): 좌측 이미지 + 우측 패널(STEP 번호·제목·태그·설정 위치 + htmlFile의 할 일/입력값/주의사항). 예: 이용매뉴얼
  const stepSheet = (sh, first) => {
    uniq(sh.id);
    const f = path.resolve(dir, sh.htmlFile || '');
    if (!sh.htmlFile || !fs.existsSync(f)) fail(`단계 시트 본문 파일이 없습니다: ${sh.htmlFile}`);
    // images: [{image, caption?, source?}] — 위에서 아래로 쌓아 보여준다(예: 카카오 공식 가이드 예시 화면)
    const imgs = sh.images || (sh.image ? [{ image: sh.image }] : []);
    const img = imgs.length ? `<div class="step-imgs">${imgs.map((x, k) => `<figure class="step-fig"><img alt="${esc(x.caption || sh.title)}" src="${imgData(x.image, `${sh.id} step ${k}`)}"><figcaption>${x.caption ? `<span class="fig-cap">${esc(x.caption)}</span>` : ''}${x.source ? `<span class="fig-src">출처 : ${esc(x.source)}</span>` : ''}<button type="button" class="original-view">${icon('external')}원본 보기</button></figcaption></figure>`).join('')}</div>` : '<p class="step-empty mute">이미지 준비 중</p>';
    const tag = sh.badge ? badge(sh.badge) : '';
    return `<section class="spec-sheet${first ? ' on' : ''}" data-sheet="${esc(sh.id)}"><div class="stage-row step-row"><div class="stage-zoom">${zoomTools(false)}</div></div><div class="spec-body step-body"><div class="stage"><div class="viewport">${img}</div></div>
<aside class="side" aria-label="단계 설명"><div class="side-head step-side-head"><span class="step-no">${esc(sh.no || sh.tab)}</span><span class="step-title">${esc(sh.title)}</span>${tag}</div><div class="side-scroll">${sh.where ? `<p class="step-where">설정 위치 : ${esc(sh.where)}</p>` : ''}${fs.readFileSync(f, 'utf8')}</div></aside></div></section>`;
  };

  const chapters = spec.chapters || [];
  const chRev = [];
  const body = chapters.map((c, i) => {
    uniq(c.id);
    const sheets = c.sheets || [];
    const htmls = sheets.map((s, j) => (s.type === 'document' ? docSheet(s, j === 0) : s.type === 'step' ? stepSheet(s, j === 0) : screenSheet(s, j === 0, c)));
    // 1차·2차 탭 태그는 화면 구성 자체가 바뀐 경우에만 rev로 직접 지정한다(안의 문구 변경만으로는 붙이지 않음)
    const shRev = sheets.map((s) => isRev(s.rev));
    chRev[i] = isRev(c.rev);
    const subtabs = sheets.length > 1 ? `<div class="tabs sub">${sheets.map((s, j) => `<button type="button" class="tab${j === 0 ? ' active' : ''}${s.tabSub ? ' two' : ''}" data-sheet-btn="${esc(s.id)}">${icon(s.icon)}${s.tabSub ? `<span class="tab-index">${esc(s.tab || s.title)}</span><span>${esc(s.tabSub)}</span>` : esc(s.tab || s.title)}${s.tabBadge ? badge(s.tabBadge) : ''}${shRev[j] ? revTag : ''}</button>`).join('')}</div>` : '';
    const noteF = c.noteHtml ? path.resolve(dir, c.noteHtml) : null;
    if (noteF && !fs.existsSync(noteF)) fail(`챕터 안내 파일이 없습니다: ${c.noteHtml}`);
    const note = noteF ? `<div class="chapter-note">${fs.readFileSync(noteF, 'utf8')}</div>` : '';
    return `<div class="spec-chapter${i === 0 ? ' on' : ''}" data-chapter="${esc(c.id)}">${note}${subtabs}${htmls.join('\n')}</div>`;
  }).join('\n');
  // 번호 마커 ON/OFF: 왼쪽 메뉴(LNB) 맨 아래. 문서 전체에 함께 적용하며, LNB가 상단 탭으로 바뀌는 폭에서는 숨기고 번호를 항상 표시한다
  const marksBtn = '<button type="button" class="marks-btn" role="switch" aria-checked="true">번호 마커<span class="marks-sw" aria-hidden="true"></span></button>';
  const nav = chapters.map((c, i) => `${c.divider ? '<hr class="tab-div" aria-hidden="true">' : ''}<button type="button" class="tab${i === 0 ? ' active' : ''}" data-chapter-btn="${esc(c.id)}">${icon(c.icon)}<span class="tab-label">${esc(c.title)}</span>${c.badge ? badge(c.badge) : ''}${chRev[i] ? revTag : ''}</button>`).join('') + marksBtn;

  const script = `(function(){
var $=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s));};
var GO={},PANEL=null;
function pick(btns,on){btns.forEach(function(b){b.classList.toggle('active',b===on);});}
$('[data-chapter-btn]').forEach(function(b){b.addEventListener('click',function(){pick($('[data-chapter-btn]'),b);$('.spec-chapter').forEach(function(c){c.classList.toggle('on',c.getAttribute('data-chapter')===b.getAttribute('data-chapter-btn'));});});});
// shadow DOM(선언형)을 지원하지 않는 브라우저용 폴백
$('.page-html > template').forEach(function(t){var h=t.parentNode;if(!h.shadowRoot){var r=h.attachShadow({mode:'open'});r.appendChild(t.content.cloneNode(true));}});
// 화면 시안(data-fit): 영역 폭이 바뀔 때마다 축소 비율을 다시 계산한다
var FO=new ResizeObserver(function(es){es.forEach(function(e){var h=e.target,w=h.clientWidth;if(w)h.style.setProperty('--fit',w/ +h.getAttribute('data-fit'));});});$('.page-html[data-fit]').forEach(function(h){FO.observe(h);});
var MARKS=true,mOn=true,mq=matchMedia('(min-width: 1024px)');function setMarks(){MARKS=mOn||!mq.matches;document.body.classList.toggle('marks-off',!MARKS);$('.page-html').forEach(function(h){h.toggleAttribute('data-marks-off',!MARKS);});$('.marks-btn').forEach(function(x){x.setAttribute('aria-checked',String(mOn));});}$('.marks-btn').forEach(function(b){b.addEventListener('click',function(){mOn=!mOn;setMarks();});});mq.addEventListener('change',setMarks);
$('.spec-chapter').forEach(function(ch){
  $('[data-sheet-btn]',ch).forEach(function(b){b.addEventListener('click',function(){pick($('[data-sheet-btn]',ch),b);$('.spec-sheet',ch).forEach(function(s){s.classList.toggle('on',s.getAttribute('data-sheet')===b.getAttribute('data-sheet-btn'));});});});
  $('.spec-sheet',ch).forEach(function(sh){
    var act=function(sel,attr,def){var e=$(sel+'.active',sh)[0];return e?e.getAttribute(attr):def;};
    function mk(){var r=$('.mark,.annos > li:not(.note)',sh);$('.page-html',sh).forEach(function(h){if(h.shadowRoot)r=r.concat([].slice.call(h.shadowRoot.querySelectorAll('.mark')));});return r;}
    var dev=act('[data-dev-btn]','data-dev-btn','pc'),st=act('[data-state-btn]','data-state-btn',''),sel=null;
    function show(){$('.spec-view',sh).forEach(function(v){v.classList.toggle('on',v.getAttribute('data-dev')===dev&&v.getAttribute('data-state')===st);});$('.viewport',sh).forEach(function(v){v.setAttribute('data-dev',dev);});$('[data-menu]',sh).forEach(function(m){var a=$('[data-state-btn].active',m)[0],mb=$('.menu-btn',m)[0];mb.classList.toggle('active',!!a);$('.menu-label',mb)[0].textContent=m.getAttribute('data-menu')+(a?' · '+a.getAttribute('data-menu-label'):'')+' ▾';$('.menu-list',m)[0].hidden=true;});$('.ovl',sh).forEach(function(o){o.hidden=true;});$('.mark,.annos > li:not(.note)',sh).forEach(function(e){e.classList.remove('sel','hot');});sel=null;var own=$('.annos[data-for="'+st+'"]',sh)[0];$('.annos',sh).forEach(function(o){o.classList.toggle('on',own?o===own:o.getAttribute('data-for')==='*');});resetCase();}
    var caseN=null,caseNs=[];
    function resetCase(){caseN=null;caseNs=[];$('.spec-view',sh).forEach(function(v){v.classList.toggle('on',v.getAttribute('data-dev')===dev&&v.getAttribute('data-state')===st);});$('.canvas img[data-orig]',sh).forEach(function(i){i.src=i.getAttribute('data-orig');});$('.canvas .cm',sh).forEach(function(m){m.remove();});$('.canvas',sh).forEach(function(c){c.classList.remove('case-on');});$('.cases',sh).forEach(function(g){$('[data-case]',g).forEach(function(b,i){b.classList.toggle('active',i===0);});});}
    $('[data-case]',sh).forEach(function(b){b.addEventListener('click',function(e){e.stopPropagation();var v=$('.spec-view.on',sh)[0];if(!v)return;var n=b.getAttribute('data-case-n');resetCase();if(!$('.canvas > img',v)[0]){var cs=b.getAttribute('data-case-state'),cv2=cs&&$('.spec-view[data-state="'+cs+'"]',sh)[0];if(cv2){$('.spec-view',sh).forEach(function(x){x.classList.toggle('on',x===cv2);});caseN=n;var ph=$('.page-html',cv2)[0];caseNs=[].slice.call(ph.shadowRoot.querySelectorAll('.mark')).map(function(m){return m.getAttribute('data-n');});}$('[data-case]',b.parentNode).forEach(function(x){x.classList.toggle('active',x===b);});focus(n,false);return;}var im=$('.canvas > img',v)[0],cv=$('.canvas',v)[0];if(!im.getAttribute('data-orig'))im.setAttribute('data-orig',im.src);var mob=v.getAttribute('data-dev')==='mobile',src=(mob&&b.getAttribute('data-case-m'))||b.getAttribute('data-case');
      if(src||b.getAttribute('data-case-marks')){if(src)im.src=src;caseN=n;var ms=(mob&&b.getAttribute('data-case-m')&&b.getAttribute('data-case-marks-m'))||b.getAttribute('data-case-marks'),dm=$('.mark[data-n="'+n+'"]',cv)[0],list=ms?JSON.parse(ms):(dm?[{n:n,x:parseFloat(dm.style.left),y:parseFloat(dm.style.top),w:parseFloat(dm.style.width),h:parseFloat(dm.style.height)}]:[]);cv.classList.add('case-on');caseNs=list.map(function(m){return String(m.n);});{list.forEach(function(m){var d=document.createElement('div');d.className='mark cm';d.setAttribute('data-n',String(m.n));d.style.left=m.x+'%';d.style.top=m.y+'%';d.style.width=m.w+'%';d.style.height=m.h+'%';d.innerHTML='<span class="n">'+m.n+'</span>';d.addEventListener('click',function(){pickN(String(m.n),true);});cv.insertBefore(d,cv.querySelector('.ovl'));});}}
      $('[data-case]',b.parentNode).forEach(function(x){x.classList.toggle('active',x===b);});focus(n,false);});});
    // 케이스 전환 중 다른 번호를 누르면 기본 화면으로 돌아간 뒤 해당 번호로 이동
    function pickN(n,fromMark){if(caseN&&n!==caseN&&caseNs.indexOf(n)<0)resetCase();focus(n,fromMark);}
    show();
    function setDev(d){dev=d;$('[data-dev-btn]',sh).forEach(function(x){x.classList.toggle('active',x.getAttribute('data-dev-btn')===d);});}
    function has(b,d){return(b.getAttribute('data-state-devs')||'').split(' ').indexOf(d)>=0;}
    $('[data-dev-btn]',sh).forEach(function(b){b.addEventListener('click',function(){if(b.disabled)return;setDev(b.getAttribute('data-dev-btn'));var all=$('[data-state-btn]',sh),cur=all.filter(function(x){return x.getAttribute('data-state-btn')===st;})[0];if(!cur||!has(cur,dev)){var nx=all.filter(function(x){return has(x,dev);})[0];if(nx){st=nx.getAttribute('data-state-btn');pick(all,nx);}}show();});});
    $('[data-state-btn]',sh).forEach(function(b){b.addEventListener('click',function(){if(!has(b,dev)){var d0=(b.getAttribute('data-state-devs')||'').split(' ')[0];if(d0)setDev(d0);}st=b.getAttribute('data-state-btn');pick($('[data-state-btn]',sh),b);show();});});
    $('.menu-btn',sh).forEach(function(g){g.addEventListener('click',function(e){e.stopPropagation();var l=g.parentNode.querySelector('.menu-list');var h=l.hidden;$('.menu-list').forEach(function(x){x.hidden=true;});l.hidden=!h;});});
    function ovl(id,on){$('.spec-view.on .ovl',sh).forEach(function(o){if(o.getAttribute('data-ovl')===id)o.hidden=!on;});}
    $('.ovl',sh).forEach(function(o){o.addEventListener('click',function(){o.hidden=true;});});
    function clearSel(){mk().forEach(function(e){e.classList.remove('sel','hot');});sel=null;}
    function items(n){return mk().filter(function(e){return e.getAttribute('data-n')===n;});}
    function hot(n,on){items(n).forEach(function(e){e.classList.toggle('hot',on);});}
    var noMarkScroll=false;
    function focus(n,scrollList){$('.ovl',sh).forEach(function(o){o.hidden=true;});mk().forEach(function(e){e.classList.remove('sel');});sel=n;items(n).forEach(function(e){e.classList.add('sel');});
      var m=items(n).filter(function(e){return e.classList.contains('mark')&&e.offsetParent;})[0];if(m&&!noMarkScroll)m.scrollIntoView({block:'center',inline:'center',behavior:'smooth'});
      var li=items(n).filter(function(e){return e.tagName==='LI';})[0];if(li&&scrollList)li.scrollIntoView({block:'nearest',behavior:'smooth'});}
    mk().forEach(function(e){var n=e.getAttribute('data-n');
      e.addEventListener('mouseenter',function(){if(MARKS||e.tagName==='LI')hot(n,true);});e.addEventListener('mouseleave',function(){hot(n,false);});
      e.addEventListener('click',function(){if(!MARKS&&e.tagName!=='LI')return;var sc=e.tagName==='LI'&&e.getAttribute('data-showcase');if(sc){var p=sc.split(':'),cb=$('.cases [data-case-n="'+p[0]+'"]',sh)[+p[1]];if(cb){if(!cb.classList.contains('active')||caseN!==p[0])cb.click();pickN(n,false);return;}}var o=e.tagName==='LI'&&e.getAttribute('data-opens');if(o){var ov=$('.spec-view.on .ovl[data-ovl="'+o+'"]',sh)[0];if(ov){noMarkScroll=true;pickN(n,false);noMarkScroll=false;ovl(o,true);ov.scrollIntoView({block:'start',inline:'nearest',behavior:'smooth'});return;}}pickN(n,e.classList.contains('mark'));});});
    $('[data-panel-btn]',sh).forEach(function(b){b.addEventListener('click',function(){var k=b.getAttribute('data-panel-btn'),was=b.classList.contains('active');
      $('[data-panel-btn]',sh).forEach(function(x){x.classList.remove('active');x.setAttribute('aria-expanded','false');});$('.spec-drawer',sh).forEach(function(d){d.classList.remove('on');});
      if(!was){b.classList.add('active');b.setAttribute('aria-expanded','true');$('.spec-drawer[data-panel="'+k+'"]',sh).forEach(function(d){d.classList.add('on');});}PANEL=was?null:k;});});
    GO[sh.getAttribute('data-sheet')]=function(state,n,open,noflow){if(state){var sb=$('[data-state-btn="'+state+'"]',sh)[0];if(sb)sb.click();}clearSel();if(n)focus(String(n),true);if(open)ovl(open,true);var fb=noflow?null:$('[data-panel-btn="flow"]',sh)[0];if(fb&&!fb.disabled&&!fb.classList.contains('active'))fb.click();};
  });
});
document.addEventListener('click',function(){$('.menu-list').forEach(function(x){x.hidden=true;});});
var TOAST=document.createElement('div');TOAST.className='toast';TOAST.hidden=true;document.body.appendChild(TOAST);var TT=null;
function toast(m){TOAST.textContent=m;TOAST.hidden=false;clearTimeout(TT);TT=setTimeout(function(){TOAST.hidden=true;},1500);}
$('[data-copy]').forEach(function(b){b.addEventListener('click',function(e){e.stopPropagation();var t=b.getAttribute('data-copy');var done=function(){toast('복사되었습니다.');};
  var fb=function(){var a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();try{document.execCommand('copy');}catch(x){}a.remove();done();};if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(t).then(done,fb);}else{fb();}});});
document.addEventListener('keydown',function(e){if(e.key==='Escape')$('.ovl').forEach(function(o){o.hidden=true;});});
$('[data-go-sheet]').forEach(function(b){b.addEventListener('click',function(e){e.stopPropagation();var id=b.getAttribute('data-go-sheet'),sh=$('.spec-sheet[data-sheet="'+id+'"]')[0];if(!sh)return;var ch=sh.closest('.spec-chapter'),cb=$('[data-chapter-btn="'+ch.getAttribute('data-chapter')+'"]')[0];if(cb)cb.click();var sb=$('[data-sheet-btn="'+id+'"]',ch)[0];if(sb)sb.click();if(GO[id])GO[id](b.getAttribute('data-go-state'),b.getAttribute('data-go-n'),b.getAttribute('data-go-open'),b.hasAttribute('data-no-flow'));var gc=b.getAttribute('data-go-case');if(gc){var gp=gc.split(':'),gb=$('.cases [data-case-n="'+gp[0]+'"]',sh)[+gp[1]];if(gb)gb.click();}$('[data-flow-key]').forEach(function(f){f.classList.toggle('here',f.getAttribute('data-flow-key')===b.getAttribute('data-flow-key'));});showHere();});});
$('[data-state-btn],[data-sheet-btn],[data-chapter-btn]').forEach(function(b){b.addEventListener('click',function(){$('[data-flow-key].here').forEach(function(f){f.classList.remove('here');});});});
// 흐름 행을 눌러 화면이 바뀌면 선택한 단계의 묶음을 펼치고, 서랍 스크롤을 그 행이 보이는 위치로 옮긴다.
function oneOpen(g){$('.flow-group',g.parentNode).forEach(function(o){if(o!==g)o.open=false;});}
$('.flow-group').forEach(function(g){g.addEventListener('toggle',function(){if(g.open)oneOpen(g);});});
function showHere(){$('.flow-row.here').forEach(function(r){var g=r.closest('details');if(g){g.open=true;oneOpen(g);}});var go=function(){var d=$('.spec-chapter.on .spec-sheet.on .spec-drawer.on[data-panel="flow"]')[0],h=d&&$('.flow-row.here',d)[0];if(!h)return;var dr=d.getBoundingClientRect(),hr=h.getBoundingClientRect();d.scrollTop+=hr.top-dr.top-(d.clientHeight-hr.height)/2;};go();requestAnimationFrame(go);}
// 하단 탭(정책·사용자 흐름·확인 필요)은 사용자가 직접 닫기 전까지 1차·2차 탭을 옮겨도 같은 탭을 펼친 상태로 유지한다.
function syncPanel(){$('.spec-chapter.on .spec-sheet.on').forEach(function(sh){$('[data-panel-btn]',sh).forEach(function(x){x.classList.remove('active');x.setAttribute('aria-expanded','false');});$('.spec-drawer',sh).forEach(function(d){d.classList.remove('on');});if(!PANEL)return;var b=$('[data-panel-btn="'+PANEL+'"]',sh)[0];if(b&&!b.disabled){b.classList.add('active');b.setAttribute('aria-expanded','true');$('.spec-drawer[data-panel="'+PANEL+'"]',sh).forEach(function(d){d.classList.add('on');});}});}
$('[data-sheet-btn],[data-chapter-btn]').forEach(function(b){b.addEventListener('click',syncPanel);});
// 배율: 50~200%, 문서 전체에 적용
function showZoom(v){v=Math.max(50,Math.min(200,v));document.documentElement.style.setProperty('--zoom',v/100);$('.magnify').forEach(function(g){$('select',g)[0].value=String(v);$('[data-change="-10"]',g)[0].disabled=v<=50;$('[data-change="10"]',g)[0].disabled=v>=200;});}
$('.magnify').forEach(function(g){var sel=$('select',g)[0];sel.addEventListener('change',function(){showZoom(Number(sel.value));});$('[data-change]',g).forEach(function(b){b.addEventListener('click',function(){showZoom(Number(sel.value)+Number(b.getAttribute('data-change')));});});});
showZoom(100);
// 원본 보기: 지금 보이는 화면 이미지(또는 매뉴얼 그림)를 새 탭으로 연다
var URLS={};function blobUrl(src,type){if(!URLS[src]){var p=src.split(','),bin=atob(p[1]),a=new Uint8Array(bin.length);for(var i=0;i<bin.length;i++)a[i]=bin.charCodeAt(i);URLS[src]=URL.createObjectURL(new Blob([a],{type:type||p[0].slice(5).split(';')[0]}));}return URLS[src];}
$('.original-view').forEach(function(b){b.addEventListener('click',function(){var f=b.closest('figure'),v=b.closest('.spec-sheet').querySelector('.spec-view.on'),im=f?f.querySelector('img'):(v&&(v.querySelector('.ovl:not([hidden]) img')||v.querySelector('.canvas > img')));if(!im)return;var u=im.src;if(u.indexOf('data:')===0)u=blobUrl(u);window.open(u,'_blank','noopener');});});
$('[data-try-html]').forEach(function(b){b.addEventListener('click',function(){window.open(blobUrl('data:text/html;charset=utf-8;base64,'+b.getAttribute('data-try-html'),'text/html;charset=utf-8'),'_blank','noopener');});});
// 2차 탭: 방향키·Home·End로 이동
$('.tabs.sub').forEach(function(strip){var tabs=$('[data-sheet-btn]',strip);strip.setAttribute('role','tablist');tabs.forEach(function(t,i){t.setAttribute('role','tab');t.addEventListener('keydown',function(e){var d={ArrowLeft:(i+tabs.length-1)%tabs.length,ArrowRight:(i+1)%tabs.length,Home:0,End:tabs.length-1}[e.key];if(d===undefined)return;e.preventDefault();tabs[d].focus();tabs[d].click();});});});
// 주소 앵커: #시트. 1차(LNB)·2차(상단) 탭에만 붙인다. 상태 칩·모달·번호 선택은 주소에 남기지 않아 새로고침하면 기본 상태로 돌아간다
var SYNC=false;
function setHash(){var sh=$('.spec-chapter.on .spec-sheet.on')[0];if(!sh)return;var h='#'+encodeURIComponent(sh.getAttribute('data-sheet'));if(h!==location.hash)history.replaceState(null,'',h);}
function openHash(){var id=decodeURIComponent(location.hash.slice(1).split('/')[0]);if(!id)return;var sh=$('.spec-sheet').filter(function(s){return s.getAttribute('data-sheet')===id;})[0];if(!sh)return;SYNC=true;var ch=sh.closest('.spec-chapter');$('[data-chapter-btn="'+ch.getAttribute('data-chapter')+'"]')[0].click();$('[data-sheet-btn]',ch).forEach(function(b){if(b.getAttribute('data-sheet-btn')===id)b.click();});SYNC=false;setHash();}
$('[data-chapter-btn],[data-sheet-btn]').forEach(function(b){b.addEventListener('click',function(){if(!SYNC)setHash();});});
window.addEventListener('hashchange',openHash);openHash();
})();`;
  return { nav, body, script };
}
