#!/usr/bin/env python3
"""v1.2 : 블로그페이 관리자 '팬톡 AI > 요청 관리 · 처리 이력 · 요청 상세' 화면 상태 가공.
베이스는 v1.1 과 같은 실제 관리자 저장본이다. UI 배치는 실제 관리자 '전체주문관리'(건수 요약 → 기간·검색 조건표 → 총 N건 → 목록표)를 따른다.
출력: real/b-*.html  (v1.1 의 a-link-*.html 은 건드리지 않는다)
"""
import re, pathlib, copy
from bs4 import BeautifulSoup
BASE = pathlib.Path(__file__).resolve().parent
SRC = BASE.parents[2] / 'meta-product-sync' / 'materials' / 'admin' / 'sns_connect.html'
OUT = BASE / 'real'
H = lambda h: BeautifulSoup(h, 'html.parser')
_src = (BASE / 'build-real.py').read_text(encoding='utf-8')
CSS = re.search(r'CSS = """(.*?)"""', _src, re.S).group(1)

CSS2 = """<style id="mockfix2">
.fr{font-size:13px;color:#1f2937}
.fr .top-summary{background:#fff;border:1px solid #e2e8f0;border-radius:8px;margin:0 0 20px}
.fr .top-statebox{display:table;width:100%;table-layout:fixed;color:#334155}
.fr .top-statebox>.counts{display:table-cell;padding:7px 12px 5px;text-align:center;vertical-align:middle;cursor:pointer;font-weight:500}
.fr .top-statebox>.counts+.counts,.fr .top-statebox>.subcounts{border-left:1px solid #e2e8f0}
.fr .top-statebox .counts span{display:block;margin:0 0 5px;font-size:14px}
.fr .top-statebox .counts strong{font-size:24px;font-weight:700;line-height:38px;color:#ef4444}
.fr .top-statebox>.subcounts{display:table-cell;padding:7px 15px 5px;vertical-align:middle}
.fr .top-statebox .subcounts .counts{display:flex;justify-content:space-between;padding:0}
.fr .top-statebox .subcounts .counts span{margin:0}.fr .top-statebox .subcounts .counts strong{font-size:14px;line-height:22px}
.fr table.sch{width:100%;border:1px solid #dfe4ea;background:#fff;margin-bottom:14px;border-collapse:collapse}
.fr table.sch th{width:112px;background:#f5f7fa;text-align:center;font-weight:600;border:1px solid #e5e9ef;padding:9px}
.fr table.sch td{border:1px solid #e5e9ef;padding:9px 12px}
.fr table.sch td.go{width:130px;text-align:center;background:#fff}
.fr .inp{display:inline-block;height:32px;line-height:30px;border:1px solid #cbd5e1;border-radius:3px;padding:0 10px;background:#fff;vertical-align:middle;margin-right:4px;color:#334155;font-size:13px}
.fr .inp.sel:after{content:"▾";float:right;margin-left:14px;color:#64748b}
.fr .inp.ph{color:#94a3b8}
.fr .pbtn{display:inline-block;height:28px;line-height:26px;border:1px solid #cbd5e1;border-radius:3px;padding:0 9px;background:#fff;font-size:12px;vertical-align:middle;margin-left:2px}
.fr .pbtn.on{background:#2563eb;border-color:#2563eb;color:#fff;font-weight:700}
.fr .bgo{display:inline-block;width:80px;height:70px;line-height:70px;border-radius:4px;background:#0f172a;color:#fff;font-weight:700;font-size:14px;text-align:center}
.fr .tools{overflow:hidden;margin:6px 0 8px}.fr .tools .l{float:left;line-height:32px}.fr .tools .r{float:right}
.fr table.lst{width:100%;border-collapse:collapse;background:#fff;border:1px solid #dfe4ea}
.fr table.lst th{background:#f5f7fa;text-align:center;font-weight:600;border:1px solid #e5e9ef;padding:10px 6px;font-size:12.5px}
.fr table.lst td{border:1px solid #eceff3;padding:11px 8px;vertical-align:middle;text-align:center;font-size:12.5px;line-height:1.5}
.fr table.lst td.l{text-align:left}.fr table.lst td .sub,.fr table.ol td .sub{color:#94a3b8;font-size:11.5px}.fr table.lst td .q{color:#64748b;font-size:11.5px;margin-top:2px}
.fr .total{margin:0 0 8px;font-size:14px;color:#334155}.fr .total b{color:#ef4444}
.fr .table-action{background:#f8fafc;border:1px solid #e2e8f0;border-bottom:0;border-radius:8px 8px 0 0;padding:10px 12px}
.fr .table-action:after{content:"";display:block;clear:both}.fr .table-action .r{float:right}
.fr table.ol{width:100%;border-collapse:collapse;background:#fff}
.fr table.ol th{background:#f8fafc;color:#334155;font-size:12px;font-weight:600;padding:6px 4px;border:1px solid #e2e8f0;text-align:center;vertical-align:middle;height:44px}
.fr table.ol td{color:#475569;font-size:12px;padding:6px 4px;border-style:solid;border-color:#e2e8f0;border-width:0 0 1px 1px;text-align:center;vertical-align:middle;line-height:18px}
.fr table.ol td:last-child{border-right:1px solid #e2e8f0}
.fr .btn-group-vertical{display:inline-block;vertical-align:middle}.fr .btn-group-vertical>.btn{display:block;float:none;width:100%;min-width:64px}
.fr .mt3{margin-top:3px}
.fr .no{font-family:Menlo,Consolas,monospace;font-size:12px;font-weight:700}.fr a.ord{color:#2563eb;font-weight:600}
.fb{display:inline-block;min-width:66px;padding:3px 8px;border-radius:3px;font-size:12px;font-weight:700;color:#fff}
.fb.wait{background:#ef4444}.fb.man{background:#f59e0b}.fb.done{background:#16a34a}.fb.rej{background:#64748b}.fb.fail{background:#334155}
.tag{display:inline-block;padding:1px 7px;border-radius:3px;font-size:11.5px;margin:1px 2px 1px 0}
.tag.y{background:#fef3c7;color:#92400e;border:1px solid #fcd34d}.tag.g{background:#eef2f7;color:#475569;border:1px solid #d5dbe3}.tag.v{background:#7c3aed;color:#fff}.tag.c{background:#e0edff;color:#1d4ed8;border:1px solid #b9d3ff}
.fr .ab{display:inline-block;min-width:74px;height:28px;line-height:26px;border-radius:3px;text-align:center;font-size:12px;font-weight:700;border:1px solid #cbd5e1;background:#fff;color:#334155;margin:1px 0}
.fr .ab.p{background:#2563eb;border-color:#2563eb;color:#fff}.fr .ab.o{background:#f59e0b;border-color:#f59e0b;color:#fff}.fr .ab.r{color:#dc2626;border-color:#f3a5a5}
.fr .dot{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:4px;background:#16a34a}.fr .dot.w{background:#fff;border:1px solid #94a3b8}
.fr .empty{padding:60px 0;text-align:center;color:#64748b;font-size:14px;background:#fff;border:1px solid #dfe4ea;border-top:0}
.fr .pg{text-align:center;margin:16px 0 4px;color:#475569}.fr .pg span{display:inline-block;min-width:28px;height:28px;line-height:26px;border:1px solid #d5dbe3;border-radius:3px;margin:0 2px;background:#fff}.fr .pg span.on{background:#2563eb;border-color:#2563eb;color:#fff;font-weight:700}
.fr .note{background:#fffbea;border:1px solid #fde68a;border-radius:4px;padding:9px 14px;margin-bottom:14px;color:#78350f}
.fr .card{background:#fff;border:1px solid #dfe4ea;border-radius:4px;margin-bottom:14px}
.fr .card .hd{padding:12px 16px;border-bottom:1px solid #e5e9ef;overflow:hidden;font-weight:700;font-size:14px}.fr .card .hd .r{float:right;font-weight:400}
.fr table.kv{width:100%;border-collapse:collapse}.fr table.kv th{width:140px;background:#f5f7fa;font-weight:600;text-align:left;padding:10px 14px;border-top:1px solid #eceff3;border-right:1px solid #eceff3}
.fr table.kv td{padding:10px 14px;border-top:1px solid #eceff3}.fr table.kv tr:first-child th,.fr table.kv tr:first-child td{border-top:0}
.fr table.cmp{width:100%;border-collapse:collapse}.fr table.cmp th{background:#f5f7fa;text-align:left;font-weight:600;padding:10px 14px;border-top:1px solid #eceff3}
.fr table.cmp td{padding:10px 14px;border-top:1px solid #eceff3}
.fr .old{display:inline-block;padding:3px 8px;border-radius:3px;background:#fee2e2;color:#991b1b;text-decoration:line-through}.fr .new{display:inline-block;padding:3px 8px;border-radius:3px;background:#dcfce7;color:#166534;font-weight:600}
.fr .req{display:inline-block;padding:3px 8px;border-radius:3px;background:#e0edff;color:#1d4ed8;font-weight:600}.fr .nm{display:inline-block;padding:3px 8px;border-radius:3px;background:#f1f5f9;color:#475569}
.fr .pii{color:#dc2626;font-size:11px;margin-left:4px}
.fr .tl{padding:6px 16px 10px}.fr .tl .it{position:relative;padding:10px 0 10px 22px;border-left:2px solid #dbeafe;margin-left:6px}.fr .tl .it:before{content:"";position:absolute;left:-6px;top:15px;width:10px;height:10px;border-radius:50%;background:#fff;border:2px solid #2563eb}
.fr .tl .it.r:before{border-color:#dc2626}.fr .tl .it .t{font-weight:700}.fr .tl .it .m{color:#64748b;font-size:12px;margin-left:6px}.fr .tl .it .d{color:#475569;margin-top:2px}
.fr .rbox{background:#fef2f2;border:1px solid #fecaca;border-radius:4px;padding:11px 16px;margin-bottom:14px;color:#991b1b}
.fr .foot{overflow:hidden;margin:6px 0 30px}.fr .foot .l{float:left}.fr .foot .r{float:right}
.fr .bt{display:inline-block;height:38px;line-height:36px;padding:0 22px;border-radius:3px;border:1px solid #cbd5e1;background:#fff;font-weight:700;margin-left:6px}
.fr .bt.p{background:#2563eb;border-color:#2563eb;color:#fff}.fr .bt.o{background:#f59e0b;border-color:#f59e0b;color:#fff}.fr .bt.dg{color:#dc2626;border-color:#f3a5a5}
.fr .h2sub{margin-left:10px;font-size:13px;vertical-align:middle}
.mdl .modal-body p{margin:0 0 8px;line-height:1.7}.mdl .modal-body .kv2{background:#f8fafc;border:1px solid #e2e8f0;border-radius:4px;padding:10px 14px;margin:10px 0}
.mdl .modal-body .kv2 div{line-height:1.8}.mdl .modal-body .kv2 b{display:inline-block;min-width:74px;color:#475569}
.mdl .modal-body .small{color:#64748b;font-size:12px}.mdl .modal-body .lab{font-weight:700;margin:10px 0 5px}
.mdl .modal-body .box{border:1px solid #cbd5e1;border-radius:3px;padding:8px 10px;background:#fff;color:#94a3b8}
.mdl .modal-body .box.h{height:84px}
.mdl .modal-dialog{margin-top:150px}
</style>"""

