# 팬톡 설정 > 연동 화면 (fantalk.im/user/settings/integrations 현행 DOM 기반) + 블로그페이 연동 항목
# 현행 화면의 본문(main) 마크업·클래스를 그대로 쓰고(3bx.css), 바깥 헤더·좌측 아이콘 바만 단순 재현한다. 샘플 값만 사용.
from pathlib import Path
D = Path(__file__).parent / 'fantalk-src'
I = lambda p, c='': f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="{c}">{p}</svg>'
PATH = {
 'search': '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
 'down': '<path d="m6 9 6 6 6-6"/>', 'right': '<path d="m9 18 6-6-6-6"/>', 'plus': '<path d="M5 12h14"/><path d="M12 5v14"/>',
 'x': '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>', 'plug': '<path d="M12 22v-5"/><path d="M9 8V2"/><path d="M15 8V2"/><path d="M18 8v5a4 4 0 0 1-4 4h-4a4 4 0 0 1-4-4V8Z"/>',
 'phone': '<rect width="14" height="20" x="5" y="2" rx="2" ry="2"/><path d="M12 18h.01"/>',
 'ext': '<path d="M15 3h6v6"/><path d="M10 14 21 3"/><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>',
 'book': '<path d="M12 7v14"/><path d="M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3z"/>',
 'gear': '<path d="M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z"/><circle cx="12" cy="12" r="3"/>',
 'puzzle': '<path d="M15.39 4.39a1 1 0 0 0 1.68-.474 2.5 2.5 0 1 1 3.014 3.015 1 1 0 0 0-.474 1.68l1.683 1.682a2.414 2.414 0 0 1 0 3.414L19.61 15.39a1 1 0 0 1-1.68-.474 2.5 2.5 0 1 0-3.014 3.015 1 1 0 0 1 .474 1.68l-1.683 1.682a2.414 2.414 0 0 1-3.414 0L8.61 19.61a1 1 0 0 0-1.68.474 2.5 2.5 0 1 1-3.014-3.015 1 1 0 0 0 .474-1.68l-1.683-1.682a2.414 2.414 0 0 1 0-3.414L4.39 8.61a1 1 0 0 1 1.68.474 2.5 2.5 0 1 0 3.014-3.015 1 1 0 0 1-.474-1.68l1.683-1.682a2.414 2.414 0 0 1 3.414 0z"/>',
}
ic = lambda n, c='': I(PATH[n], c)
BTN = 'inline-flex items-center justify-center whitespace-nowrap rounded-full text-sm font-medium transition-colors border border-line bg-transparent hover:bg-fill-ghost-hover px-5 py-2 h-11 pointer-fine:md:h-9 pointer-fine:md:px-4'
LI = 'flex min-h-11 w-full items-center gap-3 px-3 py-2 text-left text-sm'
NAV = 'flex min-h-10 min-w-0 flex-1 items-center rounded-item px-2 py-1.5 text-desk-item text-default pointer-fine:md:min-h-8'
def navitem(t, active=False, icon=None):
    ico = f'<span class="mr-2 flex size-5 shrink-0 items-center justify-center text-light [&_svg]:size-5">{ic("search","size-4")}</span>' if icon else ''
    return f'<div><div class="flex w-full min-w-0 min-h-11 md:min-h-9"><a class="{NAV}{" bg-fill-light" if active else ""}">{ico}<span class="min-w-0 flex-1 truncate text-left font-medium">{t}</span></a></div></div>'
ROW = lambda name, st, dot: (f'<li class="min-w-0"><button class="{LI} outline-none hover:bg-fill-lighter"><span class="min-w-0 flex-1 truncate font-medium text-foreground">{name}</span>'
    f'<span class="inline-flex shrink-0 items-center gap-1.5 text-xs text-muted-foreground"><span class="h-2 w-2 shrink-0 rounded-full bg-current {dot}"></span><span>{st}</span></span>{ic("down","h-4 w-4 shrink-0 text-muted-foreground")}</button></li>')
ADD = lambda t: f'<li class="min-w-0"><button class="{LI} text-muted-foreground hover:bg-fill-lighter">{ic("plus","h-4 w-4 shrink-0")}<span class="min-w-0 flex-1 truncate">{t}</span></button></li>'
OK, OFF = 'text-success-strong', 'text-lighter'
SEC = lambda t, rows, extra='': f'<section class="min-w-0 space-y-2"><h2 class="text-base font-semibold text-foreground md:text-lg">{t}</h2><ul class="min-w-0 divide-y divide-line overflow-hidden rounded-lg border border-line">{rows}</ul>{extra}</section>'


