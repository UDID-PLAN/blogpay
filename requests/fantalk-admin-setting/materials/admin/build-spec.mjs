// v1.1 spec.json 생성: 목업 HTML 캡처 → webp, 마커 좌표 실측, 디스크립션 조립
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
const ROOT = path.resolve('../../../..'); // repo root
const REQ = path.resolve('../..');
const V = path.join(REQ, 'v1.1');
const AH = 1250, GH = 1000;
const sh = (c, a) => { const r = spawnSync(c, a, { encoding: 'utf8', cwd: ROOT, maxBuffer: 1 << 26 }); return r; };
const shot = (name, h) => { const out = `/tmp/${name}.png`; const r = sh('node', ['tools/capture/shot.mjs', `requests/fantalk-admin-setting/materials/admin/${name.startsWith('a-') ? 'real/' : ''}${name}.html`, out, 'pc', String(h)]); if (!fs.existsSync(out)) throw new Error('shot ' + name + r.stderr); sh('python3', ['-c', `from PIL import Image;Image.open('${out}').convert('RGB').save('${V}/screens/${name}.webp','WEBP',quality=88,method=6)`]); };
const measure = (name, map, h) => { const r = sh('node', ['tools/capture/measure.mjs', `requests/fantalk-admin-setting/materials/admin/${name.startsWith('a-') ? 'real/' : ''}${name}.html`, JSON.stringify(map), '', String(h)]); const m = /(\[\{.*\}\])\s*$/s.exec(r.stdout || ''); if (!m) throw new Error('measure ' + name + ' ' + r.stdout + r.stderr); return JSON.parse(m[1]); };
const S = (name, h, sel, extra = {}) => { // 상태 이미지·마커 생성
  shot(name, h);
  const marks = measure(name, Object.fromEntries(Object.entries(sel).map(([n, v]) => [n, Array.isArray(v) ? v : [v]])), h);
  return { image: `screens/${name}.webp`, marks, ...extra };
};
const opens = (marks, o) => marks.map(m => (o[m.n] ? { ...m, opens: o[m.n] } : m));
const copy = (t) => ({ t: '문구', copy: t });
const go = (t, g) => ({ t, go: g });

// ───────── 블로그페이 관리자 : 연동 설정 ─────────
const admSel = (extra) => ({ 1: '#gnbAi', 2: '#lnb', 3: '#warn', 4: '#uState', 5: '#cState', 6: '#cAllow', 7: '#cHist', 8: '#btnList', 9: '#btnAgent', ...extra });
const A_COMMON = [
  { n: 1, title: '팬톡 AI 대메뉴', lines: ['상단 메뉴바의 부가서비스 오른쪽에 [팬톡 AI] 대메뉴를 노출하고 NEW 표시', '클릭 시 연동 설정 화면으로 이동'] },
  { n: 2, title: '좌측 메뉴 3종', lines: ['연동 설정 / 요청 관리 / 처리 이력', '요청 상세는 메뉴에 없고 요청 관리에서 건을 눌러 진입'] },
  { n: 3, title: '상단 안내', lines: [copy('- 팬톡 AI를 연동하면 쇼핑몰 고객 문의에 응대하고 설정에 따라 주문 관련 업무를 처리할 수 있습니다.\n- 업무별 처리 방식은 팬톡에서 변경할 수 있습니다.')] },
];
const T = (n, rest) => ({ n, ...rest });
const stDefault = S('a-link-before', AH, admSel({ 10: '#btnLink' }));
stDefault.marks = opens(stDefault.marks, { 10: 'consent' });
const stDone = S('a-link-done', AH, admSel({ 5: ['#cState', '#cRec'], 10: '#btnUnlink' }));
const csRevoked = S('a-link-revoked', AH, { 5: ['#cState', '#cRec'] });
const stConsent = S('a-link-consent', AH, { 1: '#tbox', 2: '#ckGroup', 3: '#mCancelBtn', 4: '#mOkBtn', 5: '#mClose' });
const stConsentOn = S('a-link-consent-on', AH, { 2: '#ckGroup', 4: '#mOkBtn' });
const stRevoke = S('a-link-revoke', AH, { 1: '#nMsg', 2: '#mCancel', 3: '#mOk' });
const HISTORY = (n) => T(n, { title: '연동 변경 이력', lines: ['연동·연동해제 등 변경 이력을 수정할 수 없는 기록으로 노출', '표 항목 : 변경 일시 / 약관 버전 / 변경 내용 / 관리자 / 비고', '관리자 아이디는 앞 3자만 노출하고 나머지는 ***로 표시', '이력이 없으면 {{변경 이력이 없습니다.}} 노출'] });
const LIST = (n) => T(n, { title: '버튼 - 요청 관리 바로가기', lines: ['클릭 시 요청 관리 화면으로 이동'] });
const MODES = ['사용 안함 : AI의 해당 업무 처리 제한', '요청 접수만 : 고객 요청 접수까지만 수행', '승인후 처리 : 판매자 승인 후 처리', '자동 처리 : 판매자 승인 없이 처리'];
const ALLOW = (n, extraLines = []) => T(n, { title: 'AI 업무 설정 (읽기 전용)', lines: ['팬톡 에이전트에서 저장한 AI 업무 9종의 처리 방식을 표로 노출 (AI 업무 / 처리 방식, 2열 배치)', '자동 처리 한도를 표 형태로 함께 노출', '처리 방식 4종 → ' + MODES.join(' / '), '이 화면에서는 수정할 수 없고, 팬톡에서 저장하면 블로그페이 DB에 동기화되어 반영', ...extraLines] });
const BTN_AGENT = (n, lines) => T(n, { title: '버튼 - 설정 변경', lines });

