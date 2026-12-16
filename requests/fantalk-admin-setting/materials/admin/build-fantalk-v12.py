#!/usr/bin/env python3
"""v1.2 : 팬톡 화면(가입·로그인 · 업무 설정 · 자료 준비 · 답변 테스트 · 연동 완료 · 연동 설정) 상태 가공.
베이스: 팬톡 실제 화면 저장본(fantalk-src/login·signup·connect·f1·f2·f3.html + 팬톡 CSS)에서 DOM만 바꿔 상태를 연출한다.
  - login · signup : 가입·로그인 화면 그대로 (블로그페이 진입 안내만 추가)
  - f3 (온보딩 셸: 단계 표시 · 진행 막대 · 카드) : 업무 설정 · 자료 준비 · 답변 테스트
  - f1 (첫 답 채팅 위젯) : 답변 테스트의 채팅 위젯
  - connect (상점 연결 완료) : 연동 완료
  - 설정 > 워크스페이스 > 연동 : 메뉴 개편안 v1.0 의 설정 셸 이미지(st-ws) 위에 본문만 새로 구성
개인정보·상점 키는 샘플 값으로 바꾼다. 출력: fantalk-src/ft-*.html (shot.mjs / measure.mjs 로 캡처·측정, 폭은 CAP_W)
"""
import re, pathlib
from bs4 import BeautifulSoup

D = pathlib.Path(__file__).resolve().parent / 'fantalk-src'
H = lambda h: BeautifulSoup(h, 'html.parser')
SHOP, URL = '공구몰(sample)', 'sample.shop.blogpay.co.kr'


def soup(name):
    s = BeautifulSoup((D / f'{name}.html').read_text(encoding='utf-8'), 'html.parser')
    for img in s.find_all('img'):
        if img.get('alt') == 'FanTalk':
            cls = ' '.join(img.get('class', []))
            if 'md:hidden' in cls or 'dark:md:block' in cls:
                img.decompose()
                continue
            white = img.find_parent('aside') is not None
            img.replace_with(H(f'<span style="font-weight:800;font-size:20px;letter-spacing:-.02em;{"color:#fff" if white else ""}">FanTalk</span>'))
    return s


def dump(s, name):
    h = str(s).replace('최수빈', SHOP)
    (D / f'ft-{name}.html').write_text(h, encoding='utf-8')
    print(name)


# ───────── 공통 조각 (팬톡 화면의 클래스를 그대로 사용) ─────────
BTN_P = 'flex min-h-11 items-center justify-center rounded-full bg-foreground px-5 text-sm font-semibold text-background'
BTN_S = 'flex min-h-11 items-center justify-center rounded-full border border-line bg-surface px-5 text-sm font-semibold text-strong'
LBL = 'block text-[13px] font-semibold leading-[18px] text-strong'
CARD = 'min-w-0 space-y-3 rounded-xl border border-line bg-surface p-4'
CHIP_OK = 'inline-flex items-center whitespace-nowrap rounded-full border border-transparent bg-[hsl(var(--success)/0.1)] text-success px-2.5 py-0.5 text-xs font-medium'
CHIP_GR = 'inline-flex items-center whitespace-nowrap rounded-full border border-line bg-surface-higher text-light px-2.5 py-0.5 text-xs font-medium'


def heading(t, sub):
    return (f'<header class="mb-4 md:mb-6"><h1 class="break-keep text-[20px] font-semibold leading-7 text-strong md:text-[22px] md:leading-[30px]" id="ttl">{t}</h1></header>'
            f'<p class="mb-4 break-keep text-sm leading-5 text-light" id="sub">{sub}</p>')


