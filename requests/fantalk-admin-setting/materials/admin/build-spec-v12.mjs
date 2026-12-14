// v1.2 spec.json 생성: v1.1 spec.json 을 기반으로 요청 관리 · 처리 이력 · 요청 상세 시트를 추가한다 (v1.1 산출물은 수정하지 않음).
// 실행: (cwd = materials/admin) python3 build-real-v12.py && node build-spec-v12.mjs
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
const ROOT = path.resolve('../../../..');
const REQ = path.resolve('../..');
const V = path.join(REQ, 'v1.2');
const V11 = path.join(REQ, 'v1.1');
const sh = (c, a) => spawnSync(c, a, { encoding: 'utf8', cwd: ROOT, maxBuffer: 1 << 26, env: { ...process.env, SHOW_SCROLLBARS: '1' } });
const html = (name) => `requests/fantalk-admin-setting/materials/admin/real/${name}.html`;
const shot = (name, h) => {
  const out = `/tmp/${name}.png`; fs.rmSync(out, { force: true });
  const r = sh('node', ['tools/capture/shot.mjs', html(name), out, 'pc', String(h)]);
  if (!fs.existsSync(out)) throw new Error('shot ' + name + r.stderr);
  sh('python3', ['-c', `from PIL import Image;Image.open('${out}').convert('RGB').save('${V}/screens/${name}.webp','WEBP',quality=68,method=6)`]);
};
const measure = (name, map, h) => {
  const r = sh('node', ['tools/capture/measure.mjs', html(name), JSON.stringify(map), '', String(h)]);
  const m = /(\[\{.*\}\])\s*$/s.exec(r.stdout || ''); if (!m) throw new Error('measure ' + name + ' ' + r.stdout + r.stderr); return JSON.parse(m[1]);
};
const T = (n, rest) => ({ n, ...rest });
const copy = (t) => ({ t: '문구', copy: t });
const go = (t, g) => ({ t, go: g });
// items: [{sel, title, lines, opens?}] → 마커 번호는 순서대로
const mk = (id, label, name, h, items, extra = {}) => {
  shot(name, h);
  const sel = {}; items.forEach((it, i) => { if (!it.noMark) sel[i + 1] = [it.sel]; });
  const marks = measure(name, sel, h).map(m => (items[m.n - 1].opens ? { ...m, opens: items[m.n - 1].opens } : m));
  const caseOf = (it, i) => it.cases ? { cases: it.cases.map((c) => {
    if (c.name) { const hh = c.h || h; shot(c.name, hh); return { label: c.label, image: `screens/${c.name}.webp`, marks: measure(c.name, c.map || { [i + 1]: [c.sel] }, hh) }; }
    return c.sel ? { label: c.label, marks: measure(name, { [i + 1]: [c.sel] }, h) } : { label: c.label }; }) } : {};
  const annotations = items.map((it, i) => T(i + 1, { title: it.title, lines: it.lines, ...(it.opens ? { opens: it.opens } : {}), ...(it.showCase ? { showCase: it.showCase } : {}), ...caseOf(it, i) }));
  return { id, label, image: `screens/${name}.webp`, marks, annotations, ...extra };
};
const AH = 1250, DH = 1200, LH = 1900, MH = 1000;