const linkStates = [
  { id: 'default', label: '미연동', ...stDefault, marks: stDefault.marks, annotations: [
    ...A_COMMON,
    T(4, { title: '팬톡 AI 사용 여부', lines: ['연동 상태 2종 : {{미연동}} / {{연동완료}} (사용함·사용안함 선택 없음)', '처음 진입한 상점은 {{미연동}}이 기본값', '미연동이면 팬톡의 조회·처리 API 요청을 즉시 거절 (403 / 2203)', '같은 줄의 [팬톡AI 연동하기] 버튼으로 연동 시작'] }),
    T(5, { title: '연동 약관', lines: ['동의 상태 2종 : {{미동의}} / {{동의완료}}', '상태 오른쪽에 약관 버전·시각·동의/동의철회만 간단히 기록 노출 (예 : v3.0 2026-12-01 11:00 동의)', '동의 전에는 기록 없음'],
      cases: [{ label: '동의 전' }, { label: '연동해제 후', image: csRevoked.image, marks: csRevoked.marks.filter(m => m.n === 5) }] }),
    ALLOW(6, ['미연동 상태에서는 모든 업무가 {{사용 안함}}, 자동 처리 한도는 {{미설정}}으로 노출']),
    HISTORY(7), LIST(8),
    BTN_AGENT(9, ['미연동에서는 비활성', '연동완료에서 클릭 시 팬톡 에이전트 팝업에서 AI 업무 설정 화면만 노출', go('이동 화면 → ', { sheet: 'ag-task', state: 'change', label: 'AI 업무 설정 (설정 변경)' })]),
    T(10, { title: '버튼 - 팬톡AI 연동하기', lines: ['클릭 시 약관 동의 팝업 노출', '팝업에서 동의하면 팬톡 에이전트 팝업을 노출 (로그인 → 워크스페이스 → AI 업무 설정 → 자료 준비 → 답변 시험)', '에이전트를 끝까지 마쳐야 {{연동완료}}로 전환, 중간에 닫으면 미연동 유지', go('팝업 → ', { sheet: 'link-main', state: 'consent', label: '팬톡 AI 연동 동의' })], opens: 'consent' }),
  ] },
  { id: 'done', label: '연동완료', ...stDone, marks: opens(stDone.marks, { 10: 'revoke' }), annotations: [
    ...A_COMMON,
    T(4, { title: '팬톡 AI 사용 여부', lines: ['{{연동완료}} 상태 노출', '[팬톡AI 연동해제] 버튼은 같은 줄에 노출'] }),
    T(5, { title: '연동 약관', lines: ['{{동의완료}} 상태와 약관 버전·동의 시각을 간단히 노출 (예 : v3.0 2026-12-14 14:20 동의)', '연동해제 시 동의도 함께 철회되어 {{미동의}}로 전환'] }),
    ALLOW(6, ['연동 직후 저장된 값(에이전트 AI 업무 설정 화면에서 선택한 처리 방식)을 그대로 노출']),
    HISTORY(7), LIST(8),
    BTN_AGENT(9, ['클릭 시 팬톡 에이전트 팝업에서 AI 업무 설정 화면만 노출 (로그인 등 다른 단계 없음)', '처리 방식·자동 처리 한도는 에이전트에서만 변경', go('이동 화면 → ', { sheet: 'ag-task', state: 'change', label: 'AI 업무 설정 (설정 변경)' })]),
    T(10, { title: '버튼 - 팬톡AI 연동해제', lines: ['클릭 시 연동해제 확인 알림 노출'], opens: 'revoke' }),
  ] },
  { id: 'consent', label: '팬톡 AI 연동 동의', ...stConsent, annotations: [
    T(1, { title: '약관 본문', lines: ['팝업 제목 {{팬톡 AI 연동 동의}}', '약관 전문을 팝업 안 스크롤 영역에 그대로 노출 (전문 보기 링크 없음)', '약관 내용은 작성 중인 초안이며 확정 전 (법무 확인 필요)'] }),
    T(2, { title: '체크박스 - 동의 (필수)', lines: ['[전체 동의합니다] 1개와 필수 3종 : 팬톡 AI 연동 이용약관 / 구매자 개인정보의 처리 위탁 / 구매자 개인정보의 국외 이전', '[전체 동의합니다] 체크 시 3종 모두 체크, 3종을 모두 체크하면 전체 동의도 자동 체크, 하나라도 해제하면 전체 동의도 해제', '3종을 모두 체크해야 [동의하고 연동하기] 활성', '동의는 로그인한 블로그페이 관리자 본인 기준으로 받음'],
      cases: [{ label: '미체크' }, { label: '전체 체크', image: stConsentOn.image, marks: stConsentOn.marks.filter(m => m.n === 2 || m.n === 4) }] }),
    T(3, { title: '버튼 - 취소', lines: ['클릭 시 팝업 닫힘, 미연동 상태 유지'] }),
    T(4, { title: '버튼 - 동의하고 연동하기', lines: ['체크 전 비활성', '클릭 시 팝업을 닫고 팬톡 에이전트 팝업 노출', go('이동 화면 → ', { sheet: 'ag-login', state: 'default', label: '로그인·가입' })] }),
    T(5, { title: '버튼 - 닫기(×)', lines: ['클릭 시 [취소]와 동일'] }),
  ] },
  { id: 'revoke', label: '연동해제 확인', ...stRevoke, group: '알림', annotations: [
    T(1, { title: '알림 문구', lines: [copy('팬톡 AI 연동을 해제하시겠습니까?\n해제하면 AI의 고객 응대와 주문 처리가 중단되고 연동 약관 동의도 철회됩니다.')] }),
    T(2, { title: '버튼 - 취소', lines: ['클릭 시 알림 닫힘, 연동완료 상태 유지'] }),
    T(3, { title: '버튼 - 확인', lines: ['클릭 시 연동해제 처리 후 {{미연동}} · {{미동의}}로 전환', '연동 변경 이력에 {{연동해제}} 기록, 약관 기록에 동의철회 표기', go('전환 화면 → ', { sheet: 'link-main', state: 'default', n: 5, case: '5:1', label: '연동해제 후' })] }),
  ] },
];

