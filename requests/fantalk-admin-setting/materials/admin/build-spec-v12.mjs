// v1.2 spec.json 생성: v1.1-1 spec.json 을 기반으로 처리 방식 3단계 · 요청 상태 3종 · 업무 묶음 · 팬톡 관리자 화면을 반영한다 (v1.1 · v1.1-1 산출물은 수정하지 않음).
// 실행: (cwd = materials/admin) python3 build-real-v12.py && python3 build-real-v12-req.py && python3 build-fantalk-v12.py && node build-spec-v12.mjs
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
const ROOT = path.resolve('../../../..');
const REQ = path.resolve('../..');
const V = path.join(REQ, 'v1.2');
const V11_1 = path.join(REQ, 'v1.1-1');
const MAT = 'requests/fantalk-admin-setting/materials/admin';
fs.mkdirSync(path.join(V, 'screens'), { recursive: true }); fs.mkdirSync(path.join(V, 'policy'), { recursive: true });
const sh = (c, a, env = {}) => spawnSync(c, a, { encoding: 'utf8', cwd: ROOT, maxBuffer: 1 << 26, env: { ...process.env, ...env } });
const parse = (r, what) => { const m = /(\[\{.*\}\])\s*$/s.exec(r.stdout || ''); if (!m) throw new Error(what + ' ' + (r.stdout || '') + (r.stderr || '')); return JSON.parse(m[1]); };

// 화면 소스 종류: admin = 블로그페이 관리자 저장본 가공(real/, 폭 1920, 푸터까지) / ft = 팬톡 화면 가공(fantalk-src/, 폭 W)
const srcOf = (name) => `${MAT}/${name.startsWith('t12-') ? 'agent-real' : name.startsWith('ft-') ? 'fantalk-src' : 'real'}/${name}.html`;
const _h = {};
const pageH = (name, W, sel, pad) => _h[name + W] ??= (() => {
  const m = parse(sh('node', ['tools/capture/measure.mjs', srcOf(name), JSON.stringify({ 1: [sel] }), '', '4000'], { CAP_W: String(W) }), 'pageH ' + name)[0];
  return Math.ceil((m.y + m.h) / 100 * 4000) + pad;
})();
// 높이: 관리자 화면은 푸터 하단, 팬톡 화면은 지정한 요소 하단 + 여백
const hOf = (name, o) => o.H ?? (name.startsWith('t12-') ? pageH(name, o.W, '#mockRoot .pn', 24) : name.startsWith('ft-') ? pageH(name, o.W, o.hSel || 'details', o.pad ?? 60) : pageH(name, 1920, '#footerArea', 0));
const shot = (name, o) => {
  const h = hOf(name, o); const out = `/tmp/v12-${name}.png`; fs.rmSync(out, { force: true });
  const r = sh('node', ['tools/capture/shot.mjs', srcOf(name), out, 'pc', String(h)], { CAP_W: String(o.W), ...(/consent|approve|terms/.test(name) ? { SHOW_SCROLLBARS: '1' } : {}) });
  if (!fs.existsSync(out)) throw new Error('shot ' + name + r.stderr);
  sh('python3', ['-c', `from PIL import Image;Image.open('${out}').convert('RGB').save('${V}/screens/${name}.webp','WEBP',quality=${o.q || 72},method=6)`]);
};
const measure = (name, map, o) => parse(sh('node', ['tools/capture/measure.mjs', srcOf(name), JSON.stringify(map), '', String(hOf(name, o))], { CAP_W: String(o.W) }), 'measure ' + name);

const T = (n, rest) => ({ n, ...rest });
const copy = (t) => ({ t: '문구', copy: t });
const go = (t, g) => ({ t, go: g });
const ADM = { W: 1920 }, POP = { W: 1568, q: 82, hSel: '#foot', pad: 60 };
// items: [{sel, title, lines, opens?, cases?, showCase?}] → 마커 번호는 순서대로
const mk = (id, label, name, o, items, extra = {}) => {
  shot(name, o);
  const sel = {}; items.forEach((it, i) => { sel[i + 1] = [it.sel]; });
  const marks = measure(name, sel, o).map(m => (items[m.n - 1].opens ? { ...m, opens: items[m.n - 1].opens } : m));
  const caseOf = (it, i) => it.cases ? { cases: it.cases.map((c) => {
    if (c.name) { const oo = { ...o, ...(c.o || {}) }; shot(c.name, oo); return { label: c.label, image: `screens/${c.name}.webp`, marks: measure(c.name, c.map || { [i + 1]: [c.sel || it.sel] }, oo) }; }
    return c.sel ? { label: c.label, marks: measure(name, { [i + 1]: [c.sel] }, o) } : { label: c.label }; }) } : {};
  const annotations = items.map((it, i) => T(i + 1, { title: it.title, lines: it.lines, ...(it.opens ? { opens: it.opens } : {}), ...(it.showCase ? { showCase: it.showCase } : {}), ...caseOf(it, i) }));
  return { id, label, image: `screens/${name}.webp`, marks, annotations, ...extra };
};