# ───────── 샘플 데이터 (가상 · 실제 고객 정보 없음) ─────────
LIMIT = '50,000원'
# status: wait 승인 대기 / man 직접 처리 필요 / done 처리 완료 / rej 반려 / fail 처리 불가
ROWS = [
  dict(k='r1', no='FT-20261214-005', at='2026-12-14 14:20', ord='20261214-00841', prod='캐시미어 블렌드 니트 외 1건', code='GD-10231', type='주문 정보 변경', mode='승인후 처리',
       summ='배송지 변경 · 서울 강남구 → 서울 구로구', q='"집이 아니라 회사로 받고 싶어요. 배송지랑 메모 바꿔주세요."', st='wait', who=''),
  dict(k='r2', no='FT-20261214-004', at='2026-12-14 13:52', ord='20261214-00799', prod='울 더블 롱코트 (차콜/L)', code='GD-10388', type='주문 전체취소 접수', mode='자동 처리', over=True,
       summ='전체 취소 189,000원 (자동 처리 한도 50,000원 초과)', q='"사이즈를 잘못 주문해서 전체 취소 부탁드려요."', st='wait', who=''),
  dict(k='r3', no='FT-20261214-003', at='2026-12-14 12:07', ord='20261214-00612', prod='코튼 셔츠 외 2건 (부분 1건)', code='GD-10074', type='주문 부분취소 접수', mode='요청 접수만',
       summ='부분 취소 접수 · 1건 (32,000원)', q='"같이 시킨 양말 1개만 빼고 보내주세요."', st='man', who=''),
  dict(k='r4', no='FT-20261214-002', at='2026-12-14 10:12', ord='20261213-09122', prod='레더 미니 크로스백 (블랙)', code='GD-10412', type='주문 전체취소 접수', mode='승인후 처리',
       summ='전체 취소 65,000원', q='"취소하고 싶어요."', st='wait', who=''),
  dict(k='r5', no='FT-20261214-001', at='2026-12-14 09:41', ord='20261213-08810', prod='린넨 와이드 팬츠 (네이비)', code='GD-10156', type='환불 계좌 입력', mode='자동 처리',
       summ='환불 계좌 입력 (신한은행 / 박*수)', q='"무통장 환불 계좌 등록해주세요."', st='done', who='AI 자동'),
  dict(k='r6', no='FT-20261213-009', at='2026-12-13 18:11', ord='20261212-04120', prod='데님 자켓 (인디고)', code='GD-10097', type='현금영수증 발급', mode='자동 처리',
       summ='현금영수증 소득공제 신청 (48,000원)', q='"현금영수증 휴대폰 번호로 발급해주세요."', st='done', who='AI 자동'),
  dict(k='r7', no='FT-20261213-008', at='2026-12-13 15:04', ord='20261211-02215', prod='이니셜 각인 실버 반지 (주문제작)', code='GD-10520', type='교환/반품 접수', mode='승인후 처리',
       summ='반품 접수', q='"단순 변심으로 반품하고 싶어요."', st='rej', who='sam***'),
  dict(k='r8', no='FT-20261213-007', at='2026-12-13 11:30', ord='20261212-03317', prod='플리츠 롱스커트 (베이지)', code='GD-10261', type='주문 전체취소 접수', mode='승인후 처리',
       summ='전체 취소 54,000원', q='"색상이 마음에 안 들어서 취소할게요."', st='done', who='sam***'),
  dict(k='r9', no='FT-20261213-006', at='2026-12-13 10:02', ord='20261212-03001', prod='모직 머플러 외 1건 (부분 1건)', code='GD-10333', type='주문 부분취소 접수', mode='요청 접수만',
       summ='부분 취소 접수 · 1건 (18,000원)', q='"머플러는 빼고 장갑만 받고 싶어요."', st='done', who='sam***'),
  dict(k='r10', no='FT-20261212-004', at='2026-12-12 17:45', ord='20261212-02988', prod='스웨이드 로퍼 (브라운)', code='GD-10479', type='주문 전체취소 접수', mode='승인후 처리',
       summ='전체 취소 79,000원', q='"주문 취소해 주세요."', st='fail', who='시스템'),
  dict(k='r11', no='FT-20261212-003', at='2026-12-12 15:20', ord='20261212-02731', prod='주문제작 캔버스 액자', code='GD-10688', type='주문 부분취소 접수', mode='요청 접수만',
       summ='부분 취소 접수 · 1건 (45,000원)', q='"액자 1개만 취소해 주세요."', st='fail', who='sam***'),
]
ST = {'wait': ('승인 대기', 'wait'), 'man': ('직접 처리 필요', 'man'), 'done': ('처리 완료', 'done'), 'rej': ('반려', 'rej'), 'fail': ('처리 불가', 'fail')}

