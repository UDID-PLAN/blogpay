// v1.1 spec.json 생성: 목업 HTML 캡처 → webp, 마커 좌표 실측, 디스크립션 조립
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
const ROOT = path.resolve('../../../..'); // repo root
const REQ = path.resolve('../..');
const V = path.join(REQ, 'v1.1');
const AH = 1250, GH = 1000;
const sh = (c, a) => { const r = spawnSync(c, a, { encoding: 'utf8', cwd: ROOT, maxBuffer: 1 << 26, env: { ...process.env, SHOW_SCROLLBARS: '1' } }); return r; };
// 캡처 기준: 관리자 페이지 맨 아래(푸터 Copyright 하단)까지 — 모든 화면이 같은 기준으로 잘린다
const _fh = {};
const fullH = (name) => _fh[name] ??= (() => {
  const r = sh('node', ['tools/capture/measure.mjs', `requests/fantalk-admin-setting/materials/admin/real/${name}.html`, JSON.stringify({ 1: ['#footerArea'] }), '', '4000']);
  const m = /(\[\{.*\}\])\s*$/s.exec(r.stdout || ''); if (!m) throw new Error('footer ' + name + r.stderr);
  const f = JSON.parse(m[1])[0]; return Math.ceil((f.y + f.h) / 100 * 4000);
})();
const shot = (name, h0) => { const h = fullH(name); const out = `/tmp/${name}.png`; const r = sh('node', ['tools/capture/shot.mjs', `requests/fantalk-admin-setting/materials/admin/${name.startsWith('a-') ? 'real/' : ''}${name}.html`, out, 'pc', String(h)]); if (!fs.existsSync(out)) throw new Error('shot ' + name + r.stderr); sh('python3', ['-c', `from PIL import Image;Image.open('${out}').convert('RGB').save('${V}/screens/${name}.webp','WEBP',quality=88,method=6)`]); };
const measure = (name, map, h0) => { const h = fullH(name); const r = sh('node', ['tools/capture/measure.mjs', `requests/fantalk-admin-setting/materials/admin/${name.startsWith('a-') ? 'real/' : ''}${name}.html`, JSON.stringify(map), '', String(h)]); const m = /(\[\{.*\}\])\s*$/s.exec(r.stdout || ''); if (!m) throw new Error('measure ' + name + ' ' + r.stdout + r.stderr); return JSON.parse(m[1]); };
const S = (name, h, sel, extra = {}) => { // 상태 이미지·마커 생성
  shot(name, h);
  const marks = measure(name, Object.fromEntries(Object.entries(sel).map(([n, v]) => [n, Array.isArray(v) ? v : [v]])), h);
  return { image: `screens/${name}.webp`, marks, ...extra };
};
const opens = (marks, o) => marks.map(m => (o[m.n] ? { ...m, opens: o[m.n] } : m));
const copy = (t) => ({ t: '문구', copy: t });
const go = (t, g) => ({ t, go: g });


// ───────── 블로그페이 관리자 : 연동 설정 ─────────
const admSel = (extra) => ({ 1: '#btnDash', 2: '#uState', 4: '#cState', 5: '#btnAgent', 6: '#cAllow', 7: '#cHist', ...extra });
const T = (n, rest) => ({ n, ...rest });
const stDefault = S('a-link-before', AH, admSel({ 3: '#btnLink' }));
stDefault.marks = opens(stDefault.marks, { 3: 'consent' });
const stDone = S('a-link-done', AH, admSel({ 3: '#btnUnlink', 4: ['#cState', '#cRec', '#btnTerms'] }));
const stTerms = S('a-link-terms', AH, { 1: '#tbox', 2: '#tCloseBtn' });
const csRevoked = S('a-link-revoked', AH, { 4: ['#cState', '#cRec'] });
const stConsent = S('a-link-consent', AH, { 1: '#tbox', 2: '#ckGroup', 3: '#mCancelBtn', 4: '#mOkBtn', 5: '#mClose' });
const stConsentOn = S('a-link-consent-on', AH, { 2: '#ckGroup', 4: '#mOkBtn' });
const stRevoke = S('a-link-revoke', AH, { 1: '#nMsg', 2: '#mCancel', 3: '#mOk' });
const HISTORY = T(7, { title: '연동 변경 이력', lines: ['연동·연동해제 기록을 수정할 수 없는 이력으로 노출', '변경 일시 / 약관 버전 / 변경 내용 / 관리자 / 비고 순서이며 관리자 아이디는 앞 3자만 노출', '이력이 없으면 {{변경 이력이 없습니다.}} 노출'] });
const ALLOW = (extra) => T(6, { title: 'AI 업무 설정 (읽기 전용)', lines: ['팬톡 에이전트에서 저장한 업무별 처리 방식과 자동 처리 한도를 표로 노출', '이 화면에서는 수정할 수 없고 변경은 [설정 변경]으로 진행', extra] });