// ───────── 블로그페이 관리자 : 연동 설정 ─────────
const LK = 'c-link-';
const linkItems = (st) => {
  const linked = st === 'on' || st === 'off';
  return [
  { sel: '#btnDash', title: '버튼 - 팬톡 대시보드', lines: ['클릭 시 팬톡의 해야 할 일 페이지를 새 탭으로 노출 (연결 전에는 비활성)', '팬톡에만 접수된 요청 · 완료 처리 · 이력은 팬톡에서 확인', go('새 탭 → ', { sheet: 'ft-todo', state: 'default', label: '해야 할 일' })] },
  { sel: '#uState', title: '사용여부 - 사용 전 / 준비 중 / 사용 중 / 꺼짐', lines: [{ t: '4가지 상태로 노출', sub: ['{{사용 전}} : 동의 전, 또는 연결을 해제한 상태', '{{준비 중}} : 동의를 마쳤고 팬톡에서 [적용하기]를 누르기 전', '{{사용 중}} : 팬톡 AI가 쇼핑몰 문의에 응대하는 상태', '{{꺼짐}} : 블로그페이 또는 팬톡에서 끈 상태. 연결과 설정은 유지'] }, '어느 상태에서든 해제하면 {{사용 전}}으로 돌아가며, 해제 후에는 안내 한 줄을 함께 노출'],
    ...(st === 'before' ? { cases: [{ label: '처음' }, { label: '해제 후', name: LK + 'revoked', sel: '*#uState, #uNote' }] } : {}) },
  { sel: linked ? '#btnUnlink' : '#btnLink', title: '버튼 - 연동하기 / 연동해제', lines: linked ? ['클릭 시 연동해제 확인 알림 노출', go('알림 → ', { sheet: 'link-main', state: 'revoke', label: '연동해제 알림' })] : ['클릭 시 연동 약관 동의 팝업 노출', go('팝업 → ', { sheet: 'link-main', state: 'consent', label: '팬톡 AI 연동 동의' })] },
  { sel: linked ? '*#cState, #cRec, #btnTerms' : '#cState', title: '연동약관 - 미동의 / 동의완료', lines: linked || st === 'prep' ? ['약관 버전·시각 노출', '[약관 보기] 클릭 시 약관 팝업 노출', go('팝업 → ', { sheet: 'link-main', state: 'terms', label: '약관 보기' })] : ['약관 버전·시각 노출'] },
  { sel: '#btnAgent', title: '버튼 - 설정 변경', lines: ['클릭 시 팬톡 AI 업무 설정 화면을 새 탭으로 노출 (연결 전에는 비활성)', go('새 탭 → ', { sheet: 'ag-chg', state: 'change', label: 'AI 업무 설정' })] },
  { sel: '#cAllow', title: 'AI 업무 설정', lines: ['팬톡에 저장된 AI 업무 설정을 읽기 전용으로 노출', 'AI 업무 9개마다 처리 방식을 노출', '처리 방식은 {{사용 안함}} · {{요청 접수만}} · {{자동 처리}} 3가지', '자동 처리 한도는 상점 전체에 같은 금액을 노출 (연결 전에는 {{미설정}})', '한도를 넘는 요청은 요청 접수로 처리'] },
  { sel: '#cHist', title: '연동 변경 이력', lines: ['연동·연동해제 이력 기록'] },
  ...(st === 'on' ? [{ sel: '#btnOff', title: '버튼 - 팬톡AI 끄기', lines: ['클릭 시 {{꺼짐}}으로 전환하고 팬톡에 알림', '꺼도 연결과 AI 업무 설정은 유지'] }] : []),
  ...(st === 'off' ? [{ sel: '#btnOn', title: '버튼 - 팬톡AI 켜기', lines: ['클릭 시 동의·연결을 다시 하지 않고 {{사용 중}}으로 전환하고 팬톡에 알림'] }] : []),
  ];
};
const linkQ = [
  { k: '연동 상태 동기화', v: '블로그페이와 팬톡이 같은 연동 상태를 쓰도록 **끈 것 · 켠 것 · 해제를 서로 알리는 방법(알림 / 조회)** 확인 필요. 끄기 · 켜기 버튼 문구와 {{준비 중}}에서 버튼을 눌렀을 때의 동작도 확인 필요' },
  { k: '꺼짐 중 이미 접수된 요청', v: '꺼짐으로 바꾸기 전에 접수된 요청을 꺼짐 중에도 팬톡 해야 할 일에서 처리할 수 있는지 확인 필요' },
  { k: '팬톡 대시보드 이동 대상', v: '[팬톡 대시보드]가 여는 **해야 할 일 페이지 주소**는 팬톡이 추후 안내하기로 함. 대시보드 홈이 아닌 해야 할 일로 바로 이동하는 것이 맞는지, 버튼 문구를 바꿀지 확인 필요' },
  { k: '챗봇 버튼 노출 방식', v: '{{사용 중}}인 쇼핑몰의 우측 하단에 블로그페이가 챗봇 버튼을 자동으로 띄우는 방식의 **개발 가능 여부와 적용 시점** 확인 필요' },
  { k: '연동 해제 후 미처리 요청', v: '연동 해제 후 팬톡 해야 할 일에 남은 **미처리 요청을 확인 · 처리할 수 있는지**와 블로그페이 이력 조회 범위 확인 필요' },
  { k: '3차 API 오픈 일정', v: '3차 API가 열리는 시점에 따라 **AI 업무별 처리 방식이 실제로 동작하는 시점**이 달라지므로 일정 확인 필요' },
  { k: '팬톡 화면 여는 방식', v: '팬톡 화면은 **새 탭**으로 여는 안으로 작성함. 아이프레임 등 다른 방식 적용 여부 확인 필요' },
];
const linkStates = [
  mk('default', '사용 전', LK + 'before', ADM, linkItems('before')),
  mk('prep', '준비 중', LK + 'prep', ADM, linkItems('prep')),
  mk('done', '사용 중', LK + 'done', ADM, linkItems('on')),
  mk('off', '꺼짐', LK + 'off', ADM, linkItems('off')),
  mk('consent', '팬톡 AI 연동 동의', LK + 'consent', ADM, [
    { sel: '#tbox', title: '약관 본문', lines: [] },
    { sel: '#ckGroup', title: '체크박스 - 동의', lines: ['전체 동의', '팬톡 AI 연동 이용약관 동의', '구매자 개인정보의 처리 위탁 동의', '구매자 개인정보의 국외 이전 동의'], cases: [{ label: '미체크' }, { label: '전체 체크', name: LK + 'consent-on', map: { 2: ['#ckGroup', '#mOkBtn'] }, sel: '#ckGroup' }] },
    { sel: '#mCancelBtn', title: '버튼 - 취소', lines: [] },
    { sel: '#mOkBtn', title: '버튼 - 동의하고 연동하기', lines: ['클릭 시 팝업 닫고 팬톡 연동 새 탭 노출 (미동의시 비활성)', go('새 탭 → ', { sheet: 'ag-ws', state: 'default', label: '워크스페이스 선택' })] },
    { sel: '#mClose', title: '버튼 - 닫기', lines: [] },
  ]),
  mk('approve', '팬톡에서 연결 시', LK + 'approve', ADM, [
    { sel: '#apvNote', title: '안내 문구', lines: ['팬톡 설정 > 워크스페이스 > 연동에서 [연결하기]를 눌러 들어온 경우에 노출', '팬톡 화면에서 새 탭으로 열림'] },
    { sel: '#ckGroup', title: '체크박스 - 동의', lines: ['동의 팝업과 같은 구성'] },
    { sel: '#mCancelBtn', title: '버튼 - 취소', lines: ['클릭 시 창을 닫고 팬톡 연동 화면으로 돌아감'] },
    { sel: '#mOkBtn', title: '버튼 - 승인하고 연동하기', lines: ['클릭 시 동의를 저장하고 팬톡으로 돌아가 연동을 시작한 현재 워크스페이스에 연결 (미동의시 비활성)', '워크스페이스 선택은 건너뛰고 AI 업무 설정 화면으로 이동', go('이동 화면 → ', { sheet: 'ag-task', state: 'first', label: 'AI 업무 설정' })] },
  ]),
  mk('terms', '약관 보기', LK + 'terms', ADM, [{ sel: '#tbox', title: '약관 본문', lines: [] }, { sel: '#tCloseBtn', title: '버튼 - 닫기', lines: [] }]),
  mk('revoke', '연동해제 알림', LK + 'revoke', ADM, [
    { sel: '#nMsg', title: '알림 문구', lines: [copy('팬톡 AI 연동을 해제하시겠습니까?\nAI 상담 및 주문 처리가 중단되며 약관 동의도 철회됩니다.')] },
    { sel: '#mCancel', title: '버튼 - 취소', lines: [] },
    { sel: '#mOk', title: '버튼 - 확인', lines: ['클릭 시 연동을 해제하고 {{사용 전}} · {{미동의}}로 전환하며 안내 한 줄을 노출', '연동 변경 이력에 {{연동해제}} 기록', go('화면 → ', { sheet: 'link-main', state: 'default', n: 2, case: '2:1', label: '연동해제 후' })] },
  ], { group: '알림' }),
];
// 해당 상태 안의 알림은 '알림' 그룹으로
const linkSheet = { id: 'link-main', tab: '연동 설정', icon: 'link', title: '연동 설정', menuPath: '팬톡 AI > 연동 설정 · /controller/fantalk/integration', kind: 'new',
  intro: ['연동 · 약관 동의를 관리하고, 팬톡에서 정한 AI 업무 설정을 읽기 전용으로 확인하는 화면'], devices: { pc: { states: linkStates }, mobile: null }, annotations: [],
  blocks: { policyHtml: 'policy/link.html', flow: null, questions: linkQ } };