TAGP, TAGO = 'border-transparent bg-primary text-primary-foreground', 'text-default border-line'
def appcard(on, stop=False, prep=False):
    tg = ('<div class="inline-flex items-center whitespace-nowrap rounded-full border font-medium px-2.5 py-0.5 text-[10px] ' + (TAGO if stop else TAGP) + '">' + ('꺼짐' if stop else ('연결됨' if prep else '사용 중')) + '</div>') if on else ('<div class="inline-flex items-center whitespace-nowrap rounded-full border font-medium px-2.5 py-0.5 text-[10px] ' + TAGO + '">연결 안 됨</div>')
    lines = ('<p class="text-sm text-muted-foreground">연결 상점 · 공구몰(sample)</p><p class="text-sm text-muted-foreground">sample.shop.blogpay.co.kr</p><p class="text-sm text-muted-foreground">연결 26. 12. 15. 오후 2:20</p>' if on
             else '<p class="text-sm text-muted-foreground">블로그페이 쇼핑몰의 주문 · 상품 정보를 팬톡 AI가 읽고, 주문 요청을 접수하거나 처리해요.</p>')
    box = ('<div class="space-y-1 rounded-lg border border-border/60 bg-muted/30 p-3" id="blogBox"><span class="min-w-0 break-words text-sm font-medium text-foreground">AI 업무 설정</span><p class="text-sm text-muted-foreground">AI가 처리할 업무와 처리 방식, 자동 처리 한도를 정해요. 저장하면 블로그페이 관리자에도 반영돼요.</p></div>') if on else ''
    onoff = (f'<button class="{BTN} flex-1 sm:flex-none" id="btnOn" style="background:#262626;color:#fff;border-color:#262626">팬톡AI 켜기</button>' if stop else f'<button class="{BTN} flex-1 sm:flex-none" id="btnOff">팬톡AI 끄기</button>')
    todo = '' if prep else f'<button class="{BTN} flex-1 sm:flex-none" id="btnTodo">해야 할 일</button>'
    btns = (('' if prep else onoff) + f'<button class="{BTN} flex-1 text-destructive sm:flex-none" id="btnUnlink">연결 해제</button><button class="{BTN} flex-1 sm:flex-none" id="btnTask">AI 업무 설정</button>' + todo +
            f'<a class="inline-flex h-11 flex-1 items-center justify-center gap-1 whitespace-nowrap rounded-md px-3 text-sm font-medium text-foreground sm:flex-none" id="btnOpen">블로그페이 관리자{ic("ext","h-3.5 w-3.5")}</a>') if on else \
           f'<button class="{BTN} flex-1 sm:flex-none" id="btnBlog" style="background:#262626;color:#fff;border-color:#262626">연결하기</button>'
    return (f'<li class="flex flex-col justify-between gap-3 rounded-lg border border-border bg-background p-4" id="blogCard"><div class="flex min-w-0 items-start gap-3">'
            f'<span class="flex h-9 w-9 shrink-0 items-center justify-center rounded-md border border-border text-muted-foreground">{ic("plug","h-4 w-4")}</span>'
            f'<div class="min-w-0 flex-1 space-y-1"><div class="flex flex-wrap items-center gap-2"><span class="min-w-0 break-words font-medium text-foreground">블로그페이</span>{tg}</div>{lines}</div></div>{box}'
            f'<div class="flex flex-wrap gap-2">{btns}</div></li>')

