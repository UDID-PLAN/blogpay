// v1.5 spec.json 생성 : v1.4 폴더를 복사한 뒤 변경한 화면(연동 설정 · AI 업무 목록 · 내역 상세)만 다시 캡처하고 spec.json 의 해당 시트만 교체한다.
// 실행: (cwd = materials/admin) cp -r ../../v1.4 ../../v1.5 후 FT_V15=1 FT_V14=1 python3 build-real-v12.py && FT_V15=1 FT_V14=1 python3 build-real-v12-req.py && node build-spec-v15.mjs
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
const ROOT = path.resolve('../../../..');
const REQ = path.resolve('../..');
const V = path.join(REQ, 'v1.5');
const PREV = path.join(REQ, 'v1.4');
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
  { sel: '#uState', title: '사용여부 - 사용 전 / 준비 중 / 사용 중 / 꺼짐', lines: [{ t: '4가지 상태로 노출', sub: ['{{사용 전}} : 동의 전, 또는 연결을 해제한 상태', '{{준비 중}} : 동의를 마쳤고 팬톡에서 [적용하기]를 누르기 전', '{{사용 중}} : 팬톡 AI가 쇼핑몰 문의에 응대하는 상태', '{{꺼짐}} : 블로그페이 또는 팬톡에서 끈 상태. 연결과 설정은 유지'] }, '어느 상태에서든 해제하면 {{사용 전}}으로 돌아감'],
    ...(st === 'before' ? { cases: [{ label: '처음' }, { label: '해제 후', name: LK + 'revoked', sel: '#uState' }] } : {}) },
  { sel: linked ? '#btnUnlink' : '#btnLink', title: '버튼 - 연동하기 / 연동해제', lines: linked ? ['클릭 시 연동해제 확인 알림 노출', go('알림 → ', { sheet: 'link-main', state: 'revoke', label: '연동해제 알림' })] : ['클릭 시 연동 약관 동의 팝업 노출', go('팝업 → ', { sheet: 'link-main', state: 'consent', label: '팬톡 AI 연동 동의' })] },
  { sel: linked ? '*#cState, #cRec, #btnTerms' : '#cState', title: '연동약관 - 미동의 / 동의완료', lines: linked || st === 'prep' ? ['약관 버전·시각 노출', '[약관 보기] 클릭 시 약관 팝업 노출', go('팝업 → ', { sheet: 'link-main', state: 'terms', label: '약관 보기' })] : ['약관 버전·시각 노출'] },
  { sel: '#btnAgent', title: '버튼 - 설정 변경', lines: ['클릭 시 팬톡 AI 업무 설정 화면을 새 탭으로 노출 ({{사용 중}} · {{꺼짐}}일 때만 활성)', go('새 탭 → ', { sheet: 'ag-chg', state: 'change', label: 'AI 업무 설정' })] },
  { sel: '#cAllow', title: 'AI 업무 설정', lines: ['블로그페이에 저장된 AI 업무 설정을 읽기 전용으로 노출', 'AI 업무 9개마다 처리 방식을 노출', '처리 방식은 {{사용 안함}} · {{요청 접수만}} · {{자동 처리}} 3가지', '자동 처리 한도는 상점 전체에 같은 금액을 노출 (연결 전에는 {{미설정}})', '한도를 넘는 요청은 요청 접수로 처리'] },
  { sel: '#cHist', title: '연동 변경 이력', lines: ['연동 · 연동해제 · 약관 동의 · 철회와 AI 업무 설정 변경(처리 방식 · 자동 처리 한도)을 최신순으로 기록', '업무 설정 변경은 변경한 사람을 «관리자(아이디)» 또는 «팬톡(사용자 아이디)»로 노출', '이력은 추가만 되며 수정 · 삭제할 수 없음'] },
  ...(st === 'on' ? [{ sel: '#btnOff', title: '버튼 - 팬톡AI 끄기', lines: ['클릭 시 {{꺼짐}}으로 전환하고 팬톡에 알림', '꺼도 연결과 AI 업무 설정은 유지'] }] : []),
  ...(st === 'off' ? [{ sel: '#btnOn', title: '버튼 - 팬톡AI 켜기', lines: ['클릭 시 동의·연결을 다시 하지 않고 {{사용 중}}으로 전환하고 팬톡에 알림'] }] : []),
  ];
};
const linkQ = [
  { k: '업무 설정 변경 내역', v: '업무 설정 변경을 저장하는 항목(변경 요약 · 변경 전 값)이 있는지 **개발 확인** 필요' },
  { k: '꺼짐 중 이미 접수된 요청', v: '꺼짐으로 바꾸기 전에 접수된 요청을 꺼짐 중에도 팬톡 해야 할 일에서 처리할 수 있는지 확인 필요' },
  { k: '꺼짐 중 연결 정보', v: '꺼짐 상태에서 [팬톡AI 켜기]만으로 다시 쓸 수 있는지(연결 정보를 그대로 보관), 다시 연결해야 하는지 확인 필요. 연동 인증 방식 협의 결과에 따라 달라질 수 있음' },
  { k: '연동 해제 후 미처리 요청', v: '연동 해제 후 팬톡 해야 할 일에 남은 **미처리 요청을 확인 · 처리할 수 있는지**와 블로그페이 이력 조회 범위 확인 필요' },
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
    { sel: '#mOk', title: '버튼 - 확인', lines: ['클릭 시 연동을 해제하고 {{사용 전}} · {{미동의}}로 전환', '연동 변경 이력에 {{연동해제}} 기록', go('화면 → ', { sheet: 'link-main', state: 'default', n: 1, case: '1:1', label: '연동해제 후' })] },
  ], { group: '알림' }),
];
// 해당 상태 안의 알림은 '알림' 그룹으로
const linkSheet = { id: 'link-main', tab: '연동 설정', icon: 'link', title: '연동 설정', menuPath: '팬톡 AI > 연동 설정 · /controller/fantalk/integration', kind: 'new',
  intro: ['연동 · 약관 동의를 관리하고, 팬톡에서 정한 AI 업무 설정을 읽기 전용으로 확인하는 화면'], devices: { pc: { states: linkStates }, mobile: null }, annotations: [],
  blocks: { policyHtml: 'policy/link.html', flow: null, questions: linkQ } };