def base(lnb, title, right='', badge=4):
    s = BeautifulSoup(SRC.read_text(encoding='utf-8'), 'html.parser')
    for t in s.find_all('script'):
        t.decompose()
    s.head.append(H(CSS)); s.head.append(H(CSS2))
    for t in s.select('#fantalk-chat-launcher, #fantalk-chat-panel'):
        t.decompose()
    ul = s.select_one('#navbar ul.dropdown')
    for li in ul.find_all('li', recursive=False):
        li['class'] = [c for c in (li.get('class') or []) if c != 'active']
        if li.a and li.a.get_text(strip=True).startswith('부가서비스'):
            anchor = li
    anchor.insert_after(H('<li class="active" id="gnbAi"><a href="javascript:;">팬톡 AI<span class="fai-new">NEW</span></a></li>'))
    side = s.select_one('.sidebar .menusub1')
    side.clear()
    side.append(H('<h4 class="lnb_title">팬톡 AI</h4>'))
    bd = f'<span class="fai-badge" id="lnbBadge">{badge}</span>' if badge else ''
    act = lambda i: ' class="active"' if i == lnb else ''
    side.append(H(f'<ul class="nav nav-sidebar" id="lnb"><li{act(1)} id="lnb1"><a href="javascript:;">연동 설정</a></li>'
                  f'<li{act(2)} id="lnb2"><a href="javascript:;">요청 관리{bd}</a></li>'
                  f'<li{act(3)} id="lnb3"><a href="javascript:;">처리 이력</a></li></ul>'))
    main = s.select_one('.main.clearfix')
    hdr = main.select_one('h2.page-header .pull-left')
    for e in list(main.children):
        if getattr(e, 'name', None) and e.name != 'h2':
            e.decompose()
    hdr.clear(); hdr.append(H(title))
    h2 = hdr.parent
    h2['style'] = 'position:relative'
    if right:
        h2.append(H(f'<div style="position:absolute;right:0;top:50%;margin-top:-24px">{right}</div>'))
    return s, main

def modal(mid, title, body, foot, wide=False):
    return (f'<div class="modal-backdrop fade in"></div><div class="modal fade in mdl" style="display:block" id="{mid}"><div class="modal-dialog"{" style=\"width:640px\"" if wide else ""}><div class="modal-content">'
            f'<div class="modal-header"><button type="button" class="close"><span>×</span></button><h4 class="modal-title" id="{mid}T">{title}</h4></div>'
            f'<div class="modal-body" id="{mid}B">{body}</div><div class="modal-footer" id="{mid}F">{foot}</div></div></div></div>')

def alert(msg):
    return (f'<div id="nAlert"><h4>sample.shop.blogpay.co.kr 내용:</h4><p id="nMsg">{msg}</p>'
            '<div class="b"><span id="mOk">확인</span></div></div>')

def finish(s, extra=''):
    if extra:
        s.body.append(H(extra))
        s.body['class'] = (s.body.get('class') or []) + ['modal-open']
    return str(s)

# ───────── 요청 관리 (목록) ─────────
# 실제 관리자 '전체주문관리' 의 건수 선택 UI(.top-statebox) · 목록표(#orderTable) · 세로로 쌓은 관리 버튼(.btn-group-vertical) 을 그대로 따른다.
def btns(r):
    k = r['k']
    d = f'<a class="btn btn-default btn-sm" id="bD{k}">상세보기</a>'
    if r['st'] == 'wait':
        more = f'<a class="btn btn-primary btn-sm mt3" id="bA{k}">승인</a><a class="btn btn-secondary btn-sm mt3" id="bR{k}">반려</a>'
    elif r['st'] == 'man':
        more = f'<a class="btn btn-primary btn-sm mt3" id="bC{k}">처리 완료</a><a class="btn btn-secondary btn-sm mt3" id="bU{k}">처리 불가</a>'
    else:
        more = ''
    return f'<div class="btn-group-vertical btn-group-sm" id="ab{k}">{d}{more}</div>'