// ───────── 요청 관리 (조회 전용) ─────────
const L = 'd-req-';
const stc = (id) => `#${id} td:nth-child(7)`, who = (id) => `#${id} td:nth-child(8)`;
const listQ = [
  { k: '노출 대상', v: '블로그페이 API를 호출해 남은 건(자동 처리 · 접수 전용 API)만 노출하고, 팬톡에만 접수된 «요청 접수만» 건은 노출하지 않음. **접수 전용 API 대상 업무와 자동 처리 실패 건 노출 범위** 개발 확인 필요' },
  { k: '이력번호(historyIdx)', v: '팬톡이 블로그페이 처리 API 응답으로 받는 이력번호를 팬톡 건과 이어 보는 값으로 사용함. **번호 형식과 팬톡 화면 노출 여부** 개발 · 팬톡 확인 필요' },
  { k: '접수 전용 API 범위', v: '블로그페이에 접수만 남기는 API는 현재 **교환/반품 신청 접수 · 주문 취소 접수(부분 취소)** 2개이며, 나머지 업무는 4차수 이후 협의 예정(팬톡 답변). 이 2개는 «자동 처리»일 때 접수를 남김' },
  { k: '자동 처리 실패 건', v: '자동 처리에 실패한 {{처리 불가}} 건을 팬톡이 **해야 할 일로 전환해 판매자에게 알리는지** 팬톡 · 개발 확인 필요' },
  { k: '요청상태 표시', v: '접수 완료 · 자동 처리 완료 · 처리 불가 3종으로 가정한 안. **블로그페이에 저장되는 상태값과 명칭** 개발 확인 필요' },
];
const listStates = [
  mk('default', '목록', L + 'list', ADM, [
    { sel: '#sumBar', title: '상태별 건수', lines: [{ t: '상태별 건수를 노출', sub: ['총 요청건수', '접수 완료', '자동 처리 완료', '처리 불가'] }, '건수 클릭 시 해당 상태의 요청만 목록에 노출하며 총 요청건수 클릭 시 전체 요청 노출'] },
    { sel: '#search', title: '검색 조건', lines: ['요청 기간(기본 최근 1개월), 요청 유형, 처리 방식, 상태, 주문번호 · 이력번호 · 상품명으로 조회', '[검색] 클릭 시 조건에 맞는 요청만 노출'] },
    { sel: '#btnExcel', title: '버튼 - 엑셀 다운로드', lines: ['클릭 시 목록을 엑셀 파일로 내려받음'] },
    { sel: '#selSort', title: '정렬', lines: [{ t: '선택한 기준으로 목록 순서 변경', sub: ['접수일시 최신순 · 접수일시 오래된순', '주문번호 최신순 · 주문번호 오래된순'] }, '기본은 {{접수일시 최신순}}'] },
    { sel: stc('r1'), title: '요청상태', lines: ['블로그페이 API 호출 결과를 태그로 노출하고 실패 시 태그 아래에 사유를 노출', '{{접수 완료}} : 접수 전용 API로 요청이 접수된 건', '{{자동 처리 완료}} : AI가 처리 API로 처리를 마친 건', '{{처리 불가}} : 자동 처리 중 주문 상태 확인에서 처리하지 못한 건'],
      cases: [{ label: '접수 완료' }, { label: '자동 처리 완료', sel: stc('r3') }, { label: '처리 불가 - 실행 실패', sel: stc('r7') }] },
    { sel: who('r1'), title: '처리 주체', lines: ['{{AI 자동}} : 팬톡 AI가 API를 호출한 건', '{{시스템}} : 자동 처리 중 주문 상태 확인에서 처리하지 못한 건'],
      cases: [{ label: 'AI 자동' }, { label: '시스템', sel: who('r7') }] },
    { sel: '#bDr1', title: '버튼 - 상세보기', lines: ['모든 건에 노출', '클릭 시 요청 상세 화면으로 이동', go('이동 화면 → ', { sheet: 'req-detail', state: 'default', label: '요청 상세' })] },
    { sel: '#r1 td:nth-child(3) a', title: '주문번호', lines: ['클릭 시 해당 주문의 주문 정보 화면으로 이동'] },
  ]),
];
const reqList = { id: 'req-list', tab: '요청 관리', icon: 'layout', title: '요청 관리', menuPath: '팬톡 AI > 요청 관리 · /controller/fantalk/actionRequests', kind: 'new',
  intro: ['팬톡 AI가 블로그페이 API를 호출해 남은 요청(자동 처리 · 접수 전용 API)을 조회하는 화면', '완료 처리는 팬톡에서 하며 이 화면에서는 상태를 바꾸지 않음'], devices: { pc: { states: listStates }, mobile: null }, annotations: [],
  blocks: { policyHtml: 'policy/req-list.html', flow: null, questions: listQ } };

// ───────── 처리 이력 ─────────
const HL = 'd-hist-';
const hc = (r, n) => `#${r} td:nth-child(${n})`;
const histStates = [
  mk('default', '목록', HL + 'list', ADM, [
    { sel: '#search', title: '검색 조건', lines: ['요청 기간(기본 최근 1개월), 처리 주체, 열람 여부, 주문번호 · 이력번호 · 변경 항목으로 조회', '[검색] 클릭 시 조건에 맞는 이력만 노출'],
      cases: [{ label: '전체' }, { label: '열람', name: HL + 'read', sel: '#search' }] },
    { sel: '#btnExcel', title: '버튼 - 엑셀 다운로드', lines: ['클릭 시 처리 이력을 엑셀 파일로 내려받음', '연락처 · 상세주소 · 환불 계좌번호는 가림 처리 상태로 저장'] },
    { sel: '#selSort', title: '정렬', lines: [{ t: '선택한 기준으로 목록 순서 변경', sub: ['처리일시 최신순 · 처리일시 오래된순', '주문번호 최신순 · 주문번호 오래된순'] }, '기본은 {{처리일시 최신순}}'] },
    { sel: hc('h1', 6), title: '요청상태', lines: ['{{접수 완료}} · {{자동 처리 완료}} · {{처리 불가}} 3가지', '{{처리 불가}}는 태그 아래에 사유를 노출'],
      cases: [{ label: '접수 완료' }, { label: '자동 처리 완료', sel: hc('h3', 6) }, { label: '처리 불가', sel: hc('h6', 6) }] },
    { sel: hc('h1', 8), title: '결과전송', lines: ['팬톡에 처리 결과와 이력번호를 보냈는지 노출'],
      cases: [{ label: '전송 완료' }, { label: '전송 대기', sel: hc('h6', 8) }] },
    { sel: hc('h3', 9), title: '개인정보 열람', lines: ['개인정보가 포함된 요청에 노출', '관리자가 요청 상세에서 [개인정보 보기]를 누른 건은 {{열람}}, 누르지 않은 건은 {{미열람}}으로 노출'],
      cases: [{ label: '미열람' }, { label: '열람', sel: hc('h4', 9) }] },
    { sel: '#tblList', title: '이력 목록', lines: ['블로그페이 API 호출 건별 처리 결과를 처리일시 최신순으로 노출'],
      cases: [{ label: '이력 있음' }, { label: '검색 결과 없음', name: HL + 'empty', sel: '#emptyMsg' }, { label: '이력 없음', name: HL + 'none', sel: '#emptyMsg' }] },
    { sel: '#bDh1', title: '버튼 - 상세보기', lines: ['클릭 시 요청 상세 화면으로 이동', go('이동 화면 → ', { sheet: 'req-detail', state: 'default', label: '요청 상세' })] },
  ]),
];
const reqHist = { id: 'req-hist', tab: '처리 이력', icon: 'doc-check', title: '처리 이력', menuPath: '팬톡 AI > 처리 이력 · /controller/fantalk/auditLogs', kind: 'new',
  intro: ['블로그페이 API 호출 건의 처리 결과와 개인정보 열람 이력을 확인하는 화면'], devices: { pc: { states: histStates }, mobile: null }, annotations: [],
  blocks: { policyHtml: 'policy/req-hist.html', flow: null, questions: [] } };