def shell(step, pct, inner, bar=True):
    s = soup('f3')
    hdr = s.find('header', attrs={'data-testid': 'onboarding-shell-header'})
    for p in hdr.find_all('p'):
        p.string = step
        if '자료 준비' in step or '답변 테스트' in step:
            p.append(H('<span style="margin-left:8px;display:inline-block;padding:1px 8px;border-radius:999px;background:#fee2e2;color:#dc2626;font-size:11px;font-weight:700;vertical-align:middle">제안</span>'))
    acts = hdr.find('div', attrs={'data-testid': 'onboarding-header-actions'})
    acts.find_all('button', recursive=False)[0].decompose()
    pb = s.find(attrs={'data-testid': 'onboarding-progress-bar'})
    if bar:
        pb.div['style'] = f'width: {pct}%;'
    else:
        pb.decompose()
    sec = s.find('section', attrs={'data-testid': 'onboarding-step-card'})
    sec['class'] = [c for c in sec.get('class', []) if c != 'onb-fade']
    sec.clear()
    sec.append(H(inner))
    for b in s.find_all(['button'], attrs={'aria-label': '최수빈'}):
        pass
    for sp in s.find_all('span'):
        if sp.get_text(strip=True) == '최':
            sp.clear()
            sp.append(H('<span class="flex h-full w-full items-center justify-center rounded-full bg-muted text-sm font-medium">공</span>'))
    return s


def overlay(body_html):
    return (f'<div id="ovl" style="position:fixed;inset:0;background:rgba(0,0,0,.45);z-index:999"></div>'
            f'<div id="dlg" style="position:absolute;left:50%;top:150px;margin-left:-210px;width:420px;background:#fff;border-radius:16px;padding:24px;z-index:1000;box-shadow:0 8px 32px rgba(0,0,0,.25)">{body_html}</div>')


# ───────── 가입 · 로그인 (실제 화면 + 블로그페이 진입 안내) ─────────
def auth(name, src):
    s = soup(src)
    btns = s.find_all('button')
    g = next(b for b in btns if '구글로 계속하기' in b.get_text())
    g['id'] = 'btnGoogle'
    form = s.find('form')
    form['id'] = 'frm'
    sub = form.find('button', attrs={'type': 'submit'})
    sub['id'] = 'btnSubmit'
    groups = form.find_all('div', class_='space-y-2', recursive=False)
    for i, gp in enumerate(groups):
        gp['id'] = f'f{i}'
    other = form.find_next_sibling('p')
    if other is not None:
        other['id'] = 'lnkOther'
    # 이메일 인증 안내 문구 등은 실제 화면 그대로 둔다
    if name == 'signup':
        sec = form.find('section')
        sec['id'] = 'terms'
    dump(s, name)


auth('login', 'login')
auth('signup', 'signup')

# ───────── 워크스페이스 선택 ─────────
def ws_page(new=False):
    def item(name, sub, tag, cid):
        t = f'<span class="{CHIP_OK}">{tag}</span>' if tag else ''
        return (f'<li><a class="flex min-h-14 items-center gap-3 rounded-item border border-line bg-surface px-4 py-3" id="{cid}"><span class="min-w-0 flex-1">'
                f'<span class="block text-sm font-semibold text-strong">{name}</span><span class="block text-xs text-light">{sub}</span></span>{t}</a></li>')
    items = (item('블로그페이 연동 테스트', '워크스페이스', '이 쇼핑몰에 연결됨', 'wsOn') + item('공구몰 운영팀', '워크스페이스', '', 'wsOff')
             + f'<li><a class="flex min-h-14 items-center gap-3 rounded-item border border-dashed border-line px-4 py-3 text-sm font-semibold text-strong" id="wsNew">+ 새 워크스페이스 만들기</a></li>')
    inner = (heading('워크스페이스 선택', '쇼핑몰의 고객 문의를 관리할 워크스페이스를 선택해 주세요.') + f'<ul class="w-full space-y-2" id="wsList">{items}</ul>')
    s = shell('1 / 4 · 워크스페이스', 25, inner)
    if new:
        s.body.append(H(overlay(f'<h4 style="margin:0 0 12px;font-size:16px;font-weight:600">새 워크스페이스 만들기</h4><label class="{LBL}" for="wsName">이름</label>'
                                f'<input id="wsName" value="{SHOP}" style="margin-top:6px;width:100%;box-sizing:border-box;height:44px;border:1px solid #e5e5e5;border-radius:10px;padding:0 12px;font-size:14px">'
                                '<div style="display:flex;justify-content:flex-end;gap:8px;margin-top:20px"><span id="wsCancel" style="display:inline-block;padding:9px 20px;border-radius:999px;border:1px solid #e5e5e5;font-size:14px;font-weight:600">취소</span>'
                                '<span id="wsMake" style="display:inline-block;padding:9px 20px;border-radius:999px;background:#262626;color:#fff;font-size:14px;font-weight:600">만들고 연결하기</span></div>')))
    return s


