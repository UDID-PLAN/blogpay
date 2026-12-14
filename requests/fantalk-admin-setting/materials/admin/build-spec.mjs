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

// ───────── 블로그페이 관리자 SCR-001 ─────────
const admSel = (extra) => ({ 1: '#gnbAi', 2: '#lnb', 3: '#warn', 4: '#rUse', 5: '#rConsent', 6: '#cAllow', 7: '#cHist', 8: '#btnList', 9: '#btnAgent', ...extra });
const A_COMMON = [
  { n: 1, title: '팬톡 AI 대메뉴', lines: ['상단 메뉴바의 부가서비스 오른쪽에 [팬톡 AI] 대메뉴를 노출하고 NEW 표시', '클릭 시 연동 및 동의 설정 화면으로 이동'] },
  { n: 2, title: '좌측 메뉴 3종', lines: ['연동 및 동의 설정 / AI 주문 요청 · 처리 / 전체 감사 로그 · 추적', '요청 상세는 메뉴에 없고 AI 주문 요청 · 처리 목록에서 건을 눌러 진입'] },
  { n: 3, title: '상단 안내', lines: [copy('• 연동을 켜면 상점 구매자의 문의에 팬톡 AI가 답하고, 허용된 범위 안에서 주문 정보를 조회·처리합니다.\n• 관리자 화면의 블로그페이 고객센터 상담창은 이 설정과 관계없이 그대로 유지됩니다.')] },
];
const T = (n, rest) => ({ n, ...rest });
const stDefault = S('a-link-before', AH, admSel({ 10: '#btnStart' }));
const stDone = S('a-link-done', AH, admSel({ 10: '#btnTerms', 11: '#btnRevoke' }));
const csOff = S('a-link-off', AH, { 4: '#rUse', 5: '#rConsent' });
const csRevoked = S('a-link-revoked', AH, { 5: '#rConsent' });
const csNew = S('a-link-done-new', AH, { 6: '#cAllow', 9: '#btnAgent' });
const stTerms = S('a-link-terms', AH, { 1: '#tbox', 2: '#mClose' });
const stRevoke = S('a-link-revoke', AH, { 1: '#nMsg', 2: '#mCancel', 3: '#mOk' });
const HISTORY = (n) => T(n, { title: '동의 및 연동 변경 이력', lines: ['약관 판본, 동의·철회·연동 변경 시각, 처리 관리자 아이디를 수정할 수 없는 기록으로 노출', '처리 관리자 아이디는 앞 3자만 노출하고 나머지는 ***로 표시', '이력이 없으면 {{변경 이력이 없습니다.}} 노출'] });
const LIST = (n) => T(n, { title: '버튼 - AI 주문 요청 · 처리 목록', lines: ['클릭 시 AI 주문 요청 · 처리 목록 화면으로 이동'] });
const ALLOW = (n, extraLines = []) => T(n, { title: '팬톡 에이전트 직접 처리 허용 현황 (읽기 전용)', lines: ['팬톡 에이전트에서 저장한 3차 기능 9종의 처리 방식, 설정 판본, 자동 한도를 그대로 노출', '처리 방식 4종 : 사용 안함 / 요청 접수만 / 승인 후 실행 / 자동 실행', '이 화면에서는 수정할 수 없고, 팬톡에서 저장하면 블로그페이 DB에 동기화되어 반영', ...extraLines] });
const BTN_AGENT = (n, lines) => T(n, { title: '버튼 - 팬톡 에이전트에서 설정 변경', lines });