// ───────── 요청 관리 ─────────
const L = 'b-req-';
const st = (id) => `#${id} td:nth-child(7)`, who = (id) => `#${id} td:nth-child(8)`;
const listStates = [
  mk('default', '목록', L + 'list', LH, [
    { sel: '#sumBar', title: '상태별 건수', lines: [{ t: '상태별 건수를 노출', sub: ['총 요청건수', '승인 대기', '직접 처리 필요', '처리 완료', '반려', '처리 불가'] }, '건수 클릭 시 해당 상태의 요청만 목록에 노출하며 총 요청건수 클릭 시 전체 요청 노출'] },
    { sel: '#search', title: '검색 조건', lines: ['요청 기간(기본 최근 1개월), 요청 유형, 처리 방식, 상태, 주문번호 · 접수번호 · 상품명으로 조회', '[검색] 클릭 시 조건에 맞는 요청만 노출'] },
    { sel: '#btnExcel', title: '버튼 - 엑셀 다운로드', lines: ['클릭 시 목록을 엑셀 파일로 내려받음', '연락처 · 상세주소 · 환불 계좌번호는 가림 처리 상태로 저장'] },
    { sel: '#selSort', title: '정렬', lines: ['기본은 {{접수일시순}}으로 최근 접수 건이 위에 노출', '{{처리 대기순}} 선택 시 승인 대기 → 직접 처리 필요 → 그 외 순으로 노출하고 같은 상태 안에서는 접수일시 최신순'] },
    { sel: st('r1'), title: '요청상태', lines: ['요청의 처리 상태를 태그로 노출', '{{승인 대기}} : 처리 방식이 {{승인후 처리}}인 건, 또는 {{자동 처리}} 건이 자동 처리 한도를 넘은 건 (한도를 넘은 건은 태그 아래 {{자동 처리 한도 초과}} 안내 노출)', '{{직접 처리 필요}} : 처리 방식이 {{요청 접수만}}인 건', '{{처리 완료}} · {{반려}} · {{처리 불가}} : 처리 결과가 정해진 건'],
      cases: [{ label: '승인 대기' }, { label: '한도 초과', sel: st('r2') }, { label: '직접 처리 필요', sel: st('r3') }, { label: '처리 완료', sel: st('r5') }, { label: '반려', sel: st('r7') }, { label: '처리 불가', sel: st('r10') }] },
    { sel: who('r1'), title: '처리자', lines: ['요청을 처리한 주체를 노출하며 처리 전 건은 -로 노출', '{{AI 자동}} : 자동 처리한 건', '{{관리자 아이디 일부}} : 판매자가 승인 · 반려 · 처리 완료 · 처리 불가로 처리한 건', '{{시스템}} : 승인 직전 주문 상태 확인에서 처리하지 못한 건'],
      cases: [{ label: '미처리' }, { label: 'AI 자동', sel: who('r5') }, { label: '관리자', sel: who('r8') }, { label: '시스템', sel: who('r10') }] },
    { sel: '#bAr1', title: '버튼 - 승인', lines: ['승인 대기 건에만 노출', '클릭 시 승인 확인 창 노출', go('확인 창 → ', { sheet: 'req-list', state: 'approve', label: '요청 승인' })], opens: 'approve' },
    { sel: '#bRr1', title: '버튼 - 반려', lines: ['승인 대기 건에만 노출', '클릭 시 반려 사유 입력 창 노출', go('입력 창 → ', { sheet: 'req-list', state: 'reject', label: '요청 반려' })], opens: 'reject' },
    { sel: '#bCr3', title: '버튼 - 처리 완료', lines: ['직접 처리 필요 건에만 노출', '클릭 시 처리 완료 확인 창 노출', go('확인 창 → ', { sheet: 'req-list', state: 'done', label: '처리 완료 확인' })], opens: 'done' },
    { sel: '#bUr3', title: '버튼 - 처리 불가', lines: ['직접 처리 필요 건에만 노출', '클릭 시 처리 불가 사유 입력 창 노출', go('입력 창 → ', { sheet: 'req-list', state: 'unable', label: '처리 불가 등록' })], opens: 'unable' },
    { sel: '#bDr1', title: '버튼 - 상세보기', lines: ['모든 건에 노출', '클릭 시 요청 상세 화면으로 이동', go('이동 화면 → ', { sheet: 'req-detail', state: 'default', label: '요청 상세' })] },
  ]),
  mk('approve', '요청 승인', L + 'approve', MH, [
    { sel: '#mApproveB', title: '확인 창 - 요청 승인', lines: ['접수번호 · 요청유형, 주문번호와 요청 유형별 변경 내용(항목 / 변경 전 / 변경 요청 내용)을 노출'] },
    { sel: '#mNo', title: '버튼 - 취소', lines: ['클릭 시 창만 닫힘'] },
    { sel: '#mYes', title: '버튼 - 승인', lines: ['클릭 시 요청이 {{처리 완료}}로 변경되고 목록에 반영', '승인 직전에 주문이 이미 출고(송장 등록)된 것을 확인하면 취소하지 않고 안내 노출', go('안내 → ', { sheet: 'req-list', state: 'blocked-alert', label: '출고 상태 안내' })] },
  ]),
  mk('reject', '요청 반려', L + 'reject', MH, [
    { sel: '#mSel', title: '사유 선택', lines: [{ t: '사유 목록 중 1개 선택', sub: ['이미 출고(송장 등록)됨', '취소 · 반품 불가 상품', '변경 주소 오류', '기타 판매자 반려'] }] },
    { sel: '#mTxt', title: '상세 안내', lines: ['필수 입력', '비워 두고 [반려]를 누르면 사유를 입력하라는 안내가 노출되고 저장되지 않음', '입력한 사유는 처리 이력에 저장되고 주문자 안내에 사용'] },
    { sel: '#mNo', title: '버튼 - 취소', lines: ['클릭 시 창만 닫힘'] },
    { sel: '#mYes', title: '버튼 - 반려', lines: ['클릭 시 요청이 {{반려}}로 변경되고 목록에 반영', '주문은 변경되지 않음'] },
  ]),
  mk('done', '처리 완료', L + 'done', MH, [
    { sel: '#mNo', title: '버튼 - 취소', lines: ['클릭 시 창만 닫힘'] },
    { sel: '#mYes', title: '버튼 - 확인', lines: ['클릭 시 요청이 {{처리 완료}}로 변경되고 목록에 반영', '이 버튼은 주문을 변경하지 않음'] },
  ]),
  mk('unable', '처리 불가', L + 'unable', MH, [
    { sel: '#mSel', title: '사유 선택', lines: ['사유 목록 중 1개 선택'] },
    { sel: '#mTxt', title: '상세 안내', lines: ['필수 입력', '입력한 사유는 처리 이력에 저장되고 주문자 안내에 사용'] },
    { sel: '#mNo', title: '버튼 - 취소', lines: ['클릭 시 창만 닫힘'] },
    { sel: '#mYes', title: '버튼 - 처리 불가', lines: ['클릭 시 요청이 {{처리 불가}}로 변경되고 목록에 반영', '주문은 변경되지 않음'] },
  ]),
  mk('blocked-alert', '출고 상태 안내', L + 'blocked-alert', MH, [
    { sel: '#nMsg', title: '알림 문구', lines: [copy('이미 송장이 등록된 주문은 취소할 수 없습니다.\n해당 요청은 처리 불가로 변경되며 고객에게 처리 결과가 안내됩니다.')] },
    { sel: '#mOk', title: '버튼 - 확인', lines: ['클릭 시 알림이 닫히고 요청이 {{처리 불가}}로 변경되며 처리자는 {{시스템}}으로 노출', '처리 결과는 팬톡에 전송'] },
  ], { group: '알림' }),
];