dump(ws_page(False), 'ws')
dump(ws_page(True), 'ws-new')

# ───────── 업무 설정 (AI 업무 9줄) ─────────
GROUPS = [  # (AI 업무, 설명) — 블로그페이 연동 설정의 AI 업무 설정과 같은 순서
    ('주문 정보 변경', '배송지 · 받는 분 연락처 · 배송 요청사항 변경'),
    ('주문 전체취소', '주문 전체 취소'),
    ('주문 부분취소', '주문 일부 취소 접수'),
    ('주문 부분취소 철회', '접수한 부분취소 철회'),
    ('교환/반품 신청', '배송 완료 주문의 교환 · 반품 접수'),
    ('환불 계좌 입력', '환불 계좌 등록'),
    ('현금영수증 발급', '개인 · 사업자 현금영수증 발급 신청'),
    ('현금영수증 취소', '발급된 현금영수증 취소'),
    ('정기결제 구독 취소', '정기결제 구독 해지')]
MODES = [('OFF', '사용 안함', 'AI의 해당 업무 처리 제한'), ('REQ', '요청 접수만', '요청 접수까지만 수행'), ('AUTO', '자동 처리', '조건이 맞으면 AI가 바로 처리')]


def mode_row(i, name, inc, mode):
    opts = ''
    for k, lab, _ in MODES:
        on = k == mode
        cls = 'border-primary bg-fill-lighter' if on else 'border-line bg-surface'
        opts += (f'<label class="flex min-h-10 min-w-0 cursor-pointer items-center gap-2 rounded-item border px-3 {cls}" id="g{i}{k}">'
                 f'<input {"checked" if on else ""} class="h-4 w-4 shrink-0 accent-primary" name="g{i}" type="radio" value="{k}">'
                 f'<span class="whitespace-nowrap text-sm font-semibold text-strong">{lab}</span></label>')
    return (f'<div class="grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3 px-4 py-3" id="grp{i}"><div class="min-w-0"><p class="text-sm font-semibold text-strong">{name}</p>'
            f'<p class="text-xs leading-4 text-light">{inc}</p></div><div class="grid grid-cols-3 gap-2" style="width:400px" id="modes{i}">{opts}</div></div>')


def task_page(cfg, limit, mode, conflict=False):
    show_lim = 'AUTO' in cfg
    rows = ''.join(mode_row(i, g[0], g[1], cfg[i]) for i, g in enumerate(GROUPS))
    table = f'<section class="min-w-0 divide-y divide-line overflow-hidden rounded-xl border border-line bg-surface" id="groups">{rows}</section>'
    lim_val = f'value="{limit}"' if limit else ''
    lim = (f'<section class="{CARD}" id="limit"><div class="min-w-0 space-y-1"><label class="{LBL}" for="limInput">자동 처리 한도</label>'
           f'<div class="flex items-center gap-2"><input class="h-11 w-full min-w-0 rounded-item border border-line bg-surface px-3 text-sm text-strong" id="limInput" type="text" {lim_val} placeholder="예) 50,000" {"" if show_lim else "disabled"}>'
           f'<span class="shrink-0 text-sm text-strong">원</span></div>'
           f'<p class="text-xs leading-4 text-light">설정 금액 이하의 건은 자동 처리되며, 초과하면 요청 접수로 처리돼요. 자동 처리를 하나라도 선택하면 반드시 입력해야 해요.</p></div></section>')
    warn = ('<p class="break-keep rounded-row bg-fill-lighter px-3 py-2 text-[13px] leading-[18px] text-strong" id="warn" role="status">'
            '자동 처리를 선택한 업무는 AI가 바로 처리해요. 처리 범위와 한도를 다시 확인해 주세요.</p>') if show_lim else ''
    legend = ''.join(f'<div class="min-w-0 rounded-item border border-line bg-surface px-3 py-2"><p class="text-[13px] font-semibold leading-[18px] text-strong">{lab}</p>'
                     f'<p class="text-[12px] leading-[17px] text-light">{d}</p></div>' for _, lab, d in MODES)
    legend = f'<div class="grid grid-cols-3 gap-2" id="legend">{legend}</div>'
    agree = (f'<label class="flex min-h-11 items-center gap-2 text-sm text-strong" id="agree"><input type="checkbox" class="h-5 w-5 accent-primary" {"checked" if mode != "first" else ""}>'
             f'(필수) 선택한 업무의 처리에 동의합니다</label>')
    if mode == 'change':
        foot = f'<div class="flex justify-end gap-2" id="foot"><a class="{BTN_S}" id="btnCancel">취소</a><a class="{BTN_P}" id="btnSave">저장</a></div>'
    else:
        foot = f'<div class="flex justify-end" id="foot"><a class="{BTN_P}" id="btnNext">다음</a></div>'
    inner = (heading('AI 업무 설정', 'AI에 맡길 업무와 업무별 처리 방식을 선택해 주세요.')
             + f'<div class="w-full space-y-4">{legend}{table}{warn}{lim}{agree}{foot}</div>')
    if mode == 'change':
        s = shell('AI 업무 설정', 0, inner, bar=False)
    else:
        s = shell('2 / 4 · 업무 설정', 50, inner)
    if conflict:
        s.body.append(H(overlay('<h4 style="margin:0 0 12px;font-size:16px;font-weight:600">설정 변경 안내</h4>'
                                '<p id="cfMsg" style="margin:0;font-size:14px;line-height:21px">최신 설정이 반영되어 입력하신 내용은 저장되지 않았습니다.<br>변경된 설정을 확인한 후 다시 저장해 주세요.</p>'
                                '<div style="display:flex;justify-content:flex-end;margin-top:20px"><span id="cfOk" style="display:inline-block;padding:9px 24px;border-radius:999px;background:#262626;color:#fff;font-size:14px;font-weight:600">확인</span></div>')))
    return s