// ───────── 사용자 전체 흐름 (모든 화면 시트 하단에 동일하게 노출) — 블로그페이 관리자 · 팬톡 에이전트 · 쇼핑몰을 넘나든다. label은 전체에서 중복 없이.
const FULL_FLOW = [
  { name: '최초 연동', steps: [
    { label: '블로그페이 [팬톡AI > 연동 설정] 진입', sheet: 'link-main', state: 'default', n: 2 },
    { label: '[팬톡AI 연동하기] 클릭', sheet: 'link-main', state: 'default', n: 3 },
    { label: '연동 약관 동의 후 [동의하고 연동하기] 클릭', sheet: 'link-main', state: 'consent', n: 4 },
    { label: '팬톡 로그인 (로그인되어 있으면 생략)', sheet: 'ag-login', state: 'default', n: 6 },
    { label: '계정이 없으면 회원가입', sheet: 'ag-login', state: 'signup', n: 7 },
    { label: '워크스페이스 선택', sheet: 'ag-ws', state: 'default', n: 3 },
    { label: '새 워크스페이스 만들고 연결', sheet: 'ag-ws', state: 'new', n: 3 },
    { label: 'AI 업무별 처리 방식 선택', sheet: 'ag-task', state: 'first', n: 4 },
    { label: '자동 처리 한도 입력 후 [다음] 클릭', sheet: 'ag-task', state: 'set', n: 7 },
    { label: '자료 생성', sheet: 'ag-prep', state: 'run', n: 3 },
    { label: '생성 결과 확인 후 [답변 테스트하기] 클릭', sheet: 'ag-prep', state: 'done', n: 5 },
    { label: '질문을 골라 답변 확인', sheet: 'ag-test', state: 'q1', n: 4 },
    { label: '[적용하기] 클릭', sheet: 'ag-test', state: 'q2', n: 6 },
    { label: '팬톡 AI 연동 완료 확인 후 [확인] 클릭', sheet: 'ag-done', state: 'default', n: 3 },
    { label: '블로그페이 연동설정 연동완료 표시', sheet: 'link-main', state: 'done', n: 2 },
    { label: '쇼핑몰에 팬톡 챗봇 버튼 노출', sheet: 'buyer-chat', state: 'shop', n: 1 },
    { label: '구매자가 개인정보 수집·이용에 동의하고 상담 시작', sheet: 'buyer-chat', state: 'consent', n: 1 },
  ] },
  { name: '연결된 워크스페이스', steps: [
    { label: '이미 연결된 워크스페이스 선택 (자료 준비·답변 테스트 생략)', sheet: 'ag-ws', state: 'default', n: 3 },
    { label: '저장된 설정으로 연동 완료', sheet: 'ag-done', state: 'default', n: 2 },
  ] },
  { name: '업무 설정 변경', steps: [
    { label: '연동 설정에서 [설정 변경] 클릭', sheet: 'link-main', state: 'done', n: 5 },
    { label: 'AI 업무별 처리 방식 변경', sheet: 'ag-task', state: 'change', n: 3 },
    { label: '[저장] 클릭', sheet: 'ag-task', state: 'change', n: 7 },
    { label: '다른 곳에서 설정이 먼저 바뀐 경우 충돌 안내', sheet: 'ag-task', state: 'conflict', n: 1 },
  ] },
  { name: '연동 해제', steps: [
    { label: '[팬톡AI 연동해제] 클릭', sheet: 'link-main', state: 'done', n: 3 },
    { label: '연동해제 확인 후 해제', sheet: 'link-main', state: 'revoke', n: 3 },
  ] },
];