def list_row(r, no):
    lab, cls = ST[r['st']]
    over = '<div class="sub">자동 처리 한도 초과</div>' if r.get('over') else ''
    return (f'<tr id="{r["k"]}"><td>{no}</td>'
            f'<td>{r["no"]}<div class="sub">{r["at"]}</div></td>'
            f'<td><a class="ord">{r["ord"]}</a></td>'
            f'<td>{r["prod"]}<div class="sub">{r["code"]}</div></td>'
            f'<td>{r["type"]}</td><td>{r["mode"]}</td>'
            f'<td><span class="fb {cls}">{lab}</span>{over}</td>'
            f'<td>{r["who"] or "-"}</td>'
            f'<td>{btns(r)}</td></tr>')

def request_list(rows, badge=None, modal_html='', alert_html=''):
    cnt = lambda st: sum(1 for r in rows if r['st'] == st)
    if badge is None:
        badge = cnt('wait') + cnt('man')
    s, main = base(2, '요청 관리', '<a href="javascript:;" class="btn btn-default btn-sm" id="btnHist" style="float:none">처리 이력 바로가기</a>', badge)
    cell = lambda t, n: f'<div class="counts"><span>{t}</span><strong>{n}</strong></div>'
    sumbar = ('<div class="top-summary top-state-wrap" id="sumBar"><div class="top-statebox">' + cell('총 요청건수', len(rows)) + cell('승인 대기', cnt('wait'))
              + cell('직접 처리 필요', cnt('man')) + cell('처리 완료', cnt('done'))
              + '<div class="subcounts">' + cell('반려', cnt('rej')) + cell('처리 불가', cnt('fail')) + '</div></div></div>')
    sch = ('<table class="sch" id="search"><tr id="period"><th>요청 기간</th><td><span class="inp">2026-11-14</span> ~ <span class="inp">2026-12-14</span> '
           '<span class="pbtn">당일</span><span class="pbtn">3일</span><span class="pbtn">일주일</span><span class="pbtn on">1개월</span></td>'
           '<td class="go" rowspan="2"><span class="bgo" id="btnSearch">검색</span></td></tr>'
           '<tr id="cond"><th>검색 조건</th><td><span class="inp sel" style="width:160px">요청 유형 전체</span><span class="inp sel" style="width:130px">처리 방식 전체</span>'
           '<span class="inp sel" style="width:120px">전체 상태</span><span class="inp ph" style="width:300px">주문번호, 접수번호, 상품명</span><span class="pbtn" id="btnReset">초기화</span></td></tr></table>')
    tools = (f'<div class="total" id="total">총 <b>{len(rows)}</b>건</div>'
             '<div class="tableheadbt clearfix table-action" id="tbAct"><div class="r"><a class="btn btn-default btn-sm" id="btnExcel">엑셀 다운로드</a> <span class="inp sel" id="selSort" style="width:120px;margin:0 0 0 4px">접수일시순</span>'
             '<span class="inp sel" style="width:100px;margin:0 0 0 4px">50개씩</span></div></div>')
    head = ('<table class="ol" id="tblList"><colgroup><col width="5%"><col width="12%"><col width="11%"><col width="19%"><col width="12%"><col width="10%"><col width="11%"><col width="9%"><col width="11%"></colgroup>'
            '<thead><tr><th>번호</th><th>접수번호<br>접수일시</th><th>주문번호</th><th>상품정보<br>상품코드</th><th>요청유형</th><th>처리방식</th><th>요청상태</th><th>처리자</th><th>관리</th></tr></thead><tbody>')
    show = sorted(rows, key=lambda r: r['at'], reverse=True)
    body = ''.join(list_row(r, len(show) - i) for i, r in enumerate(show))
    main.append(H(f'<div class="fr">{sumbar}{sch}{tools}{head}{body}</tbody></table><div class="pg"><span class="on">1</span></div></div>'))
    return finish(s, modal_html + alert_html)

# 업무별 승인 결과 문구
RESULT = {
  '주문 정보 변경': '주문 정보가 변경됩니다.', '주문 전체취소 접수': '주문이 전체 취소됩니다.', '주문 부분취소 접수': '부분 취소가 접수됩니다.',
  '주문 부분취소 접수철회': '부분 취소 접수가 철회됩니다.', '교환/반품 접수': '교환·반품이 접수됩니다.', '환불 계좌 입력': '환불 계좌가 등록됩니다.',
  '현금영수증 발급': '현금영수증이 발급됩니다.', '현금영수증 취소': '발급된 현금영수증이 취소됩니다.', '정기결제 구독 취소': '정기결제 구독이 취소됩니다.'}

def m_approve(r):
    body = (f'<p>[{r["no"]}] {r["type"]} 요청을 승인하시겠습니까?</p>'
            f'<div class="kv2"><div><b>주문번호</b>{r["ord"]}</div><div><b>요청 내용</b>{r["summ"].split(" (")[0]}</div></div>'
            f'<p id="mMsg"><b>승인하면 {RESULT[r["type"]]}</b></p><p class="small">승인할 때 주문의 현재 상태를 다시 확인한 뒤 처리합니다.</p>')
    return modal('mApprove', '요청 승인', body, '<button type="button" class="btn btn-default" id="mNo">취소</button> <button type="button" class="btn btn-primary" id="mYes">승인</button>')

def m_reject(r):
    body = ('<p>반려 사유를 입력해 주세요.</p><p class="small">입력한 사유는 처리 이력에 남고 고객 안내에 사용됩니다.</p>'
            '<div class="lab">사유 선택</div><div class="box" style="color:#334155" id="mSel">이미 출고(송장 등록)됨<span style="float:right">▾</span></div>'
            '<div class="lab">고객 안내 사유 <span style="color:#dc2626">*</span></div><div class="box h" id="mTxt">예) 택배사 집화가 완료되어 취소가 어렵습니다. 수령 후 반품으로 접수해 주세요.</div>')
    return modal('mReject', '요청 반려', body, '<button type="button" class="btn btn-default" id="mNo">취소</button> <button type="button" class="btn btn-danger" id="mYes">반려</button>', True)

def m_done(r):
    body = (f'<p>블로그페이에서 [{r["ord"]}] 주문의 해당 요청을 처리하셨습니까?</p>'
            '<p class="small" id="mMsg">확인하면 처리 완료로 등록하고, 처리 시점의 주문 상태를 저장한 뒤 팬톡에 결과를 전송합니다. 이 버튼은 주문을 변경하지 않습니다.</p>')
    return modal('mDone', '처리 완료 확인', body, '<button type="button" class="btn btn-default" id="mNo">취소</button> <button type="button" class="btn btn-primary" id="mYes">확인</button>')

def m_unable(r):
    body = ('<p>처리 불가 사유를 입력해 주세요.</p><p class="small">입력한 사유는 처리 이력에 남고 고객 안내에 사용됩니다.</p>'
            '<div class="lab">사유 선택</div><div class="box" style="color:#334155" id="mSel">취소·반품 불가 상품<span style="float:right">▾</span></div>'
            '<div class="lab">고객 안내 사유 <span style="color:#dc2626">*</span></div><div class="box h" id="mTxt">예) 주문 제작 상품이라 취소가 어렵습니다.</div>')
    return modal('mUnable', '처리 불가 등록', body, '<button type="button" class="btn btn-default" id="mNo">취소</button> <button type="button" class="btn btn-danger" id="mYes">처리 불가</button>', True)