// ───────── AI 업무 목록 (조회 전용 · 접수 리스트 / 처리 이력 2개 탭) ─────────
const HL = 'd-hist-';
const hc = (r, n) => `#${r} td:nth-child(${n})`;
const BANNER_TXT = "- 팬톡 AI를 통해 접수된 교환/반품 신청과 주문 취소 접수 이력을 모아서 볼 수 있습니다.\n- '요청 접수만'으로 설정한 업무는 블로그페이에 접수되지 않으므로 팬톡에서 확인해 주세요.";
const tabsItem = () => ({ sel: '#tabs', title: '탭 - 접수 리스트 / 처리 이력', lines: ['탭을 누르면 해당 목록으로 전환'] });
const bannerItems = [
  { sel: '#banner', title: '안내 배너', lines: [copy(BANNER_TXT)] },
  { sel: '#btnTodo', title: '버튼 - 팬톡 해야 할 일', lines: ['클릭 시 팬톡의 해야 할 일 페이지를 새 탭으로 노출 ({{사용 중}} · {{꺼짐}}일 때만 활성)', '팬톡에만 접수된 요청 · 완료 처리 · 이력은 팬톡에서 확인', go('새 탭 → ', { sheet: 'ft-todo', state: 'default', label: '해야 할 일' })] },
];
const histStates = [
  mk('default', '접수 리스트', HL + 'recv', ADM, [
    tabsItem(), ...bannerItems,
    { sel: '#search', title: '검색 조건', lines: ['접수 기간(기본 최근 1개월), 접수구분, 주문번호 · 내역번호로 조회', '[검색] 클릭 시 조건에 맞는 내역만 노출'] },
    { sel: '#btnExcel', title: '버튼 - 엑셀 다운로드', lines: ['클릭 시 접수 리스트를 엑셀 파일로 내려받음'] },
    { sel: '#selSort', title: '정렬', lines: [{ t: '선택한 기준으로 목록 순서 변경', sub: ['접수일시 최신순 · 접수일시 오래된순', '주문번호 최신순 · 주문번호 오래된순'] }, '기본은 {{접수일시 최신순}}'] },
    { sel: hc('h1', 4), title: '상품정보', lines: ['기존 주문 목록의 상품정보와 같은 형태로 노출'] },
    { sel: hc('h1', 5), title: '접수구분', lines: ['팬톡 AI가 접수한 업무의 종류를 노출', '{{교환/반품 신청}} · {{주문 전체취소}} · {{주문 부분취소}} · {{주문 부분취소 철회}}'] },
    { sel: '#tblList', title: '접수 리스트 목록', lines: ['팬톡 AI가 접수한 건을 접수일시 최신순으로 노출', '내역은 추가만 되며 수정 · 삭제할 수 없음'],
      cases: [{ label: '내역 있음' }, { label: '내역 없음', name: HL + 'recv-none', sel: '#emptyMsg' }] },
    { sel: '#bDh1', title: '버튼 - 상세보기', lines: ['클릭 시 내역 상세 화면으로 이동', go('이동 화면 → ', { sheet: 'req-detail', state: 'default', label: '내역 상세' })] },
  ]),
  mk('hist', '처리 이력', HL + 'list', ADM, [
    tabsItem(),
    { sel: '#search', title: '검색 조건', lines: ['처리 기간(기본 최근 1개월), 처리구분, 개인정보열람 여부, 주문번호 · 내역번호로 조회', '[검색] 클릭 시 조건에 맞는 내역만 노출'],
      cases: [{ label: '전체' }, { label: '개인정보열람', name: HL + 'read', sel: '#search' }] },
    { sel: '#btnExcel', title: '버튼 - 엑셀 다운로드', lines: ['클릭 시 처리 이력을 엑셀 파일로 내려받음', '연락처 · 상세주소 · 환불 계좌번호 · 신분확인번호는 가림 처리 상태로 저장'] },
    { sel: '#selSort', title: '정렬', lines: [{ t: '선택한 기준으로 목록 순서 변경', sub: ['처리일시 최신순 · 처리일시 오래된순', '주문번호 최신순 · 주문번호 오래된순'] }, '기본은 {{처리일시 최신순}}'] },
    { sel: hc('h1', 4), title: '처리구분', lines: ['팬톡 AI가 호출한 블로그페이 API의 종류를 노출', '주문 전체취소 · 부분취소 · 정보 변경 · 환불 계좌 입력 · 현금영수증 발급 · 취소 등'] },
    { sel: hc('h1', 6), title: '처리결과', lines: ['{{성공}} : API 호출에 성공함. 교환/반품 신청 · 부분 취소처럼 접수만 남기는 API도 호출에 성공하면 {{성공}}', '{{실행 오류}} : 요청을 받았으나 처리 중 오류로 처리하지 못한 건', '{{검증 거절}} : 요청 내용 확인(주문 상태 · 금액 등)에서 거절한 건'],
      cases: [{ label: '성공' }, { label: '검증 거절', sel: hc('h7', 6) }, { label: '실행 오류', sel: hc('h6', 6) }] },
    { sel: hc('h3', 7), title: '개인정보열람', lines: ['관리자가 내역 상세에서 [개인정보 보기]를 눌러 연락처 · 상세주소 · 환불 계좌번호 · 신분확인번호를 연 건에 {{열람}} 태그를 노출', '열람하지 않았거나 해당 없는 건은 -'],
      cases: [{ label: '열람' }, { label: '-', sel: hc('h1', 7) }] },
    { sel: '#tblList', title: '처리 이력 목록', lines: ['팬톡 AI가 호출한 API 처리 건을 처리일시 최신순으로 노출', '내역은 추가만 되며 수정 · 삭제할 수 없음'],
      cases: [{ label: '내역 있음' }, { label: '검색 결과 없음', name: HL + 'empty', sel: '#emptyMsg' }, { label: '내역 없음', name: HL + 'none', sel: '#emptyMsg' }] },
    { sel: '#bDh1', title: '버튼 - 상세보기', lines: ['클릭 시 내역 상세 화면으로 이동', go('이동 화면 → ', { sheet: 'req-detail', state: 'default', label: '내역 상세' })] },
  ]),
];
const reqHist = { id: 'req-hist', tab: 'AI 업무 목록', icon: 'doc-check', title: 'AI 업무 목록', menuPath: '팬톡 AI > AI 업무 목록 · /controller/fantalk/auditLogs', kind: 'new',
  intro: ['팬톡 AI가 블로그페이 API를 호출해 접수하거나 처리한 내역을 «접수 리스트» · «처리 이력» 2개 탭으로 확인하는 조회 화면', '완료 처리는 팬톡에서 하며 이 화면에서는 상태를 바꾸지 않음'], devices: { pc: { states: histStates }, mobile: null }, annotations: [],
  blocks: { policyHtml: 'policy/req-hist.html', flow: null, questions: [
    { k: '개인정보열람 기록', v: '«개인정보열람» 열과 내역 상세의 열람 기록(열람자 · 열람일시)을 남길 수 있는지 **개발 확인** 필요' },
    { k: '기록 보관 기간', v: '내역 종류별 보관 기간과 기간이 지난 내역의 처리 방법 확인 필요' },
    { k: '접수 리스트 조회', v: '접수 4종(교환/반품 신청 · 주문 전체취소 · 부분취소 · 부분취소 철회)으로 접수된 건만 따로 모아 조회할 수 있는지 **개발 확인** 필요' },
  ] } };

