#!/usr/bin/env node
// BlogPay 기획서 빌드 스크립트 (외부 패키지 없음, Node 18+)
//
//   node tools/build.mjs doc <slug> <버전>        기획서 생성 → requests/<slug>/<버전>/<slug>_<버전>.html  (수정 시 다시 빌드해 덮어씀, 인덱스 버전 버튼이 이 파일을 연다)
//   node tools/build.mjs index                    인덱스 생성 → index.html
//
// 결과 HTML은 CSS·이미지를 모두 내장한 단일 파일이다. 외부 링크가 하나라도 있으면 빌드가 실패한다.

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { lintCss } from './lint-css.mjs';
import { checkLayout } from './check-layout.mjs';
import { checkDoc } from './check-doc.mjs';
import { renderSpec } from './spec.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const P = (...a) => path.join(ROOT, ...a);
const MAX_BYTES = 5 * 1024 * 1024; // 단일 파일 용량 경고선
const MIME = { '.webp': 'image/webp', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.gif': 'image/gif', '.svg': 'image/svg+xml' };

const read = (p) => fs.readFileSync(p, 'utf8');
const readJson = (p) => JSON.parse(read(p));
const esc = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const stripTags = (s) => s.replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim();
// 아이콘(파비콘·홈 화면 바로가기)은 src/icons/의 PNG를 data URI로 내장한다. 외부 링크 없이 단일 파일을 유지하기 위함.
const iconUri = (f) => 'data:image/png;base64,' + fs.readFileSync(P('src', 'icons', f)).toString('base64');
const iconLinks = () => [
  `<link rel="icon" type="image/png" sizes="32x32" href="${iconUri('icon-32.png')}">`,
  `<link rel="icon" type="image/png" sizes="192x192" href="${iconUri('icon-192.png')}">`,
  `<link rel="apple-touch-icon" sizes="180x180" href="${iconUri('apple-touch-180.png')}">`,
].join('\n');
const fill = (tpl, map) => tpl.replace(/\{\{([A-Z_]+)\}\}/g, (m, k) => (k === 'ICONS' ? iconLinks() : k in map ? map[k] : m));
const fail = (msg) => { console.error('✖ ' + msg); process.exit(1); };
const kb = (n) => (n / 1024).toFixed(0) + 'KB';

function loadRequest(slug) {
  const f = P('requests', slug, 'request.json');
  if (!fs.existsSync(f)) fail(`요청 건을 찾을 수 없습니다: requests/${slug}/request.json`);
  const req = readJson(f);
  validateMaterials(slug, req);
  return req;
}

// 입력 자료 목록(materials) 검사 — 기획서를 무엇을 근거로 썼는지 요청 건마다 남긴다. (선택 항목이지만 있으면 형식을 지킨다)
const MATERIAL_KINDS = ['자료조사', '자료정리', '정책정리', '관리자UI', '기타'];
function validateMaterials(slug, req) {
  if (req.materials === undefined) return;
  if (!Array.isArray(req.materials)) fail(`requests/${slug}/request.json: materials는 배열이어야 합니다`);
  req.materials.forEach((m, i) => {
    const at = `requests/${slug}/request.json materials[${i}]`;
    if (!MATERIAL_KINDS.includes(m.kind)) fail(`${at}: kind는 ${MATERIAL_KINDS.join(' / ')} 중 하나여야 합니다 (현재: ${m.kind})`);
    if (!m.label) fail(`${at}: label이 없습니다`);
    if (!m.url && !m.path) fail(`${at}: url(공유 링크) 또는 path(로컬 경로) 중 하나는 필요합니다`);
  });
}

// 외부 리소스 참조 검사 — 단일 파일로 전달했을 때 깨지는 원인을 빌드 단계에서 차단
function assertSelfContained(html, label) {
  const bad = [];
  const rules = [
    [/<link\b[^>]*\bhref="(?!data:image\/png;base64,)/gi, '<link href> (data URI 아님)'],
    [/<script\b[^>]*\bsrc=/gi, '<script src>'],
    [/<(?:img|source|iframe|video|audio)\b[^>]*\bsrc="(?!data:)[^"]*"/gi, '<img/iframe src> (data URI 아님)'],
    [/@import\b/gi, '@import'],
    [/url\(\s*['"]?(?!data:)(?:https?:)?\/\//gi, 'url(http…)'],
  ];
  for (const [re, name] of rules) if (re.test(html)) bad.push(name);
  if (bad.length) fail(`${label}: 외부 참조가 남아 있습니다 → ${bad.join(', ')}`);
}

function inlineImages(content, dir) {
  return content.replace(/(<img\b[^>]*?\ssrc=")([^"]+)(")/gi, (m, a, src, c) => {
    if (/^(data:|https?:|\/\/)/i.test(src)) {
      if (!/^data:/i.test(src)) fail(`외부 이미지는 사용할 수 없습니다: ${src}`);
      return m;
    }
    const f = path.resolve(dir, src);
    if (!fs.existsSync(f)) fail(`이미지 파일이 없습니다: ${path.relative(ROOT, f)}`);
    const mime = MIME[path.extname(f).toLowerCase()];
    if (!mime) fail(`지원하지 않는 이미지 형식입니다: ${src}`);
    return `${a}data:${mime};base64,${fs.readFileSync(f).toString('base64')}${c}`;
  });
}

// h2/h3에 id를 보장하고 목차 생성
function buildToc(content) {
  const items = [];
  let n = 0;
  const out = content.replace(/<h([23])(\s[^>]*)?>([\s\S]*?)<\/h\1>/gi, (m, lv, attrs = '', inner) => {
    let id = (attrs.match(/\sid="([^"]+)"/) || [])[1];
    if (!id) { id = `sec-${++n}`; attrs = `${attrs} id="${id}"`; }
    items.push({ lv: Number(lv), id, label: stripTags(inner) });
    return `<h${lv}${attrs}>${inner}</h${lv}>`;
  });
  let html = '<ol>';
  let depth = 2;
  for (const it of items) {
    if (it.lv > depth) { html += '<ol>'; depth = it.lv; }
    else if (it.lv < depth) { html += '</ol></li>'; depth = it.lv; }
    else if (html !== '<ol>') html += '</li>';
    html += `<li><a href="#${it.id}">${esc(it.label)}</a>`;
  }
  if (depth === 3) html += '</li></ol>';
  html += items.length ? '</li></ol>' : '</ol>';
  return { content: out, toc: html };
}

// 개정이력 표 — request.json의 versions에서 자동 생성 (해당 버전까지만 표시 → 과거 공유본이 달라지지 않음)
function revisionsTable(versions, idx) {
  const rows = versions.slice(0, idx + 1).map((v) => `<tr>
  <td>${esc(v.version)}</td><td>${esc(v.date)}</td><td>${esc(v.reason || '-')}</td>
  <td>${esc(v.changes || v.summary || '-')}</td><td>${esc(v.author || '-')}</td><td>${esc(v.reviewer || '-')}</td></tr>`);
  return `<div class="table-wrap"><table>
<thead><tr><th>버전</th><th>변경일자</th><th>변경사유</th><th>변경내용</th><th>작성자</th><th>검토자</th></tr></thead>
<tbody>${rows.join('\n')}</tbody></table></div>`;
}

function renderDoc(slug, version, opts = {}) {
  const req = loadRequest(slug);
  const idx = (req.versions || []).findIndex((v) => v.version === version);
  if (idx < 0) fail(`request.json의 versions에 ${version}이(가) 없습니다.`);
  const ver = req.versions[idx];
  const dir = P('requests', slug, version);
  const sf = path.join(dir, 'spec.json');
  if (fs.existsSync(sf)) {
    const spec = readJson(sf);
    const { nav, body, script } = renderSpec(spec, { dir, fail, warn: (m) => console.warn('⚠ ' + m) });
    const html = fill(read(P('src', 'spec-frame.html')), { CSS: read(P('src', 'doc.css')), TITLE: esc(spec.title || req.title), VERSION: esc(spec.version || version), DATE: esc(spec.date || ver.date), NAV: nav, CONTENT: body, SCRIPT: script });
    assertSelfContained(html, `${slug} ${version}`);
    const size = Buffer.byteLength(html);
    if (size > MAX_BYTES) console.warn(`⚠ 파일 용량이 ${kb(size)}입니다. 이미지를 webp로 압축하세요. (권장 상한 ${kb(MAX_BYTES)})`);
    return { html: opts.linkCss ? linkCss(html) : html, size };
  }
  const cf = path.join(dir, 'content.html');
  if (!fs.existsSync(cf)) fail(`본문 파일이 없습니다: requests/${slug}/${version}/content.html`);

  let content = fill(read(cf), { REVISIONS: revisionsTable(req.versions, idx) });
  content = inlineImages(content, dir);
  const { content: withIds, toc } = buildToc(content);

  const html = fill(read(P('src', 'doc-frame.html')), {
    CSS: read(P('src', 'doc.css')),
    TITLE: esc(req.title),
    VERSION: esc(version),
    DATE: esc(ver.date),
    TOC: toc,
    CONTENT: withIds,
  });
  assertSelfContained(html, `${slug} ${version}`);
  const size = Buffer.byteLength(html);
  if (size > MAX_BYTES) console.warn(`⚠ 파일 용량이 ${kb(size)}입니다. 이미지를 webp로 압축하세요. (권장 상한 ${kb(MAX_BYTES)})`);
  return { html: opts.linkCss ? linkCss(html) : html, size };
}

// 기획서(requests/<slug>/<버전>/<slug>_<버전>.html): 내장 CSS 대신 레포의 src/doc.css를 링크 → CSS를 고치면 다시 빌드하지 않아도 모든 기획서에 반영된다.
// 공유용 단일 파일은 인덱스 [기획 추출]이 CSS를 다시 내장해 내려받는다.
function linkCss(html) {
  const block = `<style>\n${read(P('src', 'doc.css'))}\n</style>`;
  if (!html.includes(block)) fail('문서 틀에서 CSS 블록을 찾지 못했습니다 (src/*-frame.html의 <style>{{CSS}}</style> 형식 확인)');
  return html.replace(block, '<link rel="stylesheet" href="../../../src/doc.css">');
}

function write(out, html) {
  fs.mkdirSync(path.dirname(out), { recursive: true });
  fs.writeFileSync(out, html);
}

// 생성된 문서를 폭별로 실측해 넘침이 있으면 빌드 실패로 처리한다. (--no-check로 생략 가능)
function verify(out) {
  if (process.argv.includes('--no-check')) return;
  const r = checkDoc([out]);
  if (r.errors.length) { console.error('✖ 문서 레이아웃 넘침 발견\n' + r.errors.map((e) => '  ' + e).join('\n')); process.exit(1); }
  if (!r.skipped) console.log('✔ 문서 레이아웃 검사 통과');
}

function cmdDoc(slug, version) {
  // 넘침 검사는 CSS 내장본(draft/, git 제외)으로 실측하고, 통과하면 CSS 링크본을 requests/<slug>/<버전>/에 쓴다.
  const { html: full } = renderDoc(slug, version);
  const check = P('draft', slug, `${slug}_${version}.html`);
  write(check, full);
  verify(check);
  const { html, size } = renderDoc(slug, version, { linkCss: true });
  const out = P('requests', slug, version, `${slug}_${version}.html`);
  write(out, html);
  console.log(`✔ 기획서 생성: ${path.relative(ROOT, out)} (${kb(size)})`);
  console.log('  → node tools/build.mjs index 로 인덱스를 갱신하세요.');
}

function linkBtn(label, url, primary) {
  if (!url) return `<span class="btn disabled">${esc(label)} (미등록)</span>`;
  return `<a class="btn${primary ? ' primary' : ''}" href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(label)}</a>`;
}

// 정기배포 탭 데이터(releases/<id>/release.json) 검사·로드 — 최신 배포가 앞
function loadReleases(site) {
  const dir = P('releases');
  if (!fs.existsSync(dir)) return [];
  const stNames = (site.releaseStatuses || []).map((x) => x.name);
  const qaNames = (site.qaStates || []).map((x) => x.name);
  const isUrl = (u) => /^https?:\/\//.test(u || '');
  return fs.readdirSync(dir)
    .filter((s) => !s.startsWith('_') && fs.existsSync(P('releases', s, 'release.json')))
    .sort().reverse()
    .map((id) => {
      const rel = readJson(P('releases', id, 'release.json'));
      const at = `releases/${id}/release.json`;
      if (!rel.label) fail(`${at}: label이 없습니다`);
      if (!Array.isArray(rel.items)) fail(`${at}: items는 배열이어야 합니다`);
      const seen = new Set();
      rel.items.forEach((it, i) => {
        const w = `${at} items[${i}]`;
        if (!it.issue) fail(`${w}: issue(이슈 번호)가 없습니다`);
        if (seen.has(it.issue)) fail(`${w}: 이슈 번호가 중복됩니다 (${it.issue})`);
        seen.add(it.issue);
        if (!it.title) fail(`${w}: title이 없습니다`);
        if (!stNames.includes(it.status)) fail(`${w}: status가 올바르지 않습니다: "${it.status ?? ''}" (허용: ${stNames.join(' / ')})`);
        if (it.flow && !isUrl(it.flow)) fail(`${w}: flow는 http(s) 링크여야 합니다`);
        const qa = it.qa || { state: '불가', links: [] };
        if (!qaNames.includes(qa.state)) fail(`${w}: qa.state가 올바르지 않습니다: "${qa.state ?? ''}" (허용: ${qaNames.join(' / ')})`);
        const groups = { plans: it.plans, 'qa.links': qa.links, related: it.related, notes: it.notes };
        for (const [g, arr] of Object.entries(groups)) {
          if (arr === undefined) continue;
          if (!Array.isArray(arr)) fail(`${w}: ${g}는 배열이어야 합니다`);
          arr.forEach((l, j) => { if (!l.label || !isUrl(l.url)) fail(`${w} ${g}[${j}]: label과 http(s) url이 필요합니다`); });
        }
      });
      return { ...rel, id };
    });
}

function cmdIndex() {
  const site = readJson(P('site.json'));
  const common = `<div class="links">${(site.commonLinks || []).filter((l) => l.url).map((l) => linkBtn(l.label, l.url)).join('\n')}</div>`;
  const tones = Object.fromEntries((site.projectTags || []).map((t) => [t.name, t.tone || 'neutral']));
  const statusDefs = site.statuses || [];
  const statusNames = statusDefs.map((x) => x.name);
  const statusTones = Object.fromEntries(statusDefs.map((x) => [x.name, x.tone || 'neutral']));
  const statusTag = (name) => `<span class="tag tone-${esc(statusTones[name] || 'neutral')}">${esc(name)}</span>`;
  const projectTag = (name) => name ? `<span class="tag tone-${esc(tones[name] || 'neutral')}">${esc(name)}</span>` : '<span class="mute">-</span>';

  const reqDir = P('requests');
  const slugs = fs.existsSync(reqDir)
    ? fs.readdirSync(reqDir).filter((s) => !s.startsWith('_') && fs.existsSync(P('requests', s, 'request.json')))
    : [];
  const reqs = slugs.map((slug) => ({ slug, ...loadRequest(slug) }))
    .sort((a, b) => String(b.requestedAt).localeCompare(String(a.requestedAt)) || (b.no ?? 0) - (a.no ?? 0)); // 신규 요청이 위: 요청일 내림차순, 같은 날이면 번호(no)가 큰 순

  const dayLabel = (d) => { const m = String(d || '').match(/^(\d{4})\.(\d{2})\.(\d{2})$/); if (!m) return d || '-'; return `${d} (${'일월화수목금토'[new Date(+m[1], +m[2] - 1, +m[3]).getDay()]})`; }; // 요청일 옆 요일
  const aLink = (l) => `<a href="${esc(l.url)}" target="_blank" rel="noopener noreferrer">${esc(l.label)}</a>`;
  const linkify = (t) => esc(t).replace(/(https?:\/\/[^\s<]+)/g, '<a href="$1" target="_blank" rel="noopener noreferrer">$1</a>');
  const contentCell = (text) => {
    const lines = String(text || '').split('\n').map((x) => x.trim()).filter((x) => x && x !== '===');
    if (!lines.length) return '<span class="mute">-</span>';
    const head = lines.join(' / '); // 한 줄 표시는 CSS(말줄임)가 처리
    return `<details class="cell-content"><summary><span class="ell">${esc(head)}</span></summary><div>${linkify(String(text).trim())}</div></details>`;
  };

  for (const r of reqs) {
    if (!statusNames.includes(r.status)) fail(`requests/${r.slug}/request.json의 status가 올바르지 않습니다: "${r.status ?? ''}" (허용: ${statusNames.join(' / ')})`);
  }

  const rows = reqs.map((r) => {
    const vs = [...(r.versions || [])].reverse(); // 최신이 위
    // 기획서 열: 버전 버튼(새 탭) — requests/<slug>/<버전>/ 기획서, 없으면 versions[].url(외부 문서)
    const verFile = (v) => { const f = `requests/${r.slug}/${v.version}/${r.slug}_${v.version}.html`; return fs.existsSync(P(f)) ? f : ''; };
    const chip = (v, i) => {
      const f = verFile(v);
      const hasHtml = !!f;
      const cls = `btn${i === 0 ? ' primary' : ''}`;
      const tip = esc([v.date, v.summary].filter(Boolean).join(' · '));
      if (hasHtml) return `<a class="${cls}" href="${esc(f)}" target="_blank" rel="noopener noreferrer" title="${tip}">${esc(v.version)}</a>`;
      if (v.url) return `<a class="${cls}" href="${esc(v.url)}" target="_blank" rel="noopener noreferrer" title="${tip}">${esc(v.version)}</a>`;
      return `<span class="btn disabled" title="${tip}">${esc(v.version)}</span>`;
    };
    // 추출 후보(최신 버전부터): 기획서 HTML이 있으면 CSS를 내장해 내려받고, 없으면 외부 문서 링크로만 연다.
    const cands = vs.map((v) => {
      const f = verFile(v);
      if (f) return { label: v.version, href: f, dl: true };
      if (v.url) return { label: v.version, href: v.url, dl: false };
      return { label: v.version, href: '', dl: false };
    });
    const def = cands.find((c) => c.dl);
    const dlAttr = (c) => `href="${esc(c.href)}" download="${esc(path.basename(c.href))}"${c.href.startsWith('requests/') ? ' data-extract' : ''}`;
    const extractBtn = def
      ? `<a class="btn" ${dlAttr(def)} title="${esc(def.label)} 기획서를 HTML 파일로 내려받습니다 (스타일·이미지 내장)">기획 추출</a>`
      : '<span class="btn disabled" title="내려받을 HTML 기획서가 없습니다">기획 추출</span>';
    const others = cands.filter((c) => c !== def);
    const moreItems = others.map((c) => c.dl
      ? `<li><a ${dlAttr(c)}>${esc(c.label)}</a></li>`
      : c.href ? `<li><a href="${esc(c.href)}" target="_blank" rel="noopener noreferrer">${esc(c.label)}</a></li>` : `<li><span class="mute">${esc(c.label)} · 파일 없음</span></li>`).join('');
    const more = others.length ? `<details class="more"><summary class="btn">과거 버전</summary><ul class="more-list">${moreItems}</ul></details>` : '';
    const parts = [];
    const btns = vs.map(chip).join('');
    if (btns) parts.push(`<div class="vbtns">${btns}</div>`);
    if (!btns) parts.push('<span class="mute">작성 전</span>');
    const planCell = parts.join('');

    // group이 있는 참고자료는 유형별 토글로 묶고, group이 없으면 그대로 나열한다
    const ul = (arr) => `<ul class="reflist">${arr.map((x) => `<li>${x}</li>`).join('')}</ul>`;
    const groups = new Map();
    const flat = [];
    if (r.qa) flat.push(aLink({ label: 'QA', url: r.qa }));
    for (const l of r.references || []) {
      if (!l.group) { flat.push(aLink(l)); continue; }
      if (!groups.has(l.group)) groups.set(l.group, []);
      groups.get(l.group).push(aLink(l));
    }
    const refList = [flat.length ? ul(flat) : '',
      ...[...groups].map(([g, arr]) => `<details class="refgroup"><summary>${esc(g)} <span class="count">${arr.length}</span></summary>${ul(arr)}</details>`)].filter(Boolean).join('');
    const noteCell = [r.note ? `<div>${esc(r.note)}</div>` : '', refList].filter(Boolean).join('');

    const q = esc([r.title, r.content, r.issue, r.requestedAt, r.project].join(' ')).toLowerCase();
    return `<tr data-status="${esc(r.status)}" data-project="${esc(r.project || '')}" data-q="${q}">
  <td class="nowrap">${esc(dayLabel(r.requestedAt))}</td>
  <td class="nowrap">${esc(r.issue || '-')}</td>
  <td>${projectTag(r.project)}</td>
  <td>${statusTag(r.status)}</td>
  <td><strong>${esc(r.title)}</strong></td>
  <td class="col-content">${contentCell(r.content)}</td>
  <td class="nowrap">${r.flow ? aLink({ label: '플로우', url: r.flow }) : '<span class="mute">-</span>'}</td>
  <td>${planCell}</td>
  <td>${noteCell || '<span class="mute">-</span>'}</td>
  <td><div class="vbtns vbtns-extract">${extractBtn}${more}</div></td></tr>`;
  });
  const table = `<div class="table-wrap"><table class="index-table">
<colgroup><col class="w-sm"><col class="w-xs"><col class="w-md"><col class="w-xs"><col class="w-md"><col class="w-fluid"><col class="w-xs"><col class="w-md"><col class="w-lg"><col class="w-md"></colgroup>
<thead><tr><th>요청일</th><th>이슈 번호</th><th>프로젝트</th><th>진행상태</th><th>제목</th><th>내용</th><th>플로우</th><th>기획서</th><th>비고</th><th>기획 추출</th></tr></thead>
<tbody>${rows.join('\n') || '<tr><td colspan="10" class="mute">등록된 요청 건이 없습니다.</td></tr>'}<tr class="empty-row" hidden><td colspan="10" class="mute">조건에 맞는 요청이 없습니다.</td></tr></tbody></table></div>`;

  // 필터: 진행상태·프로젝트(선택형) + 키워드 검색(제목·내용·이슈 번호·요청일)
  const chips = (group, names) => `<div class="chips"><button type="button" class="fchip active" data-group="${group}" data-value="" aria-pressed="true">전체</button>`
    + names.map((n) => `<button type="button" class="fchip" data-group="${group}" data-value="${esc(n)}" aria-pressed="false">${esc(n)}</button>`).join('') + '</div>';
  const filters = `<div class="filters">
  <div class="filter-row"><span class="filter-label">진행상태</span>${chips('status', statusNames)}</div>
  <div class="filter-row"><span class="filter-label">프로젝트</span>${chips('project', (site.projectTags || []).map((t) => t.name))}</div>
  <div class="filter-row"><span class="filter-label">검색</span><div class="chips search-wrap"><input class="search" type="search" placeholder="제목·내용·이슈 번호 검색" autocomplete="off"><span class="mute result-count"></span></div></div>
</div>`;

  // ── 정기배포 탭: 시트 한 행 구조에 맞춰 옆으로 늘어놓지 않고, 관련 이슈·기획서·비고는 한 칸 안에 세로 목록으로 쌓는다.
  const relStatuses = site.releaseStatuses || [];
  const relTones = Object.fromEntries(relStatuses.map((x) => [x.name, x.tone || 'neutral']));
  const qaDefs = site.qaStates || [];
  const qaTones = Object.fromEntries(qaDefs.map((x) => [x.name, x.tone || 'neutral']));
  const qaHints = Object.fromEntries(qaDefs.map((x) => [x.name, x.hint || '']));
  const mkTag = (name, tonesMap) => `<span class="tag tone-${esc(tonesMap[name] || 'neutral')}">${esc(name)}</span>`;
  const linkList = (arr) => (arr && arr.length ? `<ul class="reflist">${arr.map((l) => `<li>${aLink(l)}</li>`).join('')}</ul>` : '');
  const dash = '<span class="mute">-</span>';
  // 관련 이슈: 제목 링크 + 상세 내용(펼침). 상세 첫 줄이 제목과 같으면 중복이라 본문에서 뺀다.
  const relatedList = (arr) => (arr && arr.length ? `<ul class="reflist split">${arr.map((l) => {
    const body = String(l.detail || '').trim().split('\n');
    if (body.length && body[0].trim() === String(l.label).trim()) body.shift();
    const rest = body.join('\n').trim();
    return `<li>${aLink(l)}${rest ? contentCell(rest) : ''}</li>`;
  }).join('')}</ul>` : '');

  function releasePanel(rel) {
    const items = [...rel.items].sort((x, y) => (x.no ?? 0) - (y.no ?? 0));
    const rrows = items.map((it) => {
      const qa = it.qa || { state: '불가', links: [] };
      let siteBtn = '';
      if (it.slug && fs.existsSync(P('requests', it.slug, 'request.json'))) {
        const v = [...(readJson(P('requests', it.slug, 'request.json')).versions || [])].pop();
        const f = v ? `requests/${it.slug}/${v.version}/${it.slug}_${v.version}.html` : '';
        if (f && fs.existsSync(P(f))) siteBtn = `<div class="vbtns"><a class="btn primary" href="${esc(f)}" target="_blank" rel="noopener noreferrer">${esc(v.version)}</a></div>`;
      }
      const htmlBtns = (it.plans || []).filter((l) => l.html).map((l) => `<a class="btn primary" href="${esc(l.url)}" target="_blank" rel="noopener noreferrer" title="${esc(l.label)}">기획서 HTML</a>`).join('');
      const plan = (siteBtn + (htmlBtns ? `<div class="vbtns">${htmlBtns}</div>` : '') + linkList((it.plans || []).filter((l) => !l.html))) || dash;
      const qaCell = qa.state === '불가'
        ? `<span class="mute" title="${esc(qaHints['불가'])}">-</span>`
        : mkTag(qa.state, qaTones) + linkList(qa.links);
      const q = esc([it.issue, it.title, it.content, ...(it.related || []).map((r) => `${r.label} ${r.detail || ''}`)].join(' ')).toLowerCase();
      return `<tr data-status="${esc(it.status)}" data-q="${q}">
  <td class="nowrap">#${esc(it.issue)}</td>
  <td>${mkTag(it.status, relTones)}</td>
  <td><strong>${esc(it.title)}</strong></td>
  <td class="col-content">${contentCell(it.content)}</td>
  <td class="nowrap">${it.flow ? aLink({ label: '플로우', url: it.flow }) : dash}</td>
  <td>${plan}</td>
  <td>${qaCell}</td>
  <td>${relatedList(it.related) || dash}</td>
  <td>${linkList(it.notes) || dash}</td></tr>`;
    });
    const rfilters = `<div class="filters">
  <div class="filter-row"><span class="filter-label">진행상태</span>${chips('status', relStatuses.map((x) => x.name))}</div>
  <div class="filter-row"><span class="filter-label">검색</span><div class="chips search-wrap"><input class="search" type="search" placeholder="제목·내용·이슈 번호 검색" autocomplete="off"><span class="mute result-count"></span></div></div>
</div>`;
    const rtable = `<div class="table-wrap"><table class="index-table release-table">
<colgroup><col class="w-xs"><col class="w-xs"><col class="w-md"><col class="w-fluid"><col class="w-xs"><col class="w-md"><col class="w-md"><col class="w-fluid"><col class="w-lg"></colgroup>
<thead><tr><th>이슈 번호</th><th>진행상태</th><th>제목</th><th>내용</th><th>플로우</th><th>기획서</th><th>QA</th><th>관련 이슈</th><th>비고</th></tr></thead>
<tbody>${rrows.join('\n') || '<tr><td colspan="9" class="mute">등록된 배포 건이 없습니다.</td></tr>'}<tr class="empty-row" hidden><td colspan="9" class="mute">조건에 맞는 건이 없습니다.</td></tr></tbody></table></div>`;
    return rfilters + rtable;
  }

  const releases = loadReleases(site);
  const tabDefs = [{ id: 'all', label: '기획요청', n: reqs.length, body: filters + table }]
    .concat(releases.map((r) => ({ id: `release-${r.id}`, label: r.label, n: r.items.length, body: releasePanel(r) })));
  const tabbar = `<div class="rel-tabs" role="tablist">${tabDefs.map((t, i) => `<button type="button" class="rel-tab${i === 0 ? ' active' : ''}" role="tab" id="tab-${esc(t.id)}" data-target="${esc(t.id)}" aria-controls="panel-${esc(t.id)}" aria-selected="${i === 0}">${esc(t.label)}<span class="count">${t.n}</span></button>`).join('')}</div>`;
  const panels = tabDefs.map((t, i) => `<section class="rel-panel" id="panel-${esc(t.id)}" data-panel="${esc(t.id)}" role="tabpanel" aria-labelledby="tab-${esc(t.id)}"${i === 0 ? '' : ' hidden'}>${t.body}</section>`).join('\n');

  const html = fill(read(P('src', 'index-frame.html')), {
    CSS: read(P('src', 'doc.css')),
    UPDATED: new Date().toISOString().slice(0, 10),
    COMMON: common,
    TABBAR: tabbar,
    PANELS: panels,
  });
  assertSelfContained(html, 'index');
  fs.writeFileSync(P('index.html'), html);
  console.log(`✔ 인덱스 생성: index.html (요청 건 ${reqs.length}개, 정기배포 탭 ${releases.length}개)`);
  const layout = checkLayout();
  if (layout.errors.length) { console.error('✖ 레이아웃 넘침 발견 (열 너비 토큰·패딩을 조정하세요)\n' + layout.errors.map((e) => '  ' + e).join('\n')); process.exit(1); }
  if (!layout.skipped) console.log('✔ 레이아웃 검사 통과');
}

const cssErrors = lintCss(fs.readFileSync(P('src', 'doc.css'), 'utf8'));
if (cssErrors.length) { console.error('✖ CSS 단일 규격 위반 (src/doc.css)\n' + cssErrors.map((e) => '  ' + e).join('\n')); process.exit(1); }

const [cmd, a, b, ...rest] = process.argv.slice(2);
const force = [a, b, ...rest].includes('--force');
if (cmd === 'doc' && a && b) cmdDoc(a, b);
else if (cmd === 'index') cmdIndex();
else {
  console.log(`사용법:
  node tools/build.mjs doc <slug> <버전>       기획서 생성 (requests/<slug>/<버전>/, 덮어씀)
  node tools/build.mjs index                   인덱스(index.html) 갱신`);
  process.exit(cmd ? 1 : 0);
}