STATES = {}
R = lambda k: next(r for r in ROWS if r['k'] == k)
STATES['b-req-list'] = lambda: request_list(ROWS)
STATES['b-req-approve'] = lambda: request_list(ROWS, modal_html=m_approve(R('r1')))
STATES['b-req-reject'] = lambda: request_list(ROWS, modal_html=m_reject(R('r1')))
STATES['b-req-done'] = lambda: request_list(ROWS, modal_html=m_done(R('r3')))
STATES['b-req-unable'] = lambda: request_list(ROWS, modal_html=m_unable(R('r3')))
STATES['b-req-blocked-alert'] = lambda: request_list(ROWS, alert_html=alert('이미 출고(송장 등록)된 주문이라 취소할 수 없습니다.<br>요청은 처리 불가로 등록되고 고객에게 안내됩니다.'))

# ───────── 처리 이력 ─────────
HIST = [
  dict(k='h1', no='FT-20261214-005', at='2026-12-14 14:20', ord='20261214-00841', prod='캐시미어 블렌드 니트 외 1건', type='주문 정보 변경', ver='설정 v3 · 승인후 처리',
       tags=['수령인 주소', '배송 요청사항'], summ='서울 강남구 → 서울 구로구', st='wait', who='미처리', sent=False, pii='mask'),
  dict(k='h2', no='FT-20261214-004', at='2026-12-14 13:52', ord='20261214-00799', prod='울 더블 롱코트 (차콜/L)', type='주문 전체취소 접수', ver='설정 v2 · 자동 처리',
       tags=['주문 상태'], summ='전체 취소 189,000원 (자동 처리 한도 초과)', st='wait', who='미처리', sent=False, pii=None),
  dict(k='h3', no='FT-20261214-003', at='2026-12-14 12:07', ord='20261214-00612', prod='코튼 셔츠 외 2건 (부분 1건)', type='주문 부분취소 접수', ver='설정 v3 · 요청 접수만',
       tags=['주문 상태'], summ='부분 취소 접수 · 1건 (32,000원)', st='man', who='미처리', sent=False, pii=None),
  dict(k='h4', no='FT-20261214-002', at='2026-12-14 10:12', ord='20261213-09122', prod='레더 미니 크로스백 (블랙)', type='주문 전체취소 접수', ver='설정 v3 · 승인후 처리',
       tags=['주문 상태'], summ='전체 취소 65,000원', st='wait', who='미처리', sent=False, pii=None),
  dict(k='h5', no='FT-20261214-001', at='2026-12-14 09:41', ord='20261213-08810', prod='린넨 와이드 팬츠 (네이비)', type='환불 계좌 입력', ver='설정 v3 · 자동 처리',
       tags=['은행명', '예금주', '계좌번호'], summ='환불 계좌 입력 (신한은행 / 박*수)', st='done', who='AI 자동', sent=True, pii='mask'),
  dict(k='h6', no='FT-20261213-009', at='2026-12-13 18:11', ord='20261212-04120', prod='데님 자켓 (인디고)', type='현금영수증 발급', ver='설정 v2 · 자동 처리',
       tags=['현금영수증 발급', '신분확인번호'], summ='현금영수증 소득공제 신청 (48,000원)', st='done', who='AI 자동', sent=True, pii='read'),
  dict(k='h7', no='FT-20261213-008', at='2026-12-13 15:04', ord='20261211-02215', prod='이니셜 각인 실버 반지 (주문제작)', type='교환/반품 접수', ver='설정 v2 · 승인후 처리',
       tags=['교환·반품 구분'], summ='반품 접수 반려 (주문제작 상품)', st='rej', who='sam***', sent=True, pii=None),
]

def hist_row(r):
    lab, cls = ST[r['st']]
    tags = ''.join(f'<span class="tag c">{t}</span>' for t in r['tags'])
    sent = ('<span class="dot"></span><b style="color:#16a34a">전송 완료</b>' if r['sent'] else '<span class="dot w"></span><span style="color:#94a3b8">전송 대기</span>')
    pii = {'mask': '<div><span class="tag g">가림 처리</span></div>', 'read': '<div><span class="tag v">열람 이력 있음</span></div>', None: ''}[r['pii']]
    return (f'<tr id="{r["k"]}"><td><span class="no">{r["no"]}</span><div class="sub">{r["at"]}</div></td>'
            f'<td class="l"><a class="ord">{r["ord"]}</a><div class="sub">{r["prod"]}</div></td>'
            f'<td>{r["type"]}<div class="sub">{r["ver"]}</div></td>'
            f'<td class="l">{tags}<div>{r["summ"]}</div></td>'
            f'<td><span class="fb {cls}">{lab}</span><div class="sub" style="margin-top:3px">{r["who"]}</div></td>'
            f'<td id="sec{r["k"]}">{sent}{pii}</td><td><span class="ab" id="bD{r["k"]}" style="min-width:70px">상세보기</span></td></tr>')

def history(show_read=False, empty=False, none=False):
    rows = HIST if not none else []
    if show_read:
        rows = [r for r in rows if r['pii'] == 'read']
    if empty:
        rows = []
    s, main = base(3, '처리 이력', '<a href="javascript:;" class="btn btn-default btn-sm" id="btnCsv" style="float:none">CSV 다운로드</a>', 4)
    note = '<div class="note" id="hNote">자동 처리 · 승인 · 직접 처리 · 반려 · 처리 불가 건과 개인정보 열람 이력을 최신순으로 확인합니다.</div>'
    sch = ('<table class="sch" id="search"><tr id="period"><th>요청 기간</th><td><span class="inp">2026-11-14</span> ~ <span class="inp">2026-12-14</span> '
           '<span class="inp sel" style="width:140px;margin-left:10px">처리자 전체</span><span class="inp sel" id="selPii" style="width:200px">개인정보 열람 ' + ('열람 이력 있음' if show_read else '전체') + '</span></td>'
           '<td class="go" rowspan="2"><span class="bgo" id="btnSearch">검색</span></td></tr>'
           '<tr id="cond"><th>검색 조건</th><td><span class="inp ph" style="width:420px">주문번호, 접수번호, 변경 항목 (예: 배송지, 계좌)</span><span class="pbtn" id="btnReset">초기화</span></td></tr></table>')
    tools = (f'<div class="tools"><div class="l" id="total">총 <b style="color:#ef4444">{len(rows)}</b>건 <span class="sub" style="color:#94a3b8;margin-left:8px">최신순</span></div></div>')
    head = ('<table class="lst" id="tblList"><colgroup><col width="12%"><col width="17%"><col width="13%"><col width="24%"><col width="11%"><col width="12%"><col width="11%"></colgroup>'
            '<thead><tr><th>최종 처리일시 / 접수번호</th><th>주문번호 / 상품정보</th><th>요청 유형 / 설정 버전</th><th>변경 내용</th><th>처리자 / 처리 상태</th><th>결과 전송 / 개인정보 열람</th><th>상세</th></tr></thead><tbody>')
    if rows:
        tbl = head + ''.join(hist_row(r) for r in rows) + '</tbody></table><div class="pg"><span class="on">1</span></div>'
    else:
        msg = '조건에 맞는 처리 이력이 없습니다.' if not none else '아직 처리 이력이 없습니다.'
        tbl = head + '</tbody></table>' + f'<div class="empty" id="emptyMsg">{msg}</div>'
    main.append(H(f'<div class="fr">{note}{sch}{tools}{tbl}</div>'))
    return finish(s)