SET = ['REQ', 'AUTO', 'REQ', 'OFF', 'REQ', 'AUTO', 'AUTO', 'OFF', 'OFF']  # 블로그페이 연동 설정 mock(CFG)과 같은 값
dump(task_page(['REQ'] * 9, '', 'first'), 'task-first')
dump(task_page(SET, '50,000', 'set'), 'task-set')
dump(task_page(SET, '50,000', 'change'), 'task-change')
dump(task_page(SET, '50,000', 'change', conflict=True), 'task-conflict')

# ───────── 자료 준비 ─────────
INP = 'w-full rounded-lg border border-line bg-surface px-3 py-2 text-sm text-strong'
def ck(on, t, sub=''):
    box = f'<span class="mt-0.5 flex size-4 shrink-0 items-center justify-center rounded border {"border-foreground bg-foreground text-background" if on else "border-line"} text-[10px]">{"✓" if on else ""}</span>'
    return f'<div class="flex items-start gap-2 text-sm">{box}<span class="min-w-0 flex-1 font-medium text-strong">{t}{f"<span class=\"block text-xs font-normal text-light\">{sub}</span>" if sub else ""}</span></div>'
def prep_page(kind):
    def li(t, st, sub=''):
        mark = {'done': f'<span class="{CHIP_OK}">완료</span>', 'run': f'<span class="{CHIP_GR}">진행 중</span>', 'wait': f'<span class="{CHIP_GR}">대기</span>'}[st]
        return (f'<li class="flex min-h-11 items-center gap-3 rounded-lg border border-border/60 px-4 {"bg-primary/5" if st == "run" else ""}">'
                f'<span class="min-w-0 flex-1 text-left text-sm font-medium break-keep">{t}{f"<span class=\"block text-xs font-normal text-light\">{sub}</span>" if sub else ""}</span>{mark}</li>')
    if kind == 'start':
        sub = '답변에 쓸 자료를 준비해요. 블로그페이 상품 정보는 꼭 가져와야 하고, AI로 답변 자료를 만드는 것은 선택이에요.'
        c1 = (f'<section class="{CARD}" id="cProd"><div class="flex items-center gap-2"><h2 class="text-sm font-semibold text-strong">1. 블로그페이 상품 정보 가져오기</h2><span class="{CHIP_OK}">필수</span></div>'
              f'<p class="text-sm text-light">블로그페이 쇼핑몰의 상품 정보를 한 번에 가져와요. AI를 쓰지 않아요.</p>'
              f'<div class="text-sm text-strong" id="prodInfo">{URL}<span class="ml-2 {CHIP_OK}">연결됨</span></div></section>')
        c2 = (f'<section class="{CARD}" id="cAi"><div class="flex items-center gap-2"><h2 class="text-sm font-semibold text-strong">2. AI 지식 자료 만들기</h2><span class="{CHIP_GR}">선택</span></div>'
              f'<p class="text-sm text-light">배송·교환·반품·결제 안내처럼 상품 정보에 없는 내용을 AI가 읽어 답변 자료로 만들어요. 크레딧이 사용돼요.</p>'
              f'<div class="space-y-3" id="aiOpt">{ck(True, "AI로 지식 자료 만들기", "선택하지 않으면 상품 정보만 가져와요.")}'
              f'<div class="space-y-2 pl-6" id="srcs">{ck(True, "쇼핑몰 페이지 링크 읽기")}<input class="{INP}" id="srcUrl" value="https://{URL}" readonly>'
              f'{ck(True, "텍스트 직접 입력")}<textarea class="{INP}" id="srcTxt" rows="3" placeholder="배송 · 교환/반품 · 결제 안내나 자주 묻는 질문을 붙여 넣어 주세요."></textarea>'
              f'{ck(False, "파일 올리기", "PDF · 문서 · 엑셀")}</div></div></section>')
        foot = f'<div class="flex justify-end gap-2" id="foot"><a class="{BTN_P}" id="btnStart">자료 준비 시작</a></div>'
        inner = heading('AI 답변 자료 준비', sub) + f'<div class="w-full space-y-4">{c1}{c2}{foot}</div>'
        return shell('3 / 4 · 자료 준비', 75, inner)
    if kind == 'run':
        sub = '답변 자료를 준비하고 있어요.'
        items = li('블로그페이 상품 정보 가져오기', 'done', '상품 128개를 가져왔어요.') + li('쇼핑몰 정보 읽기', 'run', '쇼핑몰 페이지를 읽고 있어요.') + li('주제별 답변 자료 만들기', 'wait')
        note = '<p class="text-xs leading-4 text-light" id="note">준비가 끝나면 필수 자료를 확인해 주세요.</p>'
        foot = '<div id="foot" style="height:8px"></div>'
        inner = (heading('AI 답변 자료 준비', sub)
                 + f'<div class="w-full space-y-4"><section class="{CARD}" id="prog"><div class="flex flex-wrap items-center gap-2 text-sm"><span class="break-all text-strong">{URL}</span>'
                   f'<span class="{CHIP_OK}">연결됨</span></div><ol class="space-y-1" id="steps" aria-label="자료 준비 단계">{items}</ol></section>{note}{foot}</div>')
        return shell('3 / 4 · 자료 준비', 75, inner)
    sub = '아래 필수 자료 4개를 확인하고 승인해 주세요. 승인한 자료만 답변에 쓰여요.'
    def rowc(t, body, ok):
        chip = f'<span class="{CHIP_OK}">승인됨</span>' if ok else f'<span class="{CHIP_GR}">확인 전</span>'
        btn = '' if ok else f'<a class="{BTN_P} !min-h-9 !px-4" id="bAp">승인</a>'
        return (f'<li class="flex items-start gap-3 rounded-lg border border-border/60 px-4 py-3"><span class="min-w-0 flex-1 text-left text-sm font-medium break-keep">{t}'
                f'<span class="block text-xs font-normal text-light">{body}</span></span>{chip}<a class="{BTN_S} !min-h-9 !px-4" id="bEd">수정</a>{btn}</li>')
    items = (rowc('배송 안내', '배송비 3,000원, 5만 원 이상 무료배송. 결제 후 2~3일 이내 출고', True) + rowc('교환·반품 안내', '수령 후 7일 이내 신청, 단순 변심 시 왕복 배송비 부담', True)
             + rowc('결제 안내', '카드 · 무통장입금 · 간편결제 이용 가능', False) + rowc('상품 정보', '블로그페이 상품 128개의 이름 · 가격 · 옵션', False))
    inner = (heading('AI 답변 자료 준비', sub)
             + f'<div class="w-full space-y-4"><section class="{CARD}" id="prog"><div class="flex items-center justify-between"><h2 class="text-sm font-semibold text-strong">필수 자료 4개</h2><span class="text-xs text-light" id="cnt">2 / 4 승인</span></div>'
               f'<ul class="space-y-2" id="reqs">{items}</ul></section>'
               f'<p class="text-xs leading-4 text-light" id="note">만든 자료는 팬톡 지식 센터에서도 확인하고 고칠 수 있어요.</p>'
               f'<div class="flex justify-end gap-2" id="foot"><a class="{BTN_S}" id="btnAll">모두 승인</a><a class="{BTN_P}" id="btnTest">답변 테스트하기</a></div></div>')
    return shell('3 / 4 · 자료 준비', 75, inner)