// ───────── 요청 상세 ─────────
const DL = 'd-det-';
const autoH = (name) => { const m = measure(name, { 1: ['#btnBack'] }, { ...ADM, H: 2400 })[0]; return Math.ceil((m.y + m.h) / 100 * 2400) + 70; };
const dO = (k) => ({ ...ADM, H: autoH(DL + k) });
const typeCases = [
  { label: '교환/반품 신청' },
  ...[['주문 정보 변경', 'done-info'], ['주문 전체취소', 'done-cancel'], ['주문 부분취소', 'recv-part'], ['주문 부분취소 철회', 'done-withdraw'],
    ['환불 계좌 입력', 'done-acct'], ['현금영수증 발급', 'done-rcpt'], ['현금영수증 취소', 'done-rcptc'], ['정기결제 구독 취소', 'done-sub']].map(([label, k]) => ({ label, name: DL + k, sel: '#cChg', o: dO(k) })),
];
const PIIB = { sel: '#btnPii', title: '버튼 - 개인정보 보기', lines: ['연락처 · 상세주소 · 환불 계좌번호 · 신분확인번호가 포함된 요청에만 노출', '클릭 시 가림 처리된 값을 원래 값으로 노출하고 버튼 문구가 {{개인정보 숨기기}}로 변경', '[개인정보 숨기기] 클릭 시 다시 가림 처리', '열람한 관리자 · 일시는 처리 이력에 기록'],
  cases: [{ label: '기본' }, { label: '열람 후', name: DL + 'done-info-open', sel: '#btnPii', o: dO('done-info-open') }] };
const TLN = { sel: '#cTl', title: '처리 이력', lines: ['요청 접수부터 자동 처리 · 결과 전송 · 개인정보 열람까지 처리자 · 처리일시 · 처리내용을 시간순으로 노출'] };
const BACK = { sel: '#btnBack', title: '버튼 - 목록', lines: ['클릭 시 진입한 목록(요청 관리 또는 처리 이력)으로 돌아감'] };
const WHO = { sel: '#who', title: '처리 주체', lines: ['{{AI 자동}} : 팬톡 AI가 API를 호출한 건', '{{시스템}} : 자동 처리 중 주문 상태 확인에서 처리하지 못한 건'] };
const detStates = [
  mk('default', '접수 완료', DL + 'recv-exch', dO('recv-exch'), [
    { sel: '#ordNo', title: '주문번호', lines: ['클릭 시 해당 주문의 주문 정보 화면으로 이동'] },
    { sel: '#stVal', title: '요청상태', lines: ['{{접수 완료}} · {{자동 처리 완료}} · {{처리 불가}} 중 API 호출 결과를 노출', '이 화면에서는 상태를 바꾸지 않음'] },
    WHO,
    { sel: '#cChg', title: '변경 내용', lines: ['요청 유형별로 항목 / 변경 전 / 변경 요청 내용을 노출'], cases: typeCases },
    PIIB, TLN, BACK,
  ]),
  mk('result', '처리 불가', DL + 'fail-ship', dO('fail-ship'), [
    { sel: '#stVal', title: '요청상태', lines: ['{{처리 불가}} : 자동 처리 중 주문 상태 확인에서 처리하지 못한 건'] },
    { sel: '#rsn', title: '처리사유', lines: ['{{처리 불가}} 건은 시스템이 판단한 사유를 노출', '그 외 상태는 -로 노출'] },
    { ...WHO, lines: ['{{시스템}} : 자동 처리 중 처리하지 못한 건'] },
    TLN, BACK,
  ]),
];
const reqDet = { id: 'req-detail', tab: '요청 상세', icon: 'layout-split', title: '요청 상세', menuPath: '팬톡 AI > 요청 관리 · 처리 이력 > 요청 상세 · /controller/fantalk/actionDetail/{이력번호}', kind: 'new',
  intro: ['요청 관리 · 처리 이력 목록에서 건을 눌러 열리는 조회 화면. 변경 내용 · 처리 이력을 확인함'], devices: { pc: { states: detStates }, mobile: null }, annotations: [],
  blocks: { policyHtml: '', flow: null, questions: [] } };

// ───────── 팬톡 연동 화면 (새 탭, 현행 팬톡 화면 기준) ─────────
// ───────── 팬톡 에이전트 팝업 ─────────
const HDR = '[data-testid="onboarding-header-journey"]';
const STEPS = (name) => ({ sel: HDR, title: '진행 단계', lines: [`워크스페이스 → 업무 설정 → 자료 준비 → 답변 테스트 4단계 중 현재 단계(${name})를 상단에 노출`] });
const TTL = (title, desc) => ({ sel: '*#ttl, #sub', title: '제목 · 안내 문구', lines: [copy(title + '\n' + desc)] });
const taskQ = [
  { k: 'AI 업무 구성', v: '**블로그페이 3차 API 1개 = 1줄, 9줄**로 구성하며 순서는 블로그페이 연동 설정의 AI 업무 설정과 같음. 팬톡 내부 묶음 이름은 사용하지 않음' },
  { k: '설정 저장값 · 전달 방식', v: '선택한 처리 방식·금액 한도·설정 버전을 **블로그페이에 전달하는 API 형식과 거절 코드**는 협의 중' },
  { k: '처리 동의 체크박스', v: '업무 설정 화면의 «(필수) 선택한 업무의 처리에 동의합니다» 체크를 **유지할지** 확인 필요. 팬톡 답변은 약관 일괄 동의로 처리 범위(consent.scope)를 따로 받지 않는다고 함' },
  { k: '전체취소 접수 철회 API', v: '무통장 · 입금완료 접수 건의 **전체 취소 접수 철회 API**를 팬톡이 요청함. 제공 전까지 팬톡은 입금 뒤 무통장 전체취소를 «요청 접수만»으로 받음. 블로그페이 개발 가능 여부 확인 필요' },
  { k: '주문 전체취소·부분취소 범위', v: '자동 처리는 **미입금 무통장 주문만 바로 취소**하고 나머지는 요청 접수로 받는 안이 있음. 화면 문구 반영 여부 확인 필요' },
];
const AGSTEP = STEPS('2 / 4 · 업무 설정');
const LEGI = () => ({ sel: '#legend', title: '처리 방식 안내', lines: ['처리 방식 3가지를 안내', '{{사용 안함}} : AI의 해당 업무 처리 제한', '{{요청 접수만}} : 요청 접수까지만 수행', '{{자동 처리}} : 조건이 맞으면 AI가 바로 처리'] });
const TBLI = () => ({ sel: '#groups', title: 'AI 업무 · 처리 방식 표', lines: ['AI 업무 9개마다 처리 방식 1개를 선택', '최초 연동 시 9개 업무 모두 {{요청 접수만}}으로 시작', '자동 처리를 선택하면 한도 입력이 필수'] });
const WARNI = () => ({ sel: '#warn', title: '자동 처리 주의 안내', lines: ['자동 처리를 선택한 업무가 1개 이상일 때만 노출', copy('자동 처리를 선택한 업무는 AI가 바로 처리합니다. 처리 범위와 한도를 다시 확인하세요.')] });
const LIMI = (n, ls) => ({ sel: '#limit', title: '자동 처리 한도', lines: ls });
const AGRI = () => ({ sel: '#agree', title: '체크박스 - 처리 동의', lines: ['{{사용 안함}}이 아닌 업무가 1개 이상이면 체크해야 저장·다음 진행 가능', '체크하지 않으면 저장·다음 버튼 비활성'] });
const taskStates = [
  mk('first', '최초 연동', 'ft-task-first', POP, [AGSTEP, { sel: '*#ttl, #sub', title: '제목 · 안내 문구', lines: [copy('AI 업무 설정\nAI에 맡길 업무와 업무별 처리 방식을 선택해 주세요.')] }, LEGI(), TBLI(),
    LIMI(5, ['자동 처리를 선택한 업무가 없으면 입력 불가']), AGRI(),
    { sel: '#btnNext', title: '버튼 - 다음', lines: ['클릭 시 설정을 저장하고 자료 준비 화면으로 이동', go('이동 화면 → ', { sheet: 'ag-prep', state: 'start', label: '자료 준비' })] }]),
  mk('set', '선택 입력', 'ft-task-set', POP, [AGSTEP, { sel: '*#ttl, #sub', title: '제목 · 안내 문구', lines: [copy('AI 업무 설정\nAI에 맡길 업무와 업무별 처리 방식을 선택해 주세요.')] }, LEGI(), TBLI(), WARNI(),
    LIMI(6, ['자동 처리를 하나라도 선택하면 필수 입력 (예 : 50,000원)', '상점 전체에 같은 금액을 적용하며, 한도를 넘는 요청은 요청 접수로 처리']), AGRI(),
    { sel: '#btnNext', title: '버튼 - 다음', lines: ['클릭 시 설정을 저장하고 자료 준비 화면으로 이동'] }]),
];
const chgStates = [
  mk('change', '설정 변경', 'ft-task-change', POP, [{ sel: '*#ttl, #sub', title: '제목 · 안내 문구', lines: ['블로그페이 [설정 변경] 또는 팬톡 [AI 업무 설정]으로 진입하며 이 화면만 노출 (진행 단계 없음)'] }, LEGI(), TBLI(), WARNI(),
    LIMI(5, ['저장된 한도를 노출, 자동 처리 업무가 없으면 입력 불가']), AGRI(),
    { sel: '#btnCancel', title: '버튼 - 취소', lines: ['클릭 시 변경 내용을 버리고 탭을 닫음'] },
    { sel: '#btnSave', title: '버튼 - 저장', lines: ['클릭 시 변경 내용을 저장하고 블로그페이 연동 설정의 AI 업무 설정에 반영', '다른 곳에서 설정이 먼저 바뀌었으면 알림 노출', go('알림 → ', { sheet: 'ag-chg', state: 'conflict', label: '설정이 먼저 바뀐 경우' })] }]),
  mk('conflict', '설정 충돌 알림', 'ft-task-conflict', POP, [
    { sel: '#cfMsg', title: '알림 문구', lines: [copy('설정 변경 안내\n최신 설정이 반영되어 입력하신 내용은 저장되지 않았습니다.\n변경된 설정을 확인한 후 다시 저장해 주세요.')] },
    { sel: '#cfOk', title: '버튼 - 확인', lines: ['클릭 시 알림이 닫히고 최신 설정으로 화면을 갱신 (입력하던 변경은 버림)'] }], { group: '알림' }),
];
const agChg = { id: 'ag-chg', tab: '설정 변경', icon: 'layout', title: 'AI 업무 설정 변경', menuPath: '팬톡 에이전트 > AI 업무 설정 (연동 완료 후)', kind: 'new',
  intro: ['연동 완료 후 AI 업무별 처리 방식과 자동 처리 한도를 바꾸는 화면', '블로그페이 [설정 변경]과 팬톡 관리자 [AI 업무 설정]에서 같은 화면을 새 탭으로 열며, 진행 단계 없이 저장만 함'],
  devices: { pc: { states: chgStates }, mobile: null }, annotations: [], blocks: { policyHtml: 'policy/agent-task-change.html', flow: null, questions: [taskQ[1]] } };