STATES['b-hist-list'] = lambda: history()
STATES['b-hist-read'] = lambda: history(show_read=True)
STATES['b-hist-empty'] = lambda: history(empty=True)
STATES['b-hist-none'] = lambda: history(none=True)

# ───────── 요청 상세 ─────────
# 업무별 변경 내용 — 항목은 3차수 API 명세서 v3.9 의 요청 항목을 따른다 (kind: pre=변경 전/요청 내용, post=변경 전/변경 후)
def chg(task, mode, acct=True):
    """mode: pre(승인 전: 변경 전 / 변경 요청 내용), post(처리 후: 변경 전 / 변경 후), nochg(반려·처리 불가·직접 처리 필요: 변경 전 / 요청 내용)"""
    old = lambda t: f'<span class="old">{t}</span>' if mode == 'post' else f'<span class="nm">{t}</span>'
    new = lambda t: f'<span class="new">{t}</span>' if mode == 'post' else f'<span class="req">{t}</span>'
    P = '<span class="pii">(개인정보)</span>'
    T = {
      '주문 정보 변경': [('수령인 주소' + P, old('서울시 강남구 테헤란로 123, ***호'), new('서울시 구로구 디지털로 300, ***호')),
                       ('배송 요청사항', old('문 앞에 놓아주세요'), new('1층 안내데스크에 맡겨주세요'))],
      '주문 전체취소 접수': [('주문 상태', old('결제완료'), new('전체 취소'))] + ([('환불 계좌' + P, old('-'), new('신한은행 / 박*수 / 110-***-***'))] if acct else []),
      '주문 부분취소 접수': [('주문 상태', old('결제완료'), new('부분 취소 접수')), ('취소 사유', old('-'), new('같이 시킨 양말 1개만 빼고 보내주세요.'))],
      '주문 부분취소 접수철회': [('주문 상태', old('부분 취소 접수'), new('접수 철회 (정상 주문)'))],
      '교환/반품 접수': [('교환·반품 구분', old('-'), new('반품')), ('신청 사유', old('-'), new('단순 변심'))],
      '환불 계좌 입력': [('환불 계좌' + P, old('미등록'), new('신한은행 / 박*수 / 110-***-***')), ('변경 사유', old('-'), new('무통장 환불 계좌 등록'))],
      '현금영수증 발급': [('현금영수증', old('미발급'), new('발급 신청')), ('발급 구분', old('-'), new('개인 (소득공제)')), ('신분확인번호' + P, old('-'), new('010-****-5678'))],
      '현금영수증 취소': [('현금영수증', old('발급됨'), new('취소'))],
      '정기결제 구독 취소': [('정기결제 구독', old('이용 중'), new('구독 취소'))],
    }[task]
    hd = {'pre': '변경 요청 내용', 'post': '변경 후', 'nochg': '요청 내용 (미반영)'}[mode]
    rows = ''.join(f'<tr><th style="width:160px">{a}</th><td style="width:42%">{b}</td><td>{c}</td></tr>' for a, b, c in T)
    return ('<table class="cmp" id="tblChg"><thead><tr><th>항목</th><th>변경 전</th><th>' + hd + '</th></tr></thead><tbody>' + rows + '</tbody></table>')

def tl(items):
    out = ''
    for t, m, d, red in items:
        out += f'<div class="it{" r" if red else ""}"><span class="t">{t}</span><span class="m">{m}</span><div class="d">{d}</div></div>'
    return f'<div class="tl" id="tl">{out}</div>'