dump(prep_page('start'), 'prep-start')
dump(prep_page('run'), 'prep-run')
dump(prep_page('done'), 'prep-done')

# ───────── 답변 테스트 (f1 의 채팅 위젯 사용) ─────────
def test_page(state):
    f1 = soup('f1')
    widget = f1.find('p', string=lambda x: x and '채팅 위젯으로' in x).parent
    # 위젯 정리: 시험 안내·입력창 제외
    msgs = widget.find('div', class_=lambda c: c and 'min-h-[240px]' in c)
    kids = [k for k in msgs.children if getattr(k, 'name', None)]
    greet, ask, ans, tags, why = kids[0], kids[1], kids[2], kids[3], kids[4]
    for k in kids[5:]:
        k.decompose()
    chips_row = widget.find('div', attrs={'role': 'group'})
    chips = chips_row.find_all('button', recursive=False)
    chips[0].find('span').string = '배송은 얼마나 걸리나요?'
    chips[1].find('span').string = '교환하려면 어떻게 해요?'
    chips[2].find('span').string = '환불받으려면 어떻게 해요?'
    lead = widget.find('p', string=lambda x: x and '시험해요' in x)
    if lead:
        lead.string = '추천 질문으로 시험해요'
    for blk in widget.find_all('div', class_=lambda c: c and 'bg-fill-light' in c and 'border-t' in c):
        blk.decompose()
    if state == 0:
        for k in (ask, ans, tags, why):
            k.decompose()
    elif state == 1:  # 일반 문의 — 답변 + 근거
        ask.find_all(string=True)[-1].replace_with('배송은 얼마나 걸리나요?')
        for p in ans.find_all('p'):
            p.string = '결제 완료 후 평균 2~3일 안에 출고돼요. 출고되면 송장번호를 문자로 안내해 드려요.'
        tags.decompose(); why.decompose()
    else:  # 교환·환불 — 상담원 확인 필요
        pass
    right = widget
    # 왼쪽 안내 패널
    left = (f'<div class="space-y-4" id="lft"><section class="{CARD}" id="intro"><h2 class="text-base font-semibold text-strong">고객이 되어 질문해 보세요</h2>'
            f'<p class="text-sm leading-5 text-light">오른쪽 채팅창의 추천 질문을 누르거나 직접 입력해 AI가 어떻게 답하는지 확인해 보세요. 테스트 대화는 실제 고객에게 보이지 않아요.</p></section></div>')
    inner = (heading('AI 답변 테스트', '쇼핑몰에 적용하기 전에 AI의 답변을 미리 확인해 주세요.')
             + f'<div class="w-full space-y-4"><div class="lg:grid lg:grid-cols-[minmax(0,1fr)_22rem] lg:items-start lg:gap-6" id="grid"><div>{left}</div><div id="wdg">{str(right)}</div></div>'
             f'<div class="flex justify-end" id="foot"><a class="{BTN_P}" id="btnApply">적용하기</a></div></div>')
    return shell('4 / 4 · 답변 테스트', 100, inner)