// ───────── 팬톡 에이전트 ─────────
const G_COMMON = [
  T(1, { title: '버튼 - 닫기(×)', lines: ['클릭 시 에이전트 팝업 닫힘, 블로그페이 관리자로 복귀', '연동 완료 전에 닫으면 블로그페이는 미연동 상태로 유지, 다시 시작하면 처음부터 진행 (이미 만들어진 워크스페이스는 유지)'] }),
  T(2, { title: '진행 단계', lines: ['로그인 → 워크스페이스 → AI 업무 설정 → 자료 준비 → 답변 시험 5단계 중 현재 단계 강조', '이미 로그인된 상태면 로그인 단계를 건너뜀'] }),
];
const GM = JSON.parse(fs.readFileSync('agent-real/marks.json', 'utf8'));
const G = (name, extra = {}) => { // 실제 팬톡 페이지(DOM 편집) 캡처본 → webp, 마커는 캡처 시 실측한 값
  sh('python3', ['-c', `from PIL import Image;Image.open('${path.resolve('agent-real')}/${name}.png').convert('RGB').save('${V}/screens/${name}.webp','WEBP',quality=90,method=6)`]);
  return { image: `screens/${name}.webp`, marks: GM[name].map(([n, x, y, w, h]) => ({ n, x, y, w, h })), ...extra };
};
const login = G('g-login'), signup = G('g-signup'), ws = G('g-ws'), wsNew = G('g-ws-new'), task0 = G('g-task-0'), task1 = G('g-task-1'), taskChg = G('g-task-change'), taskCf = G('g-task-conflict'), prepRun = G('g-prep-run'), prepDone = G('g-prep-done');
const t0 = G('g-test-0'), t1 = G('g-test-1'), t2 = G('g-test-2'), done = G('g-done');
const SHOP = T(4, { title: '연동 상점', lines: ['블로그페이 관리자에서 연동을 시작한 상점명과 쇼핑몰 주소 노출 (수정 불가)'] });
const SD = (t) => T(3, { title: '안내 문구', lines: [copy(t)] });