// ───────── 내역 상세 ─────────
const DL = 'd-det-';
const autoH = (name) => { const m = measure(name, { 1: ['#btnBack'] }, { ...ADM, H: 2400 })[0]; return Math.ceil((m.y + m.h) / 100 * 2400) + 70; };
const dO = (k) => ({ ...ADM, H: autoH(DL + k) });
const typeCases = [
  { label: '주문 정보 변경' },
  ...[['주문 전체취소', 'done-cancel'], ['주문 부분취소', 'recv-part'], ['주문 부분취소 철회', 'done-withdraw'], ['교환/반품 신청', 'recv-exch'],
    ['환불 계좌 입력', 'done-acct'], ['현금영수증 발급', 'done-rcpt'], ['현금영수증 취소', 'done-rcptc'], ['정기결제 구독 취소', 'done-sub']].map(([label, k]) => ({ label, name: DL + k, sel: '#cChg', o: dO(k) })),
];
const PIIB = { sel: '#btnPii', title: '버튼 - 개인정보 보기', lines: ['연락처 · 상세주소 · 환불 계좌번호 · 신분확인번호가 포함된 건에만 노출', '클릭 시 가림 처리된 값을 원래 값으로 노출하고 버튼 문구가 {{개인정보 숨기기}}로 변경', '[개인정보 숨기기] 클릭 시 다시 가림 처리', '열람한 관리자 · 일시는 개인정보열람 기록에 남기고 처리 이력의 {{개인정보열람}} 열에 {{열람}}으로 노출'],
  cases: [{ label: '기본' }, { label: '열람 후', name: DL + 'done-info-open', sel: '#btnPii', o: dO('done-info-open') }] };