const linkStates = [
  { id: 'default', label: '미연동', ...stDefault, annotations: [
    T(1, { title: '버튼 - 팬톡 대시보드', lines: ['미연동에서는 비활성', '연동완료에서 클릭 시 팬톡 대시보드로 이동'] }),
    T(2, { title: '팬톡 AI 사용 여부', lines: ['연동 상태 2종 : {{미연동}} / {{연동완료}}', '처음 진입한 상점은 {{미연동}}'] }),
    T(3, { title: '버튼 - 팬톡AI 연동하기', lines: ['클릭 시 연동 약관 동의 팝업 노출', '약관에 동의하면 팬톡 에이전트가 열리고, 에이전트를 끝까지 마치면 {{연동완료}}로 전환', go('팝업 → ', { sheet: 'link-main', state: 'consent', label: '팬톡 AI 연동 동의' })], opens: 'consent' }),
    T(4, { title: '연동 약관', lines: ['동의 상태 2종 : {{미동의}} / {{동의완료}}', '오른쪽에 약관 버전·시각·동의/동의철회 기록을 간단히 노출 (예 : v3.0 2026-12-01 11:00 동의)'],
      cases: [{ label: '동의 전' }, { label: '연동해제 후', image: csRevoked.image, marks: csRevoked.marks.filter(m => m.n === 4) }] }),
    T(5, { title: '버튼 - 설정 변경', lines: ['미연동에서는 비활성', '연동완료에서 클릭 시 팬톡 에이전트 팝업에서 AI 업무 설정 화면만 노출', go('이동 화면 → ', { sheet: 'ag-task', state: 'change', label: 'AI 업무 설정 (설정 변경)' })] }),
    ALLOW('미연동에서는 모든 업무가 {{사용 안함}}, 자동 처리 한도는 {{미설정}}으로 노출'),
    HISTORY,
  ] },
  { id: 'done', label: '연동완료', ...stDone, marks: opens(stDone.marks, { 3: 'revoke', 4: 'terms' }), annotations: [
    T(1, { title: '버튼 - 팬톡 대시보드', lines: ['클릭 시 팬톡 대시보드로 이동'] }),
    T(2, { title: '팬톡 AI 사용 여부', lines: ['{{연동완료}} 상태 노출'] }),
    T(3, { title: '버튼 - 팬톡AI 연동해제', lines: ['클릭 시 연동해제 확인 알림 노출'], opens: 'revoke' }),
    T(4, { title: '연동 약관', lines: ['{{동의완료}}와 약관 버전·동의 시각 노출 (예 : v3.0 2026-12-14 14:20 동의)', '[약관 보기] 클릭 시 동의한 약관 팝업 노출', '연동해제 시 동의도 함께 철회되어 {{미동의}}로 전환'], opens: 'terms' }),
    T(5, { title: '버튼 - 설정 변경', lines: ['클릭 시 팬톡 에이전트 팝업에서 AI 업무 설정 화면만 노출', go('이동 화면 → ', { sheet: 'ag-task', state: 'change', label: 'AI 업무 설정 (설정 변경)' })] }),
    ALLOW('연동할 때 저장한 값을 그대로 노출'),
    HISTORY,
  ] },
  { id: 'consent', label: '팬톡 AI 연동 동의', ...stConsent, annotations: [
    T(1, { title: '약관 본문', lines: ['약관 전문을 팝업 안 스크롤 영역에 노출'] }),
    T(2, { title: '체크박스 - 동의 (필수)', lines: ['[전체 동의합니다]와 필수 3종(팬톡 AI 연동 이용약관 / 구매자 개인정보의 처리 위탁 / 구매자 개인정보의 국외 이전) 노출', '전체 동의 체크 시 3종 모두 체크, 3종을 모두 체크하면 전체 동의도 체크, 하나라도 해제하면 전체 동의도 해제'],
      cases: [{ label: '미체크' }, { label: '전체 체크', image: stConsentOn.image, marks: stConsentOn.marks.filter(m => m.n === 2 || m.n === 4) }] }),
    T(3, { title: '버튼 - 취소', lines: ['클릭 시 팝업 닫힘, 미연동 유지'] }),
    T(4, { title: '버튼 - 동의하고 연동하기', lines: ['3종을 모두 체크해야 활성', '클릭 시 팝업을 닫고 팬톡 에이전트 노출', go('이동 화면 → ', { sheet: 'ag-login', state: 'default', label: '계정 연결' })] }),
    T(5, { title: '버튼 - 닫기(×)', lines: ['클릭 시 [취소]와 동일'] }),
  ] },
  { id: 'terms', label: '약관 보기', ...stTerms, annotations: [
    T(1, { title: '약관 본문', lines: ['동의한 약관 전문을 팝업 안 스크롤 영역에 노출 (읽기 전용)'] }),
    T(2, { title: '버튼 - 닫기', lines: ['클릭 시 팝업 닫힘 ([×]도 동일)'] }),
  ] },
  { id: 'revoke', label: '연동해제 확인', ...stRevoke, group: '알림', annotations: [
    T(1, { title: '알림 문구', lines: [copy('팬톡 AI 연동을 해제하시겠습니까?\nAI 상담 및 주문 처리가 중단되며 약관 동의도 철회됩니다.')] }),
    T(2, { title: '버튼 - 취소', lines: ['클릭 시 알림 닫힘, 연동완료 유지'] }),
    T(3, { title: '버튼 - 확인', lines: ['클릭 시 연동을 해제하고 {{미연동}} · {{미동의}}로 전환', '연동 변경 이력에 {{연동해제}} 기록', go('전환 화면 → ', { sheet: 'link-main', state: 'default', n: 4, case: '4:1', label: '연동해제 후' })] }),
  ] },
];

