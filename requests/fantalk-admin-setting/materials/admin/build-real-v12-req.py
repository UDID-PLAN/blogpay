#!/usr/bin/env python3
"""v1.2 (v1.1.1 기반) : 블로그페이 관리자 '팬톡 AI > 요청 관리 · 처리 이력 · 내역 상세' 화면 상태 가공.
베이스는 v1.1 과 같은 실제 관리자 저장본이다. UI 배치는 실제 관리자 '전체주문관리'(건수 요약 → 기간·검색 조건표 → 총 N건 → 목록표)를 따른다.
출력: real/d-*.html  (v1.1 · v1.1.1 의 a-* · b-* 산출물은 건드리지 않는다)
"""
import re, pathlib, copy, os
V15 = os.environ.get('FT_V15') == '1'  # v1.5 : 처리 내역 → AI 업무 목록(접수 리스트 · 처리 이력 탭)
V14 = os.environ.get('FT_V14') == '1'  # v1.4 빌드에서만 켬 (v1.3 산출물 재생성 시 기존 모양 유지)
from bs4 import BeautifulSoup

V17 = os.environ.get('FT_V17') == '1'  # v1.7 : GNB [AI 관리] 통합 대메뉴 · LNB 팬톡 AI / 게시판 AI 상담 묶음
V17_CSS = '<style id="v17menu">.sidebar .lnb_grp{padding:14px 14px 5px;font-size:12px;font-weight:600;color:#7b8794;background:#fff}.sidebar .lnb_grp+ul.nav-sidebar{margin-top:0}</style>'
def v17_lnb(active):
    """active: 1=연동 설정, 2=AI 업무 목록, 0=없음"""
    a = lambda i: ' class="active"' if i == active else ''
    return ('<h4 class="lnb_title">AI 관리</h4>'
            '<div class="lnb_grp">팬톡 AI</div>'
            f'<ul class="nav nav-sidebar" id="lnb"><li{a(1)} id="lnb1"><a href="javascript:;">연동 설정</a></li><li{a(2)} id="lnb2"><a href="javascript:;">AI 업무 목록</a></li></ul>'
            '<div class="lnb_grp">게시판 AI 상담</div>'
            '<ul class="nav nav-sidebar" id="lnb_b"><li><a href="javascript:;">기본 · 상담 설정</a></li><li><a href="javascript:;">연동 · 인증 관리</a></li><li><a href="javascript:;">답변 이력 · 확인 필요</a></li></ul>')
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
.fb.wait0{background:#94a3b8}.fb.view{background:#2563eb}.fb.wait{background:#ef4444}.fb.man{background:#f59e0b}.fb.done{background:#16a34a}.fb.rej{background:#64748b}.fb.fail{background:#334155}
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
.fr table.nest td.l{text-align:left}.fr table.nest.ky th{width:120px}.fr table.nest.ky td{text-align:left}.fr .thumb.sm{width:50px;height:50px;margin:0 auto}
.fr #stVal .tag{margin-left:10px}
.fr table.tbw{width:100%;background:#fff;border-collapse:collapse;border-radius:8px;overflow:hidden;box-shadow:0 1px 2px rgba(0,0,0,.05)}
.fr table.tbw td.sec{padding:12px 16px;border:1px solid #e2e8f0;font-size:14px;font-weight:700;color:#334155}.fr table.tbw td.sec .sr{float:right;font-weight:400}
.fr table.tbw th{background:#f8fafc;color:#334155;font-size:13px;font-weight:600;padding:12px 16px;border:1px solid #e2e8f0;text-align:center;vertical-align:middle}
.fr table.tbw td{color:#475569;font-size:13px;padding:12px 16px;border:1px solid #e2e8f0;vertical-align:middle}.fr table.tbw td.c{text-align:center}
.fr .ier{display:inline-block;width:18px;height:18px;line-height:16px;border-radius:50%;border:1px solid #dc2626;color:#dc2626;font-size:12px;font-weight:700;text-align:center;margin-left:5px;vertical-align:middle;background:#fff}
.fr .foot{text-align:center;margin:0 0 30px}.fr .foot .btn{min-width:64px;height:40px;line-height:26px}
.mdl .modal-body{padding:22px 28px 8px}
.mdl .sec-tit{margin:0 0 10px;font-size:15px;font-weight:700;color:#334155}.mdl .sec-tit:before{content:"✔";margin-right:8px;font-size:13px;color:#ef4444}
.mdl table.kvm{width:100%;margin:0 0 22px;border-collapse:collapse}
.mdl table.kvm th{width:120px;padding:12px 16px;border:1px solid #e2e8f0;background:#f8fafc;color:#334155;font-size:13px;font-weight:600;text-align:center;vertical-align:middle}
.mdl table.kvm td{padding:12px 16px;border:1px solid #e2e8f0;color:#475569;font-size:13px;vertical-align:middle}
.mdl table.kvm tr.hr th{width:auto}.mdl .rq{color:#ef4444;font-style:normal}
.mdl .mbox{height:38px;line-height:36px;padding:0 12px;border:1px solid #cbd5e1;border-radius:6px;background:#fff;color:#334155}.mdl .mbox i{float:right;font-style:normal;color:#64748b}
.mdl .mbox.h{height:88px;line-height:1.6;padding-top:8px;color:#94a3b8}.mdl .mq{margin:0 0 16px;font-size:14px;color:#334155}
.mdl .modal-dialog{margin-top:70px;width:640px}
.fr .ftabs{display:flex;margin:0 0 16px}
.fr .ftabs a{display:block;width:170px;height:44px;line-height:42px;text-align:center;border:1px solid #cbd5e1;background:#fff;color:#334155;font-size:14px;font-weight:600}
.fr .ftabs a:first-child{border-radius:6px 0 0 6px}.fr .ftabs a:last-child{border-radius:0 6px 6px 0;border-left:0}
.fr .ftabs a.on{background:#3b82f6;border-color:#3b82f6;color:#fff}
</style>"""

# ───────── 샘플 데이터 (가상 · 실제 고객 정보 없음) ─────────
# 블로그페이 API 호출로 남은 건만 노출 (자동 처리 건 · 접수 전용 API 건). 팬톡에만 접수된 «요청 접수만» 건은 노출하지 않는다.
# 요청상태 3종: recv 접수 완료(접수 전용 API) / done 자동 처리 완료 / fail 처리 불가(실행 실패)
ROWS = [
  dict(k='r1', no='H-20261214-007', at='2026-12-14 14:20', ord='20261214-00841', prod='캐시미어 블렌드 니트 외 1건', code='GD-10231', type='교환/반품 신청', mode='자동 처리',
       summ='교환 신청 접수', st='recv', who='AI 자동', rsn=''),
  dict(k='r2', no='H-20261214-006', at='2026-12-14 13:52', ord='20261214-00799', prod='울 더블 롱코트', code='GD-10388', type='주문 부분취소', mode='자동 처리',
       summ='부분 취소 접수 (32,000원)', st='recv', who='AI 자동', rsn=''),
  dict(k='r3', no='H-20261214-005', at='2026-12-14 12:07', ord='20261214-00612', prod='울 양말 세트', code='GD-10074', type='환불 계좌 입력', mode='자동 처리',
       summ='신한은행 / 박*수', st='done', who='AI 자동', rsn=''),
  dict(k='r4', no='H-20261214-004', at='2026-12-14 10:12', ord='20261213-09122', prod='레더 미니 크로스백', code='GD-10412', type='현금영수증 발급', mode='자동 처리',
       summ='소득공제 신청 (65,000원)', st='done', who='AI 자동', rsn=''),
  dict(k='r5', no='H-20261214-003', at='2026-12-14 09:41', ord='20261213-08810', prod='린넨 와이드 팬츠', code='GD-10156', type='주문 전체취소', mode='자동 처리',
       summ='전체 취소 29,000원', st='done', who='AI 자동', rsn=''),
  dict(k='r6', no='H-20261213-002', at='2026-12-13 18:11', ord='20261212-04120', prod='데님 자켓', code='GD-10097', type='주문 정보 변경', mode='자동 처리',
       summ='배송 요청사항 변경', st='done', who='AI 자동', rsn=''),
  dict(k='r7', no='H-20261212-001', at='2026-12-12 17:45', ord='20261212-02988', prod='스웨이드 로퍼', code='GD-10479', type='주문 전체취소', mode='자동 처리',
       summ='전체 취소 29,000원', st='fail', who='시스템', rsn='실행 실패 (이미 출고)'),
]
OPT = {'r1': '컬러 : 아이보리 / 사이즈 : M', 'r2': '컬러 : 차콜 / 사이즈 : L', 'r3': '컬러 : 그레이', 'r4': '컬러 : 블랙', 'r5': '컬러 : 네이비 / 사이즈 : M', 'r6': '컬러 : 인디고 / 사이즈 : L', 'r7': '컬러 : 브라운 / 사이즈 : 250'}
for _r in ROWS:
    _r['opt'] = OPT[_r['k']]
ST = {'recv': ('성공', 'done'), 'done': ('성공', 'done'), 'fail': ('실행 오류', 'fail')}
def stinfo(st, who=None):
    return ST[st]

def base(lnb, title, right='', badge=3, menu='ai'):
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
    anchor.insert_after(H('<li' + (' class="active"' if menu == 'ai' else '') + ' id="gnbAi"><a href="javascript:;">' + ('AI 관리' if V17 else '팬톡 AI') + '<span class="fai-new">NEW</span></a></li>'))
    if menu == 'order':
        for li in ul.find_all('li', recursive=False):
            if li.a and li.a.get_text(strip=True).startswith('주문관리'):
                li['class'] = (li.get('class') or []) + ['active']
    side = s.select_one('.sidebar .menusub1')
    side.clear()
    if menu == 'order':
        side.append(H('<h4 class="lnb_title">주문관리</h4>'))
        items = ['전체주문관리', '상품별 주문관리', '미입금확인', '무통장 입금내역', '신규주문', '배송준비', '합배송', '배송중', '배송완료', '배송예약', '반품/교환', '취소/환불', '금액별 취소', '옵션별 취소', '엑셀다운로드설정', '현금영수증 발급현황', '메모관리']
        side.append(H('<ul class="nav nav-sidebar" id="lnb">' + ''.join(f'<li{" class=\"active\"" if x == "취소/환불" else ""}><a href="javascript:;">{x}</a></li>' for x in items) + '</ul>'))
    else:
        bd = ''
        act = lambda i: ' class="active"' if i == lnb else ''
        if V17:
            s.head.append(H(V17_CSS))
            side.append(H(v17_lnb(lnb)))
        else:
            side.append(H('<h4 class="lnb_title">팬톡 AI</h4>'))
            side.append(H(f'<ul class="nav nav-sidebar" id="lnb"><li{act(1)} id="lnb1"><a href="javascript:;">연동 설정</a></li>'
                          f'<li{act(2)} id="lnb2"><a href="javascript:;">' + ('AI 업무 목록' if V15 else '처리 내역') + '</a></li></ul>'))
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
    return (f'<div class="modal-backdrop fade in"></div><div class="modal fade in mdl" style="display:block" id="{mid}"><div class="modal-dialog"><div class="modal-content">'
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
    more = ''
    return f'<div class="btn-group-vertical btn-group-sm" id="ab{k}">{d}{more}</div>'

def list_row(r, no):
    lab, cls = stinfo(r['st'], r['who'])
    sub = f'<div class="sub">{r["rsn"]}</div>' if r.get('rsn') else ''
    return (f'<tr id="{r["k"]}"><td>{no}</td>'
            f'<td>{r["no"]}<div class="sub">{r["at"]}</div></td>'
            f'<td><a class="ord">{r["ord"]}</a></td>'
            f'<td class="pc">{prod_cell(r["prod"], r["opt"], r["code"])}</td>'
            f'<td>{r["type"]}</td>'
            f'<td><span class="fb {cls}">{lab}</span>{sub}</td>'
            f'<td>{r["who"] or "-"}</td>'
            f'<td>{btns(r)}</td></tr>')

def request_list(rows, badge=None, modal_html='', alert_html=''):
    cnt = lambda st: sum(1 for r in rows if r['st'] == st)
    s, main = base(2, 'AI 요청 내역', '<a href="javascript:;" class="btn btn-default btn-sm" id="btnHist" style="float:none">처리 내역 바로가기</a>', 0)
    cell = lambda t, n: f'<div class="counts"><span>{t}</span><strong>{n}</strong></div>'
    sumbar = ('<div class="top-summary top-state-wrap" id="sumBar"><div class="top-statebox">' + cell('총 요청건수', len(rows)) + cell('접수 완료', cnt('recv'))
              + cell('자동 처리 완료', cnt('done')) + cell('처리 불가', cnt('fail')) + '</div></div>')
    sch = ('<table class="sch" id="search"><tr id="period"><th>요청 기간</th><td><span class="inp">2026-11-14</span> ~ <span class="inp">2026-12-14</span> '
           '<span class="pbtn">당일</span><span class="pbtn">3일</span><span class="pbtn">일주일</span><span class="pbtn on">1개월</span></td>'
           '<td class="go" rowspan="2"><span class="bgo" id="btnSearch">검색</span></td></tr>'
           '<tr id="cond"><th>검색 조건</th><td><span class="inp sel" style="width:160px">요청 유형 전체</span>'
           '<span class="inp sel" style="width:120px">전체 상태</span><span class="inp ph" style="width:300px">주문번호, 이력번호, 상품명</span></td></tr></table>')
    tools = (f'<div class="total" id="total">총 <b>{len(rows)}</b>건</div>'
             '<div class="tableheadbt clearfix table-action" id="tbAct"><div class="r"><a class="btn btn-default btn-sm" id="btnExcel">엑셀 다운로드</a> <span class="inp sel" id="selSort" style="width:150px;margin:0 0 0 4px">접수일시 최신순</span>'
             '<span class="inp sel" id="selSize" style="width:100px;margin:0 0 0 4px">50개씩</span></div></div>')
    head = ('<table class="ol" id="tblList"><colgroup><col width="5%"><col width="13%"><col width="12%"><col width="22%"><col width="13%"><col width="12%"><col width="10%"><col width="13%"></colgroup>'
            '<thead><tr><th>번호</th><th>이력번호<br>접수일시</th><th>주문번호</th><th>상품정보<br>상품코드</th><th>요청유형</th><th>요청상태</th><th>처리자</th><th>관리</th></tr></thead><tbody>')
    show = sorted(rows, key=lambda r: r['at'], reverse=True)
    body = ''.join(list_row(r, len(show) - i) for i, r in enumerate(show))
    main.append(H(f'<div class="fr">{sumbar}{sch}{tools}{head}{body}</tbody></table><div class="pg"><span class="on">1</span></div></div>'))
    return finish(s, modal_html + alert_html)

# 요청 유형별 변경 내용 (3차 API 명세서 v3.9 요청 항목) — 내역 상세에서 쓴다
def chg_rows(task, acct=True, fail=False):
    ST_ = {'주문 전체취소': ('결제완료', '전체 취소'), '주문 부분취소': ('결제완료', '부분 취소'), '주문 부분취소 철회': ('부분 취소', '결제완료')}
    T = {
      '주문 정보 변경': [('수령인 주소', '서울시 강남구 테헤란로 123, ***호', '서울시 구로구 디지털로 300, ***호'), ('배송 요청사항', '문 앞에 놓아주세요', '1층 안내데스크에 맡겨주세요')],
      '주문 전체취소': ([('환불 계좌', '-', '신한은행 / 박*수 / 110-***-***')] if acct else []),
      '주문 부분취소': [('취소 사유', '-', '같이 시킨 양말 주문은 취소해 주세요.')],
      '주문 부분취소 철회': [],
      '교환/반품 신청': [('교환·반품 구분', '-', '반품'), ('신청 사유', '-', '단순 변심')],
      '환불 계좌 입력': [('환불 계좌', '미등록', '신한은행 / 박*수 / 110-***-***'), ('변경 사유', '-', '무통장 환불 계좌 등록')],
      '현금영수증 발급': [('현금영수증', '미발급', '발급 신청'), ('발급 구분', '-', '개인 (소득공제)'), ('신분확인번호', '-', '010-****-5678')],
      '현금영수증 취소': [('현금영수증', '발급됨', '취소')],
      '정기결제 구독 취소': [('정기결제 구독', '이용 중', '구독 취소')],
    }
    bf, af = ST_.get(task, ('결제완료', '결제완료'))
    if fail:
        return [('주문 상태', bf, '-')]
    return [('주문 상태', bf, af)] + T[task]

def m_info(r):
    return (f'<div class="sec-tit">요청 정보</div><table class="kvm"><tr><th>접수번호</th><td>{r["no"]}</td></tr>'
            f'<tr><th>요청유형</th><td>{r["type"]}</td></tr><tr><th>주문번호</th><td>{r["ord"]}</td></tr></table>')

def m_reason(ph, opt):
    return (f'<div class="sec-tit">정보 입력</div><table class="kvm"><tr><th>사유 선택</th><td><div class="mbox" id="mSel">{opt}<i>▾</i></div></td></tr>'
            f'<tr><th>상세 안내 <em class="rq">*</em></th><td><div class="mbox h" id="mTxt">{ph}</div></td></tr></table>')

def m_done(r):
    body = m_info(r) + '<p class="mq" id="mMsg">해당 요청의 직접 처리를 완료하셨습니까?</p>'
    return modal('mDone', '처리 완료', body, '<button type="button" class="btn btn-default" id="mNo">취소</button> <button type="button" class="btn btn-primary" id="mYes">확인</button>')

def m_unable(r):
    body = m_info(r) + m_reason('예) 주문 제작 상품이라 취소가 어렵습니다.', '취소·반품 불가 상품')
    return modal('mUnable', '처리 불가', body, '<button type="button" class="btn btn-default" id="mNo">취소</button> <button type="button" class="btn btn-danger" id="mYes">처리 불가</button>')

STATES = {}
R = lambda k: next(r for r in ROWS if r['k'] == k)

# ───────── 처리 내역 ─────────
RES = {'ok': ('성공', 'done'), 'err': ('실행 오류', 'fail'), 'rej': ('검증 거절', 'rej')}
def AI(k, no, at, ord_, kind, body, res, rsn='', view=False):
    return dict(k=k, kind=kind, no=no, at=at, ord=ord_, body=body, res=res, who='AI 자동', rsn=rsn, view=view)
def EV(k, kind, at, body, who):
    return dict(k=k, kind=kind, no='', at=at, ord='', body=body, res=None, who=who, rsn='', view=False)
HIST = [
  AI('h1', 'H-20261214-007', '2026-12-14 14:20', '20261214-00841', '교환/반품 신청', '접수', 'ok'),
  AI('h2', 'H-20261214-006', '2026-12-14 13:52', '20261214-00799', '주문 부분취소', '접수 (32,000원)', 'ok'),
  AI('h3', 'H-20261214-005', '2026-12-14 12:07', '20261214-00612', '환불 계좌 입력', '신한은행 / 박*수', 'ok', view=True),
  AI('h4', 'H-20261214-004', '2026-12-14 10:12', '20261213-09122', '현금영수증 발급', '소득공제 신청 (65,000원)', 'ok', view=True),
  AI('h5', 'H-20261214-003', '2026-12-14 09:41', '20261213-08810', '주문 전체취소', '29,000원', 'ok'),
  AI('h7', 'H-20261213-001', '2026-12-13 17:20', '20261213-08811', '주문 부분취소', '50,000원', 'rej', rsn='취소 가능 금액(32,000원)을 초과함'),
  AI('h6', 'H-20261212-001', '2026-12-12 17:45', '20261212-02988', '주문 전체취소', '29,000원', 'err', rsn='이미 출고된 주문이라 취소할 수 없음'),
]

if V15:  # 접수 리스트 탭용 샘플: 접수형 API(교환/반품 신청 · 부분 취소) 호출 성공 건이 처리 이력에도 함께 남음
    for _r in HIST:
        if _r['k'] == 'h1': _r['body'] = '반품 신청'
        if _r['k'] == 'h2': _r['body'] = '부분 취소 (32,000원)'
    HIST.insert(6, AI('h8', 'H-20261213-003', '2026-12-13 15:30', '20261212-04201', '교환/반품 신청', '교환 신청', 'ok'))
    HIST.append(AI('h9', 'H-20261212-002', '2026-12-12 11:05', '20261211-07702', '주문 부분취소', '부분 취소 (15,000원)', 'ok'))
    HIST.insert(3, AI('h10', 'H-20261214-008', '2026-12-14 11:30', '20261213-08811', '주문 부분취소 철회', '부분 취소 철회 (32,000원)', 'ok'))
    for _r in HIST:
        if _r['k'] == 'h5': _r['body'] = '전체 취소 (65,000원)'

RCV15 = ('교환/반품 신청', '주문 전체취소', '주문 부분취소', '주문 부분취소 철회')
PROD15 = {'h5': ('레더 미니 크로스백', '컬러 : 블랙', 'GD-10412'), 'h10': ('울 양말 세트', '컬러 : 그레이', 'GD-10074'), 'h1': ('이니셜 각인 실버 반지', '각인 문구 : H&K', 'GD-10520'), 'h2': ('울 양말 세트', '컬러 : 그레이', 'GD-10074'),
          'h8': ('린넨 와이드 팬츠', '컬러 : 네이비 / 사이즈 : M', 'GD-10156'), 'h9': ('레더 미니 크로스백', '컬러 : 블랙', 'GD-10412')}
def prod15(k):
    nm, opt, _ = PROD15[k]
    return ('<div style="display:flex;align-items:flex-start;gap:8px;text-align:left"><span class="thumb" style="margin:0;flex:none"></span>'
            f'<div><strong>{nm}/ 1개</strong><br><em class="opt">옵션</em> {opt} (1개)</div></div>')

def tabs15(active):
    return ('<div class="fr"><div class="ftabs" id="tabs"><a id="tabRecv"' + (' class="on"' if active == 'recv' else '') + '>접수 리스트</a>'
            '<a id="tabHist"' + (' class="on"' if active == 'hist' else '') + '>처리 이력</a></div></div>')
# 접수 리스트 안내 배너 : 연동 설정 화면과 같은 alert alert-warning 마크업
BAN15 = ('<div class="alert alert-warning mb20" id="banner" style="line-height:1.9;margin-bottom:20px">'
         '- 팬톡 AI를 통해 접수된 교환/반품 신청과 주문 취소 접수 이력을 모아서 볼 수 있습니다.<br/>'
         '- &#39;요청 접수만&#39;으로 설정한 업무는 블로그페이에 접수되지 않으므로 팬톡에서 확인해 주세요.'
         '<div style="margin-top:8px"><a href="javascript:;" class="btn btn-primary btn-sm" id="btnTodo">팬톡 해야 할 일 ↗</a></div></div>')

def hist_row(r, n):
    if r['res']:
        lab, cls = RES[r['res']]
        res = f'<span class="fb {cls}">{lab}</span>' 
        act = f'<div class="btn-group-vertical"><a class="btn btn-default btn-sm" id="bD{r["k"]}">상세보기</a></div>'
        no = f'<span class="no">{r["no"]}</span>'
    else:
        res, act, no = '-', '-', '-'
    ordc = f'<a class="ord">{r["ord"]}</a>' if r['ord'] else '-'
    view = '<span class="tag y">열람</span>' if r['view'] else '-'
    return (f'<tr id="{r["k"]}"><td>{n}</td><td>{no}</td><td>{ordc}</td><td>{r["kind"]}</td><td class="pc">{r["body"]}</td>'
            f'<td>{res}</td><td>{view}</td><td>{r["at"]}</td><td>{act}</td></tr>')

def history(show_read=False, empty=False, none=False, err=None):
    rows = HIST if not none else []
    if show_read:
        rows = [r for r in rows if r['view']]
    if empty:
        rows = []
    s, main = base(2, 'AI 업무 목록' if V15 else '처리 내역', '', 3)
    sch = ('<table class="sch" id="search"><tr id="period"><th>처리 기간</th><td><span class="inp">2026-11-14</span> ~ <span class="inp">2026-12-14</span> '
           '<span class="pbtn">당일</span><span class="pbtn">3일</span><span class="pbtn">일주일</span><span class="pbtn on">1개월</span></td>'
           '<td class="go" rowspan="2"><span class="bgo" id="btnSearch">검색</span></td></tr>'
           '<tr id="cond"><th>검색 조건</th><td><span class="inp sel" style="width:140px">처리구분 전체</span>'
           '<span class="inp sel" id="selView" style="width:150px">' + ('개인정보열람 : 열람' if show_read else '개인정보열람 전체') + '</span>'
           '<span class="inp ph" style="width:280px">' + ('주문번호, 내역번호' if V14 else '주문번호, 내역번호, 처리내용') + '</span></td></tr></table>')
    tools = (f'<div class="total" id="total">총 <b>{len(rows)}</b>건</div>'
             '<div class="tableheadbt clearfix table-action" id="tbAct"><div class="r"><a class="btn btn-default btn-sm" id="btnExcel">엑셀 다운로드</a>'
             '<span class="inp sel" id="selSort" style="width:150px;margin:0 0 0 4px">처리일시 최신순</span>'
             '<span class="inp sel" id="selSize" style="width:100px;margin:0 0 0 4px">50개씩</span></div></div>')
    head = ('<table class="ol" id="tblList"><colgroup><col width="5%"><col width="11%"><col width="11%"><col width="11%"><col width="27%"><col width="11%"><col width="7%"><col width="10%"><col width="7%"></colgroup>'
            '<thead><tr><th>번호</th><th>내역번호</th><th>주문번호</th><th>처리구분</th><th>처리내용</th><th>처리결과</th><th style="white-space:nowrap">개인정보열람</th><th>처리일시</th><th>관리</th></tr></thead><tbody>')
    if rows:
        tbl = head + ''.join(hist_row(r, len(rows) - i) for i, r in enumerate(rows)) + '</tbody></table><div class="pg"><span class="on">1</span></div>'
    else:
        msg = '조건에 맞는 처리 내역이 없습니다.' if not none else '아직 처리 내역이 없습니다.'
        tbl = head + '</tbody></table>' + f'<div class="empty" id="emptyMsg">{msg}</div>'
    if V15:
        main.append(H(tabs15('hist')))
    main.append(H(f'<div class="fr">{sch}{tools}{tbl}</div>'))
    return finish(s, '')

def receipt(none=False):
    rows = [] if none else sorted([r for r in HIST if r['res'] == 'ok' and r['kind'] in RCV15], key=lambda r: r['at'], reverse=True)
    s, main = base(2, 'AI 업무 목록', '', 3)
    sch = ('<table class="sch" id="search"><tr id="period"><th>접수 기간</th><td><span class="inp">2026-11-14</span> ~ <span class="inp">2026-12-14</span> '
           '<span class="pbtn">당일</span><span class="pbtn">3일</span><span class="pbtn">일주일</span><span class="pbtn on">1개월</span></td>'
           '<td class="go" rowspan="2"><span class="bgo" id="btnSearch">검색</span></td></tr>'
           '<tr id="cond"><th>검색 조건</th><td><span class="inp sel" style="width:140px">접수구분 전체</span>'
           '<span class="inp ph" style="width:280px">주문번호, 내역번호</span></td></tr></table>')
    total = (f'<div class="total" id="total">총 <b>{len(rows)}</b>건</div>'
             '<div class="tableheadbt clearfix table-action" id="tbAct"><div class="r"><a class="btn btn-default btn-sm" id="btnExcel">엑셀 다운로드</a>'
             '<span class="inp sel" id="selSort" style="width:150px;margin:0 0 0 4px">접수일시 최신순</span>'
             '<span class="inp sel" id="selSize" style="width:100px;margin:0 0 0 4px">50개씩</span></div></div>')
    head = ('<table class="ol" id="tblList"><colgroup><col width="5%"><col width="12%"><col width="12%"><col width="24%"><col width="12%"><col width="15%"><col width="12%"><col width="8%"></colgroup>'
            '<thead><tr><th>번호</th><th>내역번호</th><th>주문번호</th><th>상품정보</th><th>접수구분</th><th>접수내용</th><th>접수일시</th><th>관리</th></tr></thead><tbody>')
    if rows:
        body = ''.join(f'<tr id="{r["k"]}"><td>{len(rows) - i}</td><td><span class="no">{r["no"]}</span></td><td><a class="ord">{r["ord"]}</a></td><td class="pc">{prod15(r["k"])}</td><td>{r["kind"]}</td><td class="pc">{r["body"]}</td><td>{r["at"]}</td>'
                       f'<td><div class="btn-group-vertical"><a class="btn btn-default btn-sm" id="bD{r["k"]}">상세보기</a></div></td></tr>' for i, r in enumerate(rows))
        tbl = head + body + '</tbody></table><div class="pg"><span class="on">1</span></div>'
    else:
        tbl = head + '</tbody></table><div class="empty" id="emptyMsg">아직 접수된 건이 없습니다.</div>'
    main.append(H(tabs15('recv'))); main.append(H(BAN15))
    main.append(H(f'<div class="fr">{sch}{total}{tbl}</div>'))
    return finish(s, '')

def cancel_list():
    s, main = base(0, '취소/환불', '', 0, menu='order')
    ban = ('<div class="alert alert-warning mb20" id="warn" style="line-height:1.9;margin-bottom:20px">- 휴대폰결제의 경우 금액부분취소가 불가능하여 부분취소 실행 시 전체금액이 취소처리 됩니다.<br/>'
           "- 옵션별 취소건은 '옵션별 취소'탭에서만 처리가 가능합니다.</div>")
    sel = lambda w, x: f'<span class="inp sel" style="width:{w}px">{x}</span>'
    sch = ('<table class="sch" id="search"><tr><th>기간</th><td colspan="3"><span class="inp">2026-10-17</span> ~ <span class="inp">2026-12-17</span> '
           '<span class="pbtn">당일</span><span class="pbtn">3일</span><span class="pbtn">일주일</span><span class="pbtn">1개월</span><span class="pbtn on">2개월</span><span class="pbtn">3개월</span><span class="pbtn">6개월</span></td>'
           '<td class="go" rowspan="5"><span class="bgo" id="btnSearch">검색</span></td></tr>'
           f'<tr><th>검색어</th><td>{sel(100, "전체")}<span class="inp" style="width:280px"></span></td><th>휴대폰 번호</th><td><span class="inp" style="width:300px"></span></td></tr>'
           f'<tr><th>처리상태</th><td>{sel(130, "전체")} 취소완료 제외</td><th>결제방식</th><td>{sel(300, "전체")}</td></tr>'
           f'<tr><th>상품구분</th><td>{sel(130, "전체")}{sel(130, "전체")}</td><th>결제금액</th><td><span class="inp" style="width:120px"></span> 원 ~ <span class="inp" style="width:120px"></span> 원</td></tr>'
           f'<tr><th>환불수단</th><td>{sel(300, "전체")}</td><th>정렬순위</th><td>{sel(130, "선택")}{sel(130, "선택")}</td></tr></table>')
    row = lambda i, d, who, od, rec: (f'<tr><td>{od}</td><td>{rec}</td><td id="cDiv{i}">{d}</td><td>{who}</td><td>신용카드</td><td>2026121420-1a2b3c<br>{od[:10].replace("-", "")}-1a2b3c{i}</td>'
        '<td class="pc"><strong>테스트상품(무배)</strong><br>8개 - 800원</td><td class="pc">테스트상품(무배) 8개 - 800원</td><td>취소완료</td><td>2026-12-14<br>20:26:26</td><td><span class="fb done">취소처리완료</span></td><td></td>'
        '<td><div class="btn-group-vertical"><a class="btn btn-default btn-sm">상세보기</a><a class="btn btn-default btn-sm">메모수정</a></div></td>'
        '<td><span class="inp sel" style="width:90px;margin:0">환불수단</span><br><a class="btn btn-warning btn-sm">환불정보확인</a></td></tr>')
    head = ('<table class="ol" id="tblList"><thead><tr><th>주문일</th><th>접수일</th><th>구분</th><th>주문자</th><th>결제방식</th><th>장바구니 주문번호<br>주문번호</th><th>주문상품</th><th>부분/취소상품</th><th>주문상태</th><th>취소 완료일</th><th>처리상태</th><th>추가금</th><th>관리</th><th>환불관리</th></tr></thead><tbody>'
            + row(1, '팬톡AI전체취소', '홍길동(sample)', '2026-12-14 20:25:39', '2026-12-14 20:26:21')
            + row(2, '관리자전체취소', '홍길동(sample)', '2026-12-13 18:02:10', '2026-12-13 18:03:41') + '</tbody></table>')
    main.append(H(f'<div class="fr">{ban}{sch}<div class="total">총 <b>2</b>건</div>{head}</div>'))
    return finish(s, '')

STATES['d-hist-list'] = lambda: history()
STATES['d-hist-read'] = lambda: history(show_read=True)
STATES['d-hist-empty'] = lambda: history(empty=True)
STATES['d-hist-none'] = lambda: history(none=True)
STATES['d-cancel'] = lambda: cancel_list()
if V15:
    STATES['d-hist-recv'] = lambda: receipt()
    STATES['d-hist-recv-none'] = lambda: receipt(none=True)

# ───────── 내역 상세 ─────────
# 실제 관리자 '주문 정보' 화면(h2 page-header + 흰 카드형 표 + 변경기록 표 + 하단 목록 버튼)을 따른다.
PINFO = {
 '캐시미어': [('캐시미어 블렌드 니트', '컬러 : 아이보리 / 사이즈 : M', 'GD-10231', '54,000원'), ('울 머플러', '컬러 : 그레이', 'GD-10232', '20,000원')],
 '울 더블': [('울 더블 롱코트', '컬러 : 차콜 / 사이즈 : L', 'GD-10388', '189,000원')],
 '울 양말': [('울 양말 세트', '컬러 : 그레이', 'GD-10074', '32,000원')],
 '레더': [('레더 미니 크로스백', '컬러 : 블랙', 'GD-10412', '65,000원')],
 '이니셜': [('이니셜 각인 실버 반지', '각인 문구 : H&K', 'GD-10520', '39,000원')],
 '데님': [('데님 자켓', '컬러 : 인디고 / 사이즈 : L', 'GD-10097', '48,000원')],
 '린넨': [('린넨 와이드 팬츠', '컬러 : 네이비 / 사이즈 : M', 'GD-10156', '59,000원')],
 '스웨이드': [('스웨이드 로퍼', '컬러 : 브라운 / 사이즈 : 250', 'GD-10479', '29,000원')],
 '주문제작': [('주문제작 캔버스 액자', '사이즈 : A3', 'GD-10688', '45,000원')],
 '프리미엄': [('프리미엄 구독 박스', '옵션 : 월 정기구독', 'GD-10905', '29,000원')],
}

def D(task, no, ord_, prod, mode, st, chg, at, otp, tl, **kw):
    return dict(task=task, no=no, ord=ord_, prod=prod, mode=mode, st=st, chg=chg, at=at, otp=otp, tl=tl, **kw)

Q = '"집이 아니라 회사로 받고 싶어요. 배송지랑 메모 바꿔주세요."'
T0 = '2026-12-14 14:20:11'
SEND = lambda t: (t, '시스템', '결과 전송 : 처리 결과를 팬톡에 전송함 (전송 완료)')
def tl_auto(t, task, ok=True, why=''):
    if ok:
        return [(t, '팬톡 AI', f'요청 접수 : {task} 요청이 접수됨'), (t, '시스템', '자동 처리 완료 : 설정(자동 처리)에 따라 블로그페이 처리 API로 처리함'), (t, '시스템', '결과 전송 : 처리 결과와 이력번호를 팬톡에 전송함 (전송 완료)')]
    return [(t, '팬톡 AI', f'요청 접수 : {task} 요청이 접수됨'), (t, '시스템', f'처리 불가 : {why}'), (t, '시스템', '결과 전송 : 처리 결과를 팬톡에 전송함 (전송 완료)')]
def tl_recv(t, task):
    return [(t, '팬톡 AI', f'요청 접수 : {task} 요청이 접수됨'), (t, '시스템', '접수 완료 : 접수 전용 처리 API로 요청이 접수됨'), (t, '시스템', '결과 전송 : 접수 결과와 이력번호를 팬톡에 전송함 (전송 완료)')]
def DD(key, task, no, ord_, prod, st, q, **kw):
    t = '2026-12-14 15:10:00'
    tl = tl_recv(t, task) if st == 'recv' else (tl_auto(t, task) if st == 'done' else tl_auto(t, task, False, '이미 출고된 주문이라 취소할 수 없음'))
    DET[key] = D(task, no, ord_, prod, '자동 처리', st, 'post' if st != 'fail' else 'nochg', t, '2026-12-14 15:08:40', tl, q=q, who='AI 자동', rsn='-' if st != 'fail' else '이미 출고된 주문이라 취소할 수 없음', **kw)
DET = {}
DD('recv-exch', '교환/반품 신청', 'H-20261214-007', '20261214-00841', '이니셜 각인 실버 반지 (주문제작) (39,000원)', 'recv', '"단순 변심으로 반품하고 싶어요."', pii=True)
DD('recv-part', '주문 부분취소', 'H-20261214-006', '20261214-00799', '울 양말 세트 (그레이) (32,000원)', 'recv', '"같이 시킨 양말 주문은 취소해 주세요."')
DD('done-info', '주문 정보 변경', 'H-20261213-002', '20261212-04120', '캐시미어 블렌드 니트 외 1건 (74,000원)', 'done', '"배송지랑 메모 바꿔주세요."', pii=True)
DD('done-cancel', '주문 전체취소', 'H-20261214-003', '20261213-08810', '레더 미니 크로스백 (블랙) (65,000원)', 'done', '"취소하고 싶어요."', acct=False)
DD('done-withdraw', '주문 부분취소 철회', 'H-20261214-008', '20261213-08811', '울 양말 세트 (그레이) (32,000원)', 'done', '"취소 접수한 것을 철회할게요."')
DD('done-acct', '환불 계좌 입력', 'H-20261214-005', '20261213-08812', '린넨 와이드 팬츠 (네이비) (59,000원)', 'done', '"무통장 환불 계좌 등록해주세요."', pii=True, acct=False)
DD('done-rcpt', '현금영수증 발급', 'H-20261214-004', '20261213-09122', '데님 자켓 (인디고) (48,000원)', 'done', '"현금영수증 휴대폰 번호로 발급해주세요."', pii=True, acct=False)
DD('done-rcptc', '현금영수증 취소', 'H-20261214-009', '20261213-08813', '데님 자켓 (인디고) (48,000원)', 'done', '"발급받은 현금영수증을 취소해주세요."', acct=False)
DD('done-sub', '정기결제 구독 취소', 'H-20261214-010', '20261213-08814', '프리미엄 구독 박스 (월 29,000원)', 'done', '"구독을 해지하고 싶어요."', acct=False)
DD('fail-ship', '주문 전체취소', 'H-20261212-001', '20261212-02988', '스웨이드 로퍼 (브라운/250) (29,000원)', 'fail', '"주문 취소해 주세요."', acct=False, ship=True)

def det_btns(d):
    return ''

def detail(key, unmask=False):
    d = DET[key]
    lab, cls = stinfo(d['st'], d.get('who'))
    s, main = base(2, 'AI 업무 상세' if V15 else '내역 상세', det_btns(d), 0)
    m = re.search(r'\(([^()]*원)\)$', d['prod'])
    amt = m.group(1).replace('월 ', ''); raw = d['prod'][:m.start()].strip()
    stv = f'<span class="fb {cls}">{lab}</span>' + (f' <span style="margin-left:6px">{d["rsn"]}</span>' if d.get('rsn') and d['rsn'] != '-' else '')
    rsn = d.get('rsn') or '-'
    od = ('<table class="nest ky">'
          f'<tr><th>주문번호</th><td><a class="ord" id="ordNo">{d["ord"]}</a></td></tr>'
          f'<tr><th>상품정보</th><td id="goods">{raw}</td></tr>'
          f'<tr><th>금액</th><td id="amt">{amt}</td></tr></table>')
    rq = ('<table class="nest ky">'
          f'<tr><th>처리구분</th><td>{d["task"]}</td></tr>'
          f'<tr><th>처리결과</th><td id="stVal">{stv}</td></tr>'
          '</table>')
    info = ('<div class="table-wrap"><table class="tbw" id="cInfo"><colgroup><col width="14%"><col width="86%"></colgroup><tr><td class="sec" colspan="2">내역 정보</td></tr>'
            f'<tr><th>내역번호</th><td>{d["no"]}</td></tr>'
            f'<tr><th>주문정보</th><td>{od}</td></tr>'
            f'<tr><th>처리정보</th><td>{rq}</td></tr>'
            f'<tr><th>처리일시</th><td>{d["at"]}</td></tr></table></div>')
    pii = ''
    if d.get('pii'):
        pii = '<a class="btn btn-default btn-sm" id="btnPii" style="float:none">' + ('개인정보 숨기기' if unmask else '개인정보 보기') + '</a>'
    hdc = '변경 후'
    rows = chg_rows(d['task'], d.get('acct', True), d['st'] == 'fail')
    if unmask:
        rows = [(a, b.replace('***호', '402호'), c.replace('서울시 구로구 디지털로 300, ***호', '서울시 구로구 디지털로 300, 5층 501호').replace('신한은행 / 박*수 / 110-***-***', '신한은행 / 박지수 / 110-234-567890').replace('010-****-5678', '010-1234-5678')) for a, b, c in rows]
    chg = ('<div class="table-wrap"><table class="tbw" id="cChg"><colgroup><col width="14%"><col width="43%"><col width="43%"></colgroup>'
           f'<tr><td class="sec" colspan="3">변경 내용<span class="sr">{pii}</span></td></tr><tr><th>항목</th><th>변경 전</th><th>{hdc}</th></tr>'
           + ''.join(f'<tr><th>{a}</th><td>{b}</td><td>{c}</td></tr>' for a, b, c in rows) + '</table></div>')
    hist = ''
    if d.get('pii'):
        rd = [('admin01', '2026-12-14 15:02:30')] if unmask else []
        body = ''.join(f'<tr><td class="c">{w}</td><td class="c">{t}</td></tr>' for w, t in rd) or '<tr><td class="c" colspan="2" id="noRead">열람 기록이 없습니다.</td></tr>'
        hist = ('<div class="table-wrap"><table class="tbw" id="cRead"><colgroup><col width="50%"><col width="50%"></colgroup>'
                '<tr><td class="sec" colspan="2">개인정보열람 기록</td></tr><tr><th>열람자</th><th>열람일시</th></tr>' + body + '</table></div>')
    foot = '<div class="foot"><a class="btn btn-default" id="btnBack">목록</a></div>'
    main.append(H(f'<div class="fr">{info}{chg}{hist}{foot}</div>'))
    return finish(s)

for k in DET:
    STATES[f'd-det-{k}'] = (lambda k=k: detail(k))
STATES['d-det-done-info-open'] = lambda: detail('done-info', unmask=True)

if __name__ == '__main__':
    for f in OUT.glob('d-*.html'):
        f.unlink()
    for name, fn in STATES.items():
        (OUT / f'{name}.html').write_text(fn(), encoding='utf-8')
    print(len(STATES), 'states')
