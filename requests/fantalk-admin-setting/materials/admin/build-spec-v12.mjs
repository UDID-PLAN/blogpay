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
// 캡처 기준: 관리자 페이지 맨 아래(푸터 Copyright 하단)까지 — 모든 화면이 같은 기준으로 잘린다
const _fh = {};
const fullH = (name) => _fh[name] ??= (() => {
  const r = sh('node', ['tools/capture/measure.mjs', html(name), JSON.stringify({ 1: ['#footerArea'] }), '', '4000']);
  const m = /(\[\{.*\}\])\s*$/s.exec(r.stdout || ''); if (!m) throw new Error('footer ' + name + r.stderr);
  const f = JSON.parse(m[1])[0]; return Math.ceil((f.y + f.h) / 100 * 4000);
})();
const shot = (name, h0) => { const h = fullH(name);
  const out = `/tmp/${name}.png`; fs.rmSync(out, { force: true });
  const r = sh('node', ['tools/capture/shot.mjs', html(name), out, 'pc', String(h)]);
  if (!fs.existsSync(out)) throw new Error('shot ' + name + r.stderr);
  sh('python3', ['-c', `from PIL import Image;Image.open('${out}').convert('RGB').save('${V}/screens/${name}.webp','WEBP',quality=68,method=6)`]);
};
const measure = (name, map, h0) => { const h = fullH(name);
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
    { sel: '#selSort', title: '정렬', lines: [{ t: '선택한 기준으로 목록 순서 변경', sub: ['접수일시 최신순 · 접수일시 오래된순', '주문번호 최신순 · 주문번호 오래된순'] }, '기본은 {{접수일시 최신순}}'] },
    { sel: st('r1'), title: '요청상태', lines: ['요청의 처리 상태를 태그로 노출', '{{승인 대기}} : 처리 방식이 {{승인후 처리}}인 건, 또는 {{자동 처리}} 건이 자동 처리 한도를 넘은 건 (한도를 넘은 건은 태그 아래 {{자동 처리 한도 초과}} 안내 노출)', '{{직접 처리 필요}} : 처리 방식이 {{요청 접수만}}인 건', '{{처리 완료}} · {{반려}} · {{처리 불가}} : 처리 결과가 정해진 건'],
      cases: [{ label: '승인 대기' }, { label: '한도 초과', sel: st('r2') }, { label: '직접 처리 필요', sel: st('r3') }, { label: '처리 완료', sel: st('r5') }, { label: '반려', sel: st('r7') }, { label: '처리 불가', sel: st('r10') }] },
    { sel: who('r1'), title: '처리자', lines: ['요청을 처리한 주체를 노출하며 처리 전 건은 -로 노출', '{{AI 자동}} : 자동 처리한 건', '{{관리자 아이디 일부}} : 판매자가 승인 · 반려 · 처리 완료 · 처리 불가로 처리한 건', '{{시스템}} : 승인 직전 주문 상태 확인에서 처리하지 못한 건'],
      cases: [{ label: '미처리' }, { label: 'AI 자동', sel: who('r5') }, { label: '관리자', sel: who('r8') }, { label: '시스템', sel: who('r10') }] },
    { sel: '#bAr1', title: '버튼 - 승인', lines: ['승인 대기 건에만 노출', '클릭 시 승인 확인 창 노출', go('확인 창 → ', { sheet: 'req-list', state: 'approve', label: '요청 승인' })], opens: 'approve' },
    { sel: '#bRr1', title: '버튼 - 반려', lines: ['승인 대기 건에만 노출', '클릭 시 반려 사유 입력 창 노출', go('입력 창 → ', { sheet: 'req-list', state: 'reject', label: '요청 반려' })], opens: 'reject' },
    { sel: '#bCr3', title: '버튼 - 처리 완료', lines: ['직접 처리 필요 건에만 노출', '클릭 시 처리 완료 확인 창 노출', go('확인 창 → ', { sheet: 'req-list', state: 'done', label: '처리 완료 확인' })], opens: 'done' },
    { sel: '#bUr3', title: '버튼 - 처리 불가', lines: ['직접 처리 필요 건에만 노출', '클릭 시 처리 불가 사유 입력 창 노출', go('입력 창 → ', { sheet: 'req-list', state: 'unable', label: '처리 불가 등록' })], opens: 'unable' },
    { sel: '#bDr1', title: '버튼 - 상세보기', lines: ['모든 건에 노출', '클릭 시 요청 상세 화면으로 이동', go('이동 화면 → ', { sheet: 'req-detail', state: 'default', label: '요청 상세' })] },
    { sel: '#r1 td:nth-child(3) a', title: '주문번호', lines: ['클릭 시 해당 주문의 주문 정보 화면으로 이동'] },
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
    { sel: '#mSel', title: '사유 선택', lines: [{ t: '사유 목록 중 1개 선택', sub: ['이미 출고(송장 등록)됨', '취소 · 반품 불가 상품', '변경 주소 오류', '기타 판매자 반려'] }] },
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
const hc = (n) => `#h5 td:nth-child(${n})`;
const histStates = [
  mk('default', '목록', HL + 'list', 1400, [
    { sel: '#search', title: '검색 조건', lines: ['요청 기간(기본 최근 1개월), 처리자, 열람 여부, 주문번호 · 접수번호 · 변경 항목으로 조회', '[검색] 클릭 시 조건에 맞는 이력만 노출'],
      cases: [{ label: '전체' }, { label: '열람', name: HL + 'read', sel: '#search', h: 1400 }] },
    { sel: '#btnExcel', title: '버튼 - 엑셀 다운로드', lines: ['클릭 시 처리 이력을 엑셀 파일로 내려받음', '연락처 · 상세주소 · 환불 계좌번호는 가림 처리 상태로 저장'] },
    { sel: '#selSort', title: '정렬', lines: [{ t: '선택한 기준으로 목록 순서 변경', sub: ['처리일시 최신순 · 처리일시 오래된순', '주문번호 최신순 · 주문번호 오래된순'] }, '기본은 {{처리일시 최신순}}'] },
    { sel: '#h1 td:nth-child(7)', title: '처리자', lines: ['요청을 처리한 주체를 노출', '승인 대기 · 직접 처리 필요 건은 {{미처리}}로 노출', '시스템이 판단해 처리 불가로 종료한 건은 {{시스템}}으로 노출'],
      cases: [{ label: '미처리' }, { label: 'AI 자동', sel: '#h5 td:nth-child(7)' }, { label: '관리자', sel: '#h7 td:nth-child(7)' }] },
    { sel: '#h1 td:nth-child(8)', title: '결과전송', lines: ['팬톡에 처리 결과를 보냈는지 노출'],
      cases: [{ label: '전송 대기' }, { label: '전송 완료', sel: hc(8) }] },
    { sel: hc(9), title: '개인정보 열람', lines: ['개인정보가 포함된 요청에 노출', '관리자가 요청 상세에서 [개인정보 보기]를 누른 건은 {{열람}}, 누르지 않은 건은 {{미열람}}으로 노출'],
      cases: [{ label: '미열람' }, { label: '열람', sel: '#h6 td:nth-child(9)' }] },
    { sel: '#tblList', title: '이력 목록', lines: ['접수 건별 최근 처리 결과를 처리일시 최신순으로 노출'],
      cases: [{ label: '이력 있음' }, { label: '검색 결과 없음', name: HL + 'empty', sel: '#emptyMsg', h: 1400 }, { label: '이력 없음', name: HL + 'none', sel: '#emptyMsg', h: 1400 }] },
    { sel: '#bDh1', title: '버튼 - 상세보기', lines: ['클릭 시 요청 상세 화면으로 이동', go('이동 화면 → ', { sheet: 'req-detail', state: 'default', label: '요청 상세' })] },
  ]),
];

// ───────── 요청 상세 ─────────
const DL = 'b-det-';
const typeCases = [
  { label: '주문 정보 변경' },
  ...[['주문 전체취소', 'wait-cancel'], ['주문 부분취소 접수', 'wait-part'], ['주문 부분취소 접수철회', 'wait-withdraw'], ['교환/반품 접수', 'wait-exch'],
    ['환불 계좌 입력', 'wait-acct'], ['현금영수증 발급', 'wait-rcpt'], ['현금영수증 취소', 'wait-rcptc'], ['정기결제 구독 취소', 'wait-sub']].map(([label, k]) => ({ label, name: DL + k, sel: '#cChg' })),
];
// 페이지 높이: #btnBack 하단 + 여백 (이미지 크기 = 화면 길이)
const autoH = (name) => { const m = measure(name, { 1: ['#btnBack'] }, 2400)[0]; return Math.ceil((m.y + m.h) / 100 * 2400) + 70; };
const dH = (k) => autoH(DL + k);
const PIIB = { sel: '#btnPii', title: '버튼 - 개인정보 보기', lines: ['연락처 · 상세주소 · 환불 계좌번호 · 신분확인번호가 포함된 요청에만 노출', '클릭 시 가림 처리된 값을 원래 값으로 노출하고 버튼 문구가 {{개인정보 숨기기}}로 변경', '[개인정보 숨기기] 클릭 시 다시 가림 처리', '열람한 관리자 · 일시는 처리 이력에 기록'],
  cases: [{ label: '기본' }, { label: '열람 후', name: DL + 'wait-info-open', sel: '#btnPii', h: dH('wait-info-open') }] };
const TLN = { sel: '#cTl', title: '처리 이력', lines: ['요청 접수부터 승인 · 반려 · 처리 · 결과 전송 · 개인정보 열람까지 처리자 · 처리일시 · 처리내용을 시간순으로 노출'] };
const BACK = { sel: '#btnBack', title: '버튼 - 목록', lines: ['클릭 시 진입한 목록(요청 관리 또는 처리 이력)으로 돌아감'] };
const withH = (cs) => cs.map((c) => (c.name ? { ...c, h: dH(c.name.slice(DL.length)) } : c));
const detStates = [
  mk('default', '승인 대기', DL + 'wait-info', dH('wait-info'), [
    { sel: '#btnRej', title: '버튼 - 반려', lines: ['클릭 시 반려 정보 입력 창 노출', go('입력 창 → ', { sheet: 'req-list', state: 'reject', label: '요청 반려' })] },
    { sel: '#btnApr', title: '버튼 - 승인', lines: ['클릭 시 승인 확인 창 노출', go('확인 창 → ', { sheet: 'req-list', state: 'approve', label: '요청 승인' })] },
    { sel: '#ordNo', title: '주문번호', lines: ['클릭 시 해당 주문의 주문 정보 화면으로 이동'] },
    { sel: '#stVal', title: '요청상태', lines: ['요청의 현재 처리 상태를 노출', '처리 방식이 {{자동 처리}}인 건이 한도를 넘으면 {{자동 처리 한도 초과}} 태그를 함께 노출'], cases: withH([{ label: '승인 대기' }, { label: '한도 초과', name: DL + 'wait-over', sel: '#stVal' }]) },
    { sel: '#cChg', title: '변경 내용', lines: ['요청 유형별로 항목 / 변경 전 / 변경 요청 내용을 노출'], cases: withH(typeCases) },
    PIIB, TLN, BACK,
  ]),
  mk('man', '직접 처리 필요', DL + 'man-part', dH('man-part'), [
    { sel: '#btnUnable', title: '버튼 - 처리 불가', lines: ['클릭 시 처리 불가 정보 입력 창 노출', go('입력 창 → ', { sheet: 'req-list', state: 'unable', label: '처리 불가' })] },
    { sel: '#btnDone', title: '버튼 - 처리 완료', lines: ['클릭 시 처리 완료 확인 창 노출', go('확인 창 → ', { sheet: 'req-list', state: 'done', label: '처리 완료' })] },
    { sel: '#stVal', title: '요청상태', lines: ['처리 방식이 {{요청 접수만}}인 건은 {{직접 처리 필요}}로 노출', '주문은 판매자가 블로그페이 주문 상세에서 직접 처리'] },
    TLN, BACK,
  ]),
  mk('result', '처리 결과', DL + 'done-info', dH('done-info'), [
    { sel: '#stVal', title: '요청상태', lines: ['{{처리 완료}} · {{반려}} · {{처리 불가}} 중 처리 결과를 노출'],
      cases: [{ label: '처리 완료' }, { label: '반려', name: DL + 'rej-info', h: dH('rej-info'), map: { 1: ['#stVal'], 2: ['#rsn'] } }, { label: '처리 불가', name: DL + 'fail-ship', h: dH('fail-ship'), map: { 1: ['#stVal'], 2: ['#rsn'] } }] },
    { sel: '#rsn', title: '처리사유', lines: ['{{반려}} · {{처리 불가}} 건은 판매자가 입력한 사유 또는 시스템이 판단한 사유를 노출', '그 외 상태는 -로 노출'], showCase: '1:1' },
    { ...PIIB, cases: undefined, lines: ['개인정보가 포함된 요청에 노출', '클릭 시 가림 처리된 값을 원래 값으로 노출하며 열람한 관리자 · 일시는 처리 이력에 기록'] },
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
  { name: '요청 승인', steps: [
    { label: '블로그페이 [팬톡AI > 요청 관리] 진입 후 승인 대기 건 확인', sheet: 'req-list', state: 'default', n: 1 },
    { label: '[승인] 클릭 후 승인 확인', sheet: 'req-list', state: 'approve', n: 3 },
  ] },
  { name: '요청 반려', steps: [
    { label: '승인 대기 건에서 [반려] 클릭', sheet: 'req-list', state: 'default', n: 8 },
    { label: '반려 사유 입력 후 [반려] 클릭', sheet: 'req-list', state: 'reject', n: 4 },
  ] },
  { name: '직접 처리 완료', steps: [
    { label: '직접 처리 필요 건 확인 후 블로그페이 주문 상세에서 직접 처리', sheet: 'req-list', state: 'default', n: 9 },
    { label: '[처리 완료] 클릭 후 처리 완료 확인', sheet: 'req-list', state: 'done', n: 2 },
  ] },
  { name: '처리 불가 등록', steps: [
    { label: '직접 처리 필요 건에서 [처리 불가] 클릭', sheet: 'req-list', state: 'default', n: 10 },
    { label: '처리 불가 사유 입력 후 [처리 불가] 클릭', sheet: 'req-list', state: 'unable', n: 4 },
  ] },
  { name: '요청 상세 확인', steps: [
    { label: '요청 관리 목록에서 [상세보기] 클릭', sheet: 'req-list', state: 'default', n: 11 },
    { label: '요청 상세에서 변경 내용 · 처리 이력 확인', sheet: 'req-detail', state: 'default', n: 5 },
    { label: '[목록] 클릭 후 요청 관리 목록으로 이동', sheet: 'req-detail', state: 'default', n: 8 },
  ] },
  { name: '처리 이력 확인', steps: [
    { label: '[팬톡AI > 처리 이력] 진입 후 조건을 입력해 처리 이력 조회', sheet: 'req-hist', state: 'default', n: 1 },
    { label: '처리 이력에서 [상세보기] 클릭', sheet: 'req-hist', state: 'default', n: 8 },
    { label: '요청 상세 확인 후 [처리 이력] 목록으로 이동', sheet: 'req-detail', state: 'default', n: 8 },
  ] },
];
const FLOW_ALL = null; // 아래에서 v1.1 의 사용자 흐름에 NEWFLOWS 를 덧붙여 채움

const listQ = [];
const histQ = [];
const detQ = [];

const reqList = sheet({ id: 'req-list', tab: '요청 관리', icon: 'layout', title: '요청 관리', menuPath: '팬톡 AI > 요청 관리 · /controller/fantalk/actionRequests', policy: 'policy/req-list.html',
  intro: ['팬톡 AI가 접수한 주문 관련 요청을 판매자가 확인하고 승인 · 반려 · 직접 처리하는 화면'], questions: listQ }, arrange(listStates, listPlan));
const reqHist = sheet({ id: 'req-hist', tab: '처리 이력', icon: 'doc-check', title: '처리 이력', menuPath: '팬톡 AI > 처리 이력 · /controller/fantalk/auditLogs', policy: 'policy/req-hist.html',
  intro: ['자동 처리를 포함한 모든 요청의 처리 결과와 개인정보 열람 이력을 확인하는 화면'], questions: histQ }, histStates);
const reqDet = sheet({ id: 'req-detail', tab: '요청 상세', icon: 'layout-split', title: '요청 상세', menuPath: '팬톡 AI > 요청 관리 · 처리 이력 > 요청 상세 · /controller/fantalk/actionDetail/{접수번호}', policy: '',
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