# 상세 상태 정의
DET = {
  'wait-info': dict(task='주문 정보 변경', no='FT-20261214-005', ord='20261214-00841', prod='캐시미어 블렌드 니트 외 1건 (74,000원)', mode='승인후 처리', st='wait', chg='pre',
        q='"집이 아니라 회사로 받고 싶어요. 배송지랑 메모 바꿔주세요."', ver='설정 v3', at='2026-12-14 14:20:11', otp='2026-12-14 14:18:19', cons='2026-12-14 14:18:02',
        tl=[('요청 접수', '12-14 14:20:11 · 팬톡 AI', '고객 본인 확인·동의 후 주문 정보 변경 요청이 접수됨', 0), ('승인 대기 등록', '12-14 14:20:11 · 시스템', '설정(승인후 처리)에 따라 승인 대기로 등록됨', 0)], pii=True),
  'wait-over': dict(task='주문 전체취소 접수', no='FT-20261214-004', ord='20261214-00799', prod='울 더블 롱코트 (차콜/L) (189,000원)', mode='자동 처리', st='wait', chg='pre', over=True, acct=False,
        q='"사이즈를 잘못 주문해서 전체 취소 부탁드려요."', ver='설정 v2', at='2026-12-14 13:52:30', otp='2026-12-14 13:50:41', cons='2026-12-14 13:50:20',
        tl=[('요청 접수', '12-14 13:52:30 · 팬톡 AI', '주문 전체취소 접수 요청이 접수됨', 0), ('승인 대기 등록', '12-14 13:52:30 · 시스템', '요청 금액 189,000원이 자동 처리 한도 50,000원을 넘어 승인 대기로 전환됨', 0)], pii=False),
  'done-info': dict(task='주문 정보 변경', no='FT-20261214-005', ord='20261214-00841', prod='캐시미어 블렌드 니트 외 1건 (74,000원)', mode='승인후 처리', st='done', chg='post', who='sam***',
        q='"집이 아니라 회사로 받고 싶어요. 배송지랑 메모 바꿔주세요."', ver='설정 v3', at='2026-12-14 14:20:11', otp='2026-12-14 14:18:19', cons='2026-12-14 14:18:02',
        tl=[('요청 접수', '12-14 14:20:11 · 팬톡 AI', '고객 본인 확인·동의 후 주문 정보 변경 요청이 접수됨', 0), ('승인 대기 등록', '12-14 14:20:11 · 시스템', '설정(승인후 처리)에 따라 승인 대기로 등록됨', 0),
            ('승인', '12-14 14:31:07 · sam***', '요청을 승인하고 주문 정보를 변경함', 0), ('결과 전송', '12-14 14:31:08 · 시스템', '처리 결과를 팬톡에 전송함 (전송 완료)', 0)], pii=True),
  'rej-info': dict(task='주문 정보 변경', no='FT-20261214-005', ord='20261214-00841', prod='캐시미어 블렌드 니트 외 1건 (74,000원)', mode='승인후 처리', st='rej', chg='nochg', who='sam***',
        rbox='<b>반려 사유 (고객 안내)</b> : 변경하려는 주소가 정확하지 않아 반려되었습니다. 주소를 확인해 다시 요청해 주세요.',
        q='"집이 아니라 회사로 받고 싶어요. 배송지랑 메모 바꿔주세요."', ver='설정 v3', at='2026-12-14 14:20:11', otp='2026-12-14 14:18:19', cons='2026-12-14 14:18:02',
        tl=[('요청 접수', '12-14 14:20:11 · 팬톡 AI', '고객 본인 확인·동의 후 주문 정보 변경 요청이 접수됨', 0), ('승인 대기 등록', '12-14 14:20:11 · 시스템', '설정(승인후 처리)에 따라 승인 대기로 등록됨', 0),
            ('반려', '12-14 14:35:40 · sam***', '변경 주소 오류로 반려함. 주문은 변경되지 않음', 1), ('결과 전송', '12-14 14:35:41 · 시스템', '반려 사유를 팬톡에 전송함 (전송 완료)', 0)], pii=True),
  'fail-ship': dict(task='주문 전체취소 접수', no='FT-20261214-002', ord='20261213-09122', prod='레더 미니 크로스백 (블랙) (65,000원)', mode='승인후 처리', st='fail', chg='nochg', who='시스템',
        rbox='<b>처리 불가 사유 (고객 안내)</b> : 승인 직전에 송장이 등록되어 취소할 수 없습니다. 고객에게 출고 완료로 안내되었습니다.',
        q='"취소하고 싶어요."', ver='설정 v3', at='2026-12-14 10:12:05', otp='2026-12-14 10:11:18', cons='2026-12-14 10:11:02', pii=False, acct=False,
        tl=[('요청 접수', '12-14 10:12:05 · 팬톡 AI', '접수 당시 배송준비중 상태로 정상 접수됨', 0), ('승인 대기 등록', '12-14 10:12:05 · 시스템', '승인 대기 등록 (이후 11:30 물류에서 송장이 등록됨)', 0),
            ('처리 불가 (출고 상태 변경)', '12-14 15:02:11 · 시스템', '승인 시 주문 상태를 다시 확인한 결과 이미 송장이 등록되어 취소하지 않음', 1), ('결과 전송', '12-14 15:02:11 · 시스템', '처리 불가 안내를 팬톡에 전송함 (전송 완료)', 0)]),
  'man-part': dict(task='주문 부분취소 접수', no='FT-20261214-003', ord='20261214-00612', prod='코튼 셔츠 외 2건 (부분 1건) (32,000원)', mode='요청 접수만', st='man', chg='nochg',
        q='"같이 시킨 양말 1개만 빼고 보내주세요."', ver='설정 v3', at='2026-12-14 12:07:45', otp='2026-12-14 12:05:27', cons='2026-12-14 12:05:10', pii=False,
        tl=[('요청 접수', '12-14 12:07:45 · 팬톡 AI', '주문 부분취소 접수 요청이 접수됨', 0), ('직접 처리 대기', '12-14 12:07:45 · 시스템', '설정(요청 접수만)에 따라 판매자가 직접 처리하도록 대기함', 0)]),
  'doned-part': dict(task='주문 부분취소 접수', no='FT-20261214-003', ord='20261214-00612', prod='코튼 셔츠 외 2건 (부분 1건) (32,000원)', mode='요청 접수만', st='done', chg='nochg', who='sam***',
        q='"같이 시킨 양말 1개만 빼고 보내주세요."', ver='설정 v3', at='2026-12-14 12:07:45', otp='2026-12-14 12:05:27', cons='2026-12-14 12:05:10', pii=False,
        tl=[('요청 접수', '12-14 12:07:45 · 팬톡 AI', '주문 부분취소 접수 요청이 접수됨', 0), ('직접 처리 대기', '12-14 12:07:45 · 시스템', '설정(요청 접수만)에 따라 판매자가 직접 처리하도록 대기함', 0),
            ('처리 완료', '12-14 12:40:22 · sam***', '판매자가 주문 상세에서 직접 처리한 결과를 등록함 (처리 시점 주문 상태 저장)', 0), ('결과 전송', '12-14 12:40:23 · 시스템', '처리 완료 결과를 팬톡에 전송함 (전송 완료)', 0)]),
  'unable-part': dict(task='주문 부분취소 접수', no='FT-20261214-003', ord='20261214-00612', prod='코튼 셔츠 외 2건 (부분 1건) (32,000원)', mode='요청 접수만', st='fail', chg='nochg', who='sam***',
        rbox='<b>처리 불가 사유 (고객 안내)</b> : 이미 포장이 완료되어 부분 취소가 어렵습니다. 수령 후 교환·반품으로 접수해 주세요.',
        q='"같이 시킨 양말 1개만 빼고 보내주세요."', ver='설정 v3', at='2026-12-14 12:07:45', otp='2026-12-14 12:05:27', cons='2026-12-14 12:05:10', pii=False,
        tl=[('요청 접수', '12-14 12:07:45 · 팬톡 AI', '주문 부분취소 접수 요청이 접수됨', 0), ('직접 처리 대기', '12-14 12:07:45 · 시스템', '설정(요청 접수만)에 따라 판매자가 직접 처리하도록 대기함', 0),
            ('처리 불가', '12-14 12:41:09 · sam***', '판매자가 처리 불가로 등록함. 주문은 변경되지 않음', 1), ('결과 전송', '12-14 12:41:10 · 시스템', '처리 불가 사유를 팬톡에 전송함 (전송 완료)', 0)]),
  'auto-acct': dict(task='환불 계좌 입력', no='FT-20261214-001', ord='20261213-08810', prod='린넨 와이드 팬츠 (네이비) (59,000원)', mode='자동 처리', st='done', chg='post', who='AI 자동',
        q='"무통장 환불 계좌 등록해주세요."', ver='설정 v3', at='2026-12-14 09:41:03', otp='2026-12-14 09:39:50', cons='2026-12-14 09:39:30', pii=True,
        tl=[('요청 접수', '12-14 09:41:03 · 팬톡 AI', '환불 계좌 입력 요청이 접수됨', 0), ('자동 처리', '12-14 09:41:04 · 시스템', '설정(자동 처리)에 따라 환불 계좌를 등록함', 0), ('결과 전송', '12-14 09:41:04 · 시스템', '처리 결과를 팬톡에 전송함 (전송 완료)', 0)]),
}
# 업무별(나머지 8종 + 접수철회 …) 승인 대기 상세 — 변경 내용만 달라진다
for key, task, pr in [('wait-withdraw', '주문 부분취소 접수철회', '울 더블 롱코트 (차콜/L) (189,000원)'), ('wait-exch', '교환/반품 접수', '이니셜 각인 실버 반지 (주문제작) (39,000원)'),
                      ('wait-rcpt', '현금영수증 발급', '데님 자켓 (인디고) (48,000원)'), ('wait-rcptc', '현금영수증 취소', '데님 자켓 (인디고) (48,000원)'),
                      ('wait-sub', '정기결제 구독 취소', '프리미엄 구독 박스 (월 29,000원)')]:
    DET[key] = dict(task=task, no='FT-20261214-0' + str(10 + len(DET)), ord='20261213-0' + str(5000 + len(DET) * 7), prod=pr, mode='승인후 처리', st='wait', chg='pre',
                    q='"요청 내용을 확인해 주세요."', ver='설정 v3', at='2026-12-14 15:10:00', otp='2026-12-14 15:08:40', cons='2026-12-14 15:08:20', pii=('rcpt' in key),
                    tl=[('요청 접수', '12-14 15:10:00 · 팬톡 AI', f'{task} 요청이 접수됨', 0), ('승인 대기 등록', '12-14 15:10:00 · 시스템', '설정(승인후 처리)에 따라 승인 대기로 등록됨', 0)])
    DET[key].pop('over', None)