// ───────── 처리 이력 ─────────
const HL = 'b-hist-';
const histStates = [
  mk('default', '목록', HL + 'list', AH, [
    { sel: '#lnb3', title: '좌측 메뉴 - 처리 이력', lines: ['클릭 시 처리 이력 목록이 먼저 열림'] },
    { sel: '#btnCsv', title: '버튼 - CSV 다운로드', lines: ['클릭 시 처리 이력을 CSV 파일로 내려받음', '개인정보는 가림 처리 상태로 저장'] },
    { sel: '#hNote', title: '안내 문구', lines: ['처리 이력에 포함되는 범위와 정렬 기준을 한 줄로 안내'] },
    { sel: '#period', title: '검색 조건 - 기간 · 처리자 · 개인정보 열람', lines: ['요청 기간, 처리자, 개인정보 열람으로 조회', { t: '처리자 선택', sub: ['AI 자동 처리', '관리자 처리', '미처리'] }, { t: '개인정보 열람 선택', sub: ['전체', '열람 이력 있음'] }, go('열람 이력 필터 → ', { sheet: 'req-hist', state: 'read', label: '열람 이력 필터' })] },
    { sel: '#cond', title: '검색 조건 - 검색어', lines: ['주문번호, 접수번호, 변경 항목(예 : 배송지, 계좌)으로 조회', '[검색] 클릭 시 조건에 맞는 이력을 노출하고 [초기화] 클릭 시 조건을 기본값으로 되돌림', go('결과 없음 → ', { sheet: 'req-hist', state: 'empty', label: '검색 결과 없음' })] },
    { sel: '#h1 td:nth-child(4)', title: '변경 내용', lines: ['바뀐 항목 이름을 태그로 먼저 노출하고 요약 내용을 아래에 노출'] },
    { sel: '#h1 td:nth-child(5)', title: '처리자 · 처리 상태', lines: ['요청 상태 태그와 처리자를 노출', '승인 대기 · 직접 처리 필요 건도 처리자는 {{미처리}}로 노출'] },
    { sel: '#sech1', title: '결과 전송 · 개인정보 열람', lines: ['팬톡에 처리 결과를 보냈는지 {{전송 대기}} / {{전송 완료}}로 노출', '개인정보가 있는 요청은 {{가림 처리}} 또는 {{열람 이력 있음}} 노출'] },
    { sel: '#bDh1', title: '버튼 - 상세보기', lines: ['행의 다른 곳을 눌러도 동일', '클릭 시 요청 상세로 이동하며 [목록]은 처리 이력으로 돌아옴', go('이동 화면 → ', { sheet: 'req-detail', state: 'default', label: '요청 상세' })] },
  ]),
  mk('read', '열람 이력 필터', HL + 'read', AH, [
    { sel: '#selPii', title: '개인정보 열람 - 열람 이력 있음', lines: ['관리자가 개인정보를 가림 해제한 이력이 있는 건만 노출'] },
    { sel: '#total', title: '총 건수', lines: ['필터가 적용된 건수를 노출'] },
  ]),
  mk('empty', '검색 결과 없음', HL + 'empty', AH, [
    { sel: '#emptyMsg', title: '안내 - 검색 결과 없음', lines: [copy('조건에 맞는 처리 이력이 없습니다.')] },
  ]),
  mk('none', '이력 없음', HL + 'none', AH, [
    { sel: '#emptyMsg', title: '안내 - 이력 없음', lines: [copy('아직 처리 이력이 없습니다.'), '접수된 요청이 한 건도 없을 때 노출'] },
  ]),
];