// ───────── 팬톡 에이전트 ─────────
const STEPS = T(1, { title: '진행 단계', lines: ['계정 연결 → 워크스페이스 → 업무 설정 → 자료 준비 → 답변 테스트 5단계 중 현재 단계를 강조'] });
const HD = (n, t, s) => T(n, { title: '제목 · 안내 문구', lines: [copy(t + '\n' + s)] });
const GM = JSON.parse(fs.readFileSync('agent-real/marks.json', 'utf8'));
const G = (name, extra = {}) => { // 실제 팬톡 페이지(DOM 편집) 캡처본 → webp, 마커는 캡처 시 실측한 값
  sh('python3', ['-c', `from PIL import Image;Image.open('${path.resolve('agent-real')}/${name}.png').convert('RGB').save('${V}/screens/${name}.webp','WEBP',quality=90,method=6)`]);
  return { image: `screens/${name}.webp`, marks: GM[name].map(([n, x, y, w, h]) => ({ n, x, y, w, h })), ...extra };
};
const login = G('g-login'), signup = G('g-signup'), ws = G('g-ws'), wsMax = G('g-ws-max'), wsNew = G('g-ws-new'), task0 = G('g-task-0'), task1 = G('g-task-1'), taskChg = G('g-task-change'), taskCf = G('g-task-conflict'), prepRun = G('g-prep-run'), prepDone = G('g-prep-done');
const t0 = G('g-test-0'), t1 = G('g-test-1'), t2 = G('g-test-2'), done = G('g-done');
const TT = { 1: ['팬톡 AI 시작하기', '팬톡 계정으로 로그인하거나 새 계정을 만들어 주세요.'], 2: ['워크스페이스 선택', '쇼핑몰의 고객 문의를 관리할 워크스페이스를 선택해 주세요.'], 3: ['AI 업무 설정', 'AI에 맡길 업무와 업무별 처리 방식을 선택해 주세요.'], 4: ['AI 답변 자료 준비', '쇼핑몰 정보를 바탕으로 고객 문의에 필요한 답변 자료를 생성합니다.'], 5: ['AI 답변 테스트', '쇼핑몰에 적용하기 전 AI의 답변을 미리 확인해 주세요.'], 6: ['팬톡 AI 연동 완료', '이제 쇼핑몰에서 팬톡 AI가 고객 문의에 응대합니다.'] };
const SHOP = T(3, { title: '연동 상점', lines: ['블로그페이에서 연동을 시작한 상점명과 쇼핑몰 주소 노출 (수정 불가)'] });
const WARN = (n) => T(n, { title: '자동 처리 주의 안내', lines: ['자동 처리를 선택한 업무가 1개 이상일 때만 노출', copy('자동 처리를 선택한 업무는 판매자 승인 없이 처리됩니다. 처리 범위와 한도를 다시 확인하세요.')] });
const LEGEND = (n) => T(n, { title: '처리 방식 안내', lines: ['처리 방식 4종의 뜻을 카드로 노출'] });