const agTask = { id: 'ag-task', tab: '업무 설정', icon: 'layout', title: 'AI 업무 설정', menuPath: '팬톡 에이전트 > AI 업무 설정', kind: 'new',
  intro: ['AI가 처리할 업무 9개의 처리 방식과 자동 처리 한도를 정하는 화면', '연동 완료 후 설정 변경은 «설정 변경» 탭 참고'],
  devices: { pc: { states: taskStates }, mobile: null }, annotations: [], blocks: { policyHtml: 'policy/agent-task.html', flow: null, questions: taskQ } };



const wsStates = [
  mk('default', '선택', 'ft-ws', { ...POP, hSel: '#wsList', pad: 100 }, [STEPS('1 / 4 · 워크스페이스'), TTL('워크스페이스 선택', '쇼핑몰의 고객 문의를 관리할 워크스페이스를 선택해 주세요.'),
    { sel: '#wsOn', title: '워크스페이스 - 연결됨', lines: ['이 상점과 이미 연결된 워크스페이스는 [이 쇼핑몰에 연결됨] 태그 노출', '클릭 시 저장된 설정을 불러오고 자료 준비 · 답변 테스트를 건너뛰어 연동 완료 화면으로 이동', go('이동 화면 → ', { sheet: 'ag-done', label: '팬톡 AI 연동 완료' })] },
    { sel: '#wsOff', title: '워크스페이스 - 미연결', lines: ['팬톡 계정의 다른 워크스페이스 노출', '클릭 시 이 상점을 연결하고 AI 업무 설정 화면으로 이동', go('이동 화면 → ', { sheet: 'ag-task', state: 'first', label: 'AI 업무 설정' })] },
    { sel: '#wsNew', title: '행 - 새 워크스페이스 만들기', lines: ['클릭 시 새 워크스페이스 만들기 창 노출', go('팝업 → ', { sheet: 'ag-ws', state: 'new', label: '새로 만들기' })] }]),
  mk('new', '새로 만들기', 'ft-ws-new', { ...POP, hSel: '#wsList', pad: 100 }, [
    { sel: '#wsName', title: '이름', lines: ['워크스페이스 이름 입력 (기본값 상점명, 필수 입력은 이름 1개)'] },
    { sel: '#wsCancel', title: '버튼 - 취소', lines: ['클릭 시 창 닫힘'] },
    { sel: '#wsMake', title: '버튼 - 만들고 연결하기', lines: ['클릭 시 워크스페이스를 만들어 이 상점에 연결하고 AI 업무 설정 화면으로 이동'] }], { group: '팝업' }),
];
const agWs = { id: 'ag-ws', tab: '워크스페이스', icon: 'grid', title: '워크스페이스 선택', menuPath: '팬톡 에이전트 > 워크스페이스 선택', kind: 'new',
  intro: ['이 상점의 고객 문의를 받을 워크스페이스를 선택하거나 새로 만드는 화면'], devices: { pc: { states: wsStates }, mobile: null }, annotations: [], blocks: { policyHtml: 'policy/agent-ws.html', flow: null, questions: [] } };