const linkStates = [
  { id: 'default', label: '미연동', ...stDefault, marks: stDefault.marks, annotations: [
    ...A_COMMON,
    T(4, { title: '팬톡 AI 연동 사용', lines: ['사용함 / 사용안함 중 1개 선택', '처음 진입한 상점은 {{사용안함}}이 기본값', '동의 전 [사용함] 클릭 시 선택은 사용안함으로 유지하고 팬톡 에이전트 새 창을 노출', '사용안함이면 팬톡의 조회·처리 API 요청을 즉시 거절 (403 / 2203)'],
      cases: [{ label: '동의 전' }, { label: '사용안함 (동의 유지)', image: csOff.image, marks: csOff.marks.filter(m => m.n === 4) }] }),
    T(5, { title: '정보 공유 동의', lines: ['동의 상태를 한 줄로 노출', '동의 전 : [동의 안 함] 배지와 안내 문구, [팬톡 AI 연동 시작 ↗] 버튼 노출', '철회 후 : [동의 안 함] 배지와 철회 일시 노출'],
      cases: [{ label: '동의 전' }, { label: '동의 철회 후', image: csRevoked.image, marks: csRevoked.marks.filter(m => m.n === 5) }] }),
    ALLOW(6, ['미연동 상태에서는 모든 항목이 {{사용 안함}}, 설정 판본 v0, 자동 한도 0원으로 노출']),
    HISTORY(7), LIST(8),
    BTN_AGENT(9, ['동의 전에는 비활성', '동의 후 클릭 시 팬톡 에이전트를 새 창으로 노출']),
    T(10, { title: '버튼 - 팬톡 AI 연동 시작', lines: ['클릭 시 팬톡 에이전트를 새 창으로 노출 ([사용함] 선택과 동일 동작)', '약관 동의는 에이전트에서 진행, 에이전트 완료 후 이 화면에 연동 완료 상태 반영', go('시작 화면 → ', { sheet: 'ag-login', state: 'default', label: '로그인·가입' })] }),
  ] },
  { id: 'done', label: '연동 완료', ...stDone, marks: opens(stDone.marks, { 10: 'terms', 11: 'revoke' }), annotations: [
    ...A_COMMON,
    T(4, { title: '팬톡 AI 연동 사용', lines: ['사용함 / 사용안함 중 1개 선택', '사용안함으로 바꾸면 팬톡의 조회·처리 API 요청을 즉시 거절 (403 / 2203)하고 변경 이력에 {{연동 끔}} 기록', '동의가 유지된 상태에서 [사용함] 선택 시 에이전트 없이 바로 연동 켬']
      ,cases: [{ label: '사용함' }, { label: '사용안함 (동의 유지)', image: csOff.image, marks: csOff.marks.filter(m => m.n === 4) }] }),
    T(5, { title: '정보 공유 동의', lines: ['동의 상태, 약관 판본, 동의 시각, 동의 관리자를 한 줄에 노출', '동의 철회 시 연동 사용이 자동으로 사용안함으로 전환'] }),
    ALLOW(6, ['연동 직후에는 모든 항목이 {{사용 안함}}이며, 에이전트에서 허용한 항목부터 반영']
      ),
    HISTORY(7), LIST(8),
    BTN_AGENT(9, ['클릭 시 팬톡 에이전트를 새 창으로 노출', '3차 기능 9종의 처리 방식과 자동 한도는 에이전트에서만 변경']),
    T(10, { title: '버튼 - 약관 보기', lines: ['클릭 시 동의한 약관 판본의 약관 팝업 노출', '팝업을 확인해도 동의 상태는 바뀌지 않음'], opens: 'terms' }),
    T(11, { title: '버튼 - 동의 철회', lines: ['클릭 시 동의 철회 확인 알림 노출'], opens: 'revoke' }),
  ] },
  { id: 'terms', label: '약관 보기', ...stTerms, annotations: [
    T(1, { title: '약관 본문', lines: [copy('1. 상점 구매자 문의 응대를 위해 주문·배송·결제 상태를 조회합니다.\n2. 구매자 문자 인증(SMS OTP) 번호는 주문자 대조에만 사용합니다.\n3. 3차 직접 처리는 판매자가 팬톡 에이전트에서 별도 허용한 항목만 실행합니다.\n4. 언제든 연동을 끄면 조회·처리 요청이 즉시 차단됩니다.')] }),
    T(2, { title: '버튼 - 닫기', lines: ['클릭 시 팝업 닫힘, 동의 상태 변경 없음'] }),
  ] },
  { id: 'revoke', label: '동의 철회 확인', ...stRevoke, group: '알림', annotations: [
    T(1, { title: '알림 문구', lines: [copy('정보 공유 동의를 철회하면 팬톡 AI 연동 사용도 함께 꺼집니다.\n계속할까요?')] }),
    T(2, { title: '버튼 - 취소', lines: ['클릭 시 알림 닫힘, 연동 완료 상태 유지'] }),
    T(3, { title: '버튼 - 확인', lines: ['클릭 시 동의 철회 처리 후 연동 사용을 사용안함으로 전환', '변경 이력에 {{동의 철회 · 연동 끔}} 기록', go('전환 화면 → ', { sheet: 'link-main', state: 'default', n: 5, case: '5:1', label: '동의 철회 후' })] }),
  ] },
];
linkStates[0].annotations.forEach(a => a);