dump(test_page(0), 'test-0')
dump(test_page(1), 'test-1')
dump(test_page(2), 'test-2')

# ───────── 연동 완료 (connect 화면 기반) ─────────
def done_page():
    li = lambda t, sub: (f'<li class="flex min-h-11 items-center gap-3 rounded-lg border border-border/60 px-4"><span class="min-w-0 flex-1 text-left text-sm font-medium break-keep">{t}'
                         f'<span class="block text-xs font-normal text-light">{sub}</span></span><span class="{CHIP_OK}">완료</span></li>')
    inner = (heading('팬톡 AI 연동이 완료됐어요', '이제 쇼핑몰에서 팬톡 AI가 고객 문의에 응대해요.')
             + f'<div class="w-full space-y-4"><section class="{CARD}" id="res"><div class="flex flex-wrap items-center gap-2 text-sm"><span class="break-all font-semibold">{SHOP}</span><span class="break-all text-light">{URL}</span>'
               f'<span class="{CHIP_OK}">연결됨</span></div>'
               f'<ol class="space-y-1" aria-label="연동 결과">{li("업무 설정", "AI 업무 9개의 처리 방식을 저장했어요.")}{li("자료 준비", "답변 자료 8개를 만들었어요.")}{li("답변 테스트", "쇼핑몰에 적용했어요.")}</ol></section>'
               f'<div class="flex justify-end" id="foot"><a class="{BTN_P}" id="btnBack">블로그페이로 돌아가기</a></div></div>')
    dump(shell('연동 완료', 100, inner), 'done')