const agentSheets = [
  { id: 'ag-login', tab: '로그인·가입', icon: 'login', title: '로그인·가입', menuPath: '팬톡 에이전트 > 로그인·가입 (팝업)', kind: 'new',
    intro: ['블로그페이 관리자에서 시작한 판매자가 팬톡 계정으로 로그인하거나 회원가입하는 화면'],
    states: [
      { id: 'default', label: '로그인', ...login, annotations: [...G_COMMON, SD('블로그페이 약관 동의가 완료되었습니다. 팬톡 계정으로 연결을 이어갑니다.'), SHOP,
        T(5, { title: '이메일 · 비밀번호', lines: ['팬톡 계정의 이메일과 비밀번호 입력'] }),
        T(6, { title: '버튼 - 로그인', lines: ['클릭 시 팬톡 로그인 처리 후 워크스페이스 선택 화면으로 이동', go('이동 화면 → ', { sheet: 'ag-ws', state: 'default', label: '워크스페이스' })] }),
        T(7, { title: '링크 - 회원가입', lines: ['클릭 시 회원가입 화면으로 전환'], go: undefined }),
        T(8, { title: '로그인 상태 안내', lines: ['팬톡에 이미 로그인된 상태(세션 유지)에서 에이전트를 열면 이 화면 없이 워크스페이스 선택 화면으로 이동'] }),
      ] },
      { id: 'signup', label: '회원가입', ...signup, annotations: [...G_COMMON, SD('가입 후 같은 창에서 워크스페이스 선택으로 이어집니다.'), SHOP,
        T(5, { title: '이메일 · 비밀번호 · 비밀번호 확인', lines: ['팬톡 계정으로 사용할 이메일과 비밀번호 입력'] }),
        T(6, { title: '버튼 - 가입하고 계속하기', lines: ['클릭 시 팬톡 계정 생성 후 워크스페이스 선택 화면으로 이동', '팬톡 이용약관·개인정보 동의 항목은 팬톡 가입 기준을 따름 (확인 필요)'] }),
        T(7, { title: '링크 - 로그인', lines: ['클릭 시 로그인 화면으로 전환'] }),
      ] },
    ],
    policy: 'policy/agent-login.html',
    flow: [{ label: '로그인 (세션이 있으면 생략)', sheet: 'ag-login', state: 'default', n: 6 }, { label: '회원가입', sheet: 'ag-login', state: 'signup', n: 6 }],
    questions: [
      { k: '가입 입력 항목', v: '팬톡 회원가입에 필요한 **필수 입력 항목**(이메일·비밀번호 외 이름·휴대폰 인증 등)과 약관 구성 확인 필요' },
      { k: '로그인 창 호출·세션 재사용', v: '블로그페이에서 팬톡 로그인 창을 **팝업으로 호출**하고 팬톡 **로그인 세션을 재사용**하는 방식 개발·팬톡 확인 필요' },
      { k: '관리자 비밀번호 저장', v: '블로그페이 상점 연결 시 **관리자 비밀번호를 저장하지 않는** 인증 방식(토큰·키 발급) 개발·팬톡 확인 필요. 현행 팬톡 블로그페이 연결은 비밀번호를 암호화 보관' },
    ] },
  { id: 'ag-ws', tab: '워크스페이스', icon: 'grid', title: '워크스페이스 선택', menuPath: '팬톡 에이전트 > 워크스페이스 선택 (팝업)', kind: 'new',
    intro: ['이 상점의 구매자 문의를 받을 팬톡 워크스페이스를 선택하거나 새로 만드는 화면'],
    states: [
      { id: 'default', label: '선택', ...ws, annotations: [...G_COMMON, SD('이 상점의 구매자 문의가 선택한 워크스페이스로 들어옵니다.'),
        T(4, { title: '워크스페이스 - 연결됨', lines: ['이 상점과 이미 연결된 워크스페이스는 [이 상점에 연결됨] 태그 노출', '클릭 시 기존에 연결된 설정값을 그대로 불러와 AI 업무 설정 화면으로 이동 (저장된 업무 설정이 있으면 그 값으로 노출)'] }),
        T(5, { title: '워크스페이스 - 미연결', lines: ['팬톡 계정의 다른 워크스페이스 목록 노출', '클릭 시 해당 워크스페이스에 이 상점을 연결하고 AI 업무 설정 화면으로 이동', go('이동 화면 → ', { sheet: 'ag-task', state: 'first', label: 'AI 업무 설정' })] }),
        T(6, { title: '행 - 새 워크스페이스 만들기', lines: ['클릭 시 새 워크스페이스 만들기 창 노출'], opens: 'new' }),
        T(7, { title: '안내 문구', lines: [copy('이미 이 상점과 연결된 워크스페이스가 있으면 그 값을 그대로 불러옵니다. 참여할 다른 워크스페이스가 있다면 워크스페이스 소유자에게 문의하세요.')] }),
      ].map(a => a.n === 6 ? a : a) },
      { id: 'new', label: '새로 만들기', ...wsNew, annotations: [
        T(1, { title: '이름', lines: ['워크스페이스 이름 입력, 기본값은 상점명', '필수 입력은 이름 1개'] }),
        T(2, { title: '버튼 - 취소', lines: ['클릭 시 창 닫힘, 워크스페이스 선택 화면 유지'] }),
        T(3, { title: '버튼 - 만들고 연결하기', lines: ['클릭 시 워크스페이스를 만들고 이 상점에 연결한 뒤 AI 업무 설정 화면으로 이동'] }),
      ] },
    ],
    policy: 'policy/agent-ws.html',
    flow: [{ label: '워크스페이스 선택', sheet: 'ag-ws', state: 'default', n: 4 }, { label: '새 워크스페이스', sheet: 'ag-ws', state: 'default', n: 6 }, { label: '만들고 연결하기', sheet: 'ag-ws', state: 'new', n: 3 }],
    questions: [
      { k: '연결된 워크스페이스의 다음 단계', v: '이미 연결된 워크스페이스를 선택했을 때 AI 업무 설정은 저장된 값을 보여 주고 **자료 준비·답변 시험은 생략하고 완료로 이동**할지 확인 필요(우선 제안: 자료가 있으면 생략)' },
      { k: '다른 상점이 연결된 워크스페이스', v: '이미 **다른 상점이 연결된 워크스페이스**에 이 상점을 연결할 수 있는지(워크스페이스당 상점 수) 팬톡 확인 필요' },
      { k: '워크스페이스 개수 한도', v: '조직당 워크스페이스 10개 한도 도달 시 [새 워크스페이스 만들기] 노출·안내 방식 확인 필요' },
    ] },
  { id: 'ag-task', tab: 'AI 업무 설정', icon: 'layout', title: 'AI 업무 설정', menuPath: '팬톡 에이전트 > AI 업무 설정 (팝업)', kind: 'new',
    intro: ['AI가 처리할 업무 9종의 처리 방식과 자동 처리 한도를 정하는 화면', '최초 연동 때는 3단계로, 연동 후에는 블로그페이 [설정 변경]에서 이 화면만 열어 변경 (블로그페이 AI 업무 설정 표는 읽기 전용)'],
    states: [
      { id: 'first', label: '최초 연동', ...task0, annotations: [...G_COMMON, SD('고객 요청 중 AI가 처리할 업무와 처리 방식을 선택합니다. 처음에는 모두 사용 안함이며, 연동 후에도 바꿀 수 있어요.'),
        T(4, { title: '처리 방식 안내', lines: ['처리 방식 4종의 뜻을 카드로 노출', '사용 안함 : AI의 해당 업무 처리 제한 / 요청 접수만 : 고객 요청 접수까지만 수행 / 승인후 처리 : 판매자 승인 후 처리 / 자동 처리 : 판매자 승인 없이 처리'] }),
        T(5, { title: 'AI 업무 · 처리 방식 표', lines: ['AI 업무 9종을 행으로, 처리 방식 4종을 행마다 1개 선택 (기본값 모두 {{사용 안함}})', '업무명 : 주문 정보 변경 / 주문 전체취소 접수 / 주문 부분취소 접수 / 주문 부분취소 접수철회 / 교환/반품 접수 / 환불 계좌 입력 / 현금영수증 발급 / 현금영수증 취소 / 정기결제 구독 취소', '업무별 허용 가능한 처리 방식이 다르면 선택지 제한 필요 (확인 필요)'] }),
        T(6, { title: '자동 처리 한도', lines: ['자동 처리를 선택한 업무가 없으면 비활성, 1개 이상이면 입력 가능', '금액(원) 입력, 비우면 자동 처리 0건 (API autoLimitKrw 미설정), 0 입력 시 0원 환불 건만 자동 처리', '상점 1개 값으로 자동 처리 업무 전체에 같은 한도 적용'] }),
        T(7, { title: '버튼 - 다음', lines: ['클릭 시 AI 업무 설정을 블로그페이에 저장 (최초 저장, 설정 판본 1) 후 자료 준비 화면으로 이동', '모두 {{사용 안함}}이어도 저장하고 이동 가능', '연동 약관 동의가 기록되지 않았으면 저장이 거절됨 (403 CONSENT_REQUIRED)', go('이동 화면 → ', { sheet: 'ag-prep', state: 'run', label: '자료 준비' })] }),
      ] },
      { id: 'set', label: '선택 입력', ...task1, annotations: [...G_COMMON, SD('고객 요청 중 AI가 처리할 업무와 처리 방식을 선택합니다. 처음에는 모두 사용 안함이며, 연동 후에도 바꿀 수 있어요.'),
        T(4, { title: '처리 방식 안내', lines: ['{{최초 연동}} 상태와 동일'] }),
        T(5, { title: 'AI 업무 · 처리 방식 표', lines: ['선택한 처리 방식을 강조, 업무별로 독립 선택'] }),
        T(6, { title: '자동 처리 한도', lines: ['자동 처리를 선택한 업무가 있어 입력 가능', '예 : 환불 계좌 입력·현금영수증 발급을 자동 처리로 선택, 한도 50,000원'] }),
        T(7, { title: '자동 처리 주의 문구', lines: [copy('자동 처리를 선택한 업무는 판매자 승인 없이 처리됩니다. 처리 범위와 한도를 다시 확인하세요.'), '자동 처리를 1개 이상 선택하면 노출'] }),
        T(8, { title: '버튼 - 다음', lines: ['클릭 시 저장 후 자료 준비 화면으로 이동'] }),
      ] },
      { id: 'change', label: '설정 변경', ...taskChg, annotations: [
        T(1, { title: '버튼 - 닫기(×)', lines: ['클릭 시 [취소]와 동일, 저장하지 않고 블로그페이 관리자로 복귀'] }),
        T(3, { title: '안내 문구', lines: [copy('저장하면 블로그페이 연동 설정에 바로 반영됩니다.'), '블로그페이 [설정 변경] 클릭으로 진입하며 이 화면만 노출 (진행 단계 표시 없음)', '진입 시 저장된 설정(GET)을 불러와 현재 값으로 표시'] }),
        T(4, { title: '처리 방식 안내', lines: ['{{최초 연동}} 상태와 동일'] }),
        T(5, { title: 'AI 업무 · 처리 방식 표', lines: ['현재 저장된 처리 방식을 선택 상태로 노출, 업무별로 변경'] }),
        T(6, { title: '자동 처리 한도', lines: ['현재 저장된 한도를 노출, 자동 처리 업무가 없으면 비활성'] }),
        T(7, { title: '자동 처리 주의 문구', lines: ['자동 처리를 1개 이상 선택했을 때 노출'] }),
        T(8, { title: '버튼 - 취소', lines: ['클릭 시 변경 내용을 버리고 블로그페이 관리자로 복귀'] }),
        T(9, { title: '버튼 - 저장', lines: ['클릭 시 변경 저장 (설정 판본 확인 후 갱신)', '저장 후 블로그페이 연동 설정의 AI 업무 설정 표에 반영', '저장 중 다른 곳에서 설정이 바뀌었으면 {{설정이 먼저 바뀌었어요}} 알림 후 최신 설정 재노출', go('충돌 시 → ', { sheet: 'ag-task', state: 'conflict', label: '설정 충돌' })] }),
      ] },
      { id: 'conflict', label: '설정 충돌', ...taskCf, annotations: [
        T(1, { title: '알림 문구', lines: [copy('설정이 먼저 바뀌었어요\n다른 곳에서 AI 업무 설정이 먼저 변경되어 최신 설정을 다시 불러왔습니다. 내용을 확인하고 다시 저장해 주세요.'), '저장 시 판본이 다르면 발생 (API 409 VERSION_CONFLICT, 최신 설정 응답 포함)'] }),
        T(2, { title: '버튼 - 확인', lines: ['클릭 시 알림 닫고 최신 설정으로 표를 갱신, 입력하던 변경은 버림'] }),
      ] },
    ],
    policy: 'policy/agent-task.html',
    flow: [{ label: '업무 처리 방식 선택', sheet: 'ag-task', state: 'first', n: 5 }, { label: '자동 처리 한도 입력', sheet: 'ag-task', state: 'set', n: 6 }, { label: '다음 (최초 저장)', sheet: 'ag-task', state: 'set', n: 8 }, { label: '설정 변경 진입', sheet: 'ag-task', state: 'change', n: 3 }, { label: '저장', sheet: 'ag-task', state: 'change', n: 9 }],
    questions: [
      { k: '최초 설정 건너뛰기', v: '모두 **사용 안함**으로 저장하고 다음으로 이동할 수 있게 제안함(필수 선택 강제 없음). 확정 필요' },
      { k: '자동 처리 한도 기본값·경고', v: '자동 처리 한도 **기본값(미설정 / 지정 금액)** 과 자동 처리 선택 시 **경고 방식**(안내 문구 / 확인 팝업) 확정 필요. 본 화면은 주의 문구 노출을 제안함' },
      { k: '업무별 처리 방식 제한', v: '업무마다 **선택 가능한 처리 방식**이 다른지(예 : 접수철회는 자동 처리만 허용 등) 확인 필요. 본 화면은 9종 모두 4가지 선택으로 제안함' },
      { k: '저장 시점·동의 순서', v: '최초 저장(POST)은 **연동 약관 동의 기록이 있어야** 가능(403 CONSENT_REQUIRED)함. 동의 기록 시점이 ① 약관 팝업 확인 즉시 / ② 업무 설정 저장 직전 / ③ 연동 완료 시 중 어느 것인지 개발 확인 필요' },
      { k: '설정 변경 진입', v: '[설정 변경]으로 열 때 **팬톡 로그인 세션 재사용** 방식과, 로그인이 없을 때 로그인 단계를 거치는지 확인 필요' },
      { k: '설정 판본 충돌', v: '저장 시 판본 충돌(409 VERSION_CONFLICT) 알림과 최신 설정 재노출 방식 개발 확인 필요' },
      { k: '연동해제 시 설정 유지', v: '연동해제 후에도 저장된 AI 업무 설정을 유지하는지(재연동 시 이어서 사용) 확인 필요' },
    ] },
  { id: 'ag-prep', tab: '자료 준비', icon: 'book', title: '자료 준비', menuPath: '팬톡 에이전트 > 자료 준비 (팝업)', kind: 'new',
    intro: ['상점 사이트를 읽어 AI 답변 자료를 자동으로 만들고, 필수 자료를 자동 승인하는 화면'],
    states: [
      { id: 'run', label: '생성 중', ...prepRun, annotations: [...G_COMMON, T(3, { title: '안내 문구', lines: [copy('상점 사이트를 읽어 배송·교환/반품·결제·상품 안내 자료를 만듭니다. 창을 닫아도 계속 진행됩니다.')] }),
        T(4, { title: '진행 상태', lines: ['상점 사이트 읽기 → 주제별 답변 자료 만들기 → 필수 자료 승인 순서로 진행 상태 노출', '상점 사이트 주소는 블로그페이 쇼핑몰 주소를 자동 사용하며 점주 입력 없음', '보통 1~2분 소요', '완료되면 알림톡·문자로 안내'] }),
        T(5, { title: '버튼 - 알림 받고 나중에 보기', lines: ['클릭 시 에이전트를 닫고 블로그페이 관리자로 복귀', '자료 생성은 계속 진행되며 완료 시 알림 발송'] }),
      ] },
      { id: 'done', label: '생성 완료', ...prepDone, annotations: [...G_COMMON, T(3, { title: '안내 문구', lines: [copy('필수 자료는 자동으로 승인되어 바로 답변에 쓰입니다.')] }),
        T(4, { title: '생성 결과', lines: ['읽은 페이지 수, 만든 자료 수, 자동 승인 수 노출'] }),
        T(5, { title: '자동 승인', lines: ['필수 자료 4종(배송 · 교환/반품 · 결제 · 상품)을 사용자 확인 없이 자동 승인', '승인된 자료만 AI 답변에 사용'] }),
        T(6, { title: '나머지 자료 안내', lines: ['자동 승인 대상이 아닌 자료는 승인 전이라 답변에 쓰이지 않음', '[지식 센터에서 보기 ↗] 클릭 시 팬톡 지식 센터를 팝업으로 노출 (확인·승인은 팬톡에서 진행)'] }),
        T(7, { title: '버튼 - 답변 시험하기', lines: ['클릭 시 답변 시험 화면으로 이동', go('이동 화면 → ', { sheet: 'ag-test', state: 'default', label: '답변 시험' })] }),
      ] },
    ],
    policy: 'policy/agent-prep.html',
    flow: [{ label: '자료 생성', sheet: 'ag-prep', state: 'run', n: 4 }, { label: '자동 승인', sheet: 'ag-prep', state: 'done', n: 5 }, { label: '답변 시험하기', sheet: 'ag-prep', state: 'done', n: 7 }],
    questions: [
      { k: '자동 승인 근거', v: '필수 자료 4종을 **자동 승인**하는 처리가 팬톡에서 가능한지, 승인 이력 표시 방식 확인 필요. 자동 승인된 자료가 오답이면 구매자에게 그대로 안내되는 위험이 있어 **승인 이력과 수정 경로** 확인 필요' },
      { k: '자료 생성 범위', v: '현행 팬톡 온보딩은 **주제 1개만** 생성하고 나머지는 승인 대기 상태임. 에이전트에서 **모든 주제를 생성**할지 확인 필요(생성 시간·크레딧 영향)' },
      { k: '생성 완료 알림', v: '완료 알림의 **발송 수단(알림톡·문자)과 발송 주체**, 비용 부담 확인 필요' },
      { k: '자료 준비 상태 조회', v: '1~3차 명세서에 자료 준비·승인 상태를 조회하는 API가 없음. 개발·팬톡 확인 필요' },
      { k: '자료 수집 실패', v: '사이트를 읽지 못한 경우(접속 불가·쇼핑몰 비공개)의 **실패 안내와 재시도** 방식 확인 필요' },
    ] },
  { id: 'ag-test', tab: '답변 시험', icon: 'layout-split', title: '답변 시험', menuPath: '팬톡 에이전트 > 답변 시험 (팝업)', kind: 'new',
    intro: ['현재 적용된 자료로 AI가 어떻게 답하는지 질문해 보고 연동을 적용하는 화면'],
    states: [
      { id: 'default', label: '시험 전', ...t0, annotations: [...G_COMMON, T(3, { title: '안내 문구', lines: [copy('지금 적용된 자료로 AI가 어떻게 답하는지 확인합니다. 시험은 건너뛰고 바로 적용할 수 있습니다.')] }),
        T(4, { title: '추천 질문', lines: ['배송 / 교환·환불 / 결제 질문 칩 노출', '클릭 시 해당 질문으로 시험 대화 시작'] }),
        T(5, { title: '시험 대화', lines: ['구매자에게 보이는 챗봇 화면과 같은 모양으로 노출', '직접 입력해 질문할 수 있음'] }),
        T(6, { title: '버튼 - 시험 없이 적용하기', lines: ['클릭 시 시험 없이 연동 적용 후 연동 완료 화면으로 이동'] }),
        T(7, { title: '버튼 - 적용하기', lines: ['클릭 시 연동 적용 후 연동 완료 화면으로 이동', go('이동 화면 → ', { sheet: 'ag-done', label: '연동 완료' })] }),
      ] },
      { id: 'q1', label: '일반 문의', ...t1, annotations: [...G_COMMON, T(3, { title: '안내 문구', lines: [copy('지금 적용된 자료로 AI가 어떻게 답하는지 확인합니다. 시험은 건너뛰고 바로 적용할 수 있습니다.')] }),
        T(4, { title: '추천 질문', lines: ['선택한 질문 칩 강조'] }),
        T(5, { title: '시험 대화', lines: ['적용된 자료 기준 AI 답변 노출'] }),
        T(6, { title: '답변 근거', lines: ['답변에 사용한 자료명 노출'] }),
        T(7, { title: '버튼 - 시험 없이 적용하기', lines: ['클릭 시 연동 적용 후 연동 완료 화면으로 이동'] }),
        T(8, { title: '버튼 - 적용하기', lines: ['클릭 시 연동 적용 후 연동 완료 화면으로 이동'] }),
      ] },
      { id: 'q2', label: '교환·환불', ...t2, annotations: [...G_COMMON, T(3, { title: '안내 문구', lines: [copy('지금 적용된 자료로 AI가 어떻게 답하는지 확인합니다. 시험은 건너뛰고 바로 적용할 수 있습니다.')] }),
        T(4, { title: '추천 질문', lines: ['선택한 질문 칩 강조'] }),
        T(5, { title: '시험 대화', lines: ['교환·환불 문의는 AI가 처리하지 않고 담당자 전달 안내로 답변'] }),
        T(6, { title: '상담원 확인 필요', lines: ['담당자 전달 상태를 {{상담원 확인 필요}} 태그로 노출'] }),
        T(7, { title: '시험 결과 안내', lines: [copy('교환·환불·결제 실패 문의는 처리 방식이 \'사용 안함\'인 동안 상담원에게 전달됩니다. 정상 동작입니다.')] }),
        T(8, { title: '버튼 - 시험 없이 적용하기', lines: ['클릭 시 연동 적용 후 연동 완료 화면으로 이동'] }),
        T(9, { title: '버튼 - 적용하기', lines: ['클릭 시 연동 적용 후 연동 완료 화면으로 이동'] }),
      ] },
    ],
    policy: 'policy/agent-test.html',
    flow: [{ label: '질문 선택', sheet: 'ag-test', state: 'default', n: 4 }, { label: '답변 확인', sheet: 'ag-test', state: 'q1', n: 5 }, { label: '교환·환불 시험', sheet: 'ag-test', state: 'q2', n: 7 }, { label: '적용하기', sheet: 'ag-test', state: 'q2', n: 9 }],
    questions: [
      { k: '시험 필수 여부', v: '현행 팬톡 온보딩은 **교환·환불 질문 1회 시험이 필수**임. 에이전트는 시험을 **선택**으로 제안하며 확정 필요' },
      { k: '시험 대화 방식', v: '시험은 팬톡의 **예시 회원(샘플 주문)** 으로 진행하는 방식 확인 필요. 실제 구매자 주문이 시험에 노출되지 않아야 함' },
      { k: '시험 API', v: '현재 적용된 자료 기준 **답변과 근거를 반환하는 API**가 1~3차 명세서에 없음. 개발·팬톡 확인 필요' },
      { k: '적용 시 쇼핑몰 노출', v: '[적용하기] 시점에 **쇼핑몰에 챗봇 버튼을 노출**하는 방식(스크립트 자동 삽입 / 설정값 반영)과 해제 시 제거 방식 개발 확인 필요' },
    ] },
  { id: 'ag-done', tab: '연동 완료', icon: 'doc-check', title: '연동 완료', menuPath: '팬톡 에이전트 > 연동 완료 (팝업)', kind: 'new',
    intro: ['연동 적용을 마치고 블로그페이 관리자로 복귀하는 화면'],
    states: [
      { id: 'default', label: '연동 완료', ...done, annotations: [
        T(1, { title: '링크 - 블로그페이 관리자로 돌아가기', lines: ['클릭 시 에이전트 창 닫힘, 블로그페이 관리자로 복귀'] }),
        T(2, { title: '연동 결과', lines: ['워크스페이스명, 동의한 약관 판본, 저장한 AI 업무 설정 요약(처리 방식별 업무 수) 노출'] }),
        T(3, { title: '버튼 - 블로그페이 관리자로 돌아가기', lines: ['클릭 시 블로그페이 관리자 연동 설정으로 복귀', go('복귀 화면 → ', { sheet: 'link-main', state: 'done', n: 1, label: '연동완료' })] }),
      ] },
    ],
    policy: 'policy/agent-done.html',
    flow: [{ label: '연동 완료', sheet: 'ag-done', state: 'default', n: 2 }, { label: '관리자로 복귀', sheet: 'ag-done', state: 'default', n: 3 }],
    questions: [
      { k: '복귀 방식', v: '창을 닫고 부모 창을 **새로고침**하는 방식인지, 블로그페이 URL로 **이동**하는 방식인지 개발 확인 필요' },
    ] },
];
// 링크 - 회원가입 전환은 state 이동으로 표기
agentSheets[0].states[0].annotations.find(a => a.n === 7).lines = [go('클릭 시 회원가입 화면으로 전환 → ', { sheet: 'ag-login', state: 'signup', label: '회원가입' })];
agentSheets[0].states[1].annotations.find(a => a.n === 7).lines = [go('클릭 시 로그인 화면으로 전환 → ', { sheet: 'ag-login', state: 'default', label: '로그인' })];
// 링크 - 돌아가기: 공통 2번 이전 단계 연결 (워크스페이스 6번 opens)
agentSheets[1].states[0].marks = opens(agentSheets[1].states[0].marks, { 6: 'new' });