// ───────── 요청 상세 ─────────
const DL = 'b-det-';
const typeCases = [
  { label: '주문 정보 변경' },
  ...[['주문 전체취소 접수', 'wait-cancel'], ['주문 부분취소 접수', 'wait-part'], ['주문 부분취소 접수철회', 'wait-withdraw'], ['교환/반품 접수', 'wait-exch'],
    ['환불 계좌 입력', 'wait-acct'], ['현금영수증 발급', 'wait-rcpt'], ['현금영수증 취소', 'wait-rcptc'], ['정기결제 구독 취소', 'wait-sub']].map(([label, k]) => ({ label, name: DL + k, sel: '#cChg' })),
];
// 페이지 높이: #btnBack 하단 + 여백 (이미지 크기 = 화면 길이)
const autoH = (name) => { const m = measure(name, { 1: ['#btnBack'] }, 2400)[0]; return Math.ceil((m.y + m.h) / 100 * 2400) + 70; };
const dH = (k) => autoH(DL + k);
const PIIB = { sel: '#btnPii', title: '버튼 - 개인정보 보기', lines: ['연락처 · 상세주소 · 환불 계좌번호 · 신분확인번호가 포함된 요청에만 노출', '클릭 시 가림 처리된 값을 원래 값으로 노출하고 버튼 문구가 {{가림 처리 중}}으로 변경', '열람한 관리자 · 일시는 처리 이력에 기록'],
  cases: [{ label: '가림 처리' }, { label: '열람 후', name: DL + 'wait-info-open', sel: '#btnPii', h: dH('wait-info-open') }] };