const agentSheets = [
  { id: 'ag-login', tab: '계정 연결', icon: 'login', title: '계정 연결', menuPath: '팬톡 에이전트 > 계정 연결 (팝업)', kind: 'new',
    intro: ['팬톡 계정으로 로그인하거나 새로 가입하는 화면'],
    states: [
      { id: 'default', label: '로그인', ...login, annotations: [STEPS, HD(2, ...TT[1]), SHOP,
        T(4, { title: '버튼 - 구글로 계속하기', lines: ['클릭 시 구글 계정으로 로그인하고 워크스페이스 선택 화면으로 이동'] }),
        T(5, { title: '이메일 · 비밀번호', lines: ['팬톡 계정의 이메일과 비밀번호 입력', '[비밀번호를 잊으셨나요?] 클릭 시 팬톡의 비밀번호 찾기로 이동', '[로그인 상태 유지] 체크 시 로그인 상태를 유지'] }),
        T(6, { title: '버튼 - 로그인', lines: ['클릭 시 로그인 후 워크스페이스 선택 화면으로 이동', go('이동 화면 → ', { sheet: 'ag-ws', state: 'default', label: '워크스페이스 선택' })] }),
        T(7, { title: '링크 - 무료로 가입하기', lines: [go('클릭 시 회원가입 화면으로 전환 → ', { sheet: 'ag-login', state: 'signup', label: '회원가입' })] }),
      ] },
      { id: 'signup', label: '회원가입', ...signup, annotations: [STEPS, HD(2, ...TT[1]), SHOP,
        T(4, { title: '버튼 - 구글로 계속하기', lines: ['클릭 시 구글 계정으로 가입하고 워크스페이스 선택 화면으로 이동'] }),
        T(5, { title: '이름 · 이메일 · 비밀번호', lines: ['이름, 이메일, 비밀번호, 비밀번호 확인 입력', '비밀번호는 8자 이상, 대문자·소문자·숫자 포함'] }),
        T(6, { title: '약관 동의', lines: ['[모두 동의합니다] 체크 시 아래 3종 모두 체크', '(필수) 서비스 이용약관 · (필수) 개인정보 수집·이용 동의는 체크해야 가입 가능', '(선택) 마케팅 정보 수신 동의는 체크하지 않아도 가입 가능', '각 항목의 › 클릭 시 약관 내용 확인'] }),
        T(7, { title: '버튼 - 가입하기', lines: ['클릭 시 계정을 만들고 워크스페이스 선택 화면으로 이동', go('이동 화면 → ', { sheet: 'ag-ws', state: 'default', label: '워크스페이스 선택' })] }),
        T(8, { title: '링크 - 로그인', lines: [go('클릭 시 로그인 화면으로 전환 → ', { sheet: 'ag-login', state: 'default', label: '로그인' })] }),
      ] },
    ],
    policy: 'policy/agent-login.html',
    flow: FULL_FLOW,
    questions: [] },
  { id: 'ag-ws', tab: '워크스페이스', icon: 'grid', title: '워크스페이스 선택', menuPath: '팬톡 에이전트 > 워크스페이스 선택 (팝업)', kind: 'new',
    intro: ['이 상점의 고객 문의를 받을 워크스페이스를 선택하거나 새로 만드는 화면'],
    states: [
      { id: 'default', label: '선택', ...ws, marks: opens(ws.marks, { 5: 'new' }), annotations: [STEPS, HD(2, ...TT[2]),
        T(3, { title: '워크스페이스 - 연결됨', lines: ['이 상점과 이미 연결된 워크스페이스는 [이 쇼핑몰에 연결됨] 태그 노출', '클릭 시 저장된 설정을 불러오고 자료 준비 · 답변 테스트를 건너뛰어 연동 완료 화면으로 이동', go('이동 화면 → ', { sheet: 'ag-done', label: '팬톡 AI 연동 완료' })] }),
        T(4, { title: '워크스페이스 - 미연결', lines: ['팬톡 계정의 다른 워크스페이스 노출', '클릭 시 이 상점을 연결하고 AI 업무 설정 화면으로 이동', go('이동 화면 → ', { sheet: 'ag-task', state: 'first', label: 'AI 업무 설정' })] }),
        T(5, { title: '행 - 새 워크스페이스 만들기', lines: ['클릭 시 새 워크스페이스 만들기 창 노출', '만들 수 있는 최대 개수에 도달하면 이 행 대신 안내 문구와 [팬톡 바로가기] 링크 노출'], opens: 'new',
          cases: [{ label: '기본' }, { label: '개수 한도 도달', image: wsMax.image, marks: wsMax.marks.filter(m => m.n === 5) }] }),
      ] },
      { id: 'new', label: '새로 만들기', ...wsNew, annotations: [
        T(1, { title: '이름', lines: ['워크스페이스 이름 입력 (기본값 상점명, 필수 입력은 이름 1개)'] }),
        T(2, { title: '버튼 - 취소', lines: ['클릭 시 창 닫힘'] }),
        T(3, { title: '버튼 - 만들고 연결하기', lines: ['클릭 시 워크스페이스를 만들어 이 상점에 연결하고 AI 업무 설정 화면으로 이동'] }),
      ] },
    ],
    policy: 'policy/agent-ws.html',
    flow: FULL_FLOW,
    questions: [] },
  { id: 'ag-task', tab: '업무 설정', icon: 'layout', title: 'AI 업무 설정', menuPath: '팬톡 에이전트 > AI 업무 설정 (팝업)', kind: 'new',
    intro: ['AI가 처리할 업무의 처리 방식과 자동 처리 한도를 정하는 화면', '연동 완료 후 블로그페이 [설정 변경]을 눌러도 이 화면이 열림'],
    states: [
      { id: 'first', label: '최초 연동', ...task0, annotations: [STEPS, HD(2, ...TT[3]), LEGEND(3),
        T(4, { title: 'AI 업무 · 처리 방식 표', lines: ['AI 업무마다 처리 방식 4가지 중 1개를 스위치 버튼으로 선택', '기본값은 모두 {{사용 안함}}'] }),
        T(5, { title: '자동 처리 한도', lines: ['자동 처리를 선택한 업무가 있을 때만 입력 가능'] }),
        T(6, { title: '버튼 - 다음', lines: ['클릭 시 설정을 저장하고 AI 답변 자료 준비 화면으로 이동', '모두 {{사용 안함}}이어도 이동 가능', go('이동 화면 → ', { sheet: 'ag-prep', state: 'run', label: 'AI 답변 자료 준비' })] }),
      ] },
      { id: 'set', label: '선택 입력', ...task1, annotations: [STEPS, HD(2, ...TT[3]), LEGEND(3),
        T(4, { title: 'AI 업무 · 처리 방식 표', lines: ['업무마다 스위치 버튼으로 처리 방식을 따로 선택'] }),
        WARN(5),
        T(6, { title: '자동 처리 한도', lines: ['자동 처리를 선택한 업무가 있어 입력 가능 (예 : 50,000원)'] }),
        T(7, { title: '버튼 - 다음', lines: ['클릭 시 설정을 저장하고 AI 답변 자료 준비 화면으로 이동'] }),
      ] },
      { id: 'change', label: '설정 변경', ...taskChg, annotations: [
        HD(1, ...TT[3]),
        T(2, { title: '처리 방식 안내', lines: ['처리 방식 4종의 뜻을 카드로 노출'] }),
        T(3, { title: 'AI 업무 · 처리 방식 표', lines: ['블로그페이 [설정 변경]으로 진입하며 이 화면만 노출 (진행 단계 없음)', '저장된 처리 방식을 선택한 상태로 보여 주고 업무마다 변경'] }),
        WARN(4),
        T(5, { title: '자동 처리 한도', lines: ['저장된 한도를 노출, 자동 처리 업무가 없으면 입력 불가'] }),
        T(6, { title: '버튼 - 취소', lines: ['클릭 시 변경 내용을 버리고 블로그페이로 돌아감'] }),
        T(7, { title: '버튼 - 저장', lines: ['클릭 시 변경 내용을 저장하고 블로그페이 연동 설정의 AI 업무 설정에 반영', '다른 곳에서 설정이 먼저 바뀌었으면 알림 노출', go('알림 → ', { sheet: 'ag-task', state: 'conflict', label: '설정이 먼저 바뀐 경우' })] }),
      ] },
      { id: 'conflict', label: '설정 충돌', ...taskCf, group: '알림', annotations: [
        T(1, { title: '알림 문구', lines: [copy('설정 변경 안내\n최신 설정이 반영되어 입력하신 내용은 저장되지 않았습니다.\n변경된 설정을 확인한 후 다시 저장해 주세요.')] }),
        T(2, { title: '버튼 - 확인', lines: ['클릭 시 알림이 닫히고 최신 설정으로 표를 갱신 (입력하던 변경은 버림)'] }),
      ] },
    ],
    policy: 'policy/agent-task.html',
    flow: FULL_FLOW,
    questions: [
      { k: '주문 전체취소 · 주문 부분취소 구분', v: '두 API의 요청 항목이 같고 응답만 다름(전체취소 = 취소된 주문번호 배열 / 부분취소 = 데이터 없음). **"전체"와 "부분"이 각각 어디까지를 말하는지** 명세서에 없어 확인 필요' },
      { k: '요청 후 주문 상태', v: '주문 부분취소 · 교환/반품 신청 · 주문 부분취소 철회 API를 호출하면 **주문 상태가 어떻게 바뀌는지** 명세서에 없어 확인 필요' },
    ] },
  { id: 'ag-prep', tab: '자료 준비', icon: 'book', title: 'AI 답변 자료 준비', menuPath: '팬톡 에이전트 > AI 답변 자료 준비 (팝업)', kind: 'new',
    intro: ['쇼핑몰 정보를 읽어 AI 답변 자료를 만들고, 필수 자료를 자동 승인하는 화면'],
    states: [
      { id: 'run', label: '생성 중', ...prepRun, annotations: [STEPS, HD(2, ...TT[4]),
        T(3, { title: '진행 상태', lines: ['쇼핑몰 정보 읽기 → 주제별 답변 자료 만들기 → 필수 자료 승인 순서로 진행 상태 노출', '쇼핑몰 주소는 블로그페이 쇼핑몰 주소를 자동으로 사용'] }),
      ] },
      { id: 'done', label: '생성 완료', ...prepDone, annotations: [STEPS, HD(2, ...TT[4]),
        T(3, { title: '생성 결과', lines: ['읽은 페이지 수, 만든 자료 수, 자동 승인 수 노출'] }),
        T(4, { title: '안내 - 나머지 자료 승인', lines: ['나머지 자료는 팬톡 지식 센터에서 확인하고 승인해 주세요.', '[지식 센터 바로가기] 클릭 시 팬톡 지식 센터로 이동', '자동 승인되지 않은 자료는 승인 전까지 AI 답변에 쓰이지 않음'] }),
        T(5, { title: '버튼 - 답변 테스트하기', lines: ['클릭 시 AI 답변 테스트 화면으로 이동', go('이동 화면 → ', { sheet: 'ag-test', state: 'default', label: 'AI 답변 테스트' })] }),
      ] },
    ],
    policy: 'policy/agent-prep.html',
    flow: FULL_FLOW,
    questions: [
      { k: '자료 생성 시간', v: '자료 생성이 **1분 안팎**에 끝나는지, 상품·페이지가 많은 상점에서는 얼마나 걸리는지 확인 필요 (생성 중에는 에이전트를 닫는 버튼 없이 진행 화면만 노출)' },
      { k: '자료 수집 실패', v: '쇼핑몰 정보를 읽지 못한 경우(접속 불가·비공개 쇼핑몰)와 생성이 길어지는 경우의 **실패·지연 안내와 재시도 방식** 확인 필요' },
    ] },
  { id: 'ag-test', tab: '답변 테스트', icon: 'layout-split', title: 'AI 답변 테스트', menuPath: '팬톡 에이전트 > AI 답변 테스트 (팝업)', kind: 'new',
    intro: ['준비된 자료로 AI가 어떻게 답하는지 질문해 보고 연동을 적용하는 화면'],
    states: [
      { id: 'default', label: '테스트 전', ...t0, annotations: [STEPS, HD(2, ...TT[5]),
        T(3, { title: '추천 질문', lines: ['배송 / 교환·환불 / 결제 질문을 칩으로 노출', '클릭 시 해당 질문으로 테스트 대화 시작'] }),
        T(4, { title: '테스트 대화', lines: ['고객에게 보이는 챗봇과 같은 모양으로 노출', '직접 입력해 질문할 수도 있음'] }),
        T(5, { title: '버튼 - 적용하기', lines: ['클릭 시 쇼핑몰에 적용하고 연동 완료 화면으로 이동', '테스트를 하지 않아도 누를 수 있음', go('이동 화면 → ', { sheet: 'ag-done', label: '팬톡 AI 연동 완료' })] }),
      ] },
      { id: 'q1', label: '일반 문의', ...t1, annotations: [STEPS, HD(2, ...TT[5]),
        T(3, { title: '추천 질문', lines: ['선택한 질문을 강조'] }),
        T(4, { title: '테스트 대화', lines: ['준비된 자료를 바탕으로 한 AI 답변 노출'] }),
        T(5, { title: '답변 근거', lines: ['답변에 사용한 자료명 노출'] }),
        T(6, { title: '버튼 - 적용하기', lines: ['클릭 시 쇼핑몰에 적용하고 연동 완료 화면으로 이동'] }),
      ] },
      { id: 'q2', label: '교환·환불', ...t2, annotations: [STEPS, HD(2, ...TT[5]),
        T(3, { title: '추천 질문', lines: ['선택한 질문을 강조'] }),
        T(4, { title: '테스트 대화', lines: ['교환·환불 문의는 AI가 처리하지 않고 담당자에게 전달한다고 답변'] }),
        T(5, { title: '상담원 확인 필요', lines: ['담당자 전달 상태를 {{상담원 확인 필요}} 태그로 노출'] }),
        T(6, { title: '버튼 - 적용하기', lines: ['클릭 시 쇼핑몰에 적용하고 연동 완료 화면으로 이동'] }),
      ] },
    ],
    policy: 'policy/agent-test.html',
    flow: FULL_FLOW,
    questions: [] },
  { id: 'ag-done', tab: '연동 완료', icon: 'doc-check', title: '팬톡 AI 연동 완료', menuPath: '팬톡 에이전트 > 팬톡 AI 연동 완료 (팝업)', kind: 'new',
    intro: ['연동 적용을 마치고 블로그페이로 돌아가는 화면'],
    states: [
      { id: 'default', label: '연동 완료', ...done, annotations: [
        HD(1, ...TT[6]),
        T(2, { title: '연동 결과', lines: ['연동한 쇼핑몰과 워크스페이스를 노출'] }),
        T(3, { title: '버튼 - 확인', lines: ['클릭 시 팝업이 닫히고 블로그페이 연동 설정에서 {{연동완료}} 확인', go('복귀 화면 → ', { sheet: 'link-main', state: 'done', n: 2, label: '연동완료' })] }),
      ] },
    ],
    flow: FULL_FLOW,
    questions: [] },
];

