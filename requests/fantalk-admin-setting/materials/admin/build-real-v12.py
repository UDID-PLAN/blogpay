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
.fb{display:inline-block;min-width:66px;text-align:center;padding:3px 8px;border-radius:3px;font-size:12px;font-weight:700;color:#fff}
.fb.wait{background:#ef4444}.fb.man{background:#f59e0b}.fb.done{background:#16a34a}.fb.rej{background:#64748b}.fb.fail{background:#334155}
.tag{display:inline-block;padding:1px 7px;border-radius:3px;font-size:11.5px;margin:1px 2px 1px 0}
.tag.y{background:#fef3c7;color:#92400e;border:1px solid #fcd34d}.tag.g{background:#eef2f7;color:#475569;border:1px solid #d5dbe3}.tag.v{background:#7c3aed;color:#fff}.tag.c{background:#e0edff;color:#1d4ed8;border:1px solid #b9d3ff}
.fr .ab{display:inline-block;min-width:74px;height:28px;line-height:26px;border-radius:3px;text-align:center;font-size:12px;font-weight:700;border:1px solid #cbd5e1;background:#fff;color:#334155;margin:1px 0}
.fr .ab.p{background:#2563eb;border-color:#2563eb;color:#fff}.fr .ab.o{background:#f59e0b;border-color:#f59e0b;color:#fff}.fr .ab.r{color:#dc2626;border-color:#f3a5a5}
.fr .dot{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:4px;background:#16a34a}.fr .dot.w{background:#fff;border:1px solid #94a3b8}
.fr .empty{padding:60px 0;text-align:center;color:#64748b;font-size:14px;background:#fff;border:1px solid #dfe4ea;border-top:0}
.fr .pg{text-align:center;margin:16px 0 4px;color:#475569}.fr .pg span{display:inline-block;min-width:28px;height:28px;line-height:26px;border:1px solid #d5dbe3;border-radius:3px;margin:0 2px;background:#fff}.fr .pg span.on{background:#2563eb;border-color:#2563eb;color:#fff;font-weight:700}
.fr .note{background:#fffbea;border:1px solid #fde68a;border-radius:4px;padding:9px 14px;margin-bottom:14px;color:#78350f}
.fr .thumb{display:block;width:60px;height:60px;margin:0 0 4px;background:#e2e8f0}
.fr .op_list strong{display:block;font-weight:700;color:#334155}.fr .op_list p{margin:0 0 2px}
.fr em.opt{display:inline-block;padding:2px 3px 1px;border:1px solid #64748b;background:#fff;color:#64748b;font-size:11px;font-weight:700;font-style:normal;margin-right:2px}
.fr .gray{display:block;color:#64748b;font-size:11px}.fr table.ol td.pc{text-align:left}
.fr .table-wrap{margin:0 0 20px}
.fr table.nest{width:100%;border-collapse:collapse;background:#fff}
.fr table.nest th{background:#f8fafc;color:#334155;font-size:12px;font-weight:600;padding:8px 12px;border:1px solid #e2e8f0;text-align:center;vertical-align:middle}
.fr table.nest td{color:#475569;font-size:12px;padding:8px 12px;border:1px solid #e2e8f0;vertical-align:middle;text-align:center}
.fr table.nest td.l{text-align:left}.fr table.nest.ky th{width:120px}.fr .thumb.sm{width:50px;height:50px;margin:0 auto}
.fr #stVal .tag{margin-left:10px}
.fr table.tbw{width:100%;background:#fff;border-collapse:collapse;border-radius:8px;overflow:hidden;box-shadow:0 1px 2px rgba(0,0,0,.05)}
.fr table.tbw td.sec{padding:12px 16px;border:1px solid #e2e8f0;font-size:14px;font-weight:700;color:#334155}.fr table.tbw td.sec .sr{float:right;font-weight:400}
.fr table.tbw th{background:#f8fafc;color:#334155;font-size:13px;font-weight:600;padding:12px 16px;border:1px solid #e2e8f0;text-align:center;vertical-align:middle}
.fr table.tbw td{color:#475569;font-size:13px;padding:12px 16px;border:1px solid #e2e8f0;vertical-align:middle}.fr table.tbw td.c{text-align:center}
.fr .foot{text-align:center;margin:0 0 30px}.fr .foot .btn{min-width:64px;height:40px;line-height:26px}
.mdl .modal-body{padding:22px 28px 8px}
.mdl .sec-tit{margin:0 0 10px;font-size:15px;font-weight:700;color:#334155}.mdl .sec-tit:before{content:"✔";margin-right:8px;font-size:13px;color:#ef4444}
.mdl table.kvm{width:100%;margin:0 0 22px;border-collapse:collapse}
.mdl table.kvm th{width:120px;padding:12px 16px;border:1px solid #e2e8f0;background:#f8fafc;color:#334155;font-size:13px;font-weight:600;text-align:center;vertical-align:middle}
.mdl table.kvm td{padding:12px 16px;border:1px solid #e2e8f0;color:#475569;font-size:13px;vertical-align:middle}
.mdl table.kvm tr.hr th{width:auto}.mdl .rq{color:#ef4444;font-style:normal}
.mdl .mbox{height:38px;line-height:36px;padding:0 12px;border:1px solid #cbd5e1;border-radius:6px;background:#fff;color:#334155}.mdl .mbox i{float:right;font-style:normal;color:#64748b}
.mdl .mbox.h{height:88px;line-height:1.6;padding-top:8px;color:#94a3b8}.mdl .mq{margin:0 0 16px;font-size:14px;color:#334155}
.mdl .modal-dialog{margin-top:70px}
</style>"""

# ───────── 샘플 데이터 (가상 · 실제 고객 정보 없음) ─────────
LIMIT = '50,000원'
# status: wait 승인 대기 / man 직접 처리 필요 / done 처리 완료 / rej 반려 / fail 처리 불가
ROWS = [
  dict(k='r1', no='FT-20261214-005', at='2026-12-14 14:20', ord='20261214-00841', prod='캐시미어 블렌드 니트 외 1건', code='GD-10231', type='주문 정보 변경', mode='승인후 처리',
       summ='배송지 변경 · 서울 강남구 → 서울 구로구', q='"집이 아니라 회사로 받고 싶어요. 배송지랑 메모 바꿔주세요."', st='wait', who=''),
  dict(k='r2', no='FT-20261214-004', at='2026-12-14 13:52', ord='20261214-00799', prod='울 더블 롱코트', code='GD-10388', type='주문 전체취소 접수', mode='자동 처리', over=True,
       summ='전체 취소 189,000원 (자동 처리 한도 50,000원 초과)', q='"사이즈를 잘못 주문해서 전체 취소 부탁드려요."', st='wait', who=''),
  dict(k='r3', no='FT-20261214-003', at='2026-12-14 12:07', ord='20261214-00612', prod='코튼 셔츠 외 2건 (부분 1건)', code='GD-10074', type='주문 부분취소 접수', mode='요청 접수만',
       summ='부분 취소 접수 · 1건 (32,000원)', q='"같이 시킨 양말 1개만 빼고 보내주세요."', st='man', who=''),
  dict(k='r4', no='FT-20261214-002', at='2026-12-14 10:12', ord='20261213-09122', prod='레더 미니 크로스백', code='GD-10412', type='주문 전체취소 접수', mode='승인후 처리',
       summ='전체 취소 65,000원', q='"취소하고 싶어요."', st='wait', who=''),
  dict(k='r5', no='FT-20261214-001', at='2026-12-14 09:41', ord='20261213-08810', prod='린넨 와이드 팬츠', code='GD-10156', type='환불 계좌 입력', mode='자동 처리',
       summ='환불 계좌 입력 (신한은행 / 박*수)', q='"무통장 환불 계좌 등록해주세요."', st='done', who='AI 자동'),
  dict(k='r6', no='FT-20261213-009', at='2026-12-13 18:11', ord='20261212-04120', prod='데님 자켓', code='GD-10097', type='현금영수증 발급', mode='자동 처리',
       summ='현금영수증 소득공제 신청 (48,000원)', q='"현금영수증 휴대폰 번호로 발급해주세요."', st='done', who='AI 자동'),
  dict(k='r7', no='FT-20261213-008', at='2026-12-13 15:04', ord='20261211-02215', prod='이니셜 각인 실버 반지', code='GD-10520', type='교환/반품 접수', mode='승인후 처리',
       summ='반품 접수', q='"단순 변심으로 반품하고 싶어요."', st='rej', who='sam***'),
  dict(k='r8', no='FT-20261213-007', at='2026-12-13 11:30', ord='20261212-03317', prod='플리츠 롱스커트', code='GD-10261', type='주문 전체취소 접수', mode='승인후 처리',
       summ='전체 취소 54,000원', q='"색상이 마음에 안 들어서 취소할게요."', st='done', who='sam***'),
  dict(k='r9', no='FT-20261213-006', at='2026-12-13 10:02', ord='20261212-03001', prod='모직 머플러 외 1건 (부분 1건)', code='GD-10333', type='주문 부분취소 접수', mode='요청 접수만',
       summ='부분 취소 접수 · 1건 (18,000원)', q='"머플러는 빼고 장갑만 받고 싶어요."', st='done', who='sam***'),
  dict(k='r10', no='FT-20261212-004', at='2026-12-12 17:45', ord='20261212-02988', prod='스웨이드 로퍼', code='GD-10479', type='주문 전체취소 접수', mode='승인후 처리',
       summ='전체 취소 79,000원', q='"주문 취소해 주세요."', st='fail', who='시스템'),
  dict(k='r11', no='FT-20261212-003', at='2026-12-12 15:20', ord='20261212-02731', prod='주문제작 캔버스 액자', code='GD-10688', type='주문 부분취소 접수', mode='요청 접수만',
       summ='부분 취소 접수 · 1건 (45,000원)', q='"액자 1개만 취소해 주세요."', st='fail', who='sam***'),
]
OPT = {'r1': '컬러 : 아이보리 / 사이즈 : M', 'r2': '컬러 : 차콜 / 사이즈 : L', 'r3': '컬러 : 화이트 / 사이즈 : M', 'r4': '컬러 : 블랙', 'r5': '컬러 : 네이비 / 사이즈 : M', 'r6': '컬러 : 인디고 / 사이즈 : L',
       'r7': '각인 문구 : H&K', 'r8': '컬러 : 베이지 / 사이즈 : F', 'r9': '컬러 : 그레이', 'r10': '컬러 : 브라운 / 사이즈 : 250', 'r11': '사이즈 : A3'}
for _r in ROWS:
    _r['opt'] = OPT[_r['k']]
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
def prod_cell(name, opt, code):
    return f'<span class="thumb"></span><div class="op_list"><strong>{name}</strong><p>{"<em class=\"opt\">옵션</em> " + opt}</p></div><span class="gray">{code}</span>'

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
            f'<td class="pc">{prod_cell(r["prod"], r["opt"], r["code"])}</td>'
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
           '<span class="inp sel" style="width:120px">전체 상태</span><span class="inp ph" style="width:300px">주문번호, 접수번호, 상품명</span></td></tr></table>')
    tools = (f'<div class="total" id="total">총 <b>{len(rows)}</b>건</div>'
             '<div class="tableheadbt clearfix table-action" id="tbAct"><div class="r"><a class="btn btn-default btn-sm" id="btnExcel">엑셀 다운로드</a> <span class="inp sel" id="selSort" style="width:120px;margin:0 0 0 4px">접수일시순</span>'
             '<span class="inp sel" style="width:100px;margin:0 0 0 4px">50개씩</span></div></div>')
    head = ('<table class="ol" id="tblList"><colgroup><col width="5%"><col width="12%"><col width="11%"><col width="19%"><col width="12%"><col width="10%"><col width="11%"><col width="9%"><col width="11%"></colgroup>'
            '<thead><tr><th>번호</th><th>접수번호<br>접수일시</th><th>주문번호</th><th>상품정보<br>상품코드</th><th>요청유형</th><th>처리방식</th><th>요청상태</th><th>처리자</th><th>관리</th></tr></thead><tbody>')
    show = sorted(rows, key=lambda r: r['at'], reverse=True)
    body = ''.join(list_row(r, len(show) - i) for i, r in enumerate(show))
    main.append(H(f'<div class="fr">{sumbar}{sch}{tools}{head}{body}</tbody></table><div class="pg"><span class="on">1</span></div></div>'))
    return finish(s, modal_html + alert_html)

# 요청 유형별 변경 내용 (3차 API 명세서 v3.9 요청 항목) — 승인 모달 · 요청 상세에서 같이 쓴다
def chg_rows(task, acct=True):
    T = {
      '주문 정보 변경': [('수령인 주소', '서울시 강남구 테헤란로 123, ***호', '서울시 구로구 디지털로 300, ***호'), ('배송 요청사항', '문 앞에 놓아주세요', '1층 안내데스크에 맡겨주세요')],
      '주문 전체취소 접수': [('주문 상태', '결제완료', '전체 취소')] + ([('환불 계좌', '-', '신한은행 / 박*수 / 110-***-***')] if acct else []),
      '주문 부분취소 접수': [('주문 상태', '결제완료', '부분 취소 접수'), ('취소 사유', '-', '같이 시킨 양말 1개만 빼고 보내주세요.')],
      '주문 부분취소 접수철회': [('주문 상태', '부분 취소 접수', '접수 철회 (정상 주문)')],
      '교환/반품 접수': [('교환·반품 구분', '-', '반품'), ('신청 사유', '-', '단순 변심')],
      '환불 계좌 입력': [('환불 계좌', '미등록', '신한은행 / 박*수 / 110-***-***'), ('변경 사유', '-', '무통장 환불 계좌 등록')],
      '현금영수증 발급': [('현금영수증', '미발급', '발급 신청'), ('발급 구분', '-', '개인 (소득공제)'), ('신분확인번호', '-', '010-****-5678')],
      '현금영수증 취소': [('현금영수증', '발급됨', '취소')],
      '정기결제 구독 취소': [('정기결제 구독', '이용 중', '구독 취소')],
    }
    return T[task]

def m_info(r):
    return (f'<div class="sec-tit">요청 정보</div><table class="kvm"><tr><th>접수번호</th><td>{r["no"]}</td></tr>'
            f'<tr><th>요청유형</th><td>{r["type"]}</td></tr><tr><th>주문번호</th><td>{r["ord"]}</td></tr></table>')

def m_reason(ph, opt):
    return (f'<div class="sec-tit">정보 입력</div><table class="kvm"><tr><th>사유 선택</th><td><div class="mbox" id="mSel">{opt}<i>▾</i></div></td></tr>'
            f'<tr><th>상세 안내 <em class="rq">*</em></th><td><div class="mbox h" id="mTxt">{ph}</div></td></tr></table>')

def m_approve(r):
    rows = ''.join(f'<tr><th>{a}</th><td>{b}</td><td>{c}</td></tr>' for a, b, c in chg_rows(r['type']))
    body = (m_info(r) + '<div class="sec-tit">변경 내용</div><table class="kvm"><tr class="hr"><th>항목</th><th>변경 전</th><th>변경 요청 내용</th></tr>' + rows + '</table>')
    return modal('mApprove', '요청 승인', body, '<button type="button" class="btn btn-default" id="mNo">취소</button> <button type="button" class="btn btn-primary" id="mYes">승인</button>', True)

def m_reject(r):
    body = m_info(r) + m_reason('예) 택배사 집화가 완료되어 취소가 어렵습니다. 수령 후 반품으로 접수해 주세요.', '이미 출고(송장 등록)됨')
    return modal('mReject', '요청 반려', body, '<button type="button" class="btn btn-default" id="mNo">취소</button> <button type="button" class="btn btn-danger" id="mYes">반려</button>')

def m_done(r):
    body = m_info(r) + '<p class="mq" id="mMsg">블로그페이에서 해당 요청을 직접 처리하셨습니까?</p>'
    return modal('mDone', '처리 완료', body, '<button type="button" class="btn btn-default" id="mNo">취소</button> <button type="button" class="btn btn-primary" id="mYes">확인</button>')

def m_unable(r):
    body = m_info(r) + m_reason('예) 주문 제작 상품이라 취소가 어렵습니다.', '취소·반품 불가 상품')
    return modal('mUnable', '처리 불가', body, '<button type="button" class="btn btn-default" id="mNo">취소</button> <button type="button" class="btn btn-danger" id="mYes">처리 불가</button>')

STATES = {}
R = lambda k: next(r for r in ROWS if r['k'] == k)
STATES['b-req-list'] = lambda: request_list(ROWS)
STATES['b-req-approve'] = lambda: request_list(ROWS, modal_html=m_approve(R('r1')))
STATES['b-req-reject'] = lambda: request_list(ROWS, modal_html=m_reject(R('r1')))
STATES['b-req-done'] = lambda: request_list(ROWS, modal_html=m_done(R('r3')))
STATES['b-req-unable'] = lambda: request_list(ROWS, modal_html=m_unable(R('r3')))
STATES['b-req-blocked-alert'] = lambda: request_list(ROWS, alert_html=alert('이미 송장이 등록된 주문은 취소할 수 없습니다.<br>해당 요청은 처리 불가로 변경되며 고객에게 처리 결과가 안내됩니다.'))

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
# 실제 관리자 '주문 정보' 화면(h2 page-header + 흰 카드형 표 + 변경기록 표 + 하단 목록 버튼)을 따른다.
PINFO = {
 '캐시미어': [('캐시미어 블렌드 니트', '컬러 : 아이보리 / 사이즈 : M', 'GD-10231', '54,000원'), ('울 머플러', '컬러 : 그레이', 'GD-10232', '20,000원')],
 '울 더블': [('울 더블 롱코트', '컬러 : 차콜 / 사이즈 : L', 'GD-10388', '189,000원')],
 '코튼': [('코튼 셔츠', '컬러 : 화이트 / 사이즈 : M', 'GD-10074', '18,000원'), ('면 양말', '컬러 : 그레이', 'GD-10075', '8,000원'), ('면 양말', '컬러 : 블랙', 'GD-10076', '6,000원')],
 '레더': [('레더 미니 크로스백', '컬러 : 블랙', 'GD-10412', '65,000원')],
 '이니셜': [('이니셜 각인 실버 반지', '각인 문구 : H&K', 'GD-10520', '39,000원')],
 '데님': [('데님 자켓', '컬러 : 인디고 / 사이즈 : L', 'GD-10097', '48,000원')],
 '린넨': [('린넨 와이드 팬츠', '컬러 : 네이비 / 사이즈 : M', 'GD-10156', '59,000원')],
 '프리미엄': [('프리미엄 구독 박스', '옵션 : 월 정기구독', 'GD-10905', '29,000원')],
}

def D(task, no, ord_, prod, mode, st, chg, at, otp, tl, **kw):
    return dict(task=task, no=no, ord=ord_, prod=prod, mode=mode, st=st, chg=chg, at=at, otp=otp, tl=tl, **kw)

Q = '"집이 아니라 회사로 받고 싶어요. 배송지랑 메모 바꿔주세요."'
T0 = '2026-12-14 14:20:11'
DET = {
  'wait-info': D('주문 정보 변경', 'FT-20261214-005', '20261214-00841', '캐시미어 블렌드 니트 외 1건 (74,000원)', '승인후 처리', 'wait', 'pre', T0, '2026-12-14 14:18:19',
        [(T0, '팬톡 AI', '요청 접수 : 본인인증 후 주문 정보 변경 요청이 접수됨'), (T0, '시스템', '승인 대기 등록 : 설정(승인후 처리)에 따라 승인 대기로 등록됨')], q=Q, pii=True),
  'wait-over': D('주문 전체취소 접수', 'FT-20261214-004', '20261214-00799', '울 더블 롱코트 (차콜/L) (189,000원)', '자동 처리', 'wait', 'pre', '2026-12-14 13:52:30', '2026-12-14 13:50:41',
        [('2026-12-14 13:52:30', '팬톡 AI', '요청 접수 : 주문 전체취소 접수 요청이 접수됨'), ('2026-12-14 13:52:30', '시스템', '승인 대기 등록 : 요청 금액 189,000원이 자동 처리 한도 50,000원을 넘어 승인 대기로 전환됨')],
        q='"사이즈를 잘못 주문해서 전체 취소 부탁드려요."', over=True, acct=False),
  'man-part': D('주문 부분취소 접수', 'FT-20261214-003', '20261214-00612', '코튼 셔츠 외 2건 (부분 1건) (32,000원)', '요청 접수만', 'man', 'nochg', '2026-12-14 12:07:45', '2026-12-14 12:05:27',
        [('2026-12-14 12:07:45', '팬톡 AI', '요청 접수 : 주문 부분취소 접수 요청이 접수됨'), ('2026-12-14 12:07:45', '시스템', '직접 처리 대기 : 설정(요청 접수만)에 따라 판매자가 직접 처리하도록 대기함')],
        q='"같이 시킨 양말 1개만 빼고 보내주세요."'),
  'done-info': D('주문 정보 변경', 'FT-20261214-005', '20261214-00841', '캐시미어 블렌드 니트 외 1건 (74,000원)', '승인후 처리', 'done', 'post', T0, '2026-12-14 14:18:19',
        [(T0, '팬톡 AI', '요청 접수 : 본인인증 후 주문 정보 변경 요청이 접수됨'), (T0, '시스템', '승인 대기 등록 : 설정(승인후 처리)에 따라 승인 대기로 등록됨'),
         ('2026-12-14 14:31:07', 'sam***', '승인 : 요청을 승인하고 주문 정보를 변경함'), ('2026-12-14 14:31:08', '시스템', '결과 전송 : 처리 결과를 팬톡에 전송함 (전송 완료)')], q=Q, pii=True),
  'rej-info': D('주문 정보 변경', 'FT-20261214-005', '20261214-00841', '캐시미어 블렌드 니트 외 1건 (74,000원)', '승인후 처리', 'rej', 'nochg', T0, '2026-12-14 14:18:19',
        [(T0, '팬톡 AI', '요청 접수 : 본인인증 후 주문 정보 변경 요청이 접수됨'), (T0, '시스템', '승인 대기 등록 : 설정(승인후 처리)에 따라 승인 대기로 등록됨'),
         ('2026-12-14 14:35:40', 'sam***', '반려 : 변경 주소 오류로 반려함. 주문은 변경되지 않음'), ('2026-12-14 14:35:41', '시스템', '결과 전송 : 반려 사유를 팬톡에 전송함 (전송 완료)')],
        q=Q, pii=True, rsn='변경하려는 주소가 정확하지 않아 반려되었습니다. 주소를 확인해 다시 요청해 주세요.'),
  'fail-ship': D('주문 전체취소 접수', 'FT-20261214-002', '20261213-09122', '레더 미니 크로스백 (블랙) (65,000원)', '승인후 처리', 'fail', 'nochg', '2026-12-14 10:12:05', '2026-12-14 10:11:18',
        [('2026-12-14 10:12:05', '팬톡 AI', '요청 접수 : 접수 당시 배송준비중 상태로 정상 접수됨'), ('2026-12-14 10:12:05', '시스템', '승인 대기 등록 : 설정(승인후 처리)에 따라 승인 대기로 등록됨'),
         ('2026-12-14 15:02:11', '시스템', '처리 불가 : 승인 직전 주문 상태 확인에서 이미 송장이 등록되어 취소하지 않음'), ('2026-12-14 15:02:11', '시스템', '결과 전송 : 처리 불가 안내를 팬톡에 전송함 (전송 완료)')],
        q='"취소하고 싶어요."', acct=False, rsn='승인 직전에 송장이 등록되어 취소할 수 없습니다. 주문자에게 출고 완료로 안내되었습니다.'),
}
# 요청 유형별 승인 대기 상세 — 변경 내용만 달라진다
for key, task, pr, qq in [('wait-cancel', '주문 전체취소 접수', '레더 미니 크로스백 (블랙) (65,000원)', '"취소하고 싶어요."'), ('wait-part', '주문 부분취소 접수', '코튼 셔츠 외 2건 (부분 1건) (32,000원)', '"같이 시킨 양말 1개만 빼고 보내주세요."'),
                          ('wait-withdraw', '주문 부분취소 접수철회', '코튼 셔츠 외 2건 (부분 1건) (32,000원)', '"부분 취소 접수한 것을 철회할게요."'), ('wait-exch', '교환/반품 접수', '이니셜 각인 실버 반지 (주문제작) (39,000원)', '"단순 변심으로 반품하고 싶어요."'),
                          ('wait-acct', '환불 계좌 입력', '린넨 와이드 팬츠 (네이비) (59,000원)', '"무통장 환불 계좌 등록해주세요."'), ('wait-rcpt', '현금영수증 발급', '데님 자켓 (인디고) (48,000원)', '"현금영수증 휴대폰 번호로 발급해주세요."'),
                          ('wait-rcptc', '현금영수증 취소', '데님 자켓 (인디고) (48,000원)', '"발급받은 현금영수증을 취소해주세요."'), ('wait-sub', '정기결제 구독 취소', '프리미엄 구독 박스 (월 29,000원)', '"구독을 해지하고 싶어요."')]:
    DET[key] = D(task, 'FT-20261214-0' + str(10 + len(DET)), '20261213-0' + str(5000 + len(DET) * 7), pr, '승인후 처리', 'wait', 'pre', '2026-12-14 15:10:00', '2026-12-14 15:08:40',
                 [('2026-12-14 15:10:00', '팬톡 AI', f'요청 접수 : {task} 요청이 접수됨'), ('2026-12-14 15:10:00', '시스템', '승인 대기 등록 : 설정(승인후 처리)에 따라 승인 대기로 등록됨')], q=qq, pii=('rcpt' in key), acct=False)

def det_btns(d):
    if d['st'] == 'wait':
        return '<a class="btn btn-secondary btn-sm" id="btnRej" style="float:none">반려</a> <a class="btn btn-primary btn-sm" id="btnApr" style="float:none">승인</a>'
    if d['st'] == 'man':
        return '<a class="btn btn-secondary btn-sm" id="btnUnable" style="float:none">처리 불가</a> <a class="btn btn-primary btn-sm" id="btnDone" style="float:none">처리 완료</a>'
    return ''

def detail(key, unmask=False):
    d = DET[key]
    lab, cls = ST[d['st']]
    s, main = base(2, '요청 상세', det_btns(d), 4)
    m = re.search(r'\(([^()]*원)\)$', d['prod'])
    amt = m.group(1).replace('월 ', ''); raw = d['prod'][:m.start()].strip()
    items = next(v for k, v in PINFO.items() if raw.startswith(k))
    ship = key == 'fail-ship'
    prow = ''.join(
        f'<tr><td><span class="thumb sm"></span></td><td class="l"><div class="op_list"><strong>{n}</strong><p><em class="opt">옵션</em> {o}</p></div><span class="gray">{c}</span></td>'
        f'<td>1</td><td>{pr}</td><td>{pr}</td><td>{"배송중" if ship else "결제완료"}</td><td>{"샘플택배 1234567890" if ship else "-"}</td></tr>' for n, o, c, pr in items)
    ptab = ('<table class="nest"><tr><th>이미지</th><th>상품명</th><th>수량</th><th>가격</th><th>주문금액</th><th>주문상태</th><th>배송정보</th></tr>' + prow + '</table>')
    otab = f'<table class="nest ky"><tr><th>주문번호</th><td class="l">{d["ord"]}</td></tr><tr><th>주문금액</th><td class="l">{amt}</td></tr></table>'
    stv = f'<span class="fb {cls}">{lab}</span>' + ('<span class="tag y">자동 처리 한도 초과</span>' if d.get('over') else '')
    rsn = ''
    if d.get('rsn'):
        rsn = f'<tr><th>{"반려 사유" if d["st"] == "rej" else "처리 불가 사유"}</th><td colspan="3" id="rsn">{d["rsn"]}</td></tr>'
    info = ('<div class="table-wrap"><table class="tbw" id="cInfo"><colgroup><col width="14%"><col width="36%"><col width="14%"><col width="36%"></colgroup><tr><td class="sec" colspan="4">요청 정보</td></tr>'
            f'<tr><th>접수번호</th><td colspan="3">{d["no"]}</td></tr>'
            f'<tr><th>요청유형</th><td>{d["task"]}</td><th>요청상태</th><td id="stVal">{stv}</td></tr>'
            f'<tr><th>주문정보</th><td colspan="3">{otab}</td></tr>'
            f'<tr><th>상품정보</th><td colspan="3">{ptab}</td></tr>'
            f'<tr><th>처리방식</th><td colspan="3">{d["mode"]}</td></tr>'
            f'<tr><th>본인인증일시</th><td colspan="3">{d["otp"]}</td></tr>'
            f'<tr><th>접수일시</th><td colspan="3">{d["at"]}</td></tr>'
            f'<tr><th>주문자 요청 내용</th><td colspan="3">{d["q"].strip(chr(34))}</td></tr>{rsn}</table></div>')
    pii = ''
    if d.get('pii'):
        pii = '<a class="btn btn-default btn-sm" id="btnPii" style="float:none">' + ('가림 처리 중' if unmask else '개인정보 보기') + '</a>'
    hdc = {'pre': '변경 요청 내용', 'post': '변경 후', 'nochg': '요청 내용'}[d['chg']]
    rows = chg_rows(d['task'], d.get('acct', True))
    if unmask:
        rows = [(a, b.replace('***호', '402호'), c.replace('서울시 구로구 디지털로 300, ***호', '서울시 구로구 디지털로 300, 5층 501호').replace('신한은행 / 박*수 / 110-***-***', '신한은행 / 박지수 / 110-234-567890').replace('010-****-5678', '010-1234-5678')) for a, b, c in rows]
    chg = ('<div class="table-wrap"><table class="tbw" id="cChg"><colgroup><col width="14%"><col width="43%"><col width="43%"></colgroup>'
           f'<tr><td class="sec" colspan="3">변경 내용<span class="sr">{pii}</span></td></tr><tr><th>항목</th><th>변경 전</th><th>{hdc}</th></tr>'
           + ''.join(f'<tr><th>{a}</th><td>{b}</td><td>{c}</td></tr>' for a, b, c in rows) + '</table></div>')
    tl = list(d['tl'])
    if unmask:
        tl.append(('2026-12-14 15:02:30', 'sam***', '개인정보 열람 : 변경 내용의 상세주소를 열람함'))
    hist = ('<div class="table-wrap"><table class="tbw" id="cTl"><colgroup><col width="14%"><col width="22%"><col width="64%"></colgroup>'
            '<tr><td class="sec" colspan="3">처리 이력</td></tr><tr><th>처리자</th><th>처리일시</th><th>처리내용</th></tr>'
            + ''.join(f'<tr><td class="c">{w}</td><td class="c">{t}</td><td>{c}</td></tr>' for t, w, c in tl) + '</table></div>')
    foot = '<div class="foot"><a class="btn btn-default" id="btnBack">목록</a></div>'
    main.append(H(f'<div class="fr">{info}{chg}{hist}{foot}</div>'))
    return finish(s)

for k in DET:
    STATES[f'b-det-{k}'] = (lambda k=k: detail(k))
STATES['b-det-wait-info-open'] = lambda: detail('wait-info', unmask=True)

if __name__ == '__main__':
    for f in OUT.glob('b-*.html'):
        f.unlink()
    for name, fn in STATES.items():
        (OUT / f'{name}.html').write_text(fn(), encoding='utf-8')
    print(len(STATES), 'states')