const prepStates = [
  mk('start', '자료 선택', 'ft-prep-start', POP, [STEPS('3 / 4 · 자료 준비'), TTL('AI 답변 자료 준비', '답변에 쓸 자료를 준비해요. 블로그페이 상품 정보는 꼭 가져와야 하고, AI로 답변 자료를 만드는 것은 선택이에요.'),
    { sel: '#cProd', title: '블로그페이 상품 정보 가져오기', lines: ['필수 단계이며 AI와 크레딧을 사용하지 않음', '연결된 블로그페이 쇼핑몰의 상품 정보를 한 번에 가져옴'] },
    { sel: '#aiOpt', title: '선택 - AI로 지식 자료 만들기', lines: ['선택 단계. 체크를 해제하면 AI 자료 만들기를 건너뛰고 상품 정보만 가져옴', '크레딧이 사용된다는 안내 노출', '체크 시 아래 3가지 자료 중 1개 이상을 사용'] },
    { sel: '#srcUrl', title: '쇼핑몰 페이지 링크 읽기', lines: ['기본값은 블로그페이 쇼핑몰 주소', '다른 페이지 주소로 바꿀 수 있음'] },
    { sel: '#srcTxt', title: '텍스트 직접 입력', lines: ['배송 · 교환/반품 · 결제 안내나 자주 묻는 질문을 직접 입력하거나 붙여넣기'] },
    { sel: '#btnStart', title: '버튼 - 자료 준비 시작', lines: ['클릭 시 상품 정보 가져오기를 시작하고, AI를 선택한 경우 이어서 지식 자료를 만듦', go('진행 화면 → ', { sheet: 'ag-prep', state: 'start', label: '진행 중' })] }]),
  mk('run', '진행 중', 'ft-prep-run', POP, [STEPS('3 / 4 · 자료 준비'), TTL('AI 답변 자료 준비', '답변 자료를 준비하고 있어요.'),
    { sel: '#prog', title: '진행 상태', lines: ['블로그페이 상품 정보 가져오기 → (AI 선택 시) 쇼핑몰 정보 읽기 → 주제별 답변 자료 만들기 순서로 단계별 상태를 노출', 'AI를 선택하지 않으면 상품 정보 가져오기만 노출'] },
    { sel: '#note', title: '안내 문구', lines: [copy('준비가 끝나면 필수 자료를 확인해 주세요.')] }]),
  mk('done', '결과 확인', 'ft-prep-done', POP, [STEPS('3 / 4 · 자료 준비'), TTL('AI 답변 자료 준비', '아래 필수 자료 4개를 확인하고 승인해 주세요. 승인한 자료만 답변에 쓰여요.'),
    { sel: '#reqs', title: '필수 자료 4개', lines: ['배송 · 교환/반품 · 결제 · 상품 자료를 한 줄씩 요약해 노출', '상태는 {{확인 전}} · {{승인됨}} 2가지'] },
    { sel: '#cnt', title: '승인 현황', lines: ['승인한 자료 수를 4개 기준으로 노출'] },
    { sel: '#bEd', title: '버튼 - 수정', lines: ['클릭 시 해당 자료 내용을 수정'] },
    { sel: '#bAp', title: '버튼 - 승인', lines: ['{{확인 전}} 자료에만 노출', '클릭 시 해당 자료를 {{승인됨}}으로 변경'] },
    { sel: '#btnAll', title: '버튼 - 모두 승인', lines: ['클릭 시 {{확인 전}} 자료를 모두 {{승인됨}}으로 변경'] },
    { sel: '#btnTest', title: '버튼 - 답변 테스트하기', lines: ['필수 자료 4개를 모두 승인해야 활성', '클릭 시 AI 답변 테스트 화면으로 이동', go('이동 화면 → ', { sheet: 'ag-test', state: 'default', label: 'AI 답변 테스트' })] }]),
];
const agPrep = { id: 'ag-prep', tab: '자료 준비', icon: 'book', title: 'AI 답변 자료 준비', menuPath: '팬톡 에이전트 > AI 답변 자료 준비', kind: 'new',
  intro: ['블로그페이 상품 정보를 가져오고, 선택에 따라 AI 지식 자료를 만든 뒤 필수 자료 4개를 승인하는 화면'], devices: { pc: { states: prepStates }, mobile: null }, annotations: [],
  blocks: { policyHtml: 'policy/agent-prep.html', flow: null, questions: [
    { k: '상품 일괄 가져오기', v: '현재 블로그페이 API 명세에는 **상품을 한 번에 가져오는 목록 API가 없음**(상품 정보 조회는 상품번호 1건 단위, 상품 검색은 4차 미완성본). 일괄 가져오기 방식과 **상품 수 한도** 확인 필요' },
    { k: 'AI 건너뛴 경우의 필수 자료', v: 'AI 자료 만들기를 선택하지 않으면 **배송 · 교환/반품 · 결제 자료를 무엇으로 채우는지**(직접 입력, 블로그페이 상점 운영 정책 조회 등) 확인 필요' },
    { k: '자료 생성 시간', v: '상품 · 페이지가 많은 상점의 **생성 시간**과 읽기 실패(접속 불가 · 비공개 쇼핑몰) 시 **실패 · 재시도 방식** 팬톡 확인 필요' },
    { k: '승인 전 답변', v: '필수 자료를 승인하지 않고 나간 경우 **답변 테스트 · 실제 답변에 쓰이는 자료 범위** 확인 필요' }] } };

const testItems = (sub) => [STEPS('4 / 4 · 답변 테스트'), TTL('AI 답변 테스트', '쇼핑몰에 적용하기 전에 AI의 답변을 미리 확인해 주세요.'),
  { sel: '#intro', title: '안내', lines: ['추천 질문을 누르거나 직접 입력해 AI의 답변을 확인', '테스트 대화는 실제 고객에게 보이지 않음'] },
  { sel: '#wdg [role="group"]', title: '추천 질문', lines: ['배송 / 교환 / 환불 질문을 칩으로 노출', '클릭 시 해당 질문으로 테스트 대화 시작'] },
  { sel: '#wdg div[class*="min-h-[240px]"]', title: '테스트 대화', lines: sub },
  { sel: '#btnApply', title: '버튼 - 적용하기', lines: ['클릭 시 쇼핑몰에 적용하고 연동 완료 화면으로 이동', '테스트를 하지 않아도 누를 수 있음', go('이동 화면 → ', { sheet: 'ag-done', label: '팬톡 AI 연동 완료' })] }];
const testStates = [
  mk('default', '테스트 전', 'ft-test-0', { ...POP, hSel: '#foot', pad: 60 }, testItems(['고객에게 보이는 챗봇과 같은 모양으로 노출', '직접 입력해 질문할 수도 있음'])),
  mk('q1', '일반 문의', 'ft-test-1', { ...POP, hSel: '#foot', pad: 60 }, testItems(['준비된 자료를 바탕으로 한 AI 답변을 노출'])),
  mk('q2', '교환·환불', 'ft-test-2', { ...POP, hSel: '#foot', pad: 60 }, testItems(['교환·환불 문의는 AI가 처리하지 않고 담당자에게 전달한다고 답변', '담당자 전달 상태를 {{상담원 확인 필요}} 태그로 노출'])),
];
const agTest = { id: 'ag-test', tab: '답변 테스트', icon: 'layout-split', title: 'AI 답변 테스트', menuPath: '팬톡 에이전트 > AI 답변 테스트', kind: 'new',
  intro: ['준비된 자료로 AI가 어떻게 답하는지 질문해 보고 연동을 적용하는 화면'], devices: { pc: { states: testStates }, mobile: null }, annotations: [],
  blocks: { policyHtml: 'policy/agent-test.html', flow: null, questions: [] } };

const doneStates = [
  mk('default', '연동 완료', 'ft-done', { ...POP, hSel: '#btnBack', pad: 120 }, [
    TTL('팬톡 AI 연동이 완료됐어요', '이제 쇼핑몰에서 팬톡 AI가 고객 문의에 응대해요.'),
    { sel: '#res', title: '연동 결과', lines: ['연동한 쇼핑몰과 단계별 결과(업무 설정 · 자료 준비 · 답변 테스트)를 노출'] },
    { sel: '#btnBack', title: '버튼 - 블로그페이로 돌아가기', lines: ['클릭 시 새 탭이 닫히고 블로그페이 연동 설정에서 {{사용 중}} 확인', go('복귀 화면 → ', { sheet: 'link-main', state: 'done', n: 2, label: '사용 중' })] }]),
];
const agDone = { id: 'ag-done', tab: '연동 완료', icon: 'doc-check', title: '팬톡 AI 연동 완료', menuPath: '팬톡 에이전트 > 팬톡 AI 연동 완료', kind: 'new',
  intro: ['연동 적용을 마치고 블로그페이로 돌아가는 화면'], devices: { pc: { states: doneStates }, mobile: null }, annotations: [], blocks: { policyHtml: '', flow: null, questions: [] } };