def page(on, custom=None, stop=False, prep=False):
    secs = (f'<section class="space-y-3" id="apps"><div class="min-w-0"><h2 class="text-base font-semibold text-foreground md:text-lg">외부 서비스 연동하기</h2>'
            f'<p class="mt-0.5 text-sm text-muted-foreground">연결할 서비스를 선택해 팬톡과 연동해요.</p></div>'
            f'<ul class="grid grid-cols-1 gap-3 sm:grid-cols-2">{appcard(on, stop, prep)}</ul></section>')
    if custom:
        secs = custom[1]
    crumb = f'<nav class="hidden md:flex items-center gap-2 text-sm mb-2"><a class="flex items-center gap-1.5 text-muted-foreground">{ic("gear","h-4 w-4")}<span class="font-medium">설정</span></a><div class="flex items-center gap-2">{ic("right","h-4 w-4 text-muted-foreground")}<a class="inline-flex min-h-10 items-center text-muted-foreground">워크스페이스</a></div><div class="flex items-center gap-2">{ic("right","h-4 w-4 text-muted-foreground")}<span class="text-foreground font-medium">연동</span></div></nav>'
    head = f'<h1 class="font-display text-xl sm:text-2xl font-bold tracking-tight leading-tight text-foreground">{custom[0] if custom else "연동"}</h1>'
    if custom:
        crumb = crumb.replace('>설정</span>','>팬톡AI</span>').replace('>워크스페이스</a>','>해야 할 일</a>').replace('>연동</span></div></nav>','>블로그페이</span></div></nav>')
    def li(t, act=False): return f'<div class="flex min-h-9 items-center rounded-lg px-3 text-sm {"bg-fill-light font-medium text-strong" if act else "text-default"}">{t}</div>'
    def grp(t): return f'<div class="flex min-h-9 items-center gap-1 px-1 pt-2 text-sm font-medium text-strong">{t}{ic("down","size-4 text-light")}</div>'
    lnb = (f'<aside id="lnb" style="width:290px;flex:none;padding:18px 12px 12px 8px;background:#fff"><h2 class="px-2 text-desk-title text-strong" style="font-size:20px;font-weight:700;margin-bottom:10px">워크스페이스 설정</h2>'
           + li('홈') + grp('채팅 운영') + li('채널') + li('웹챗 설치') + li('인사말·운영시간') + li('상담원 배정') + li('워크스페이스 정보')
           + grp('운영 관리') + li('웹챗 화면') + li('연동', not custom) + li('자동화') + li('대화 태그') + '</aside>')
    main = (f'<main class="flex min-h-0 min-w-0 flex-1 overflow-hidden rounded-card border border-line bg-surface-high" id="mainBox" style="background:#fff;border-radius:16px 0 0 0">{lnb}'
            f'<div class="min-w-0 flex-1"><div class="mx-auto max-w-5xl px-6 pt-5 pb-10" style="padding-left:40px"><div id="crumbBox">{crumb}</div><div class="space-y-6"><div>{head}</div>{secs}</div></div></div></main>')
    tabs = ''.join(f'<span style="padding:9px 22px;border-radius:999px;font-size:15px;{"background:#e8e8e8;font-weight:600;color:#262626" if i == 3 else "color:#777"}">{t}</span>' for i, t in enumerate(['응대', '지식관리', '팬톡AI', '설정']))
    top = (f'<header style="height:60px;display:flex;align-items:center;padding:0 12px;position:relative;flex:none" id="topbar"><div style="display:flex;align-items:center;gap:8px;border-radius:999px;background:#fff;padding:8px 16px;font-weight:700;font-size:17px"><span style="width:22px;height:22px;border-radius:6px;background:#5b4bdb;display:inline-block"></span>FanTalk {ic("down","size-4")}</div>'
           f'<div style="position:absolute;left:50%;transform:translateX(-50%);display:flex;gap:2px;border-radius:999px;background:#fff;padding:4px">{tabs}</div>'
           f'<div style="margin-left:auto;display:flex;align-items:center;gap:26px;font-size:15px;color:#555"><span style="background:#fff;border-radius:999px;padding:8px 16px;color:#999;white-space:nowrap;display:inline-flex;align-items:center;gap:6px">{ic("search","size-4")} 검색</span><span>체크리스트 0/3</span><span>팬톡헬프 <span style="background:#e8e8e8;border-radius:6px;padding:1px 6px;font-size:12px">⌘/</span></span><span>🔔</span></div></header>')
    def rl(t, act=False): return f'<div style="display:flex;flex-direction:column;align-items:center;gap:2px;padding:8px 0;width:64px;border-radius:10px;font-size:10px;white-space:nowrap;letter-spacing:-.04em;{"background:#e6e6e6;color:#262626" if act else "color:#777"}"><span style="font-size:20px">▥</span>{t}</div>'
    rail = ('<div id="rail" style="width:72px;flex:none;display:flex;flex-direction:column;align-items:center;padding-top:6px;gap:8px">' + rl('워크스페이스', True) + rl('조직') + rl('내 설정')
            + f'<div style="margin-top:auto;display:flex;flex-direction:column;align-items:center;gap:22px;padding-bottom:16px;color:#777">{ic("phone","size-5")}<span>?</span><span style="width:26px;height:26px;border-radius:50%;background:#ddd;font-size:12px;display:flex;align-items:center;justify-content:center">F</span>{ic("gear","size-5")}</div></div>')
    html = (f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><link rel="stylesheet" href="3bx.css"><style>html,body{{margin:0;padding:0}}body{{font-family:Pretendard,"Noto Sans KR","Noto Sans CJK KR",sans-serif;background:#efefef;color:#262626}}'
            f'html::-webkit-scrollbar,body::-webkit-scrollbar{{display:none}}#app{{display:flex;flex-direction:column;height:100vh}}#row{{display:flex;flex:1;min-height:0}}#row>main{{margin:0}}</style></head>'
            f'<body class="bg-surface"><div id="app">{top}<div id="row">{rail}{main}</div></div></body></html>')
    (D / (custom[2] if custom else f'ft-int-{"stop" if stop else ("prep" if prep else ("on" if on else "off"))}.html')).write_text(html, encoding='utf-8')

def todo():
    TH = 'px-3 py-2.5 text-left text-xs font-medium text-muted-foreground'
    def chip(t, c): return f'<span class="inline-flex items-center whitespace-nowrap rounded-full border px-2.5 py-0.5 text-xs font-medium {c}">{t}</span>'
    WAIT, DONE, SKIP = 'border-transparent bg-primary text-primary-foreground', 'text-success-strong border-line', 'text-default border-line'
    def row(i, dt, no, job, req, mode, st, act, note=''):
        return (f'<tr class="border-t border-line" id="t{i}"><td class="px-3 py-3 text-sm">{dt}</td><td class="px-3 py-3 text-sm">{no}</td><td class="px-3 py-3 text-sm font-medium text-foreground">{job}</td>'
                f'<td class="px-3 py-3 text-sm text-muted-foreground">{req}</td><td class="px-3 py-3 text-sm">{mode}</td><td class="px-3 py-3" id="s{i}">{st}</td><td class="px-3 py-3 text-sm" id="a{i}">{act}{note}</td></tr>')
    b1 = f'<button class="{BTN} mr-1" id="bDone{{i}}">완료</button><button class="{BTN}" id="bSkip{{i}}">처리 안 함</button>'
    rows = (row(1, '26. 12. 15. 오후 3:02', '2026121500123', '주문 전체취소', '단순 변심으로 전체 취소 요청', '요청 접수만', chip('해야 할 일', WAIT), b1.format(i=1))
          + row(2, '26. 12. 15. 오후 2:41', '2026121500098', '주문 정보 변경', '배송지 주소 변경 요청', '요청 접수만', chip('해야 할 일', WAIT), b1.format(i=2))
          + row(3, '26. 12. 15. 오전 11:20', '2026121500051', '환불 계좌 입력', '환불 계좌 등록 요청', '자동 처리', chip('완료', DONE), '<span class="text-muted-foreground">자동 처리</span>')
          + row(4, '26. 12. 14. 오후 5:12', '2026121400210', '교환/반품 신청', '반품 신청 요청', '요청 접수만', chip('완료', DONE), '<span class="text-muted-foreground">주문 조회로 확인되어 자동 완료</span>')
          + row(5, '26. 12. 14. 오후 1:30', '2026121400077', '주문 부분취소', '일부 상품 취소 요청', '요청 접수만', chip('처리 안 함', SKIP), '<span class="text-muted-foreground">판매자 선택</span>'))
    tbl = (f'<section class="space-y-3"><div class="flex flex-wrap items-center gap-2" id="tabs"><span class="inline-flex h-9 items-center rounded-full bg-primary px-4 text-sm font-medium text-primary-foreground">전체</span>'
           f'<span class="inline-flex h-9 items-center rounded-full border border-line px-4 text-sm text-default">해야 할 일 2</span><span class="inline-flex h-9 items-center rounded-full border border-line px-4 text-sm text-default">완료</span><span class="inline-flex h-9 items-center rounded-full border border-line px-4 text-sm text-default">처리 안 함</span></div>'
           f'<p class="text-sm text-muted-foreground" id="note">블로그페이에서 접수된 요청이에요. 판매자가 블로그페이 관리자에서 주문을 처리하면 팬톡이 주문 정보를 다시 확인해 «완료»로 바꿔요. 조회로 확인할 수 없으면 직접 선택해 주세요.</p>'
           f'<div class="overflow-x-auto rounded-lg border border-line"><table class="w-full" id="tbl"><thead><tr class="bg-fill-lighter"><th class="{TH}">접수 일시</th><th class="{TH}">주문번호</th><th class="{TH}">업무</th><th class="{TH}">요청 내용</th><th class="{TH}">처리 방식</th><th class="{TH}">상태</th><th class="{TH}">처리</th></tr></thead><tbody>{rows}</tbody></table></div></section>')
    page(True, ('해야 할 일 · 블로그페이', tbl, 'ft-todo.html'))
todo()
page(True); page(False); page(True, None, True); page(True, None, False, True); print('ok')