const RDL = { sel: '#cRead', title: '개인정보열람 기록', lines: ['개인정보가 포함된 건에만 노출', '관리자가 [개인정보 보기]로 연 열람자 · 열람일시를 시간순으로 노출', '열람 기록이 없으면 «열람 기록이 없습니다.» 노출'],
  cases: [{ label: '열람 기록 없음' }, { label: '열람 후', name: DL + 'done-info-open', sel: '#cRead', o: dO('done-info-open') }] };
const BACK = { sel: '#btnBack', title: '버튼 - 목록', lines: ['클릭 시 이전 목록(접수 리스트 · 처리 이력)으로 돌아감'] };
const detStates = [
  mk('default', '성공', DL + 'done-info', dO('done-info'), [
    { sel: '#ordNo', title: '주문번호', lines: ['클릭 시 해당 주문의 주문 정보 화면으로 이동'] },
    { sel: '#goods', title: '상품정보', lines: ['상품명을 노출 (상품이 여러 개이면 «상품명 외 N건»)'] },
    { sel: '#amt', title: '금액', lines: ['요청 대상 금액을 노출'] },
    { sel: '#stVal', title: '처리결과', lines: ['{{성공}} · {{실행 오류}} · {{검증 거절}} 중 API 처리 결과를 노출', '이 화면에서는 결과를 바꾸지 않음'] },
    { sel: '#cChg', title: '변경 내용', lines: ['처리구분별로 항목 / 변경 전 / 변경 후를 노출', '첫 행에 {{주문 상태}}의 변경 전 · 후를 노출', '{{실행 오류}} · {{검증 거절}}은 변경 후를 -로 노출'], cases: typeCases },
    PIIB, RDL, BACK,
  ]),
  mk('result', '실행 오류', DL + 'fail-ship', dO('fail-ship'), [
    { sel: '#stVal', title: '처리결과', lines: ['{{실행 오류}} : 요청을 받았으나 처리 중 오류로 처리하지 못한 건', '{{실행 오류}} · {{검증 거절}} 건은 배지 오른쪽에 오류 · 거절 사유를 함께 노출'] },
    BACK,
  ]),
];
const reqDet = { id: 'req-detail', tab: '내역 상세', icon: 'layout-split', title: '내역 상세', menuPath: '팬톡 AI > AI 업무 목록 > 내역 상세 · /controller/fantalk/actionDetail/{내역번호}', kind: 'new',
  intro: ['접수 리스트 · 처리 이력 목록에서 건을 눌러 열리는 조회 화면. 내역 정보 · 변경 내용 · 개인정보열람 기록을 확인함'], devices: { pc: { states: detStates }, mobile: null }, annotations: [],
  blocks: { policyHtml: '', flow: null, questions: [
    { k: '주문 상태 변경 전 · 후', v: '처리구분별로 어떤 주문 상태 값이 남는지(특히 교환/반품 신청 · 부분 취소 접수) **개발 확인** 필요' },
  ] } };