const toSheet = (s) => ({ id: s.id, tab: s.tab, icon: s.icon, title: s.title, menuPath: s.menuPath, kind: s.kind, intro: s.intro, devices: { pc: { states: s.states.map(({ id, label, image, marks, annotations, group }) => ({ id, label, image, marks, annotations, ...(group ? { group } : {}) })) }, mobile: null }, annotations: [], blocks: { policyHtml: s.policy, flow: s.flow, questions: s.questions } });

const linkSheet = { id: 'link-main', tab: '연동 설정', icon: 'link', title: '연동 설정', menuPath: '팬톡 AI > 연동 설정 · /controller/fantalk/integration', kind: 'new',
  intro: ['판매자가 팬톡 AI 연동과 연동 약관 동의를 관리하고, 팬톡 에이전트에서 정한 AI 업무 설정을 읽기 전용으로 확인하는 화면'],
  devices: { pc: { states: linkStates.map(({ id, label, image, marks, annotations, group }) => ({ id, label, image, marks, annotations, ...(group ? { group } : {}) })) }, mobile: null },
  annotations: [],
  blocks: { policyHtml: 'policy/link.html',
    flow: FULL_FLOW,
    questions: [] } };

// ───────── 쇼핑몰 화면 (구매자 챗봇) — v1.0 반영 ─────────
const shopBtn = (n, x, y, w, h) => ({ n, x, y, w, h });
const shopAnn = T(1, { title: '버튼 - 팬톡 챗봇', lines: ['팬톡 연동완료 시 쇼핑몰 화면에 노출', '클릭 시 쇼핑몰 챗봇 노출', go('노출 화면 → ', { sheet: 'buyer-chat', state: 'consent', label: '개인정보 수집·이용 동의' })] });
const buyerSheet = { id: 'buyer-chat', tab: '쇼핑몰 적용 화면', icon: 'bag', title: '쇼핑몰 적용 화면', menuPath: '쇼핑몰 > 쇼핑몰 챗봇 · fantalk.im/embed/chat-widget', kind: 'extend',
  intro: ['팬톡이 연동된 쇼핑몰에서 구매자가 챗봇에 진입해 개인정보 수집·이용에 동의하고, 주문 문의 시 주문자 본인 확인을 거치는 화면'],
  devices: {
    pc: { states: [{ id: 'shop', label: '쇼핑몰 연동완료', image: 'screens/f-shop-p.webp', marks: [shopBtn(1, 83.18, 43.94, 3.02, 4.11)], annotations: [shopAnn] }] },
    mobile: { states: [
      { id: 'shop', label: '쇼핑몰 연동완료', image: 'screens/f-shop-m.webp', marks: [shopBtn(1, 86.41, 52.4, 11.79, 3.48)], annotations: [shopAnn] },
      { id: 'consent', label: '개인정보 수집·이용 동의', image: 'screens/f-chat-consent.webp', marks: [shopBtn(1, 6.45, 86.01, 88.67, 5.98)], annotations: [
        T(1, { title: '버튼 - 동의하고 시작', lines: ['블로그페이 팬톡 연동 쇼핑몰 챗봇의 최초 화면(기본 화면)', '클릭 시 개인정보 수집·이용 동의 처리 후 대화 시작', go('시작 화면 → ', { sheet: 'buyer-chat', state: 'verify', label: '구매자 대화' })] })] },
      { id: 'verify', label: '구매자 대화', image: 'screens/f-chat-verify.webp', marks: [], annotations: [] },
    ] } },
  annotations: [],
  blocks: { policyHtml: 'policy/buyer.html',
    flow: FULL_FLOW,
    questions: [] } };