const toSheet = (s) => ({ id: s.id, tab: s.tab, icon: s.icon, title: s.title, menuPath: s.menuPath, kind: s.kind, intro: s.intro, devices: { pc: { states: s.states.map(({ id, label, image, marks, annotations, group }) => ({ id, label, image, marks, annotations, ...(group ? { group } : {}) })) }, mobile: null }, annotations: [], blocks: { policyHtml: s.policy, flow: s.flow, questions: s.questions } });

const linkSheet = { id: 'link-main', tab: '연동 설정', icon: 'link', title: '연동 설정', menuPath: '팬톡 AI > 연동 설정 · /controller/fantalk/integration', kind: 'new',
  intro: ['판매자가 팬톡 AI 연동과 연동 약관 동의를 관리하고, 팬톡 에이전트에서 정한 AI 업무 설정을 읽기 전용으로 확인하는 화면'],
  devices: { pc: { states: linkStates.map(({ id, label, image, marks, annotations, group }) => ({ id, label, image, marks, annotations, ...(group ? { group } : {}) })) }, mobile: null },
  annotations: [],
  blocks: { policyHtml: 'policy/link.html',
    flow: [
      { label: '연동 설정 진입', sheet: 'link-main', state: 'default', n: 1 }, { label: '팬톡AI 연동하기', sheet: 'link-main', state: 'default', n: 10 }, { label: '연동 동의 후 연동하기', sheet: 'link-main', state: 'consent', n: 4 },
      { label: '팬톡 에이전트에서 로그인·워크스페이스·AI 업무 설정·자료 준비·답변 시험 (팬톡 에이전트 장 참고)', sheet: 'link-main', state: 'consent', n: 4 }, { label: '연동완료 상태 확인', sheet: 'link-main', state: 'done', n: 4 },
      { label: 'AI 업무 설정 변경 (설정 변경)', sheet: 'link-main', state: 'done', n: 9 }, { label: '팬톡AI 연동해제', sheet: 'link-main', state: 'done', n: 10 }, { label: '해제 확인', sheet: 'link-main', state: 'revoke', n: 3 },
    ],
    questions: [
      { k: '연동 상태 기본값', v: '처음 진입한 상점은 **미연동 + 미동의**로 시작하는 것으로 정리함. 이 상태의 기준 화면이 없어 확인 필요' },
      { k: '동의 기록 시점', v: '약관 팝업 [동의하고 연동하기] 시 동의 의사를 보관하고 **연동 완료 시점에 동의 일시·약관 버전·관리자를 기록**하는 방식을 우선 제안함. 다만 AI 업무 설정 최초 저장(POST)이 동의 기록을 요구(403 CONSENT_REQUIRED)하므로 기록 시점(팝업 확인 즉시 / 업무 설정 저장 직전 / 연동 완료 시)은 개발 확인 필요' },
      { k: '연동 진행 중 이탈', v: '연동 상태는 **미연동 · 연동완료 2가지**로 정리함. 완료 전 이탈하면 미연동으로 유지하고 처음부터 다시 진행하며, 이미 만들어진 워크스페이스는 유지됨. 재진입 시 만들어 둔 워크스페이스를 재사용하는 방식 확인 필요' },
      { k: '약관 구성 법무 확인', v: '약관 전문은 초안이며 **같은 법인 위탁/제3자 제공 구분, 국외 이전 고지 방식, 보유기간**은 법무 확인 필요. 동의 항목을 3종(팬톡 AI 연동 이용약관 / 구매자 개인정보의 처리 위탁 / 구매자 개인정보의 국외 이전)으로 나눈 구성도 법무 확인 후 확정. 법령·ISMS-P 인증기준상 수탁자 공개·국외 이전 고지는 약관·처리방침 공개로도 충족될 수 있어 어느 화면에서 받을지 법무 판단 필요' },
      { k: '약관 재확인', v: '연동완료 후 [약관 보기] 버튼을 두지 않고 약관 버전·동의 기록만 노출함. 동의한 약관을 다시 볼 경로 필요 여부 확인 필요' },
      { k: '업무 9행 표시', v: 'AI 업무 9종을 표에서 **2열(AI 업무 / 처리 방식 2쌍)** 로 노출함. 업무별 처리 방식이 달라질 수 있어 항목별로 분리 표시함' },
      { k: '자동 처리 한도', v: '자동 처리 한도는 상점 1개 값이라 **표 형태 1행**으로 노출함. 자동 처리 업무 전체에 같은 한도가 적용되는지, 0원 설정의 의미(0원 환불 건만 자동 처리) 확인 필요' },
      { k: '설정 동기화 시점', v: '팬톡에서 설정을 저장한 뒤 이 화면에 반영되는 **동기화 시점**(즉시 / 새로고침)과 실패 시 표시 방식 확인 필요' },
      { k: '설정 변경 버튼', v: '[설정 변경]을 **미연동에서는 비활성**으로 정리함. 연동해제 후 재연동 전까지의 활성 여부 확인 필요' },
      { k: '관리자 아이디 표시', v: '처리 관리자 아이디는 **앞 3자 노출**로 제안함. 표시 기준 확정 필요' },
      { k: '미연동 API 응답', v: '미연동 시 3차 API 403 (2203) 응답 예시와 오류 본문 형식(code·message)은 명세서에 없음. 개발 확인 필요' },
    ] } };