def detail(key, lnb=2, unmask=False, back='요청 관리', ship_banner=False):
    d = DET[key]
    lab, cls = ST[d['st']]
    over = ' <span class="tag y" id="tOver" style="vertical-align:middle">자동 처리 한도 초과</span>' if d.get('over') else ''
    badge = 4
    s, main = base(lnb, f'{d["task"]} <span class="fb {cls} h2sub" id="stBadge">{lab}</span>{over}', '', badge)
    rbox = f'<div class="rbox" id="rbox">{d["rbox"]}</div>' if d.get('rbox') else ''
    info = ('<div class="card" id="cInfo"><div class="hd">요청 정보</div><table class="kv" id="tblInfo">'
            f'<tr><th>접수번호</th><td style="width:36%">{d["no"]}</td><th>처리 방식</th><td>{d["mode"]}</td></tr>'
            f'<tr><th>주문번호</th><td>{d["ord"]}</td><th>접수일시</th><td>{d["at"]}</td></tr>'
            f'<tr><th>주문상품 / 금액</th><td colspan="3"><b>{d["prod"]}</b></td></tr>'
            f'<tr><th>고객 요청 내용</th><td colspan="3"><b>{d["q"]}</b></td></tr></table></div>')
    right = ''
    if d.get('pii'):
        right = ('<span class="ab" id="btnPii" style="min-width:110px;background:#f1f5f9">가림 처리 중</span>' if unmask else '<span class="ab p" id="btnPii" style="min-width:110px">개인정보 보기</span>')
    cmp_html = chg(d['task'], d['chg'], d.get('acct', True))
    if unmask:
        cmp_html = (cmp_html.replace('서울시 강남구 테헤란로 123, ***호', '서울시 강남구 테헤란로 123, 402호').replace('서울시 구로구 디지털로 300, ***호', '서울시 구로구 디지털로 300, 5층 501호')
                    .replace('신한은행 / 박*수 / 110-***-***', '신한은행 / 박지수 / 110-234-567890'))
    hdtitle = '변경 내용' + (' <span class="muted" style="font-weight:400;color:#94a3b8;margin-left:6px;font-size:12px">주문은 아직 변경되지 않았습니다</span>' if d['chg'] == 'pre' else '')
    if d['chg'] == 'nochg' and d['st'] in ('rej', 'fail'):
        hdtitle = '변경 내용 <span class="muted" style="font-weight:400;color:#94a3b8;margin-left:6px;font-size:12px">주문에 반영되지 않았습니다</span>'
    if d['chg'] == 'nochg' and d['st'] == 'man':
        hdtitle = '변경 내용 <span class="muted" style="font-weight:400;color:#94a3b8;margin-left:6px;font-size:12px">주문 상세에서 직접 처리해 주세요</span>'
    if d['chg'] == 'nochg' and d['st'] == 'done':
        hdtitle = '변경 내용 <span class="muted" style="font-weight:400;color:#94a3b8;margin-left:6px;font-size:12px">판매자가 직접 처리한 요청입니다</span>'
    cmp = f'<div class="card" id="cChg"><div class="hd"><span id="chgT">{hdtitle}</span><span class="r">{right}</span></div>{cmp_html}</div>'
    if ship_banner:
        pass
    ev = (f'<div class="card" id="cProof"><div class="hd">인증 및 동의 내역</div><table class="kv" id="tblProof">'
          f'<tr><th>문자 인증</th><td style="width:36%">{d["otp"]} (주문자 번호 일치)</td><th>고객 동의</th><td>v3.0 · {d["cons"]}</td></tr>'
          f'<tr><th>판매자 약관 · 설정</th><td colspan="3">약관 v3.0 / {d["ver"]}</td></tr></table></div>')
    hist = f'<div class="card" id="cTl"><div class="hd">처리 이력 <span class="r" style="color:#94a3b8;font-size:12px">총 {len(d["tl"])}건 · 수정 · 삭제 불가</span></div>{tl(d["tl"])}</div>'
    if d['st'] == 'wait':
        rb = '<span class="bt dg" id="btnRej">반려</span><span class="bt p" id="btnApr">승인</span>'
    elif d['st'] == 'man':
        rb = '<span class="bt dg" id="btnUnable">처리 불가</span><span class="bt o" id="btnDone">처리 완료</span>'
    else:
        rb = ''
    foot = f'<div class="foot"><div class="l"><span class="bt" id="btnBack" style="margin-left:0">← 목록으로</span></div><div class="r">{rb}</div></div>'
    main.append(H(f'<div class="fr">{rbox}{info}{cmp}{ev}{hist}{foot}</div>'))
    return finish(s)

for k in DET:
    STATES[f'b-det-{k}'] = (lambda k=k: detail(k))
STATES['b-det-wait-info-open'] = lambda: detail('wait-info', unmask=True)
STATES['b-det-from-hist'] = lambda: detail('wait-info', lnb=3, back='처리 이력')

if __name__ == '__main__':
    for f in OUT.glob('b-*.html'):
        f.unlink()
    for name, fn in STATES.items():
        (OUT / f'{name}.html').write_text(fn(), encoding='utf-8')
    print(len(STATES), 'states')