const TLN = { sel: '#cTl', title: '처리 이력', lines: ['요청 접수부터 승인 · 반려 · 처리 · 결과 전송 · 개인정보 열람까지 처리자 · 처리일시 · 처리내용을 시간순으로 노출'] };
const BACK = { sel: '#btnBack', title: '버튼 - 목록', lines: ['클릭 시 진입한 목록(요청 관리 또는 처리 이력)으로 돌아감'] };
const withH = (cs) => cs.map((c) => (c.name ? { ...c, h: dH(c.name.slice(DL.length)) } : c));
const detStates = [
  mk('default', '승인 대기', DL + 'wait-info', dH('wait-info'), [
    { sel: '#btnRej', title: '버튼 - 반려', lines: ['클릭 시 반려 정보 입력 창 노출', go('입력 창 → ', { sheet: 'req-list', state: 'reject', label: '요청 반려' })] },
    { sel: '#btnApr', title: '버튼 - 승인', lines: ['클릭 시 승인 확인 창 노출', go('확인 창 → ', { sheet: 'req-list', state: 'approve', label: '요청 승인' })] },
    { sel: '#stVal', title: '요청상태', lines: ['요청의 현재 처리 상태를 노출', '처리 방식이 {{자동 처리}}인 건이 한도를 넘으면 {{자동 처리 한도 초과}} 태그를 함께 노출'], cases: withH([{ label: '승인 대기' }, { label: '한도 초과', name: DL + 'wait-over', sel: '#stVal' }]) },
    { sel: '#cChg', title: '변경 내용', lines: ['요청 유형별로 항목 / 변경 전 / 변경 요청 내용을 노출', '주문은 아직 변경되지 않았으며 승인 시 변경'], cases: withH(typeCases) },
    PIIB, TLN, BACK,
  ]),
  mk('man', '직접 처리 필요', DL + 'man-part', dH('man-part'), [
    { sel: '#btnUnable', title: '버튼 - 처리 불가', lines: ['클릭 시 처리 불가 정보 입력 창 노출', go('입력 창 → ', { sheet: 'req-list', state: 'unable', label: '처리 불가' })] },
    { sel: '#btnDone', title: '버튼 - 처리 완료', lines: ['클릭 시 처리 완료 확인 창 노출', go('확인 창 → ', { sheet: 'req-list', state: 'done', label: '처리 완료' })] },
    { sel: '#stVal', title: '요청상태', lines: ['처리 방식이 {{요청 접수만}}인 건은 {{직접 처리 필요}}로 노출'] },
    { sel: '#cChg', title: '변경 내용', lines: ['요청 내용만 노출하며 주문은 판매자가 블로그페이 주문 상세에서 직접 처리', '직접 처리 완료 전에는 {{변경 후}} 값을 노출하지 않음'] },
    TLN, BACK,
  ]),
  mk('result', '처리 결과', DL + 'done-info', dH('done-info'), [
    { sel: '#stVal', title: '요청상태', lines: ['{{처리 완료}} · {{반려}} · {{처리 불가}} 중 처리 결과를 노출', '{{반려}} · {{처리 불가}} 건은 하단에 사유 행을 추가로 노출'],
      cases: withH([{ label: '처리 완료' }, { label: '반려', name: DL + 'rej-info', sel: '#stVal' }, { label: '처리 불가', name: DL + 'fail-ship', sel: '#stVal' }]) },
    { sel: '#cChg', title: '변경 내용', lines: ['{{처리 완료}} 건은 세 번째 열이 {{변경 후}}로 바뀌어 실제 반영된 값을 노출', '{{반려}} · {{처리 불가}} 건은 요청 내용만 노출하며 주문은 변경되지 않음'] },
    { ...PIIB, cases: undefined, lines: ['개인정보가 포함된 요청에만 노출', '클릭 시 가림 처리된 값을 원래 값으로 노출하며 열람한 관리자 · 일시는 처리 이력에 기록'] },
    TLN, BACK,
  ]),
];