// ───────── 팬톡 관리자 ─────────
const FI = { W: 1568, q: 82, H: 760 };
const ftIntQ = [
  { k: '블로그페이 연동 위치', v: '현행 연동 화면의 **연결된 앱** 영역에 블로그페이를 추가하는 안(페이앱 운영센터와 같은 형태)으로 제안함. 위치·명칭 확인 필요' },
  { k: '팬톡에서 시작하는 연동', v: '[블로그페이 연결하기]는 블로그페이 연동 승인 화면(블로그페이 화면)을 새 탭으로 엶. **연동 인증 방식은 미정**이라 팬톡이 정한 뒤 개발' },
  { k: '연동 해제', v: '팬톡 [연동 해제]를 누르면 연결을 끊고 블로그페이에 해제를 알림. **확인 창 문구와 해제 후 블로그페이 표시**는 연동 상태 결정에 따라 확인 필요' },
  { k: '여러 워크스페이스', v: '이 화면은 현재 워크스페이스 기준이므로 **같은 상점을 다른 워크스페이스에서 연동하려 할 때의 안내** 확인 필요' },
];
const ftIntItems = (on) => on ? [
  { sel: '#blogCard', title: '블로그페이 연동 카드', lines: ['블로그페이 상점과 연결된 경우에만 노출', '연결 상태 · 연결 상점 · 쇼핑몰 주소 · 연결 일시를 노출'] },
  { sel: '#blogBox', title: 'AI 업무 설정 안내', lines: ['AI 업무 설정 변경이 블로그페이 관리자에도 반영된다는 안내'] },
  { sel: '#btnUnlink', title: '버튼 - 연동 해제', lines: ['클릭 시 연동 해제 확인 후 연결을 끊고 블로그페이에 해제를 알림'] },
  { sel: '#btnTask', title: '버튼 - AI 업무 설정', lines: ['클릭 시 AI 업무 설정 화면을 새 탭으로 노출', '저장하면 블로그페이 연동 설정에 반영', go('새 탭 → ', { sheet: 'ag-chg', state: 'change', label: 'AI 업무 설정' })] },
  { sel: '#btnOpen', title: '링크 - 블로그페이 관리자', lines: ['클릭 시 블로그페이 관리자를 새 탭으로 열기'] },
  { sel: '#btnTodo', title: '버튼 - 해야 할 일', lines: ['클릭 시 블로그페이 요청 접수 건을 확인하는 해야 할 일 화면으로 이동', go('이동 화면 → ', { sheet: 'ft-todo', state: 'default', label: '해야 할 일' })] },
] : [
  { sel: '#btnBlog', title: '버튼 - 연결하기', lines: ['클릭 시 블로그페이 연동 승인 화면(약관 동의)을 새 탭으로 노출', '연결된 블로그페이 상점이 없을 때만 노출', go('새 탭 → ', { sheet: 'link-main', state: 'approve', label: '블로그페이 연동 승인' })] },
  { sel: '#apps', title: '연결된 앱', lines: ['연결된 앱 영역에서 블로그페이를 연동 · 해제 · 설정'] },
];
const ftTodoQ = [
  { k: '화면 위치 · 명칭', v: '팬톡 내 메뉴 위치와 화면 명칭(요청 이력 / 해야 할 일)은 팬톡이 정함. 현재는 «해야 할 일 · 블로그페이»로 가정한 화면이며 확인 필요' },
  { k: '자동 처리 이력 노출', v: '조건이 맞아 AI가 바로 처리한 건(자동 처리)의 이력도 이 화면에 노출하는지 팬톡 확인 필요. 현재는 요청 접수만 건 중심으로 작성함' },
  { k: '자동 완료 확인 시점', v: '팬톡이 주문 조회 API로 처리 여부를 다시 확인하는 시점(주기·조회 시점)과 확인 방식 확인 필요' },
  { k: '처리 안 함 이후', v: '«처리 안 함» 선택 시 구매자 안내 방식과 되돌릴 수 있는지 확인 필요' },
];
const ftTodoItems = [
  { sel: '#tabs', title: '상태 탭', lines: ['전체 · {{해야 할 일}} · {{완료}} · {{처리 안 함}} 건수별로 조회'] },
  { sel: '#note', title: '안내 문구', lines: ['블로그페이에서 접수된 요청이라는 안내', '판매자가 블로그페이 관리자에서 주문을 처리하면 팬톡이 주문 정보를 다시 확인해 {{완료}}로 바꾼다는 안내'] },
  { sel: '#tbl', title: '요청 목록', lines: ['«요청 접수만» 업무로 접수된 요청과 «자동 처리» 이력을 접수 일시 최신순으로 노출', '접수 일시 · 주문번호 · 업무 · 요청 내용 · 처리 방식 · 상태 · 처리를 노출', '이 요청은 블로그페이 관리자에 남지 않고 팬톡에서만 관리'] },
  { sel: '#s3', title: '상태 - 완료', lines: ['{{완료}} : 자동 처리를 마쳤거나, 팬톡이 주문 조회로 처리를 확인해 자동으로 바뀐 건', '{{완료}}로 바뀌면 구매자에게 안내'] },
  { sel: '#bDone1', title: '버튼 - 완료', lines: ['{{해야 할 일}} 건에 노출', '주문 조회로 확인할 수 없을 때 판매자가 직접 {{완료}}로 변경'] },
  { sel: '#bSkip1', title: '버튼 - 처리 안 함', lines: ['{{해야 할 일}} 건에 노출', '판매자가 처리하지 않기로 한 건을 {{처리 안 함}}으로 변경'] },
];
const ftTodo = { id: 'ft-todo', tab: '요청 이력', icon: 'doc-check', title: '해야 할 일 > 블로그페이', menuPath: '팬톡 > 해야 할 일 · 블로그페이 [팬톡 대시보드] 버튼으로 새 탭 진입 (주소 팬톡 안내 예정)', kind: 'new',
  intro: ['블로그페이에서 «요청 접수만»으로 접수된 요청의 처리 이력을 확인하고 완료 처리하는 팬톡 화면', '블로그페이 API 호출로 남은 건(자동 처리 · 접수 전용 API)은 블로그페이 요청 관리 · 처리 이력에서 조회'],
  devices: { pc: { states: [mk('default', '요청 이력', 'ft-todo', FI, ftTodoItems)] }, mobile: null }, annotations: [],
  blocks: { policyHtml: 'policy/ft-todo.html', flow: null, questions: ftTodoQ } };
const ftLink = { id: 'ft-link', tab: '연동', icon: 'link', title: '연동 > 블로그페이', menuPath: '팬톡 > 설정 > 서비스 설정 > 연동 · fantalk.im/user/settings/integrations', kind: 'new',
  intro: ['현행 팬톡 서비스 설정 > 연동 화면의 연결된 앱 영역에서 블로그페이 연동을 시작하고 AI 업무 설정으로 이동하는 화면. 블로그페이에서 시작하는 연동과 같은 결과를 만듦'],
  devices: { pc: { states: [mk('on', '연결됨', 'ft-int-on', FI, ftIntItems(true)), mk('off', '연결 안 됨', 'ft-int-off', FI, ftIntItems(false))] }, mobile: null }, annotations: [],
  blocks: { policyHtml: 'policy/ft-link.html', flow: null, questions: ftIntQ } };