// ───────── 팬톡 에이전트 ─────────
const gSel = (extra) => ({ 1: '#back', 2: '#steps', 3: '#sd', ...extra });
const G_COMMON = [
  T(1, { title: '링크 - 블로그페이 관리자로 돌아가기', lines: ['클릭 시 에이전트 창 닫힘, 블로그페이 관리자로 복귀', '진행 중이던 단계는 저장하지 않으며 다시 시작하면 처음부터 진행'] }),
  T(2, { title: '진행 단계', lines: ['로그인 → 약관 동의 → 워크스페이스 → 자료 준비 → 답변 시험 5단계 중 현재 단계 강조', '이미 로그인된 상태면 로그인 단계를 건너뜀'] }),
];
const gs = (name, sel, extra) => S(name, GH, gSel(sel), extra);
const login = gs('g-login', { 4: '#shop', 5: ['#iMail', '#iPw'], 6: '#bLogin', 7: '#lSignup', 8: '#sess' });
const signup = gs('g-signup', { 4: '#shop', 5: ['#iMail', '#iPw', '#iPw2'], 6: '#bLogin', 7: '#lSignup' });
const consent = gs('g-consent', { 4: '#shop', 5: '#acc', 6: '#terms', 7: '#ck', 8: '#bAgree' });
const consentOn = gs('g-consent-on', { 4: '#shop', 5: '#acc', 6: '#terms', 7: '#ck', 8: '#bAgree' });
const ws = gs('g-ws', { 4: '#wsA', 5: '#wsB', 6: '#wsNew', 7: '#wsNote' });
const wsNew = S('g-ws-new', GH, { 1: '#dName', 2: '#dCancel', 3: '#dOk' });
const prepRun = gs('g-prep-run', { 4: '#cPrep', 5: '#bLater' });
const prepDone = gs('g-prep-done', { 4: '#met', 5: '#mAuto', 6: '#nRest', 7: '#bNext' });
const t0 = gs('g-test-0', { 4: '#chips', 5: '#wd', 6: '#bSkip', 7: '#bApply' });
const t1 = gs('g-test-1', { 4: '#chips', 5: '#wd', 6: '#ev', 7: '#bSkip', 8: '#bApply' });
const t2 = gs('g-test-2', { 4: '#chips', 5: '#wd', 6: '#ev', 7: '#nRef', 8: '#bSkip', 9: '#bApply' });
const done = S('g-done', GH, { 1: '#back', 2: '#sum', 3: '#bBack' });
const SHOP = T(4, { title: '연동 상점', lines: ['블로그페이 관리자에서 연동을 시작한 상점명과 쇼핑몰 주소 노출 (수정 불가)'] });
const SD = (t) => T(3, { title: '안내 문구', lines: [copy(t)] });