// ───────── 취소/환불 (기존 화면 · 구분 값 추가) ─────────
const cancelSheet = { id: 'cancel-list', tab: '취소/환불', icon: 'doc-check', title: '취소/환불', menuPath: '주문관리 > 취소/환불 · /controller/order/orderlist_cancelnew?sOrderState=32', kind: 'extend',
  intro: ['기존 취소/환불 목록의 구분 컬럼에 팬톡 AI 접수 건의 구분 값을 추가'], devices: { pc: { states: [mk('default', '취소/환불', 'd-cancel', ADM, [
    { sel: '#cDiv1', title: '구분', lines: ['팬톡 AI가 접수한 주문 전체취소 건은 {{팬톡AI전체취소}}로 노출', '그 외 구분은 기존과 같음'] },
  ])] }, mobile: null }, annotations: [],
  blocks: { policyHtml: '', flow: null, questions: [
    { k: '부분 취소 접수 · 철회', v: '주문 부분취소 접수 · 철회 건의 구분 값 표기 **확인 필요**' },
  ] } };

// ───────── 조립: v1.4 spec 을 기반으로 (변경한 시트만 교체) ─────────
fs.mkdirSync(`${V}/screens`, { recursive: true });
fs.mkdirSync(`${V}/policy`, { recursive: true });
const spec = JSON.parse(fs.readFileSync(path.join(PREV, 'spec.json'), 'utf8'));
spec.version = '1.5'; spec.date = '2026-12-17';
spec.revisions.unshift({ version: 'v1.5', date: '2026-12-17', reason: '접수 건 조회 구조 개편', changes: 'AI 업무 목록 : 처리 내역을 접수 리스트 · 처리 이력 탭으로 개편\nAI 업무 상세 : 내역\u00a0상세에서 명칭 변경\n연동 설정 : [팬톡 대시보드] 버튼 삭제\n취소/환불 : 구분 값 팬톡AI전체취소 추가', author: '최수빈', reviewer: '-' });
for (const r of spec.revisions) if (typeof r.changes === 'string' && r.changes.includes('\n')) r.changes = r.changes.split('\n');
// 연동 설정 마커 1(팬톡 대시보드) 삭제로 번호가 1씩 당겨짐 : 다른 시트의 이동 링크 · 흐름 번호 보정
const shift = (o) => { if (Array.isArray(o)) o.forEach(shift); else if (o && typeof o === 'object') {
  if (o.sheet === 'link-main' && ['default', 'prep', 'done', 'off'].includes(o.state) && typeof o.n === 'number' && o.n >= 2) o.n -= 1;
  for (const v of Object.values(o)) shift(v); } };