// ───────── 상태 칩 정리: 같은 성격의 상태는 드롭다운 한 칩으로 묶음 (그룹은 연속 배치) ─────────
const arrange = (states, plan) => plan.map(([id, group, label]) => {
  const s = states.find((x) => x.id === id); if (!s) throw new Error('state ' + id);
  const o = { ...s }; delete o.group; if (group) o.group = group; if (label) o.label = label; return o; });
const listPlan = [['default'], ['approve'], ['reject'], ['done'], ['unable'], ['blocked-alert', '알림', '출고 상태 안내']];

// ───────── 시트 ─────────
const sheet = (o, states) => ({ id: o.id, tab: o.tab, icon: o.icon, title: o.title, menuPath: o.menuPath, kind: 'new', intro: o.intro,
  devices: { pc: { states }, mobile: null }, annotations: [], blocks: { policyHtml: o.policy, flow: FLOW_ALL, questions: o.questions } });

const NEWFLOWS = [
  { name: '승인 대기 요청 처리', steps: [
    { label: '블로그페이 [팬톡AI > 요청 관리] 진입 후 승인 대기 건 확인', sheet: 'req-list', state: 'default', n: 1 },
    { label: '[승인] 클릭 후 승인 확인', sheet: 'req-list', state: 'approve', n: 3 },
    { label: '[상세보기] 클릭 후 요청 상세 확인', sheet: 'req-detail', state: 'default', n: 3 },
  ] },
  { name: '직접 처리 필요 요청 처리', steps: [
    { label: '직접 처리 필요 건 확인 후 블로그페이 주문 상세에서 직접 처리', sheet: 'req-list', state: 'default', n: 9 },
    { label: '[처리 완료] 클릭 후 처리 완료 확인', sheet: 'req-list', state: 'done', n: 2 },
  ] },
  { name: '처리 이력 확인', steps: [
    { label: '[팬톡AI > 처리 이력] 진입', sheet: 'req-hist', state: 'default', n: 1 },
    { label: '조건을 입력해 처리 이력 조회', sheet: 'req-hist', state: 'default', n: 4 },
    { label: '처리 이력에서 [상세보기] 클릭', sheet: 'req-hist', state: 'default', n: 9 },
    { label: '요청 상세 확인 후 [목록] 클릭', sheet: 'req-detail', state: 'default', n: 7 },
  ] },
];
const FLOW_ALL = null; // 아래에서 v1.1 의 사용자 흐름에 NEWFLOWS 를 덧붙여 채움