const spec = {
  title: '팬톡AI상담 연동 설정', version: '1.1', date: '2026-12-14',
  revisions: [
    { version: 'v1.1', date: '2026-12-14', reason: '본부장 기획안(팬톡 AI 대메뉴 · 3차수 처리 · 감사 로그) 기준으로 재작성', changes: '연동 및 동의 설정(SCR-001)을 연동 설정으로 개편(약관 동의 팝업 추가, 연동 상태 2종), 팬톡 에이전트(로그인·워크스페이스·AI 업무 설정·자료 준비·답변 시험·연동 완료) 신규, 요청처리·쇼핑몰 챗봇 시트 제외', author: '최수빈', reviewer: '-' },
    { version: 'v1.0', date: '2026-12-09', reason: '-', changes: '최초 작성', author: '최수빈', reviewer: '-' },
  ],
  chapters: [
    { id: 'overview', title: '개요', icon: 'grid', sheets: [{ id: 'overview-doc', type: 'document', title: '개요', sections: [
      { title: '개정이력', kind: 'revisions', open: true },
      { title: '적용 기준', kind: 'html', htmlFile: 'policy/ov-summary.html', open: false },
      { title: '본부장 기획안 대비 변경', kind: 'html', htmlFile: 'policy/ov-diff.html', open: false },
    ] }] },
    { id: 'ch-admin', title: '블로그페이 관리자', icon: 'layout', sheets: [linkSheet] },
    { id: 'ch-agent', title: '팬톡 에이전트', icon: 'user-plus', sheets: agentSheets.map(toSheet) },
  ],
};
fs.writeFileSync(path.join(V, 'spec.json'), JSON.stringify(spec, null, 1));
console.log('spec.json', fs.statSync(path.join(V, 'spec.json')).size);