// ───────── 사용자 전체 흐름 ─────────
const FULL_FLOW = [
  { name: '블로그페이에서 연동', steps: [
    { label: '블로그페이 [팬톡AI > 연동 설정] 진입', sheet: 'link-main', state: 'default', n: 2 },
    { label: '[팬톡AI 연동하기] 클릭', sheet: 'link-main', state: 'default', n: 3 },
    { label: '약관 일괄 동의 후 [동의하고 연동하기] 클릭 (팬톡 새 탭이 열리고, 로그인되어 있지 않으면 기존 팬톡 로그인·가입)', sheet: 'link-main', state: 'consent', n: 4 },
    { label: '워크스페이스 선택', sheet: 'ag-ws', state: 'default', n: 3 },
    { label: '새 워크스페이스 만들고 연결', sheet: 'ag-ws', state: 'new', n: 3 },
    { label: 'AI 업무별 처리 방식 선택', sheet: 'ag-task', state: 'first', n: 4 },
    { label: '자동 처리 한도 입력 후 [다음] 클릭', sheet: 'ag-task', state: 'set', n: 8 },
    { label: '상품 정보 가져오기 · (선택) AI 자료 만들기', sheet: 'ag-prep', state: 'start', n: 7 },
    { label: '필수 자료 4개 승인 후 [답변 테스트하기] 클릭', sheet: 'ag-prep', state: 'done', n: 8 },
    { label: '질문을 골라 답변 확인', sheet: 'ag-test', state: 'q1', n: 4 },
    { label: '[적용하기] 클릭', sheet: 'ag-test', state: 'q2', n: 6 },
    { label: '팬톡 AI 연동 완료 확인 후 [확인] 클릭', sheet: 'ag-done', state: 'default', n: 3 },
    { label: '블로그페이 연동 설정에 사용 중 표시', sheet: 'link-main', state: 'done', n: 2 },
    { label: '사용 중이 되면 쇼핑몰 우측 하단에 챗봇 버튼 자동 노출', sheet: 'buyer-chat', state: 'shop', n: 1 },
  ] },
  { name: '팬톡에서 연동', steps: [
    { label: '팬톡 [설정 > 워크스페이스 > 연동] 진입', sheet: 'ft-link', state: 'off', n: 2 },
    { label: '블로그페이 [연결하기] 클릭', sheet: 'ft-link', state: 'off', n: 1 },
    { label: '블로그페이 연동 승인 화면에서 약관 확인 후 [승인하고 연동하기] 클릭', sheet: 'link-main', state: 'approve', n: 4 },
    { label: '현재 워크스페이스에 연결되고 AI 업무 설정으로 이동 (워크스페이스 선택 생략, 이후 자료 준비 · 답변 테스트 · 완료는 같은 흐름)', sheet: 'ag-task', state: 'first', n: 4 },
  ] },
  { name: '연결된 워크스페이스', steps: [
    { label: '이미 연결된 워크스페이스 선택 (자료 준비·답변 테스트 생략)', sheet: 'ag-ws', state: 'default', n: 3 },
    { label: '저장된 설정으로 연동 완료', sheet: 'ag-done', state: 'default', n: 2 },
  ] },
  { name: '업무 설정 변경', steps: [
    { label: '블로그페이 [설정 변경] 또는 팬톡 [AI 업무 설정] 클릭', sheet: 'link-main', state: 'done', n: 5 },
    { label: 'AI 업무별 처리 방식 변경', sheet: 'ag-chg', state: 'change', n: 3 },
    { label: '[저장] 클릭', sheet: 'ag-chg', state: 'change', n: 8 },
    { label: '다른 곳에서 설정이 먼저 바뀐 경우 충돌 안내', sheet: 'ag-chg', state: 'conflict', n: 1 },
  ] },
  { name: '연동 해제', steps: [
    { label: '블로그페이 [팬톡AI 연동해제] 또는 팬톡 [연동 해제] 클릭', sheet: 'link-main', state: 'done', n: 3 },
    { label: '연동해제 확인 후 해제', sheet: 'link-main', state: 'revoke', n: 3 },
  ] },
  { name: '팬톡 요청 확인', steps: [
    { label: '블로그페이 [팬톡 대시보드] 클릭', sheet: 'link-main', state: 'done', n: 1 },
    { label: '팬톡 해야 할 일(새 탭)에서 접수된 요청 확인 · 완료 처리', sheet: 'ft-todo', state: 'default', n: 3 },
  ] },
  { name: 'API 호출 건 확인', steps: [
    { label: '[팬톡 AI > 요청 관리]에서 접수 완료 · 자동 처리 건 확인', sheet: 'req-list', state: 'default', n: 1 },
    { label: '[상세보기] 클릭 후 변경 내용 · 처리 이력 확인', sheet: 'req-detail', state: 'default', n: 6 },
    { label: '[팬톡 AI > 처리 이력]에서 기간 · 열람 여부로 조회', sheet: 'req-hist', state: 'default', n: 1 },
  ] },
];

// ───────── 조립: v1.1-1 spec 을 기반으로 ─────────
fs.mkdirSync(`${V}/screens`, { recursive: true });
fs.mkdirSync(`${V}/policy`, { recursive: true });
const spec = JSON.parse(fs.readFileSync(path.join(V11_1, 'spec.json'), 'utf8'));
spec.version = '1.2'; spec.date = '2026-12-15';
spec.revisions.unshift({ version: 'v1.2', date: '2026-12-16', reason: '팬톡 처리 방식·이력 구조 개편 및 팬톡 화면 추가', changes: '① 처리 방식 3단계(사용 안함·요청 접수만·자동 처리), 최초 값 모두 요청 접수만 ② 약관 일괄 동의로 변경, 연동 상태 «꺼짐» 추가 ③ 요청 관리·처리 이력·요청 상세를 조회 전용으로 변경(승인·반려·직접 처리 삭제), 블로그페이 API 호출 건만 노출하고 이력번호 추가 ④ «요청 접수만» 건의 요청·완료 처리는 팬톡 해야 할 일에서 진행, 블로그페이 [팬톡 대시보드]로 새 탭 이동 ⑤ 팬톡 에이전트 화면 구성(워크스페이스·업무 설정·자료 준비·답변 테스트·연동 완료·설정 변경), 자료 준비를 상품 정보 가져오기·선택 AI 자료·필수 자료 4개 승인으로 개편 ⑥ 팬톡 관리자 화면 추가(연동·해야 할 일) ⑦ 챗봇 버튼 쇼핑몰 우측 하단 고정 노출', author: '최수빈', reviewer: '-' });
const byId = Object.fromEntries(spec.chapters.map((c) => [c.id, c]));
byId['ch-admin'].sheets = [linkSheet, reqList, reqHist, reqDet];
byId['ch-agent'].sheets = [agWs, agTask, agPrep, agTest, agDone, agChg];
byId['ch-agent'].title = '팬톡 에이전트'; byId['ch-agent'].divider = true;
spec.chapters.push({ id: 'ch-ft', title: '팬톡 관리자', icon: 'layout-split', sheets: [ftLink, ftTodo] });
spec.chapters.sort((a, b) => ['overview', 'ch-admin', 'ch-shop', 'ch-agent', 'ch-ft'].indexOf(a.id) - ['overview', 'ch-admin', 'ch-shop', 'ch-agent', 'ch-ft'].indexOf(b.id));
const buyer = byId['ch-shop'].sheets[0];
for (const d of ['pc', 'mobile']) if (buyer.devices[d]) for (const st of buyer.devices[d].states) if (st.id === 'shop') {
  st.label = '챗봇 버튼 노출';
  if (d === 'pc') st.marks = [{ n: 1, x: 94.79, y: 92.13, w: 3.12, h: 4.25 }];
  for (const a of st.annotations) if (a.n === 1) a.lines = ['연동 상태가 {{사용 중}}일 때만 쇼핑몰 화면 우측 하단에 고정 노출', '{{사용 전}} · {{준비 중}} · {{꺼짐}}이거나 연동 해제 시 노출하지 않음', '클릭 시 쇼핑몰 챗봇 노출'];
}
const setFlow = (o) => { if (Array.isArray(o)) o.forEach(setFlow); else if (o && typeof o === 'object') { for (const [k, v] of Object.entries(o)) { if (k === 'flow' && (Array.isArray(v) || v === null)) o[k] = FULL_FLOW; else setFlow(v); } } };
setFlow(spec.chapters);
const used = new Set(); JSON.stringify(spec, (k, v) => { if (k === 'image' && typeof v === 'string') used.add(path.basename(v)); return v; });
JSON.stringify(spec, (k, v) => { if (k === 'image' && typeof v === 'string') used.add(path.basename(v)); return v; });
for (const f of used) if (!fs.existsSync(`${V}/screens/${f}`) && fs.existsSync(`${V11_1}/screens/${f}`)) fs.copyFileSync(`${V11_1}/screens/${f}`, `${V}/screens/${f}`);
for (const f of fs.readdirSync(`${V}/screens`)) if (!used.has(f)) fs.rmSync(`${V}/screens/${f}`);
for (const f of ['agent-ws', 'agent-test']) fs.copyFileSync(`${V11_1}/policy/${f}.html`, `${V}/policy/${f}.html`);
fs.writeFileSync(path.join(V, 'spec.json'), JSON.stringify(spec, null, 1));
console.log('spec.json', fs.statSync(path.join(V, 'spec.json')).size, 'images', used.size);
