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
  const r = sh('node', ['tools/capture/shot.mjs', srcOf(name), out, 'pc', String(h)], { CAP_W: String(o.W) });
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
  { sel: '#btnDash', title: '버튼 - 팬톡 대시보드', lines: ['클릭 시 팬톡 대시보드로 이동 (연결 전에는 비활성)'] },
  { sel: '#uState', title: '사용여부 - 사용 전 / 준비 중 / 사용 중 / 꺼짐', lines: [{ t: '4가지 상태로 노출', sub: ['{{사용 전}} : 동의 전, 또는 연결을 해제한 상태', '{{준비 중}} : 동의를 마쳤고 팬톡에서 [적용하기]를 누르기 전', '{{사용 중}} : 팬톡 AI가 쇼핑몰 문의에 응대하는 상태', '{{꺼짐}} : 블로그페이 또는 팬톡에서 끈 상태. 연결과 설정은 유지'] }, '어느 상태에서든 해제하면 {{사용 전}}으로 돌아가며, 해제 후에는 안내 한 줄을 함께 노출'],
    ...(st === 'before' ? { cases: [{ label: '처음' }, { label: '해제 후', name: LK + 'revoked', sel: '*#uState, #uNote' }] } : {}) },
  { sel: linked ? '#btnUnlink' : '#btnLink', title: '버튼 - 연동하기 / 연동해제', lines: linked ? ['클릭 시 연동해제 확인 알림 노출', go('알림 → ', { sheet: 'link-main', state: 'revoke', label: '연동해제 알림' })] : ['클릭 시 연동 약관 동의 팝업 노출', go('팝업 → ', { sheet: 'link-main', state: 'consent', label: '팬톡 AI 연동 동의' }), ...(st === 'prep' ? ['{{준비 중}}에서 누르면 팬톡 연동 화면을 이어서 열지 확인 필요'] : [])] },
  { sel: linked ? '*#cState, #cRec, #btnTerms' : '#cState', title: '연동약관 - 미동의 / 동의완료', lines: linked || st === 'prep' ? ['약관 버전·시각 노출', '[약관 보기] 클릭 시 약관 팝업 노출', go('팝업 → ', { sheet: 'link-main', state: 'terms', label: '약관 보기' })] : ['약관 버전·시각 노출'] },
  { sel: '#btnAgent', title: '버튼 - 설정 변경', lines: ['클릭 시 팬톡 AI 업무 설정 화면을 새 탭으로 노출 (연결 전에는 비활성)', go('새 탭 → ', { sheet: 'ag-task', state: 'change', label: 'AI 업무 설정' })] },
  { sel: '#cAllow', title: 'AI 업무 설정', lines: ['팬톡에 저장된 AI 업무 설정을 읽기 전용으로 노출', 'AI 업무 9개마다 처리 방식을 노출', '처리 방식은 {{사용 안함}} · {{요청 접수만}} · {{자동 처리}} 3가지', '자동 처리 한도는 상점 전체에 같은 금액을 노출 (연결 전에는 {{미설정}})', '한도를 넘는 요청은 요청 접수로 처리'] },
  { sel: '#cHist', title: '연동 변경 이력', lines: ['연동·연동해제 이력 기록'] },
  ...(st === 'on' ? [{ sel: '#btnOff', title: '버튼 - 팬톡AI 끄기', lines: ['클릭 시 {{꺼짐}}으로 전환하고 팬톡에 알림', '꺼도 연결과 AI 업무 설정은 유지'] }] : []),
  ...(st === 'off' ? [{ sel: '#btnOn', title: '버튼 - 팬톡AI 켜기', lines: ['클릭 시 동의·연결을 다시 하지 않고 {{사용 중}}으로 전환하고 팬톡에 알림'] }] : []),
  ];
};
const linkQ = [
  { k: 'AI 업무 처리 범위 동의', v: '동의 팝업의 **AI가 대신 처리할 일** 목록(블로그페이 3차 API 9개 기준)은 팬톡 답변(12-15)에 따른 구성이며, 선택한 업무만 팬톡 설정에서 처리 방식을 고를 수 있음. 선택하지 않은 업무는 {{사용 안함}}으로 잠김. **선택 저장값·최소 선택 개수** 확인 필요' },
  { k: '연동 상태 4종', v: '팬톡 답변(12-15) 6절의 상태 4종을 따름. **끄기·켜기 버튼 문구, {{준비 중}}에서의 버튼 동작, 끈 것을 팬톡에 알리는 방법(알림 / 팬톡 조회)** 확인 필요' },
  { k: '챗봇 설치 코드', v: '판매자가 팬톡 설치 코드를 넣는 **블로그페이 외부스크립트의 위치와 안내 방식** 확인 필요' },
  { k: '3차 API 오픈 일정', v: '3차 API가 열리는 시점에 따라 **AI 업무별 처리 방식이 실제로 동작하는 시점**이 달라지므로 일정 확인 필요' },
  { k: '팬톡 화면 여는 방식', v: '팬톡 답변은 팬톡 화면을 **새 탭**으로 여는 안을 제안함(아이프레임은 미검증). 새 탭 / 새 탭 중 **어느 방식으로 할지** 확인 필요' },
];
const linkStates = [
  mk('default', '사용 전', LK + 'before', ADM, linkItems('before')),
  mk('prep', '준비 중', LK + 'prep', ADM, linkItems('prep')),
  mk('done', '사용 중', LK + 'done', ADM, linkItems('on')),
  mk('off', '꺼짐', LK + 'off', ADM, linkItems('off')),
  mk('consent', '팬톡 AI 연동 동의', LK + 'consent', ADM, [
    { sel: '#ckRange', title: '체크박스 - AI가 대신 처리할 일', lines: ['AI 업무 9개 중 팬톡 AI가 접수·처리할 수 있는 업무를 선택', '전체 선택 가능', '선택하지 않은 업무는 팬톡 업무 설정에서 {{사용 안함}}으로 고정'] },
    { sel: '#tbox', title: '약관 본문', lines: [] },
    { sel: '#ckGroup', title: '체크박스 - 동의', lines: ['전체 동의', '팬톡 AI 연동 이용약관 동의', '구매자 개인정보의 처리 위탁 동의', '구매자 개인정보의 국외 이전 동의'], cases: [{ label: '미체크' }, { label: '전체 체크', name: LK + 'consent-on', map: { 2: ['#ckGroup', '#mOkBtn'] }, sel: '#ckGroup' }] },
    { sel: '#mCancelBtn', title: '버튼 - 취소', lines: [] },
    { sel: '#mOkBtn', title: '버튼 - 동의하고 연동하기', lines: ['클릭 시 팝업 닫고 팬톡 에이전트 팝업 노출 (미동의시 비활성)', go('팝업 → ', { sheet: 'ag-login', state: 'default', label: '팬톡 가입·로그인' })] },
    { sel: '#mClose', title: '버튼 - 닫기', lines: [] },
  ]),
  mk('approve', '팬톡에서 연결 시', LK + 'approve', ADM, [
    { sel: '#apvNote', title: '안내 문구', lines: ['팬톡 설정 > 워크스페이스 > 연동에서 [연결하기]를 눌러 들어온 경우에 노출', '팬톡 화면에서 새 탭으로 열림'] },
    { sel: '#ckRange', title: '체크박스 - AI가 대신 처리할 일', lines: ['동의 팝업과 같은 구성'] },
    { sel: '#ckGroup', title: '체크박스 - 동의', lines: ['동의 팝업과 같은 구성'] },
    { sel: '#mCancelBtn', title: '버튼 - 취소', lines: ['클릭 시 창을 닫고 팬톡 연동 화면으로 돌아감'] },
    { sel: '#mOkBtn', title: '버튼 - 승인하고 연동하기', lines: ['클릭 시 동의를 저장하고 팬톡 연동 화면(새 탭)으로 이동 (미동의시 비활성)', go('이동 화면 → ', { sheet: 'ag-login', state: 'default', label: '팬톡 로그인' })] },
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

// ───────── 요청 관리 ─────────
const L = 'd-req-';
const stc = (id) => `#${id} td:nth-child(7)`, who = (id) => `#${id} td:nth-child(8)`;
const listQ = [
  { k: '요청 상태 3종 저장', v: '본부장 기획안은 요청 상태 6종(승인 대기·직접 처리 필요·처리 완료·수동 완료·반려됨·처리 불가)이며, 이 기획은 **처리 대기 · 처리 완료 · 처리 불가 3종 + 처리 주체 + 사유**로 바뀜. **저장 방식과 팬톡에 전달하는 값** 개발 확인 필요' },
  { k: '직접 처리 후 상태 반영', v: '판매자가 블로그페이 주문 상세에서 주문을 직접 처리했을 때 요청 상태가 **자동으로 바뀌는지**, [처리 완료]를 눌러야만 바뀌는지 개발 확인 필요' },
];
const listStates = [
  mk('default', '목록', L + 'list', { ...ADM, H: 1900 }, [
    { sel: '#sumBar', title: '상태별 건수', lines: [{ t: '상태별 건수를 노출', sub: ['총 요청건수', '처리 대기', '처리 완료', '처리 불가'] }, '건수 클릭 시 해당 상태의 요청만 목록에 노출하며 총 요청건수 클릭 시 전체 요청 노출'] },
    { sel: '#search', title: '검색 조건', lines: ['요청 기간(기본 최근 1개월), 요청 유형, 처리 방식, 상태, 주문번호 · 접수번호 · 상품명으로 조회', '[검색] 클릭 시 조건에 맞는 요청만 노출'] },
    { sel: '#btnExcel', title: '버튼 - 엑셀 다운로드', lines: ['클릭 시 목록을 엑셀 파일로 내려받음', '연락처 · 상세주소 · 환불 계좌번호는 가림 처리 상태로 저장'] },
    { sel: '#selSort', title: '정렬', lines: [{ t: '선택한 기준으로 목록 순서 변경', sub: ['접수일시 최신순 · 접수일시 오래된순', '주문번호 최신순 · 주문번호 오래된순'] }, '기본은 {{접수일시 최신순}}'] },
    { sel: stc('r1'), title: '요청상태', lines: ['요청의 처리 상태를 태그로 노출하고 태그 아래에 사유를 노출', '{{처리 대기}} : 판매자가 직접 처리하기를 기다리는 건. 사유는 {{요청 접수만}} 또는 {{자동 처리 한도 초과}}', '{{처리 완료}} : AI가 자동 처리했거나 판매자가 직접 처리한 건', '{{처리 불가}} : 처리할 수 없어 끝난 건. 사유는 {{실행 실패}} 또는 {{판매자 거절}}'],
      cases: [{ label: '처리 대기' }, { label: '한도 초과', sel: stc('r2') }, { label: '처리 완료', sel: stc('r3') }, { label: '처리 불가 - 실행 실패', sel: stc('r10') }, { label: '처리 불가 - 판매자 거절', sel: stc('r11') }] },
    { sel: who('r1'), title: '처리 주체', lines: ['요청을 처리한 주체를 노출하며 처리 전 건은 -로 노출', '{{AI 자동}} : 자동 처리한 건', '{{관리자 아이디 일부}} : 판매자가 [처리 완료] · [처리 불가]로 처리한 건', '{{시스템}} : 자동 처리 중 주문 상태 확인에서 처리하지 못한 건'],
      cases: [{ label: '-' }, { label: 'AI 자동', sel: who('r3') }, { label: '판매자', sel: who('r7') }, { label: '시스템', sel: who('r10') }] },
    { sel: '#bCr1', title: '버튼 - 처리 완료', lines: ['처리 대기 건에만 노출', '클릭 시 처리 완료 확인 창 노출', go('확인 창 → ', { sheet: 'req-list', state: 'done', label: '처리 완료 확인' })] },
    { sel: '#bUr1', title: '버튼 - 처리 불가', lines: ['처리 대기 건에만 노출', '클릭 시 처리 불가 사유 입력 창 노출', go('입력 창 → ', { sheet: 'req-list', state: 'unable', label: '처리 불가 등록' })] },
    { sel: '#bDr1', title: '버튼 - 상세보기', lines: ['모든 건에 노출', '클릭 시 요청 상세 화면으로 이동', go('이동 화면 → ', { sheet: 'req-detail', state: 'default', label: '요청 상세' })] },
    { sel: '#r1 td:nth-child(3) a', title: '주문번호', lines: ['클릭 시 해당 주문의 주문 정보 화면으로 이동'] },
  ]),
  mk('done', '처리 완료', L + 'done', { ...ADM, H: 1000 }, [
    { sel: '#mNo', title: '버튼 - 취소', lines: ['클릭 시 창만 닫힘'] },
    { sel: '#mYes', title: '버튼 - 확인', lines: ['클릭 시 요청이 {{처리 완료}}로 변경되고 처리 주체가 판매자로 노출되어 목록에 반영', '이 버튼은 주문을 변경하지 않음'] },
  ]),
  mk('unable', '처리 불가', L + 'unable', { ...ADM, H: 1000 }, [
    { sel: '#mSel', title: '사유 선택', lines: [{ t: '사유 목록 중 1개 선택', sub: ['이미 출고(송장 등록)됨', '취소 · 반품 불가 상품', '변경 주소 오류', '기타 판매자 거절'] }] },
    { sel: '#mTxt', title: '상세 안내', lines: ['필수 입력', '비워 두고 [처리 불가]를 누르면 사유를 입력하라는 안내가 노출되고 저장되지 않음', '입력한 사유는 처리 이력에 저장되고 주문자 안내에 사용'] },
    { sel: '#mNo', title: '버튼 - 취소', lines: ['클릭 시 창만 닫힘'] },
    { sel: '#mYes', title: '버튼 - 처리 불가', lines: ['클릭 시 요청이 {{처리 불가}}로 변경되고 사유가 {{판매자 거절}}로 노출되어 목록에 반영', '주문은 변경되지 않음'] },
  ]),
];
const reqList = { id: 'req-list', tab: '요청 관리', icon: 'layout', title: '요청 관리', menuPath: '팬톡 AI > 요청 관리 · /controller/fantalk/actionRequests', kind: 'new',
  intro: ['팬톡 AI가 접수한 주문 관련 요청을 판매자가 확인하고 직접 처리하는 화면'], devices: { pc: { states: listStates }, mobile: null }, annotations: [],
  blocks: { policyHtml: 'policy/req-list.html', flow: null, questions: listQ } };

// ───────── 처리 이력 ─────────
const HL = 'd-hist-';
const hc = (r, n) => `#${r} td:nth-child(${n})`;
const histStates = [
  mk('default', '목록', HL + 'list', { ...ADM, H: 1400 }, [
    { sel: '#search', title: '검색 조건', lines: ['요청 기간(기본 최근 1개월), 처리 주체, 열람 여부, 주문번호 · 접수번호 · 변경 항목으로 조회', '[검색] 클릭 시 조건에 맞는 이력만 노출'],
      cases: [{ label: '전체' }, { label: '열람', name: HL + 'read', sel: '#search' }] },
    { sel: '#btnExcel', title: '버튼 - 엑셀 다운로드', lines: ['클릭 시 처리 이력을 엑셀 파일로 내려받음', '연락처 · 상세주소 · 환불 계좌번호는 가림 처리 상태로 저장'] },
    { sel: '#selSort', title: '정렬', lines: [{ t: '선택한 기준으로 목록 순서 변경', sub: ['처리일시 최신순 · 처리일시 오래된순', '주문번호 최신순 · 주문번호 오래된순'] }, '기본은 {{처리일시 최신순}}'] },
    { sel: hc('h1', 6), title: '요청상태', lines: ['요청의 처리 상태를 태그로 노출하고 태그 아래에 사유를 노출', '{{처리 대기}} · {{처리 완료}} · {{처리 불가}} 3가지'],
      cases: [{ label: '처리 대기' }, { label: '처리 완료', sel: hc('h3', 6) }, { label: '처리 불가', sel: hc('h7', 6) }] },
    { sel: hc('h1', 7), title: '처리 주체', lines: ['요청을 처리한 주체를 노출', '처리 대기 건은 {{-}}로 노출', '시스템이 판단해 처리 불가로 종료한 건은 {{시스템}}으로 노출'],
      cases: [{ label: '-' }, { label: 'AI 자동', sel: hc('h3', 7) }, { label: '판매자', sel: hc('h6', 7) }] },
    { sel: hc('h1', 8), title: '결과전송', lines: ['팬톡에 처리 결과를 보냈는지 노출'],
      cases: [{ label: '전송 대기' }, { label: '전송 완료', sel: hc('h3', 8) }] },
    { sel: hc('h1', 9), title: '개인정보 열람', lines: ['개인정보가 포함된 요청에 노출', '관리자가 요청 상세에서 [개인정보 보기]를 누른 건은 {{열람}}, 누르지 않은 건은 {{미열람}}으로 노출'],
      cases: [{ label: '미열람' }, { label: '열람', sel: hc('h5', 9) }] },
    { sel: '#tblList', title: '이력 목록', lines: ['접수 건별 최근 처리 결과를 처리일시 최신순으로 노출'],
      cases: [{ label: '이력 있음' }, { label: '검색 결과 없음', name: HL + 'empty', sel: '#emptyMsg' }, { label: '이력 없음', name: HL + 'none', sel: '#emptyMsg' }] },
    { sel: '#bDh1', title: '버튼 - 상세보기', lines: ['클릭 시 요청 상세 화면으로 이동', go('이동 화면 → ', { sheet: 'req-detail', state: 'default', label: '요청 상세' })] },
  ]),
];
const reqHist = { id: 'req-hist', tab: '처리 이력', icon: 'doc-check', title: '처리 이력', menuPath: '팬톡 AI > 처리 이력 · /controller/fantalk/auditLogs', kind: 'new',
  intro: ['자동 처리를 포함한 모든 요청의 처리 결과와 개인정보 열람 이력을 확인하는 화면'], devices: { pc: { states: histStates }, mobile: null }, annotations: [],
  blocks: { policyHtml: 'policy/req-hist.html', flow: null, questions: [] } };

// ───────── 요청 상세 ─────────
const DL = 'd-det-';
const autoH = (name) => { const m = measure(name, { 1: ['#btnBack'] }, { ...ADM, H: 2400 })[0]; return Math.ceil((m.y + m.h) / 100 * 2400) + 70; };
const dO = (k) => ({ ...ADM, H: autoH(DL + k) });
const typeCases = [
  { label: '주문 정보 변경' },
  ...[['주문 전체취소', 'wait-cancel'], ['주문 부분취소', 'wait-part'], ['주문 부분취소 철회', 'wait-withdraw'], ['교환/반품 신청', 'wait-exch'],
    ['환불 계좌 입력', 'wait-acct'], ['현금영수증 발급', 'wait-rcpt'], ['현금영수증 취소', 'wait-rcptc'], ['정기결제 구독 취소', 'wait-sub']].map(([label, k]) => ({ label, name: DL + k, sel: '#cChg', o: dO(k) })),
];
const PIIB = { sel: '#btnPii', title: '버튼 - 개인정보 보기', lines: ['연락처 · 상세주소 · 환불 계좌번호 · 신분확인번호가 포함된 요청에만 노출', '클릭 시 가림 처리된 값을 원래 값으로 노출하고 버튼 문구가 {{개인정보 숨기기}}로 변경', '[개인정보 숨기기] 클릭 시 다시 가림 처리', '열람한 관리자 · 일시는 처리 이력에 기록'],
  cases: [{ label: '기본' }, { label: '열람 후', name: DL + 'wait-info-open', sel: '#btnPii', o: dO('wait-info-open') }] };
const TLN = { sel: '#cTl', title: '처리 이력', lines: ['요청 접수부터 자동 처리 · 직접 처리 · 결과 전송 · 개인정보 열람까지 처리자 · 처리일시 · 처리내용을 시간순으로 노출'] };
const BACK = { sel: '#btnBack', title: '버튼 - 목록', lines: ['클릭 시 진입한 목록(요청 관리 또는 처리 이력)으로 돌아감'] };
const WHO = { sel: '#who', title: '처리 주체', lines: ['요청을 처리한 주체를 노출', '{{AI 자동}} · {{판매자 직접(관리자 아이디 일부)}} · {{시스템}}', '처리 전 건은 {{-}}로 노출'] };
const detStates = [
  mk('default', '처리 대기', DL + 'wait-info', dO('wait-info'), [
    { sel: '#btnUnable', title: '버튼 - 처리 불가', lines: ['클릭 시 처리 불가 정보 입력 창 노출', go('입력 창 → ', { sheet: 'req-list', state: 'unable', label: '처리 불가' })] },
    { sel: '#btnDone', title: '버튼 - 처리 완료', lines: ['클릭 시 처리 완료 확인 창 노출', go('확인 창 → ', { sheet: 'req-list', state: 'done', label: '처리 완료' })] },
    { sel: '#ordNo', title: '주문번호', lines: ['클릭 시 해당 주문의 주문 정보 화면으로 이동', '판매자는 이 주문 화면에서 요청 내용을 직접 처리'] },
    { sel: '#stVal', title: '요청상태', lines: ['요청의 현재 처리 상태를 노출', '자동 처리 한도를 넘은 건은 {{자동 처리 한도 초과}} 태그를 함께 노출'],
      cases: [{ label: '처리 대기', }, { label: '한도 초과', name: DL + 'wait-over', sel: '#stVal', o: dO('wait-over') }] },
    { ...WHO, lines: ['요청을 처리한 주체를 노출', '처리 대기 건은 {{-}}로 노출'] },
    { sel: '#cChg', title: '변경 내용', lines: ['요청 유형별로 항목 / 변경 전 / 변경 요청 내용을 노출'], cases: typeCases },
    PIIB, TLN, BACK,
  ]),
  mk('result', '처리 결과', DL + 'done-seller', dO('done-seller'), [
    { sel: '#stVal', title: '요청상태', lines: ['{{처리 완료}} · {{처리 불가}} 중 처리 결과를 노출'],
      cases: [{ label: '처리 완료 - 판매자 직접' }, { label: '처리 완료 - AI 자동', name: DL + 'done-auto', o: dO('done-auto') },
        { label: '처리 불가 - 실행 실패', name: DL + 'fail-ship', o: dO('fail-ship'), map: { 1: ['#stVal'], 2: ['#rsn'], 3: ['#who'] } },
        { label: '처리 불가 - 판매자 거절', name: DL + 'fail-seller', o: dO('fail-seller'), map: { 1: ['#stVal'], 2: ['#rsn'], 3: ['#who'] } }] },
    { sel: '#rsn', title: '처리사유', lines: ['{{처리 불가}} 건은 시스템이 판단한 사유 또는 판매자가 입력한 사유를 노출', '그 외 상태는 -로 노출'], showCase: '1:2' },
    { ...WHO, lines: ['{{AI 자동}} · {{판매자 직접(관리자 아이디 일부)}} · {{시스템}} 중 처리한 주체를 노출'], showCase: '1:2' },
    { ...PIIB, cases: undefined, lines: ['개인정보가 포함된 요청에 노출', '클릭 시 가림 처리된 값을 원래 값으로 노출하며 열람한 관리자 · 일시는 처리 이력에 기록'] },
    TLN, BACK,
  ]),
];
const reqDet = { id: 'req-detail', tab: '요청 상세', icon: 'layout-split', title: '요청 상세', menuPath: '팬톡 AI > 요청 관리 · 처리 이력 > 요청 상세 · /controller/fantalk/actionDetail/{접수번호}', kind: 'new',
  intro: ['요청 관리 · 처리 이력 목록에서 건을 눌러 열리는 화면. 변경 내용 · 처리 이력을 확인하고 처리 대기 건은 여기서 처리'], devices: { pc: { states: detStates }, mobile: null }, annotations: [],
  blocks: { policyHtml: '', flow: null, questions: [] } };

// ───────── 팬톡 연동 화면 (새 탭, 현행 팬톡 화면 기준) ─────────
// ───────── 팬톡 에이전트 팝업 ─────────
const HDR = '[data-testid="onboarding-header-journey"]';
const STEPS = (name) => ({ sel: HDR, title: '진행 단계', lines: [`계정 연결 → 워크스페이스 → 업무 설정 → 자료 준비 → 답변 테스트 5단계 중 현재 단계(${name})를 상단에 노출`] });
const TTL = (title, desc) => ({ sel: '*#ttl, #sub', title: '제목 · 안내 문구', lines: [copy(title + '\n' + desc)] });
const taskQ = [
  { k: 'AI 업무 구성', v: '팬톡 답변(12-15)에 따라 **블로그페이 3차 API 1개 = 1줄, 9줄**로 구성함. 팬톡 내부 묶음 이름은 사용하지 않음' },
  { k: '동의한 업무만 선택', v: '블로그페이 동의 팝업에서 **선택하지 않은 업무**는 이 화면에서 {{사용 안함}}으로 잠김(화면은 전체 동의 기준). 잠금 표시 방식 팬톡 확인 필요' },
  { k: '설정 저장값 · 전달 방식', v: '선택한 처리 방식·금액 한도·설정 버전을 **블로그페이에 전달하는 API 형식과 거절 코드**는 협의 중(팬톡 답변 ④)' },
  { k: '주문 전체취소·부분취소 범위', v: '자동 처리는 **미입금 무통장 주문만 바로 취소**하고 나머지는 요청 접수로 받는다는 팬톡 답변(6번 API)이 있음. 화면 문구 반영 여부 확인 필요' },
];
const AGSTEP = STEPS('3 / 5 · 업무 설정');
const LEGI = () => ({ sel: '#legend', title: '처리 방식 안내', lines: ['처리 방식 3가지를 안내', '{{사용 안함}} : AI의 해당 업무 처리 제한', '{{요청 접수만}} : 요청 접수까지만 수행', '{{자동 처리}} : 조건이 맞으면 AI가 바로 처리'] });
const TBLI = () => ({ sel: '#groups', title: 'AI 업무 · 처리 방식 표', lines: ['AI 업무 9개마다 처리 방식 1개를 선택', '블로그페이 동의 팝업에서 선택한 업무는 {{요청 접수만}}으로 시작', '자동 처리를 선택하면 한도 입력이 필수'] });
const WARNI = () => ({ sel: '#warn', title: '자동 처리 주의 안내', lines: ['자동 처리를 선택한 업무가 1개 이상일 때만 노출', copy('자동 처리를 선택한 업무는 AI가 바로 처리합니다. 처리 범위와 한도를 다시 확인하세요.')] });
const LIMI = (n, ls) => ({ sel: '#limit', title: '자동 처리 한도', lines: ls });
const AGRI = () => ({ sel: '#agree', title: '체크박스 - 처리 동의', lines: ['{{사용 안함}}이 아닌 업무가 1개 이상이면 체크해야 저장·다음 진행 가능', '체크하지 않으면 저장·다음 버튼 비활성'] });
const taskStates = [
  mk('first', '최초 연동', 'ft-task-first', POP, [AGSTEP, { sel: '*#ttl, #sub', title: '제목 · 안내 문구', lines: [copy('AI 업무 설정\nAI에 맡길 업무와 업무별 처리 방식을 선택해 주세요.')] }, LEGI(), TBLI(),
    LIMI(5, ['자동 처리를 선택한 업무가 없으면 입력 불가']), AGRI(),
    { sel: '#btnNext', title: '버튼 - 다음', lines: ['클릭 시 설정을 저장하고 자료 준비 화면으로 이동', go('이동 화면 → ', { sheet: 'ag-prep', state: 'run', label: '자료 준비' })] }]),
  mk('set', '선택 입력', 'ft-task-set', POP, [AGSTEP, { sel: '*#ttl, #sub', title: '제목 · 안내 문구', lines: [copy('AI 업무 설정\nAI에 맡길 업무와 업무별 처리 방식을 선택해 주세요.')] }, LEGI(), TBLI(), WARNI(),
    LIMI(6, ['자동 처리를 하나라도 선택하면 필수 입력 (예 : 50,000원)', '상점 전체에 같은 금액을 적용하며, 한도를 넘는 요청은 요청 접수로 처리']), AGRI(),
    { sel: '#btnNext', title: '버튼 - 다음', lines: ['클릭 시 설정을 저장하고 자료 준비 화면으로 이동'] }]),
  mk('change', '설정 변경', 'ft-task-change', POP, [{ sel: '*#ttl, #sub', title: '제목 · 안내 문구', lines: ['블로그페이 [설정 변경] 또는 팬톡 [AI 업무 설정]으로 진입하며 이 화면만 노출 (진행 단계 없음)'] }, LEGI(), TBLI(), WARNI(),
    LIMI(5, ['저장된 한도를 노출, 자동 처리 업무가 없으면 입력 불가']), AGRI(),
    { sel: '#btnCancel', title: '버튼 - 취소', lines: ['클릭 시 변경 내용을 버리고 탭을 닫음'] },
    { sel: '#btnSave', title: '버튼 - 저장', lines: ['클릭 시 변경 내용을 저장하고 블로그페이 연동 설정의 AI 업무 설정에 반영', '다른 곳에서 설정이 먼저 바뀌었으면 알림 노출', go('알림 → ', { sheet: 'ag-task', state: 'conflict', label: '설정이 먼저 바뀐 경우' })] }]),
  mk('conflict', '설정 충돌 알림', 'ft-task-conflict', POP, [
    { sel: '#cfMsg', title: '알림 문구', lines: [copy('설정 변경 안내\n최신 설정이 반영되어 입력하신 내용은 저장되지 않았습니다.\n변경된 설정을 확인한 후 다시 저장해 주세요.')] },
    { sel: '#cfOk', title: '버튼 - 확인', lines: ['클릭 시 알림이 닫히고 최신 설정으로 화면을 갱신 (입력하던 변경은 버림)'] }], { group: '알림' }),
];
const agTask = { id: 'ag-task', tab: '업무 설정', icon: 'layout', title: 'AI 업무 설정', menuPath: '팬톡 에이전트 > AI 업무 설정 (새 탭)', kind: 'new',
  intro: ['AI가 처리할 업무 9개의 처리 방식과 자동 처리 한도를 정하는 화면', '연동 완료 후 블로그페이 [설정 변경]이나 팬톡 [AI 업무 설정]을 눌러도 이 화면이 열림'],
  devices: { pc: { states: taskStates }, mobile: null }, annotations: [], blocks: { policyHtml: 'policy/agent-task.html', flow: null, questions: taskQ } };



const wsStates = [
  mk('default', '선택', 'ft-ws', { ...POP, hSel: '#wsList', pad: 200 }, [STEPS('2 / 5 · 워크스페이스'), TTL('워크스페이스 선택', '쇼핑몰의 고객 문의를 관리할 워크스페이스를 선택해 주세요.'),
    { sel: '#wsOn', title: '워크스페이스 - 연결됨', lines: ['이 상점과 이미 연결된 워크스페이스는 [이 쇼핑몰에 연결됨] 태그 노출', '클릭 시 저장된 설정을 불러오고 자료 준비 · 답변 테스트를 건너뛰어 연동 완료 화면으로 이동', go('이동 화면 → ', { sheet: 'ag-done', label: '팬톡 AI 연동 완료' })] },
    { sel: '#wsOff', title: '워크스페이스 - 미연결', lines: ['팬톡 계정의 다른 워크스페이스 노출', '클릭 시 이 상점을 연결하고 AI 업무 설정 화면으로 이동', go('이동 화면 → ', { sheet: 'ag-task', state: 'first', label: 'AI 업무 설정' })] },
    { sel: '#wsNew', title: '행 - 새 워크스페이스 만들기', lines: ['클릭 시 새 워크스페이스 만들기 창 노출', go('팝업 → ', { sheet: 'ag-ws', state: 'new', label: '새로 만들기' })] }]),
  mk('new', '새로 만들기', 'ft-ws-new', { ...POP, hSel: '#wsList', pad: 200 }, [
    { sel: '#wsName', title: '이름', lines: ['워크스페이스 이름 입력 (기본값 상점명, 필수 입력은 이름 1개)'] },
    { sel: '#wsCancel', title: '버튼 - 취소', lines: ['클릭 시 창 닫힘'] },
    { sel: '#wsMake', title: '버튼 - 만들고 연결하기', lines: ['클릭 시 워크스페이스를 만들어 이 상점에 연결하고 AI 업무 설정 화면으로 이동'] }], { group: '팝업' }),
];
const agWs = { id: 'ag-ws', tab: '워크스페이스', icon: 'grid', title: '워크스페이스 선택', menuPath: '팬톡 연동 > 워크스페이스 선택 (새 탭)', kind: 'new',
  intro: ['이 상점의 고객 문의를 받을 워크스페이스를 선택하거나 새로 만드는 화면'], devices: { pc: { states: wsStates }, mobile: null }, annotations: [], blocks: { policyHtml: 'policy/agent-ws.html', flow: null, questions: [] } };

const prepStates = [
  mk('run', '생성 중', 'ft-prep-run', POP, [STEPS('4 / 5 · 자료 준비'), TTL('AI 답변 자료 준비', '쇼핑몰 정보를 바탕으로 고객 문의에 필요한 답변 자료를 만들고 있어요.'),
    { sel: '#prog', title: '진행 상태', lines: ['블로그페이 쇼핑몰 주소를 자동으로 사용하며, 이 화면에 들어오면 자료 준비가 자동으로 시작', '쇼핑몰 정보 읽기 → 주제별 답변 자료 만들기 순서로 단계별 상태를 노출'] },
    { sel: '#note', title: '안내 문구', lines: [copy('자료 준비는 자동으로 시작돼요. 건너뛰어도 연동은 계속할 수 있어요.')] },
    { sel: '#btnSkip', title: '버튼 - 건너뛰기', lines: ['클릭 시 자료 준비를 중단하고 AI 답변 테스트 화면으로 이동', go('이동 화면 → ', { sheet: 'ag-test', state: 'default', label: 'AI 답변 테스트' })] }]),
  mk('done', '생성 완료', 'ft-prep-done', POP, [STEPS('4 / 5 · 자료 준비'), TTL('AI 답변 자료 준비', '쇼핑몰 정보를 바탕으로 답변 자료를 만들었어요.'),
    { sel: '#prog', title: '생성 결과', lines: ['읽은 페이지 수와 만든 자료 수를 단계별로 노출'] },
    { sel: '#note', title: '안내 문구', lines: [copy('만든 자료는 팬톡 지식 센터에서 확인하고 고칠 수 있어요.')] },
    { sel: '#btnSkip', title: '버튼 - 건너뛰기', lines: ['클릭 시 AI 답변 테스트 화면으로 이동'] },
    { sel: '#btnTest', title: '버튼 - 답변 테스트하기', lines: ['클릭 시 AI 답변 테스트 화면으로 이동', go('이동 화면 → ', { sheet: 'ag-test', state: 'default', label: 'AI 답변 테스트' })] }]),
];
const agPrep = { id: 'ag-prep', tab: '자료 준비', icon: 'book', title: 'AI 답변 자료 준비', menuPath: '팬톡 에이전트 > AI 답변 자료 준비 (새 탭)', kind: 'new',
  intro: ['쇼핑몰 정보를 읽어 AI 답변 자료를 자동으로 만드는 화면'], devices: { pc: { states: prepStates }, mobile: null }, annotations: [],
  blocks: { policyHtml: 'policy/agent-prep.html', flow: null, questions: [
    { k: '자료 생성 시간', v: '상품·페이지가 많은 상점에서 **자료 생성에 걸리는 시간**과, 쇼핑몰 정보를 읽지 못한 경우(접속 불가·비공개 쇼핑몰)의 **실패·지연 안내와 재시도 방식** 팬톡 확인 필요' },
    { k: '건너뛴 경우', v: '자료 준비를 건너뛴 뒤 **지식 센터에서 자료를 만드는 방식**과 답변 테스트에서의 안내 팬톡 확인 필요' }] } };

const testItems = (sub) => [STEPS('5 / 5 · 답변 테스트'), TTL('AI 답변 테스트', '쇼핑몰에 적용하기 전에 AI의 답변을 미리 확인해 주세요.'),
  { sel: '#intro', title: '안내', lines: ['추천 질문을 누르거나 직접 입력해 AI의 답변을 확인', '테스트 대화는 실제 고객에게 보이지 않음'] },
  { sel: '#wdg [role="group"]', title: '추천 질문', lines: ['배송 / 교환 / 환불 질문을 칩으로 노출', '클릭 시 해당 질문으로 테스트 대화 시작'] },
  { sel: '#wdg div[class*="min-h-[240px]"]', title: '테스트 대화', lines: sub },
  { sel: '#btnApply', title: '버튼 - 적용하기', lines: ['클릭 시 쇼핑몰에 적용하고 연동 완료 화면으로 이동', '테스트를 하지 않아도 누를 수 있음', go('이동 화면 → ', { sheet: 'ag-done', label: '팬톡 AI 연동 완료' })] }];
const testStates = [
  mk('default', '테스트 전', 'ft-test-0', { ...POP, hSel: '#grid', pad: 60 }, testItems(['고객에게 보이는 챗봇과 같은 모양으로 노출', '직접 입력해 질문할 수도 있음'])),
  mk('q1', '일반 문의', 'ft-test-1', { ...POP, hSel: '#grid', pad: 60 }, testItems(['준비된 자료를 바탕으로 한 AI 답변을 노출'])),
  mk('q2', '교환·환불', 'ft-test-2', { ...POP, hSel: '#grid', pad: 60 }, testItems(['교환·환불 문의는 AI가 처리하지 않고 담당자에게 전달한다고 답변', '담당자 전달 상태를 {{상담원 확인 필요}} 태그로 노출'])),
];
const agTest = { id: 'ag-test', tab: '답변 테스트', icon: 'layout-split', title: 'AI 답변 테스트', menuPath: '팬톡 에이전트 > AI 답변 테스트 (새 탭)', kind: 'new',
  intro: ['준비된 자료로 AI가 어떻게 답하는지 질문해 보고 연동을 적용하는 화면'], devices: { pc: { states: testStates }, mobile: null }, annotations: [],
  blocks: { policyHtml: 'policy/agent-test.html', flow: null, questions: [] } };

const doneStates = [
  mk('default', '연동 완료', 'ft-done', { ...POP, hSel: '#btnBack', pad: 120 }, [
    TTL('팬톡 AI 연동이 완료됐어요', '이제 쇼핑몰에서 팬톡 AI가 고객 문의에 응대해요.'),
    { sel: '#res', title: '연동 결과', lines: ['연동한 쇼핑몰과 단계별 결과(업무 설정 · 자료 준비 · 답변 테스트)를 노출'] },
    { sel: '#btnBack', title: '버튼 - 블로그페이로 돌아가기', lines: ['클릭 시 새 탭이 닫히고 블로그페이 연동 설정에서 {{사용 중}} 확인', go('복귀 화면 → ', { sheet: 'link-main', state: 'done', n: 2, label: '사용 중' })] }]),
];
const agDone = { id: 'ag-done', tab: '연동 완료', icon: 'doc-check', title: '팬톡 AI 연동 완료', menuPath: '팬톡 에이전트 > 팬톡 AI 연동 완료 (새 탭)', kind: 'new',
  intro: ['연동 적용을 마치고 블로그페이로 돌아가는 화면'], devices: { pc: { states: doneStates }, mobile: null }, annotations: [], blocks: { policyHtml: '', flow: null, questions: [] } };

const authQ = [{ k: '이메일 · 전화번호 인증', v: '팬톡 가입·로그인에 **이메일 · 전화번호 인증을 유지하는지** 팬톡 확인 필요' }];
const authStates = [
  mk('default', '로그인', 'ft-login', { ...POP, H: 860 }, [
        { sel: '#btnGoogle', title: '버튼 - 구글로 계속하기', lines: ['클릭 시 구글 계정으로 로그인하고 워크스페이스 선택 화면으로 이동'] },
    { sel: '*#f0, #f1', title: '이메일 · 비밀번호', lines: ['팬톡 계정의 이메일과 비밀번호 입력', '[비밀번호를 잊으셨나요?] 클릭 시 팬톡의 비밀번호 찾기로 이동', '[로그인 상태 유지] 체크 시 로그인 상태를 유지'] },
    { sel: '#btnSubmit', title: '버튼 - 로그인', lines: ['클릭 시 로그인 후 워크스페이스 선택 화면으로 이동', go('이동 화면 → ', { sheet: 'ag-ws', state: 'default', label: '워크스페이스 선택' })] },
    { sel: '#lnkOther', title: '링크 - 무료로 가입하기', lines: [go('클릭 시 회원가입 화면으로 전환 → ', { sheet: 'ag-login', state: 'signup', label: '회원가입' })] }]),
  mk('signup', '회원가입', 'ft-signup', { ...POP, H: 1100 }, [
        { sel: '#btnGoogle', title: '버튼 - 구글로 계속하기', lines: ['클릭 시 구글 계정으로 가입하고 워크스페이스 선택 화면으로 이동'] },
    { sel: '*#f0, #f1, #f2, #f3', title: '이름 · 이메일 · 비밀번호', lines: ['이름, 이메일, 비밀번호, 비밀번호 확인 입력', '비밀번호는 8자 이상, 대문자·소문자·숫자 포함'] },
    { sel: '#terms', title: '약관 동의', lines: ['[모두 동의합니다] 체크 시 아래 항목 모두 체크', '(필수) 서비스 이용약관 · (필수) 개인정보 수집·이용 동의는 체크해야 가입 가능', '(선택) 항목은 체크하지 않아도 가입 가능', '각 항목의 › 클릭 시 약관 내용 확인'] },
    { sel: '#btnSubmit', title: '버튼 - 가입하기', lines: ['클릭 시 계정을 만들고 워크스페이스 선택 화면으로 이동', go('이동 화면 → ', { sheet: 'ag-ws', state: 'default', label: '워크스페이스 선택' })] },
    { sel: '#lnkOther', title: '링크 - 로그인', lines: [go('클릭 시 로그인 화면으로 전환 → ', { sheet: 'ag-login', state: 'default', label: '로그인' })] }]),
];
const agLogin = { id: 'ag-login', tab: '가입·로그인', icon: 'login', title: '가입·로그인', menuPath: '팬톡 > 가입·로그인 · fantalk.im/auth/login · /auth/register (새 탭)', kind: 'new',
  intro: ['팬톡 계정으로 로그인하거나 새로 가입하는 화면. 가입은 구글 · 이메일 2가지', '블로그페이에서 연동을 시작한 경우 팬톡 연동 새 탭의 첫 화면으로 노출'],
  devices: { pc: { states: authStates }, mobile: null }, annotations: [], blocks: { policyHtml: 'policy/agent-login.html', flow: null, questions: authQ } };


// ───────── 팬톡 관리자 ─────────
// 최초 진입 · 체크리스트 — 메뉴 개편안 v1.0 의 화면을 그대로 사용
const OB = (id, label, img, marks, annotations) => ({ id, label, image: `screens/${img}.webp`, marks, annotations });
const OB1 = { n: 1, x: 76.51, y: 1.05, w: 8.59, h: 6.32 };
const OBH = T(1, { title: '헤더 · 체크리스트', lines: ['모든 화면 헤더에서 열 수 있으며, 필수 설정 진행 현황(완료 항목/3)을 표시'] });
const ftOb = { id: 'ft-ob', tab: '최초 진입·체크리스트', icon: 'doc-check', title: '최초 진입·체크리스트', menuPath: '팬톡 > 응대 > 받은 문의 (최초 진입)', kind: 'new',
  intro: ['팬톡 메뉴 구조 개편안 v1.0의 최초 진입·체크리스트 화면. 블로그페이에서 연동해 들어온 워크스페이스는 필수 설정 값이 자동 또는 추천값으로 채워진 상태로 시작'],
  devices: { pc: { states: [
    OB('first', '최초 진입', 'ft-ob-first', [OB1, { n: 2, x: 23.12, y: 8.42, w: 76.41, h: 90.53 }], [OBH, T(2, { title: '최초 진입 빈 상태', lines: ['연결된 채널이 없으면 문의 목록이 비어 있고, [체크리스트 열기] 버튼을 노출'] })]),
    OB('open', '체크리스트 열기', 'ft-ob-open', [OB1, { n: 2, x: 72.19, y: 9.74, w: 26.53, h: 80.52 }], [OBH, T(2, { title: '체크리스트 패널', lines: ['필수 설정 3개와 AI 응대 설정(선택) 3개를 노출. 항목을 누르면 안내 화면으로 이동하고, 완료하면 체크됨', '[최소 설정을 마쳤어요] 버튼은 필수 3개를 완료하면 활성화'] })]),
    OB('part', '필수 3개 완료', 'ft-ob-part', [OB1, { n: 2, x: 72.19, y: 9.74, w: 26.53, h: 80.52 }], [OBH, T(2, { title: '체크리스트 패널', lines: ['필수 3개를 완료하면 [최소 설정을 마쳤어요] 버튼이 활성화', '버튼을 누르면 헤더 체크리스트 버튼과 최초 진입 화면의 안내 버튼이 더 이상 표시되지 않으며, AI 응대 설정이 남아 있어도 동일'] })]),
    OB('guide', '항목 안내', 'ft-ob-guide', [{ n: 1, x: 41.65, y: 47.76, w: 39.03, h: 50.26 }, { n: 2, x: 82.27, y: 48.95, w: 15.94, h: 28.16 }], [
      T(1, { title: '강조 영역', lines: ['항목을 누르면 해당 설정 화면에 어두운 배경을 깔고, 설정해야 할 영역만 밝게 강조'] }), T(2, { title: '안내 카드', lines: ['설정할 내용을 안내하고, 우측 상단 X로 닫을 수 있음'] })]),
  ] }, mobile: null }, annotations: [],
  blocks: { policyHtml: 'policy/ft-ob.html', flow: null, questions: [
    { k: '추천값 기준', v: '블로그페이 연동으로 들어온 워크스페이스의 **필수 설정 추천값 기준**(예 : 상점 운영시간을 상담원 응대 시간 추천값으로 쓸 수 있는지) 팬톡 확인 필요' },
    { k: '상담원 연결 요청 받기', v: '현행 온보딩의 상담원 연결 요청 받기(메일·텔레그램·자동 배정)가 저장되는 **현행 설정 화면**을 개발에 확인해야 함' }] } };


const FI = { W: 1568, q: 82, H: 760 };
const ftIntQ = [
  { k: '블로그페이 연동 위치', v: '현행 연동 화면의 **연결된 앱** 영역에 블로그페이를 추가하는 안(페이앱 운영센터와 같은 형태)으로 제안함. 위치·명칭 확인 필요' },
  { k: '팬톡에서 시작하는 연동', v: '[블로그페이 연동하기]는 블로그페이 연동 승인 화면(블로그페이 화면)을 새 탭으로 엶. **연동 인증 방식은 미정**이라 팬톡이 정한 뒤 개발(팬톡 답변)' },
  { k: '연동 해제', v: '팬톡 [연동 해제]를 누르면 연결을 끊고 블로그페이에 해제를 알림(팬톡 답변 기준). **확인 창 문구와 해제 후 블로그페이 표시**는 연동 상태 결정에 따라 확인 필요' },
  { k: '여러 워크스페이스', v: '이 화면은 현재 워크스페이스 기준이므로 **같은 상점을 다른 워크스페이스에서 연동하려 할 때의 안내** 확인 필요' },
];
const ftIntItems = (on) => on ? [
  { sel: '#blogCard', title: '블로그페이 연동 카드', lines: ['블로그페이 상점과 연결된 경우에만 노출', '연결 상태 · 연결 상점 · 쇼핑몰 주소 · 연결 일시를 노출'] },
  { sel: '#blogBox', title: 'AI 업무 설정 안내', lines: ['AI 업무 설정 변경이 블로그페이 관리자에도 반영된다는 안내'] },
  { sel: '#btnUnlink', title: '버튼 - 연동 해제', lines: ['클릭 시 연동 해제 확인 후 연결을 끊고 블로그페이에 해제를 알림'] },
  { sel: '#btnTask', title: '버튼 - AI 업무 설정', lines: ['클릭 시 AI 업무 설정 화면을 새 탭으로 노출', '저장하면 블로그페이 연동 설정에 반영', go('새 탭 → ', { sheet: 'ag-task', state: 'change', label: 'AI 업무 설정' })] },
  { sel: '#btnOpen', title: '링크 - 블로그페이 관리자', lines: ['클릭 시 블로그페이 관리자를 새 탭으로 열기'] },
] : [
  { sel: '#btnBlog', title: '버튼 - 블로그페이 연동하기', lines: ['클릭 시 블로그페이 연동 승인 화면을 새 탭으로 노출', '연결된 블로그페이 상점이 없을 때만 노출', go('새 탭 → ', { sheet: 'link-main', state: 'approve', label: '블로그페이 연동 승인' })] },
  { sel: '#apps', title: '연결된 앱', lines: ['연결된 앱 영역에서 블로그페이를 연동 · 해제 · 설정'] },
];
const ftLink = { id: 'ft-link', tab: '연동', icon: 'link', title: '연동 > 블로그페이', menuPath: '팬톡 > 설정 > 서비스 설정 > 연동 · fantalk.im/user/settings/integrations', kind: 'new',
  intro: ['현행 팬톡 서비스 설정 > 연동 화면의 연결된 앱 영역에서 블로그페이 연동을 시작하고 AI 업무 설정으로 이동하는 화면. 블로그페이에서 시작하는 연동과 같은 결과를 만듦'],
  devices: { pc: { states: [mk('on', '연결됨', 'ft-int-on', FI, ftIntItems(true)), mk('off', '연결 안 됨', 'ft-int-off', FI, ftIntItems(false))] }, mobile: null }, annotations: [],
  blocks: { policyHtml: 'policy/ft-link.html', flow: null, questions: ftIntQ } };

// ───────── 사용자 전체 흐름 ─────────
const FULL_FLOW = [
  { name: '블로그페이에서 연동', steps: [
    { label: '블로그페이 [팬톡AI > 연동 설정] 진입', sheet: 'link-main', state: 'default', n: 2 },
    { label: '[팬톡AI 연동하기] 클릭', sheet: 'link-main', state: 'default', n: 3 },
    { label: 'AI가 대신 처리할 일 · 약관 동의 후 [동의하고 연동하기] 클릭', sheet: 'link-main', state: 'consent', n: 5 },
    { label: '팬톡 로그인 (로그인되어 있으면 생략)', sheet: 'ag-login', state: 'default', n: 3 },
    { label: '계정이 없으면 회원가입 (구글 · 이메일)', sheet: 'ag-login', state: 'signup', n: 4 },
    { label: '워크스페이스 선택', sheet: 'ag-ws', state: 'default', n: 3 },
    { label: '새 워크스페이스 만들고 연결', sheet: 'ag-ws', state: 'new', n: 3 },
    { label: 'AI 업무별 처리 방식 선택', sheet: 'ag-task', state: 'first', n: 4 },
    { label: '자동 처리 한도 입력 후 [다음] 클릭', sheet: 'ag-task', state: 'set', n: 8 },
    { label: '자료 자동 생성', sheet: 'ag-prep', state: 'run', n: 3 },
    { label: '생성 결과 확인 후 [답변 테스트하기] 클릭', sheet: 'ag-prep', state: 'done', n: 5 },
    { label: '질문을 골라 답변 확인', sheet: 'ag-test', state: 'q1', n: 4 },
    { label: '[적용하기] 클릭', sheet: 'ag-test', state: 'q2', n: 6 },
    { label: '팬톡 AI 연동 완료 확인 후 [확인] 클릭', sheet: 'ag-done', state: 'default', n: 3 },
    { label: '블로그페이 연동 설정에 사용 중 표시', sheet: 'link-main', state: 'done', n: 2 },
    { label: '팬톡 설치 코드를 외부스크립트에 넣으면 쇼핑몰에 챗봇 버튼 노출', sheet: 'buyer-chat', state: 'shop', n: 1 },
  ] },
  { name: '팬톡에서 연동', steps: [
    { label: '팬톡 [설정 > 워크스페이스 > 연동] 진입', sheet: 'ft-link', state: 'off', n: 2 },
    { label: '블로그페이 [연결하기] 클릭', sheet: 'ft-link', state: 'off', n: 1 },
    { label: '블로그페이 연동 승인 화면에서 처리할 일 · 약관 확인 후 [승인하고 연동하기] 클릭', sheet: 'link-main', state: 'approve', n: 5 },
    { label: '팬톡 로그인 → 워크스페이스 → AI 업무 설정 (이후 자료 준비 · 답변 테스트 · 완료는 같은 흐름)', sheet: 'ag-login', state: 'default', n: 3 },
  ] },
  { name: '연결된 워크스페이스', steps: [
    { label: '이미 연결된 워크스페이스 선택 (자료 준비·답변 테스트 생략)', sheet: 'ag-ws', state: 'default', n: 3 },
    { label: '저장된 설정으로 연동 완료', sheet: 'ag-done', state: 'default', n: 2 },
  ] },
  { name: '업무 설정 변경', steps: [
    { label: '블로그페이 [설정 변경] 또는 팬톡 [AI 업무 설정] 클릭', sheet: 'link-main', state: 'done', n: 5 },
    { label: 'AI 업무별 처리 방식 변경', sheet: 'ag-task', state: 'change', n: 3 },
    { label: '[저장] 클릭', sheet: 'ag-task', state: 'change', n: 8 },
    { label: '다른 곳에서 설정이 먼저 바뀐 경우 충돌 안내', sheet: 'ag-task', state: 'conflict', n: 1 },
  ] },
  { name: '연동 해제', steps: [
    { label: '블로그페이 [팬톡AI 연동해제] 또는 팬톡 [연동 해제] 클릭', sheet: 'link-main', state: 'done', n: 3 },
    { label: '연동해제 확인 후 해제', sheet: 'link-main', state: 'revoke', n: 3 },
  ] },
  { name: '팬톡 관리자 최초 진입', steps: [
    { label: '팬톡 최초 진입 (응대 > 받은 문의)', sheet: 'ft-ob', state: 'first', n: 2 },
    { label: '체크리스트 열기', sheet: 'ft-ob', state: 'open', n: 2 },
    { label: '항목 선택 후 안내 화면에서 설정', sheet: 'ft-ob', state: 'guide', n: 1 },
    { label: '필수 3개 완료 후 [최소 설정을 마쳤어요] 클릭', sheet: 'ft-ob', state: 'part', n: 2 },
  ] },
  { name: '직접 처리 완료', steps: [
    { label: '처리 대기 건 확인 후 블로그페이 주문 상세에서 직접 처리', sheet: 'req-list', state: 'default', n: 7 },
    { label: '[처리 완료] 클릭 후 처리 완료 확인', sheet: 'req-list', state: 'done', n: 2 },
  ] },
  { name: '처리 불가 등록', steps: [
    { label: '처리 대기 건에서 [처리 불가] 클릭', sheet: 'req-list', state: 'default', n: 8 },
    { label: '처리 불가 사유 입력 후 [처리 불가] 클릭', sheet: 'req-list', state: 'unable', n: 4 },
  ] },
  { name: '요청 상세 확인', steps: [
    { label: '요청 관리 목록에서 [상세보기] 클릭', sheet: 'req-list', state: 'default', n: 9 },
    { label: '요청 상세에서 변경 내용 · 처리 이력 확인', sheet: 'req-detail', state: 'default', n: 6 },
    { label: '[목록] 클릭 후 요청 관리 목록으로 이동', sheet: 'req-detail', state: 'default', n: 9 },
  ] },
  { name: '처리 이력 확인', steps: [
    { label: '[팬톡AI > 처리 이력] 진입 후 조건을 입력해 처리 이력 조회', sheet: 'req-hist', state: 'default', n: 1 },
    { label: '처리 이력에서 [상세보기] 클릭', sheet: 'req-hist', state: 'default', n: 9 },
    { label: '요청 상세 확인 후 [처리 이력] 목록으로 이동', sheet: 'req-detail', state: 'default', n: 9 },
  ] },
];

// ───────── 조립: v1.1-1 spec 을 기반으로 ─────────
fs.mkdirSync(`${V}/screens`, { recursive: true });
fs.mkdirSync(`${V}/policy`, { recursive: true });
for (const n of ['first', 'open', 'part', 'guide']) fs.copyFileSync(`${ROOT}/${MAT}/fantalk-src/ob-first-${n}.webp`, `${V}/screens/ft-ob-${n}.webp`);
const spec = JSON.parse(fs.readFileSync(path.join(V11_1, 'spec.json'), 'utf8'));
spec.version = '1.2'; spec.date = '2026-12-15';
spec.revisions.unshift({ version: 'v1.2', date: '2026-12-15', reason: '처리 방식·요청 상태 개편, 팬톡 답변 및 현행 팬톡 화면 반영', changes: '처리 방식 3단계(사용 안함·요청 접수만·자동 처리), 요청 상태 3종(처리 대기·처리 완료·처리 불가), AI 업무 9줄 설정과 처리 범위 동의, 팬톡 연동 화면(블로그페이 연동 시작·해제) 및 최초 진입·체크리스트 화면 추가', author: '최수빈', reviewer: '-' });
const byId = Object.fromEntries(spec.chapters.map((c) => [c.id, c]));
byId['ch-admin'].sheets = [linkSheet, reqList, reqHist, reqDet];
byId['ch-agent'].sheets = [agLogin, agWs, agTask, agPrep, agTest, agDone];
byId['ch-agent'].title = '팬톡 연동 (새 탭)';
spec.chapters.push({ id: 'ch-ft', title: '팬톡 관리자', icon: 'layout-split', divider: true, sheets: [ftOb, ftLink] });
const buyer = byId['ch-shop'].sheets[0];
for (const d of ['pc', 'mobile']) if (buyer.devices[d]) for (const st of buyer.devices[d].states) if (st.id === 'shop') {
  st.label = '챗봇 버튼 노출';
  for (const a of st.annotations) if (a.n === 1) a.lines = ['팬톡 설치 코드를 외부스크립트에 넣은 쇼핑몰 화면에 노출', '클릭 시 쇼핑몰 챗봇 노출'];
}
const setFlow = (o) => { if (Array.isArray(o)) o.forEach(setFlow); else if (o && typeof o === 'object') { for (const [k, v] of Object.entries(o)) { if (k === 'flow' && (Array.isArray(v) || v === null)) o[k] = FULL_FLOW; else setFlow(v); } } };
setFlow(spec.chapters);
const used = new Set(); JSON.stringify(spec, (k, v) => { if (k === 'image' && typeof v === 'string') used.add(path.basename(v)); return v; });
JSON.stringify(spec, (k, v) => { if (k === 'image' && typeof v === 'string') used.add(path.basename(v)); return v; });
for (const f of used) if (!fs.existsSync(`${V}/screens/${f}`) && fs.existsSync(`${V11_1}/screens/${f}`)) fs.copyFileSync(`${V11_1}/screens/${f}`, `${V}/screens/${f}`);
for (const f of fs.readdirSync(`${V}/screens`)) if (!used.has(f)) fs.rmSync(`${V}/screens/${f}`);
for (const f of ['agent-login', 'agent-ws', 'agent-prep', 'agent-test']) fs.copyFileSync(`${V11_1}/policy/${f}.html`, `${V}/policy/${f}.html`);
fs.writeFileSync(path.join(V, 'spec.json'), JSON.stringify(spec, null, 1));
console.log('spec.json', fs.statSync(path.join(V, 'spec.json')).size, 'images', used.size);