const spec = {
  title: '팬톡AI 연동 설정', version: '1.1', date: '2026-12-14',
  revisions: [
    { version: 'v1.1', date: '2026-12-14', reason: '팬톡 AI 연동 기획 개편', changes: '연동 설정 화면 개편, 팬톡 에이전트 연동 프로세스 추가', author: '최수빈', reviewer: '-' },
    { version: 'v1.0', date: '2026-12-09', reason: '-', changes: '최초 작성', author: '최수빈', reviewer: '-' },
  ],
  chapters: [
    { id: 'overview', title: '개요', icon: 'grid', sheets: [{ id: 'overview-doc', type: 'document', title: '개요', sections: [
      { title: '개정이력', kind: 'revisions', open: true },
      { title: '공통 정책', kind: 'html', htmlFile: 'policy/common.html', open: false },
    ] }] },
    { id: 'ch-admin', title: '블로그페이 관리자', icon: 'layout', sheets: [linkSheet] },
    { id: 'ch-agent', title: '팬톡 에이전트', icon: 'user-plus', sheets: agentSheets.map(toSheet) },
    { id: 'ch-shop', title: '쇼핑몰 화면', icon: 'bag', sheets: [buyerSheet] },
  ],
};
fs.writeFileSync(path.join(V, 'spec.json'), JSON.stringify(spec, null, 1));
console.log('spec.json', fs.statSync(path.join(V, 'spec.json')).size);
