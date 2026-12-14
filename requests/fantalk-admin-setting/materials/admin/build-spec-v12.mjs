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
  const sel = {}; items.forEach((it, i) => { sel[i + 1] = [it.sel]; });
  const marks = measure(name, sel, h).map(m => (items[m.n - 1].opens ? { ...m, opens: items[m.n - 1].opens } : m));
  const caseOf = (it, i) => it.cases ? { cases: it.cases.map((c) => (c.sel ? { label: c.label, marks: measure(name, { [i + 1]: [c.sel] }, h) } : { label: c.label })) } : {};
  const annotations = items.map((it, i) => T(i + 1, { title: it.title, lines: it.lines, ...(it.opens ? { opens: it.opens } : {}), ...caseOf(it, i) }));
  return { id, label, image: `screens/${name}.webp`, marks, annotations, ...extra };
};
const AH = 1250, DH = 1330, LH = 1400;

// ───────── 요청 관리 ─────────
const L = 'b-req-';
const st = (id) => `#${id} td:nth-child(7)`, who = (id) => `#${id} td:nth-child(8)`;
const listStates = [
  mk('default', '목록', L + 'list', LH, [
    { sel: '#btnHist', title: '버튼 - 처리 이력 바로가기', lines: ['클릭 시 처리 이력 화면으로 이동', go('이동 화면 → ', { sheet: 'req-hist', state: 'default', label: '처리 이력' })] },
    { sel: '#sumBar', title: '상태별 건수', lines: ['총 요청건수 / 승인 대기 / 직접 처리 필요 / 처리 완료 / 반려 / 처리 불가 건수를 노출', '건수 클릭 시 해당 상태의 요청만 목록에 노출하며 총 요청건수 클릭 시 전체 요청 노출'] },
    { sel: '#search', title: '검색 조건', lines: ['요청 기간(기본 최근 1개월), 요청 유형, 처리 방식, 상태, 주문번호 · 접수번호 · 상품명으로 조회', '[검색] 클릭 시 조건에 맞는 요청만 노출하고, [초기화] 클릭 시 조건을 기본값으로 되돌림'] },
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
    { sel: '#bDr1', title: '버튼 - 상세보기', lines: ['모든 건에 노출', '클릭 시 요청 상세 화면으로 이동', go('이동 화면 → ', { sheet: 'req-detail', state: 'wait-info', label: '요청 상세' })] },
  ]),
  mk('approve', '요청 승인', L + 'approve', LH, [
    { sel: '#mApproveB', title: '확인 창 - 요청 승인', lines: ['접수번호 · 유형, 주문번호, 요청 내용과 승인 시 처리 내용을 노출', '승인 시 처리 내용은 업무별로 다르게 노출 (예 : 주문 정보가 변경됩니다. / 부분 취소가 접수됩니다.)', '승인할 때 주문의 현재 상태를 다시 확인한 뒤 처리한다는 안내 노출'] },
    { sel: '#mNo', title: '버튼 - 취소', lines: ['클릭 시 창만 닫힘'] },
    { sel: '#mYes', title: '버튼 - 승인', lines: ['클릭 시 요청이 {{처리 완료}}로 변경되고 목록에 반영', '승인 직전에 주문이 이미 출고(송장 등록)된 것을 확인하면 취소하지 않고 안내 노출', go('안내 → ', { sheet: 'req-list', state: 'blocked-alert', label: '출고 상태 안내' })] },
  ], { group: '모달' }),
  mk('reject', '요청 반려', L + 'reject', LH, [
    { sel: '#mSel', title: '사유 선택', lines: ['이미 출고(송장 등록)됨 / 취소 · 반품 불가 상품 / 변경 주소 오류 / 기타 판매자 반려 중 선택'] },
    { sel: '#mTxt', title: '고객 안내 사유', lines: ['필수 입력', '비워 두고 [반려]를 누르면 사유를 입력하라는 안내가 노출되고 저장되지 않음', '입력한 사유는 처리 이력에 저장되고 고객 안내에 사용'] },
    { sel: '#mNo', title: '버튼 - 취소', lines: ['클릭 시 창만 닫힘'] },
    { sel: '#mYes', title: '버튼 - 반려', lines: ['클릭 시 요청이 {{반려}}로 변경되고 목록에 반영', '주문은 변경되지 않음'] },
  ], { group: '모달' }),
  mk('done', '처리 완료 확인', L + 'done', LH, [
    { sel: '#mMsg', title: '확인 창 - 처리 완료 확인', lines: ['판매자가 블로그페이에서 해당 요청을 직접 처리했는지 확인', '확인하면 처리 완료로 등록하고 처리 시점의 주문 상태를 저장한 뒤 팬톡에 결과를 전송', '이 버튼은 주문을 변경하지 않음'] },
    { sel: '#mNo', title: '버튼 - 취소', lines: ['클릭 시 창만 닫힘'] },
    { sel: '#mYes', title: '버튼 - 확인', lines: ['클릭 시 요청이 {{처리 완료}}로 변경되고 목록에 반영'] },
  ], { group: '모달' }),
  mk('unable', '처리 불가 등록', L + 'unable', LH, [
    { sel: '#mSel', title: '사유 선택', lines: ['사유 선택 목록 중 1개 선택 (선택지는 확인 필요)'] },
    { sel: '#mTxt', title: '고객 안내 사유', lines: ['필수 입력', '입력한 사유는 처리 이력에 저장되고 고객 안내에 사용'] },
    { sel: '#mNo', title: '버튼 - 취소', lines: ['클릭 시 창만 닫힘'] },
    { sel: '#mYes', title: '버튼 - 처리 불가', lines: ['클릭 시 요청이 {{처리 불가}}로 변경되고 목록에 반영', '주문은 변경되지 않음'] },
  ], { group: '모달' }),
  mk('blocked-alert', '출고 상태 안내', L + 'blocked-alert', LH, [
    { sel: '#nMsg', title: '알림 문구', lines: [copy('이미 출고(송장 등록)된 주문이라 취소할 수 없습니다.\n요청은 처리 불가로 등록되고 고객에게 안내됩니다.')] },
    { sel: '#mOk', title: '버튼 - 확인', lines: ['클릭 시 알림이 닫히고 요청이 {{처리 불가}}로 변경되며 처리자는 {{시스템}}으로 노출', '처리 결과는 팬톡에 전송'] },
  ]),
];