const listQ = [
  { k: '요청 유형 선택지', v: '검색 조건의 요청 유형 선택지 범위 확인 필요. **제안** : AI 업무 9종 전체를 선택지로 노출 / **대안** : 자주 쓰는 6종만 노출' },
  { k: '기간 밖 미처리 건', v: '상단 건수와 목록의 집계 기간 확인 필요. **제안** : 조회 기간 기준으로 통일 / **대안** : 승인 대기 · 직접 처리 필요 건수만 전체 기간 기준으로 노출하여 기간 밖 미처리 건을 놓치지 않도록 함' },
  { k: '업무 명칭', v: 'API 명세서 v3.9의 "주문 취소 (전체 취소)"는 바로 취소하는 API이고 "주문 취소 접수 (부분 취소)"는 접수 API임. v1.1 명칭 "주문 전체취소 접수"는 접수로 읽힘. 교환/반품 접수 · 현금영수증 발급 · 주문 부분취소 접수철회도 명세서 표기와 다름. **제안** : "주문 전체취소"로 변경 / **대안** : v1.1 명칭 유지 (이 문서는 v1.1 명칭을 그대로 사용)' },
  { k: '자동 처리 한도', v: '금액이 없는 업무(환불 계좌 입력 · 현금영수증 · 구독 취소 등)에 한도를 적용하는지, 한도 0원의 의미(0원 환불 건만 자동 처리)와 해당하는 요청 유형 확인 필요' },
  { k: '처리 방식 변경 후 기존 요청', v: '처리 방식을 바꾼 뒤에도 이전 설정으로 접수된 승인 대기 · 직접 처리 필요 건을 계속 처리할 수 있는지 확인 필요. **제안** : 접수 당시 설정을 따라 계속 처리' },
  { k: '연동 해제 후 미처리 요청', v: '연동 해제 시 승인 대기 · 직접 처리 필요 건을 계속 처리할 수 있는지 확인 필요. **제안** : 처리 불가로 종료하고 주문자에게 안내 / **대안** : 해제 후에도 처리 가능' },
  { k: '미처리 요청 처리 기한', v: '승인 대기 · 직접 처리 필요 건의 처리 기한과 기한이 지난 건의 처리 방식 확인 필요' },
  { k: '권한 · 동시 처리', v: '관리자 계정별 승인 · 반려 권한과, 두 관리자가 같은 요청을 동시에 처리할 때의 안내 방식 확인 필요' },
  { k: '처리 불가 사유 선택지', v: '반려 사유 선택지(4가지)는 정의되어 있으나 처리 불가 사유 선택지는 정의되어 있지 않음. **제안** : 반려와 같은 사유 목록 사용 / **대안** : 처리 불가 전용 사유 목록 정의' },
  { k: '엑셀 형식', v: '파일 형식(엑셀 · CSV), 열 구성, 현재 검색 결과만 받을지, 다운로드 기록을 남길지 확인 필요' },
  { k: '주문번호 링크', v: '주문번호 클릭 시 이동할 화면 확인 필요. 현재는 연결 없이 노출. **제안** : 기존 주문 상세 화면으로 연결 / **대안** : 연결 없이 번호만 노출' },
];
const histQ = [
  { k: '정렬 기준 시각', v: '처리 이력의 일시 열 기준 확인 필요. **제안** : 최종 처리일시(미처리 건은 접수일시) 기준 최신순' },
  { k: '결과 전송 상태', v: '결과 전송 상태를 전송 대기 · 전송 완료 2가지로 구분함. 전송 실패와 재전송을 구분할지, 실패 시 판매자에게 안내할지 확인 필요' },
  { k: '처리자 선택지 이름', v: '처리자 선택지의 미처리 항목은 미처리 건만 조회함. **제안** : 선택지 이름을 "미처리"로 표기' },
  { k: '보관 기간', v: '"3~5년"은 범위임. 기록 종류별 보관 기간과 기간이 지난 기록의 처리 방법은 법무 확인 필요' },
  { k: 'CSV 범위', v: '현재 검색 결과만 받을지 전체 이력을 받을지, 열 구성, 개인정보 가림 여부 확인 필요' },
];
const detQ = [
  { k: '부분 취소 · 교환/반품 대상 품목', v: 'API 명세서 v3.9의 부분 취소 접수 · 교환/반품 접수 요청에는 대상 품목 항목이 없어 취소 요청 상품 정보를 이 화면에 노출할 수 없음. 품목 전달 방식 확인 필요' },
  { k: '직접 처리 완료 건의 변경 내용', v: '직접 처리한 건은 시스템이 변경한 값이 없어 요청 내용만 노출함. 처리 시점에 저장한 주문 상태를 상세에 노출할지 확인 필요' },
  { k: '이전 · 다음 요청 이동', v: '상세에서 이전 · 다음 요청으로 이동하는 기능이 필요한지 확인 필요' },
  { k: '처리 후 이동', v: '처리 후 상세에 머무르며 [목록으로]로 돌아감. 처리 이력에서 연 미처리 건을 처리한 뒤 [목록으로]가 이동할 목록 확인 필요. **제안** : 진입한 목록 / **대안** : 요청 관리' },
  { k: '화면 미노출 식별값', v: '중복 방지 키는 판매자에게 필요하지 않아 화면에 노출하지 않고 저장만 유지함. **제안** : 노출 제외 / **대안** : 고객센터 문의용으로 접수번호만 사용' },
  { k: '개인정보 보기 권한', v: '관리자 계정별로 [개인정보 보기] 권한을 나눌지 확인 필요' },
];