const byId = Object.fromEntries(spec.chapters.map((c) => [c.id, c]));
const FLOW = JSON.parse(JSON.stringify(byId['ch-admin'].sheets[0].blocks.flow));
shift(FLOW);
const fl = (name) => FLOW.find((f) => f.name === name);
const todo = fl('팬톡 요청 확인').steps[0];
Object.assign(todo, { label: '블로그페이 [AI 업무 목록]의 [팬톡 해야 할 일] 클릭', sheet: 'req-hist', state: 'default', n: 3 });
const chk = fl('API 호출 건 확인');
Object.assign(chk.steps[0], { label: '[팬톡 AI > AI 업무 목록 > 처리 이력]에서 처리 기간 · 처리구분으로 조회', sheet: 'req-hist', state: 'hist', n: 2 });
FLOW.splice(FLOW.indexOf(chk), 0, { name: '접수 건 확인', steps: [
  { label: '[팬톡 AI > AI 업무 목록]의 [접수 리스트] 탭에서 접수 기간 · 접수구분으로 조회', sheet: 'req-hist', state: 'default', n: 4 },
  { label: '[상세보기] 클릭 후 변경 내용 확인', sheet: 'req-detail', state: 'default', n: 5 },
] });
shift(spec.chapters.filter((c) => c.id !== 'ch-admin'));
byId['ch-admin'].sheets = [linkSheet, reqHist, reqDet, cancelSheet];
const swap = (o) => { if (Array.isArray(o)) o.forEach(swap); else if (o && typeof o === 'object') { for (const [k, v] of Object.entries(o)) {
  if (typeof v === 'string') o[k] = v.replace('블로그페이 [팬톡 대시보드] 버튼으로 새 탭 진입', '블로그페이 AI 업무 목록의 [팬톡 해야 할 일] 버튼으로 새 탭 진입').replace('블로그페이 처리 내역에도 남음', '블로그페이 AI 업무 목록에도 남음');
  else swap(v); } } };
swap(spec.chapters);
const setFlow = (o) => { if (Array.isArray(o)) o.forEach(setFlow); else if (o && typeof o === 'object') { for (const [k, v] of Object.entries(o)) { if (k === 'flow' && (Array.isArray(v) || v === null)) o[k] = FLOW; else setFlow(v); } } };
setFlow(spec.chapters);
const clean = (o) => { if (Array.isArray(o)) o.forEach((x, i) => { if (typeof x === 'string') o[i] = fixS(x); else clean(x); }); else if (o && typeof o === 'object') for (const [k, v] of Object.entries(o)) { if (typeof v === 'string') o[k] = fixS(v); else clean(v); } };
const fixS = (s) => s.replace(/내역 상세/g, 'AI 업무 상세').replace(/[«»]/g, '');
clean(spec);
const used = new Set(); JSON.stringify(spec, (k, v) => { if (k === 'image' && typeof v === 'string') used.add(path.basename(v)); return v; });
for (const f of used) if (!fs.existsSync(`${V}/screens/${f}`)) throw new Error('missing screen ' + f);
for (const f of fs.readdirSync(`${V}/screens`)) if (!used.has(f)) fs.rmSync(`${V}/screens/${f}`);
fs.writeFileSync(path.join(V, 'spec.json'), JSON.stringify(spec, null, 1));
console.log('spec.json', fs.statSync(path.join(V, 'spec.json')).size, 'images', used.size);