// ───────── 처리 이력 ─────────
const HL = 'b-hist-';
const histStates = [
  mk('default', '목록', HL + 'list', AH, [
    { sel: '#lnb3', title: '좌측 메뉴 - 처리 이력', lines: ['클릭 시 처리 이력 목록이 먼저 열림'] },
    { sel: '#btnCsv', title: '버튼 - CSV 다운로드', lines: ['클릭 시 처리 이력을 CSV 파일로 내려받음', '개인정보는 가림 처리 상태로 저장'] },
    { sel: '#hNote', title: '안내 문구', lines: ['처리 이력에 포함되는 범위와 정렬 기준을 한 줄로 안내'] },
    { sel: '#period', title: '검색 조건 - 기간 · 처리자 · 개인정보 열람', lines: ['요청 기간, 처리자(AI 자동 처리 / 관리자 처리 / 미처리), 개인정보 열람(전체 / 열람 이력 있음)으로 조회', go('열람 이력 필터 → ', { sheet: 'req-hist', state: 'read', label: '열람 이력 필터' })] },
    { sel: '#cond', title: '검색 조건 - 검색어', lines: ['주문번호, 접수번호, 변경 항목(예 : 배송지, 계좌)으로 조회', '[검색] 클릭 시 조건에 맞는 이력을 노출하고 [초기화] 클릭 시 조건을 기본값으로 되돌림', go('결과 없음 → ', { sheet: 'req-hist', state: 'empty', label: '검색 결과 없음' })] },
    { sel: '#h1 td:nth-child(4)', title: '변경 내용', lines: ['바뀐 항목 이름을 태그로 먼저 노출하고 요약 내용을 아래에 노출'] },
    { sel: '#h1 td:nth-child(5)', title: '처리자 · 처리 상태', lines: ['요청 상태 태그와 처리자를 노출', '승인 대기 · 직접 처리 필요 건도 처리자는 {{미처리}}로 노출'] },
    { sel: '#sech1', title: '결과 전송 · 개인정보 열람', lines: ['팬톡에 처리 결과를 보냈는지 {{전송 대기}} / {{전송 완료}}로 노출', '개인정보가 있는 요청은 {{가림 처리}} 또는 {{열람 이력 있음}} 노출'] },
    { sel: '#bDh1', title: '버튼 - 상세보기', lines: ['행의 다른 곳을 눌러도 동일', '클릭 시 요청 상세로 이동하며 [목록으로]는 처리 이력으로 돌아옴', go('이동 화면 → ', { sheet: 'req-detail', state: 'from-hist', label: '처리 이력에서 연 상세' })] },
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
const TITLE = { sel: '#stBadge', title: '제목 · 상태 태그', lines: ['화면 제목은 요청 유형이고 제목 옆 태그가 현재 상태'] };
const INFO = (extra = []) => ({ sel: '#cInfo', title: '요청 정보', lines: ['접수번호, 처리 방식, 주문번호, 접수일시, 주문상품 · 금액, 고객이 챗봇에 쓴 요청 내용을 노출', ...extra] });
const CHG = (lines) => ({ sel: '#cChg', title: '변경 내용', lines });
const PROOF = { sel: '#cProof', title: '인증 및 동의 내역', lines: ['요청 접수 당시의 문자 인증 시각, 고객 동의 버전과 시각, 판매자 약관 · 설정 버전을 노출'] };
const TLN = (lines = []) => ({ sel: '#cTl', title: '처리 이력', lines: ['접수 → 승인 · 반려 · 처리 → 결과 전송 → 개인정보 열람을 시간순으로 노출', '수정 · 삭제할 수 없음', ...lines] });
const BACK = { sel: '#btnBack', title: '버튼 - 목록으로', lines: ['클릭 시 진입한 목록으로 돌아감 (요청 관리 또는 처리 이력)'] };
const PII = (opens) => ({ sel: '#btnPii', title: '버튼 - 개인정보 보기', lines: ['개인정보가 있는 요청에만 노출', '클릭 시 연락처 · 주소 · 계좌번호의 원래 값을 노출하고 열람한 관리자 · 시각을 처리 이력에 기록', ...(opens ? [go('열람 후 → ', { sheet: 'req-detail', state: 'wait-info-open', label: '개인정보 보기 후' })] : [])], ...(opens ? { opens } : {}) });
const BTN_WAIT = [
  { sel: '#btnRej', title: '버튼 - 반려', lines: ['클릭 시 요청 관리 목록과 같은 반려 사유 입력 창 노출', go('입력 창 → ', { sheet: 'req-list', state: 'reject', label: '요청 반려' })] },
  { sel: '#btnApr', title: '버튼 - 승인', lines: ['클릭 시 요청 관리 목록과 같은 승인 확인 창 노출', go('확인 창 → ', { sheet: 'req-list', state: 'approve', label: '요청 승인' })] },
];
const BTN_MAN = [
  { sel: '#btnUnable', title: '버튼 - 처리 불가', lines: ['클릭 시 요청 관리 목록과 같은 처리 불가 사유 입력 창 노출', go('입력 창 → ', { sheet: 'req-list', state: 'unable', label: '처리 불가 등록' })] },
  { sel: '#btnDone', title: '버튼 - 처리 완료', lines: ['클릭 시 요청 관리 목록과 같은 처리 완료 확인 창 노출', go('확인 창 → ', { sheet: 'req-list', state: 'done', label: '처리 완료 확인' })] },
];
const RBOX = (t) => ({ sel: '#rbox', title: '사유 안내', lines: [t, '판매자가 입력한 사유 또는 시스템이 판단한 사유를 고객 안내와 같은 문구로 노출'] });
const waitItems = (chgLines, extra = {}) => [TITLE, INFO(), CHG(chgLines), ...(extra.pii === false ? [] : [PII(extra.piiOpens)]), PROOF, TLN(), BACK, ...BTN_WAIT];
const detStates = [
  mk('wait-info', '승인 대기 · 주문 정보 변경', DL + 'wait-info', DH,
    waitItems(['고객이 바꾸려는 항목만 {{변경 전}} / {{변경 요청 내용}}으로 비교하여 노출', '연락처 · 상세주소는 가림 처리로 노출', '주문은 아직 변경되지 않았다는 안내 노출'], { piiOpens: 'wait-info-open' })),
  mk('wait-info-open', '개인정보 보기 후', DL + 'wait-info-open', DH, [
    { sel: '#btnPii', title: '버튼 - 개인정보 보기', lines: ['클릭 후에는 가림 해제 상태로 바뀌고 버튼 문구가 {{가림 처리 중}}으로 변경'] },
    { sel: '#tblChg', title: '변경 내용 - 개인정보 노출', lines: ['가림 처리된 상세주소가 원래 값으로 노출', '열람한 관리자 · 시각은 처리 이력에 기록되고 처리 이력 목록에 {{열람 이력 있음}}으로 표시'] },
  ]),
  mk('wait-over', '승인 대기 · 자동 처리 한도 초과', DL + 'wait-over', DH, [
    { ...TITLE, lines: [...TITLE.lines, '{{자동 처리}} 업무가 한도를 넘으면 {{자동 처리 한도 초과}} 태그를 함께 노출'] }, INFO(), CHG(['주문 상태 변경 요청을 {{변경 전}} / {{변경 요청 내용}}으로 비교하여 노출', '무통장 입금 후 주문이면 환불 계좌도 함께 노출']),
    PROOF, { ...TLN(), lines: [...TLN().lines, '한도 초과로 승인 대기가 된 사유를 이력에 남김'] }, BACK, ...BTN_WAIT]),
  mk('done-info', '처리 완료 · 승인 후', DL + 'done-info', DH, [
    TITLE, INFO(), PII(null), CHG(['{{변경 전}} / {{변경 후}}로 실제 변경된 값을 노출']), PROOF, TLN(['승인한 관리자와 시각, 팬톡에 결과를 전송한 시각 포함']), BACK]),
  mk('rej-info', '반려', DL + 'rej-info', DH, [
    TITLE, RBOX('반려 사유를 빨간 안내 상자로 노출'), INFO(), CHG(['{{변경 전}} / {{요청 내용 (미반영)}}으로 노출', '반려된 요청은 주문이 변경되지 않았다는 안내 노출']), PROOF, TLN(['반려한 관리자와 시각, 반려 사유 전송 이력 포함']), BACK]),
  mk('fail-ship', '처리 불가 · 출고 상태 변경', DL + 'fail-ship', DH, [
    TITLE, RBOX('승인 직전에 이미 출고(송장 등록)되어 처리하지 못한 사유를 안내'), INFO(), CHG(['{{변경 전}} / {{요청 내용 (미반영)}}으로 노출', '처리 불가 건은 주문이 변경되지 않았다는 안내 노출']), PROOF,
    TLN(['접수 이후 송장이 등록된 시점, 승인 시 주문 상태를 다시 확인한 결과를 {{처리 불가 (출고 상태 변경)}}으로 기록']), BACK]),
  mk('man-part', '직접 처리 필요 · 주문 부분취소 접수', DL + 'man-part', DH, [
    TITLE, INFO(), CHG(['요청 내용만 노출하며 주문은 판매자가 블로그페이 주문 상세에서 직접 처리', '직접 처리 완료 전에는 {{변경 후}} 값을 노출하지 않음']), PROOF, TLN(), BACK, ...BTN_MAN]),
  mk('doned-part', '직접 처리 완료', DL + 'doned-part', DH, [
    TITLE, INFO(), CHG(['직접 처리한 건도 시스템이 변경한 값은 없으므로 요청 내용만 노출', '판매자가 직접 처리한 요청이라는 안내 노출']), PROOF, TLN(['처리 완료를 등록한 관리자와 시각, 처리 시점 주문 상태 저장, 결과 전송 이력 포함']), BACK]),
  mk('unable-part', '처리 불가 · 직접 처리 불가', DL + 'unable-part', DH, [
    TITLE, RBOX('판매자가 입력한 처리 불가 사유를 안내'), INFO(), CHG(['{{요청 내용 (미반영)}}으로 노출']), PROOF, TLN(['처리 불가를 등록한 관리자와 시각, 사유 전송 이력 포함']), BACK]),
  mk('auto-acct', '처리 완료 · AI 자동 처리', DL + 'auto-acct', DH, [
    TITLE, INFO(['처리 방식이 {{자동 처리}}인 건은 처리자가 AI로 기록']), PII(null), CHG(['환불 계좌를 {{변경 전}} / {{변경 후}}로 노출', '은행명 · 예금주 · 계좌번호 · 변경 사유가 팬톡에서 전달됨']), PROOF, TLN(['관리자 승인 없이 접수 직후 자동 처리한 이력 포함']), BACK]),
  mk('wait-withdraw', '승인 대기 · 주문 부분취소 접수철회', DL + 'wait-withdraw', DH, waitItems(['주문 상태가 부분 취소 접수에서 접수 철회로 바뀌는 요청을 노출'], { pii: false })),
  mk('wait-exch', '승인 대기 · 교환/반품 접수', DL + 'wait-exch', DH, waitItems(['교환 · 반품 구분과 신청 사유를 노출'], { pii: false })),
  mk('wait-rcpt', '승인 대기 · 현금영수증 발급', DL + 'wait-rcpt', DH, waitItems(['발급 구분(개인 · 사업자)과 신분확인번호(가림 처리)를 노출'], { piiOpens: null })),
  mk('wait-rcptc', '승인 대기 · 현금영수증 취소', DL + 'wait-rcptc', DH, waitItems(['발급된 현금영수증의 취소 요청을 노출'], { pii: false })),
  mk('wait-sub', '승인 대기 · 정기결제 구독 취소', DL + 'wait-sub', DH, waitItems(['정기결제 구독의 취소 요청을 노출'], { pii: false })),
  mk('from-hist', '처리 이력에서 연 상세', DL + 'from-hist', DH, [
    { sel: '#lnb3', title: '좌측 메뉴 - 처리 이력', lines: ['처리 이력에서 진입하면 처리 이력 메뉴가 활성화'] },
    { sel: '#btnBack', title: '버튼 - 목록으로', lines: ['클릭 시 처리 이력 목록으로 돌아감', '처리 이력에서 연 미처리 건도 상세에서 승인 · 반려할 수 있으며 처리 후에도 [목록으로]는 처리 이력으로 돌아감'] },
    { sel: '#btnApr', title: '버튼 - 승인', lines: ['요청 관리에서 연 상세와 동일하게 동작'] },
  ]),
];

// ───────── 상태 칩 정리: 같은 성격의 상태는 드롭다운 한 칩으로 묶음 (그룹은 연속 배치) ─────────
const arrange = (states, plan) => plan.map(([id, group, label]) => {
  const s = states.find((x) => x.id === id); if (!s) throw new Error('state ' + id);
  const o = { ...s }; delete o.group; if (group) o.group = group; if (label) o.label = label; return o; });
const listPlan = [['default'], ['approve', '모달'], ['reject', '모달'], ['done', '모달'], ['unable', '모달'], ['blocked-alert', null, '출고 상태 안내']];
const detPlan = [['wait-info', null, '승인 대기'], ['wait-info-open', null, '개인정보 보기 후'], ['man-part', null, '직접 처리 필요'],
  ['wait-over', '유형별'], ['wait-withdraw', '유형별'], ['wait-exch', '유형별'], ['wait-rcpt', '유형별'], ['wait-rcptc', '유형별'], ['wait-sub', '유형별'],
  ['done-info', '처리 완료'], ['doned-part', '처리 완료'], ['auto-acct', '처리 완료'],
  ['rej-info', '반려·불가'], ['fail-ship', '반려·불가'], ['unable-part', '반려·불가'],
  ['from-hist', null, '이력에서 열기']];

// ───────── 시트 ─────────
const sheet = (o, states) => ({ id: o.id, tab: o.tab, icon: o.icon, title: o.title, menuPath: o.menuPath, kind: 'new', intro: o.intro,
  devices: { pc: { states }, mobile: null }, annotations: [], blocks: { policyHtml: o.policy, flow: FLOW_ALL, questions: o.questions } });

const NEWFLOWS = [
  { name: '승인 대기 요청 처리', steps: [
    { label: '블로그페이 [팬톡AI > 요청 관리] 진입 후 승인 대기 건 확인', sheet: 'req-list', state: 'default', n: 2 },
    { label: '[승인] 클릭 후 승인 확인', sheet: 'req-list', state: 'approve', n: 3 },
    { label: '[상세보기] 클릭 후 요청 상세 확인', sheet: 'req-detail', state: 'done-info', n: 4 },
  ] },
  { name: '직접 처리 필요 요청 처리', steps: [
    { label: '직접 처리 필요 건 확인 후 블로그페이 주문 상세에서 직접 처리', sheet: 'req-list', state: 'default', n: 10 },
    { label: '[처리 완료] 클릭 후 처리 완료 확인', sheet: 'req-list', state: 'done', n: 3 },
  ] },
  { name: '처리 이력 확인', steps: [
    { label: '[처리 이력 바로가기] 클릭', sheet: 'req-list', state: 'default', n: 1 },
    { label: '조건을 입력해 처리 이력 조회', sheet: 'req-hist', state: 'default', n: 4 },
    { label: '처리 이력에서 [상세보기] 클릭', sheet: 'req-hist', state: 'default', n: 9 },
    { label: '요청 상세 확인 후 [목록으로] 클릭', sheet: 'req-detail', state: 'from-hist', n: 2 },
  ] },
];
const FLOW_ALL = null; // 아래에서 v1.1 의 사용자 흐름에 NEWFLOWS 를 덧붙여 채움

const listQ = [
  { k: '요청 유형 선택지', v: '검색 조건의 요청 유형 선택지 범위 확인 필요. **제안** : AI 업무 9종 전체를 선택지로 노출 / **대안** : 자주 쓰는 6종만 노출' },
  { k: '기간 밖 미처리 건', v: '상단 건수와 목록의 집계 기간 확인 필요. **제안** : 조회 기간 기준으로 통일 / **대안** : 승인 대기 · 직접 처리 필요 건수만 전체 기간 기준으로 노출하여 기간 밖 미처리 건을 놓치지 않도록 함' },
  { k: '업무 명칭', v: 'API 명세서 v3.9의 "주문 취소 (전체 취소)"는 바로 취소하는 API이고 "주문 취소 접수 (부분 취소)"는 접수 API임. v1.1 명칭 "주문 전체취소 접수"는 접수로 읽힘. 교환/반품 접수 · 현금영수증 발급 · 주문 부분취소 접수철회도 명세서 표기와 다름. **제안** : "주문 전체취소"로 변경 / **대안** : v1.1 명칭 유지 (이 문서는 v1.1 명칭을 그대로 사용)' },
  { k: '자동 처리 한도', v: '금액이 없는 업무(환불 계좌 입력 · 현금영수증 · 구독 취소 등)에 한도를 적용하는지, 한도 0원의 의미(0원 환불 건만 자동 처리)와 해당하는 요청 유형 확인 필요' },
  { k: '처리 방식 변경 후 기존 요청', v: '처리 방식을 바꾼 뒤에도 이전 설정으로 접수된 승인 대기 · 직접 처리 필요 건을 계속 처리할 수 있는지 확인 필요. **제안** : 접수 당시 설정을 따라 계속 처리' },
  { k: '연동 해제 후 미처리 요청', v: '연동 해제 시 승인 대기 · 직접 처리 필요 건을 계속 처리할 수 있는지 확인 필요. **제안** : 처리 불가로 종료하고 고객에게 안내 / **대안** : 해제 후에도 처리 가능' },
  { k: '미처리 요청 처리 기한', v: '승인 대기 · 직접 처리 필요 건의 처리 기한과 기한이 지난 건의 처리 방식 확인 필요' },
  { k: '권한 · 동시 처리', v: '관리자 계정별 승인 · 반려 권한과, 두 관리자가 같은 요청을 동시에 처리할 때의 안내 방식 확인 필요' },
  { k: '처리 불가 사유 선택지', v: '반려 사유 선택지(4가지)는 정의되어 있으나 처리 불가 사유 선택지는 정의되어 있지 않음. 처리 불가 전용 선택지가 필요한지 확인 필요' },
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
  intro: ['요청 관리 · 처리 이력 목록에서 건을 눌러 열리는 화면 (좌측 메뉴에는 없음). 변경 내용 · 인증 및 동의 내역 · 처리 이력을 확인하고 미처리 건은 여기서 처리'], questions: detQ }, arrange(detStates, detPlan));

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