const reqList = sheet({ id: 'req-list', tab: '요청 관리', icon: 'layout', title: '요청 관리', menuPath: '팬톡 AI > 요청 관리 · /controller/fantalk/actionRequests', policy: 'policy/req-list.html',
  intro: ['팬톡 AI가 접수한 주문 관련 요청을 판매자가 확인하고 승인 · 반려 · 직접 처리하는 화면'], questions: listQ }, arrange(listStates, listPlan));
const reqHist = sheet({ id: 'req-hist', tab: '처리 이력', icon: 'doc-check', title: '처리 이력', menuPath: '팬톡 AI > 처리 이력 · /controller/fantalk/auditLogs', policy: 'policy/req-hist.html',
  intro: ['자동 처리를 포함한 모든 요청의 처리 결과와 개인정보 열람 이력을 최신순으로 확인하는 화면'], questions: histQ }, histStates);
const reqDet = sheet({ id: 'req-detail', tab: '요청 상세', icon: 'layout-split', title: '요청 상세', menuPath: '팬톡 AI > 요청 관리 · 처리 이력 > 요청 상세 · /controller/fantalk/actionDetail/{접수번호}', policy: 'policy/req-detail.html',
  intro: ['요청 관리 · 처리 이력 목록에서 건을 눌러 열리는 화면. 변경 내용 · 처리 이력을 확인하고 미처리 건은 여기서 처리'], questions: detQ }, detStates);

// ───────── 조립: v1.1 spec 을 기반으로 ─────────
const spec = JSON.parse(fs.readFileSync(path.join(V11, 'spec.json'), 'utf8'));
spec.version = '1.2'; spec.date = '2026-12-14';
spec.revisions.unshift({ version: 'v1.2', date: '2026-12-14', reason: '요청 처리 화면 보완', changes: '요청 관리, 처리 이력 및 요청 상세 화면 추가', author: '최수빈', reviewer: '-' });
const adm = spec.chapters.find(c => c.id === 'ch-admin');
adm.sheets.push(reqList, reqHist, reqDet);
// 사용자 흐름: 기존(v1.1) 흐름 뒤에 새 흐름을 덧붙여 모든 시트가 같은 전체 흐름을 노출
const base = [];
const walk = (o) => { if (Array.isArray(o)) o.forEach(walk); else if (o && typeof o === 'object') { for (const [k, v] of Object.entries(o)) { if (k === 'flow' && Array.isArray(v)) { if (!base.length) base.push(...v); } else walk(v); } } };
walk(spec.chapters);
const FLOW = [...base, ...NEWFLOWS];
const setFlow = (o) => { if (Array.isArray(o)) o.forEach(setFlow); else if (o && typeof o === 'object') { for (const [k, v] of Object.entries(o)) { if (k === 'flow' && (Array.isArray(v) || v === null)) o[k] = FLOW; else setFlow(v); } } };
setFlow(spec.chapters);
fs.writeFileSync(path.join(V, 'spec.json'), JSON.stringify(spec, null, 1));
console.log('spec.json', fs.statSync(path.join(V, 'spec.json')).size, 'states', listStates.length + histStates.length + detStates.length);