done_page()

# ───────── 설정 > 워크스페이스 > 연동 (설정 셸 이미지 위에 본문 구성) ─────────
def link_page(on):
    if on:
        st = f'<span class="{CHIP_OK}" id="stChip">연결됨</span>'
        rows = [('연결 상점', SHOP), ('쇼핑몰 주소', URL), ('연결 일시', '2026-12-14 14:20')]
        acts = (f'<a class="{BTN_S}" id="btnTask" style="min-height:40px">AI 업무 설정</a>'
                f'<a class="{BTN_S}" id="btnOpen" style="min-height:40px">블로그페이 관리자 열기</a>')
    else:
        st = f'<span class="{CHIP_GR}" id="stChip">연결 안 됨</span>'
        rows = [('연결 상점', '-')]
        acts = ''
    kv = ''.join(f'<div class="flex gap-4 py-2 border-b border-line"><span class="w-28 shrink-0 text-[13px] font-semibold text-strong">{k}</span><span class="text-sm text-strong">{v}</span></div>' for k, v in rows)
    guide = '' if on else '<p class="text-[13px] leading-[19px] text-light" id="guide">블로그페이 관리자 &gt; 팬톡AI &gt; 연동 설정에서 [팬톡AI 연동하기]를 눌러 연동해 주세요.</p>'
    body = (f'<div id="lbody" style="position:absolute;left:24.2%;top:8.5%;right:2.4%;bottom:2%;background:#fff;padding:0 0 0 2px;font-family:inherit"><div style="zoom:1.12">'
            f'<p class="text-[13px] text-light" id="crumb">설정 &nbsp;›&nbsp; 워크스페이스 &nbsp;›&nbsp; <span class="text-strong">연동</span></p>'
            f'<h1 class="mt-3 text-[28px] font-bold leading-9 text-strong">연동</h1><p class="mt-1 text-sm text-light">외부 서비스와 연결해 고객 문의를 받아요.</p>'
            f'<section class="{CARD}" id="card" style="margin-top:20px"><div class="flex flex-wrap items-center justify-between gap-2"><div class="flex items-center gap-2"><h2 class="text-base font-semibold text-strong">블로그페이</h2>{st}</div>'
            f'<div class="flex gap-2">{acts}</div></div>{kv}{guide}</section>'
            f'<div class="mt-4 flex items-center justify-center rounded-xl border-2 border-dashed border-line text-sm text-light" style="height:150px" id="others">그 밖의 연동 항목은 현행 구성을 따릅니다</div></div></div>')
    # 설정 셸 이미지: 좌측 소메뉴의 선택 표시를 '연동'으로 옮긴다
    mask = ('<div id="selOff" style="position:absolute;left:4.7%;top:46.8%;width:18.2%;height:5.8%;background:#fff"></div>'
            '<div id="selOffTxt" style="position:absolute;left:7.8%;top:47.4%;height:4.8%;display:flex;align-items:center;font-size:15.5px;color:#262626">워크스페이스 정보</div>'
            '<div id="selOn" style="position:absolute;left:5.0%;top:62.9%;width:17.9%;height:5.0%;background:#e6e6e6;border-radius:8px;mix-blend-mode:multiply"></div>')
    page = (f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><link rel="stylesheet" href="3bx.css"><style>html,body{{margin:0;padding:0;background:#fff}}'
            f'#shell{{position:relative;width:100%;font-family:Pretendard,"Noto Sans KR",sans-serif}}#shell>img{{display:block;width:100%}}</style></head>'
            f'<body><div id="shell"><img src="st-ws.webp" alt="">{mask}{body}</div></body></html>')
    (D / f'ft-link-{"on" if on else "off"}.html').write_text(page, encoding='utf-8')
    print('link', on)


link_page(True)
link_page(False)