const agentSheets = [
  { id: 'ag-login', tab: '로그인·가입', icon: 'login', title: '로그인·가입', menuPath: '팬톡 에이전트 > 로그인·가입 (새 창)', kind: 'new',
    intro: ['블로그페이 관리자에서 시작한 판매자가 팬톡 계정으로 로그인하거나 회원가입하는 화면'],
    states: [
      { id: 'default', label: '로그인', ...login, annotations: [...G_COMMON, SD('블로그페이 쇼핑몰 구매자 문의에 팬톡 AI가 답하도록 연결합니다.'), SHOP,
        T(5, { title: '이메일 · 비밀번호', lines: ['팬톡 계정의 이메일과 비밀번호 입력'] }),
        T(6, { title: '버튼 - 로그인', lines: ['클릭 시 팬톡 로그인 처리 후 약관 동의 화면으로 이동', go('이동 화면 → ', { sheet: 'ag-consent', state: 'default', label: '약관 동의' })] }),
        T(7, { title: '링크 - 회원가입', lines: ['클릭 시 회원가입 화면으로 전환'], go: undefined }),
        T(8, { title: '로그인 상태 안내', lines: ['팬톡에 이미 로그인된 상태(세션 유지)에서 에이전트를 열면 이 화면 없이 약관 동의 화면으로 이동'] }),
      ] },
      { id: 'signup', label: '회원가입', ...signup, annotations: [...G_COMMON, SD('가입 후 같은 창에서 약관 동의와 연동을 이어서 진행합니다.'), SHOP,
        T(5, { title: '이메일 · 비밀번호 · 비밀번호 확인', lines: ['팬톡 계정으로 사용할 이메일과 비밀번호 입력'] }),
        T(6, { title: '버튼 - 가입하고 계속하기', lines: ['클릭 시 팬톡 계정 생성 후 약관 동의 화면으로 이동'] }),
        T(7, { title: '링크 - 로그인', lines: ['클릭 시 로그인 화면으로 전환'] }),
      ] },
    ],
    policy: 'policy/agent-login.html',
    flow: [{ label: '로그인 (세션이 있으면 생략)', sheet: 'ag-login', state: 'default', n: 6 }, { label: '회원가입', sheet: 'ag-login', state: 'signup', n: 6 }],
    questions: [
      { k: '가입 입력 항목', v: '팬톡 회원가입에 필요한 **필수 입력 항목**(이메일·비밀번호 외 이름·휴대폰 인증 등)과 약관 구성 확인 필요' },
      { k: '로그인 창 호출·세션 재사용', v: '블로그페이에서 팬톡 로그인 창을 **새 창으로 호출**하고 팬톡 **로그인 세션을 재사용**하는 방식 개발·팬톡 확인 필요' },
      { k: '관리자 비밀번호 저장', v: '블로그페이 상점 연결 시 **관리자 비밀번호를 저장하지 않는** 인증 방식(토큰·키 발급) 개발·팬톡 확인 필요. 현행 팬톡 블로그페이 연결은 비밀번호를 암호화 보관' },
    ] },
  { id: 'ag-consent', tab: '약관 동의', icon: 'doc-check', title: '약관 동의', menuPath: '팬톡 에이전트 > 약관 동의 (새 창)', kind: 'new',
    intro: ['팬톡 AI 연동 정보 공유 약관을 확인하고 하나의 체크박스로 동의하는 화면'],
    states: [
      { id: 'default', label: '동의 전', ...consent, annotations: [...G_COMMON, SD('동의 후 이 상점과 팬톡 AI가 연결됩니다.'), SHOP,
        T(5, { title: '팬톡 계정', lines: ['로그인된 팬톡 계정 노출', '[다른 계정으로 로그인] 클릭 시 로그아웃 후 로그인 화면으로 이동'] }),
        T(6, { title: '약관 본문', lines: ['팬톡 AI 연동 정보 공유 약관(v3.0) 4개 항목 노출', copy('1. 상점 구매자 문의 응대를 위해 주문·배송·결제 상태를 조회합니다.\n2. 구매자 문자 인증(SMS OTP) 번호는 주문자 대조에만 사용합니다.\n3. 3차 직접 처리는 판매자가 팬톡 에이전트에서 별도 허용한 항목만 실행합니다.\n4. 언제든 연동을 끄면 조회·처리 요청이 즉시 차단됩니다.')] }),
        T(7, { title: '체크박스 - 약관 동의 (필수)', lines: ['약관 전체에 대한 필수 동의 1개', '체크 시 [동의하고 계속하기] 활성'] }),
        T(8, { title: '버튼 - 동의하고 계속하기', lines: ['체크 전 비활성'] }),
      ] },
      { id: 'checked', label: '동의 체크', ...consentOn, annotations: [...G_COMMON, SD('동의 후 이 상점과 팬톡 AI가 연결됩니다.'), SHOP,
        T(5, { title: '팬톡 계정', lines: ['로그인된 팬톡 계정 노출'] }),
        T(6, { title: '약관 본문', lines: ['팬톡 AI 연동 정보 공유 약관(v3.0) 4개 항목 노출'] }),
        T(7, { title: '체크박스 - 약관 동의 (필수)', lines: ['체크 상태'] }),
        T(8, { title: '버튼 - 동의하고 계속하기', lines: ['클릭 시 동의 일시·약관 판본·동의 관리자를 기록하고 워크스페이스 선택 화면으로 이동', '블로그페이 관리자에는 정보 공유 동의 {{동의함}}, 연동 사용 {{사용함}}으로 반영', go('이동 화면 → ', { sheet: 'ag-ws', state: 'default', label: '워크스페이스' })] }),
      ] },
    ],
    policy: 'policy/agent-consent.html',
    flow: [{ label: '약관 확인', sheet: 'ag-consent', state: 'default', n: 6 }, { label: '필수 동의 체크', sheet: 'ag-consent', state: 'checked', n: 7 }, { label: '동의하고 계속하기', sheet: 'ag-consent', state: 'checked', n: 8 }],
    questions: [
      { k: '약관 본문', v: '약관 v3.0 본문에 **구매자 개인정보 처리 위탁(팬톡·수탁사)과 국외 이전(AI 모델 호출)** 고지가 포함되는지 법무 확인 필요. 포함되지 않으면 별도 고지 위치 확정 필요' },
      { k: '동의 기록 전달', v: '에이전트에서 받은 동의(일시·판본·관리자)를 블로그페이에 **전달하는 API**가 1~3차 명세서에 없음. 개발·팬톡 확인 필요' },
      { k: '동의 관리자 아이디', v: '동의한 사람이 팬톡 계정이므로 블로그페이 **관리자 아이디와 매핑하는 방식** 확인 필요' },
    ] },
  { id: 'ag-ws', tab: '워크스페이스', icon: 'grid', title: '워크스페이스 선택', menuPath: '팬톡 에이전트 > 워크스페이스 선택 (새 창)', kind: 'new',
    intro: ['이 상점의 구매자 문의를 받을 팬톡 워크스페이스를 선택하거나 새로 만드는 화면'],
    states: [
      { id: 'default', label: '선택', ...ws, annotations: [...G_COMMON, SD('이 상점의 구매자 문의가 선택한 워크스페이스로 들어옵니다.'),
        T(4, { title: '워크스페이스 - 연결됨', lines: ['이 상점과 이미 연결된 워크스페이스는 [이 상점에 연결됨] 태그 노출', '클릭 시 기존에 연결된 설정값을 그대로 불러와 다음 단계로 이동'] }),
        T(5, { title: '워크스페이스 - 미연결', lines: ['팬톡 계정의 다른 워크스페이스 목록 노출', '클릭 시 해당 워크스페이스에 이 상점을 연결하고 자료 준비 화면으로 이동', go('이동 화면 → ', { sheet: 'ag-prep', state: 'run', label: '자료 준비' })] }),
        T(6, { title: '행 - 새 워크스페이스 만들기', lines: ['클릭 시 새 워크스페이스 만들기 창 노출'], opens: 'new' }),
        T(7, { title: '안내 문구', lines: [copy('이미 이 상점과 연결된 워크스페이스가 있으면 그 값을 그대로 불러옵니다. 참여할 다른 워크스페이스가 있다면 워크스페이스 소유자에게 문의하세요.')] }),
      ].map(a => a.n === 6 ? a : a) },
      { id: 'new', label: '새로 만들기', ...wsNew, annotations: [
        T(1, { title: '이름', lines: ['워크스페이스 이름 입력, 기본값은 상점명', '필수 입력은 이름 1개'] }),
        T(2, { title: '버튼 - 취소', lines: ['클릭 시 창 닫힘, 워크스페이스 선택 화면 유지'] }),
        T(3, { title: '버튼 - 만들고 연결하기', lines: ['클릭 시 워크스페이스를 만들고 이 상점에 연결한 뒤 자료 준비 화면으로 이동'] }),
      ] },
    ],
    policy: 'policy/agent-ws.html',
    flow: [{ label: '워크스페이스 선택', sheet: 'ag-ws', state: 'default', n: 4 }, { label: '새 워크스페이스', sheet: 'ag-ws', state: 'default', n: 6 }, { label: '만들고 연결하기', sheet: 'ag-ws', state: 'new', n: 3 }],
    questions: [
      { k: '연결된 워크스페이스의 다음 단계', v: '이미 연결된 워크스페이스를 선택했을 때 **자료 준비·답변 시험을 생략하고 완료로 이동**할지 확인 필요(우선 제안: 자료가 있으면 생략)' },
      { k: '다른 상점이 연결된 워크스페이스', v: '이미 **다른 상점이 연결된 워크스페이스**에 이 상점을 연결할 수 있는지(워크스페이스당 상점 수) 팬톡 확인 필요' },
      { k: '워크스페이스 개수 한도', v: '조직당 워크스페이스 10개 한도 도달 시 [새 워크스페이스 만들기] 노출·안내 방식 확인 필요' },
    ] },
  { id: 'ag-prep', tab: '자료 준비', icon: 'book', title: '자료 준비', menuPath: '팬톡 에이전트 > 자료 준비 (새 창)', kind: 'new',
    intro: ['상점 사이트를 읽어 AI 답변 자료를 자동으로 만들고, 필수 자료를 자동 승인하는 화면'],
    states: [
      { id: 'run', label: '생성 중', ...prepRun, annotations: [...G_COMMON, T(3, { title: '안내 문구', lines: [copy('상점 사이트를 읽어 배송·교환/반품·결제·상품 안내 자료를 만듭니다. 창을 닫아도 계속 진행됩니다.')] }),
        T(4, { title: '진행 상태', lines: ['상점 사이트 읽기 → 주제별 답변 자료 만들기 → 필수 자료 승인 순서로 진행 상태 노출', '상점 사이트 주소는 블로그페이 쇼핑몰 주소를 자동 사용하며 점주 입력 없음', '보통 1~2분 소요', '완료되면 알림톡·문자로 안내'] }),
        T(5, { title: '버튼 - 알림 받고 나중에 보기', lines: ['클릭 시 에이전트를 닫고 블로그페이 관리자로 복귀', '자료 생성은 계속 진행되며 완료 시 알림 발송'] }),
      ] },
      { id: 'done', label: '생성 완료', ...prepDone, annotations: [...G_COMMON, T(3, { title: '안내 문구', lines: [copy('필수 자료는 자동으로 승인되어 바로 답변에 쓰입니다.')] }),
        T(4, { title: '생성 결과', lines: ['읽은 페이지 수, 만든 자료 수, 자동 승인 수 노출'] }),
        T(5, { title: '자동 승인', lines: ['필수 자료 4종(배송 · 교환/반품 · 결제 · 상품)을 사용자 확인 없이 자동 승인', '승인된 자료만 AI 답변에 사용'] }),
        T(6, { title: '나머지 자료 안내', lines: ['자동 승인 대상이 아닌 자료는 승인 전이라 답변에 쓰이지 않음', '[지식 센터에서 보기 ↗] 클릭 시 팬톡 지식 센터를 새 창으로 노출 (확인·승인은 팬톡에서 진행)'] }),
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
  { id: 'ag-test', tab: '답변 시험', icon: 'layout-split', title: '답변 시험', menuPath: '팬톡 에이전트 > 답변 시험 (새 창)', kind: 'new',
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
  { id: 'ag-done', tab: '연동 완료', icon: 'doc-check', title: '연동 완료', menuPath: '팬톡 에이전트 > 연동 완료 (새 창)', kind: 'new',
    intro: ['연동 적용을 마치고 블로그페이 관리자로 복귀하는 화면'],
    states: [
      { id: 'default', label: '연동 완료', ...done, annotations: [
        T(1, { title: '링크 - 블로그페이 관리자로 돌아가기', lines: ['클릭 시 에이전트 창 닫힘, 블로그페이 관리자로 복귀'] }),
        T(2, { title: '연동 결과', lines: ['워크스페이스명, 동의한 약관 판본, 직접 처리 허용 상태 요약 노출', '연동 직후 직접 처리 허용 항목은 모두 {{사용 안함}}'] }),
        T(3, { title: '버튼 - 블로그페이 관리자로 돌아가기', lines: ['클릭 시 블로그페이 관리자 연동 및 동의 설정으로 복귀', go('복귀 화면 → ', { sheet: 'link-main', state: 'done', n: 1, label: '연동 완료' })] }),
      ] },
    ],
    policy: 'policy/agent-done.html',
    flow: [{ label: '연동 완료', sheet: 'ag-done', state: 'default', n: 2 }, { label: '관리자로 복귀', sheet: 'ag-done', state: 'default', n: 3 }],
    questions: [
      { k: '복귀 방식', v: '창을 닫고 부모 창을 **새로고침**하는 방식인지, 블로그페이 URL로 **이동**하는 방식인지 개발 확인 필요' },
      { k: '직접 처리 허용 설정', v: '3차 기능 9종 처리 방식은 연동 직후 모두 **사용 안함**이며, 변경은 에이전트의 별도 설정 화면에서 진행함. 해당 화면은 이 기획서 범위 외이며 팬톡 기준 화면 확인 필요' },
    ] },
];
// 링크 - 회원가입 전환은 state 이동으로 표기
agentSheets[0].states[0].annotations.find(a => a.n === 7).lines = [go('클릭 시 회원가입 화면으로 전환 → ', { sheet: 'ag-login', state: 'signup', label: '회원가입' })];
agentSheets[0].states[1].annotations.find(a => a.n === 7).lines = [go('클릭 시 로그인 화면으로 전환 → ', { sheet: 'ag-login', state: 'default', label: '로그인' })];
// 링크 - 돌아가기: 공통 2번 이전 단계 연결 (워크스페이스 6번 opens)
agentSheets[2].states[0].marks = opens(agentSheets[2].states[0].marks, { 6: 'new' });

const toSheet = (s) => ({ id: s.id, tab: s.tab, icon: s.icon, title: s.title, menuPath: s.menuPath, kind: s.kind, intro: s.intro, devices: { pc: { states: s.states.map(({ id, label, image, marks, annotations, group }) => ({ id, label, image, marks, annotations, ...(group ? { group } : {}) })) }, mobile: null }, annotations: [], blocks: { policyHtml: s.policy, flow: s.flow, questions: s.questions } });

const linkSheet = { id: 'link-main', tab: '연동 및 동의 설정', icon: 'link', title: '연동 및 동의 설정', menuPath: '팬톡 AI > 연동 관리 > 연동 및 동의 설정 · /controller/fantalk/integration', kind: 'new',
  intro: ['판매자가 팬톡 AI 연동 사용과 정보 공유 동의를 관리하고, 팬톡 에이전트에서 정한 직접 처리 허용 현황을 읽기 전용으로 확인하는 화면'],
  devices: { pc: { states: linkStates.map(({ id, label, image, marks, annotations, group }) => ({ id, label, image, marks, annotations, ...(group ? { group } : {}) })) }, mobile: null },
  annotations: [],
  blocks: { policyHtml: 'policy/link.html',
    flow: [
      { label: '연동 및 동의 설정 진입', sheet: 'link-main', state: 'default', n: 1 }, { label: '연동 시작', sheet: 'link-main', state: 'default', n: 10 },
      { label: '팬톡 에이전트에서 로그인·약관 동의·워크스페이스·자료 준비 (팬톡 에이전트 장 참고)', sheet: 'link-main', state: 'default', n: 10 }, { label: '연동 완료 상태 확인', sheet: 'link-main', state: 'done', n: 4 },
      { label: '약관 보기', sheet: 'link-main', state: 'done', n: 10 }, { label: '동의 철회', sheet: 'link-main', state: 'done', n: 11 }, { label: '철회 확인', sheet: 'link-main', state: 'revoke', n: 3 },
    ],
    questions: [
      { k: '연동 사용 기본값', v: '처음 진입한 상점은 **사용안함 + 동의 안 함**으로 시작하는 것으로 정리함. 이 상태의 기준 화면이 없어 확인 필요' },
      { k: '미동의 상태에서 사용함 선택', v: '[사용함] 선택 시 선택은 사용안함으로 유지하고 에이전트를 여는 방식으로 정리함. 에이전트를 **중간에 닫았을 때** 상태(동의 전 유지) 확인 필요' },
      { k: '허용 현황 행 수', v: '9종을 **9개 행**으로 분리해 표시함(기존 8행은 주문 취소 철회·구독 취소를 묶어 표시). 항목별 허용 상태가 달라질 수 있어 분리 필요' },
      { k: '자동 한도', v: '자동 한도(autoLimitKrw)는 상점 1개 값이라 **설정 판본 옆에 1회만 표시**하고 항목별 배지에서는 금액을 뺌. 자동 실행 항목 전체에 같은 한도가 적용되는지, 0원 설정의 의미(0원 환불 건만 자동 실행) 확인 필요' },
      { k: '허용 현황 표시 시점', v: '팬톡에서 설정을 저장한 뒤 이 화면에 반영되는 **동기화 시점**(즉시 / 새로고침)과 실패 시 표시 방식 확인 필요' },
      { k: '연동 설정 변경 버튼', v: '동의 전 [팬톡 에이전트에서 설정 변경 ↗]을 **비활성**으로 정리함. 연동만 끈 상태(동의 유지)에서의 활성 여부 확인 필요' },
      { k: '약관 필수 항목', v: '필수 동의를 **약관 1개·체크 1개**로 정리함. 변경 이력 비고의 \'필수 약관 2종\' 표기는 이에 맞게 수정함' },
      { k: '관리자 아이디 표시', v: '처리 관리자 아이디는 **앞 3자 노출**로 제안함. 표시 기준 확정 필요' },
      { k: '연동 사용 API', v: '사용안함 시 3차 API 403 (2203) 응답 예시와 오류 본문 형식(code·message)은 명세서에 없음. 개발 확인 필요' },
    ] } };

const spec = {
  title: '팬톡AI상담 연동 설정', version: '1.1', date: '2026-12-14',
  revisions: [
    { version: 'v1.1', date: '2026-12-14', reason: '본부장 기획안(팬톡 AI 대메뉴 · 3차수 처리 · 감사 로그) 기준으로 재작성', changes: '연동 및 동의 설정(SCR-001)을 기준으로 개편, 팬톡 에이전트(로그인·약관 동의·워크스페이스·자료 준비·답변 시험·연동 완료) 신규, 요청처리·쇼핑몰 챗봇 시트 제외', author: '최수빈', reviewer: '-' },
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
