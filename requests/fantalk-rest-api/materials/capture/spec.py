# spec.json 생성 (마커 = 약관·고지 문구 위치만). 실행 위치: requests/fantalk-rest-api
import json
M=json.load(open('materials/capture/marks.json'))
def mk(n, opens=None): return [dict(m, **({'opens':opens[m['n']]} if opens and m['n'] in opens else {})) for m in M[n]]
S=lambda n: f'screens/{n}.webp'
Q=lambda k,v: {"k":k,"v":v}
copy=lambda t,c: {"t":t,"copy":c}
INTRO_ONLY="번호는 약관·고지 문구가 들어가는 위치에만 표시했습니다."

scr001={"id":"scr001","tab":"SCR-001 연동 설정","icon":"link","title":"팬톡 AI 연동","menuPath":"환경설정 > 연동설정 > 팬톡 AI 연동","kind":"new",
 "intro":["팬톡 화면정의서 SCR-001 구성을 블로그페이 관리자 UI(환경설정 > 연동설정)에 옮겼습니다. "+INTRO_ONLY,{"t":"사장님 오더(판매점 관리자 내 설정 화면 제외)에 따라 이 화면의 유지 여부는 별도로 정합니다.","warn":True}],
 "devices":{"pc":{"states":[
  {"id":"default","label":"팬톡 AI 연동","image":S('a-scr001'),"marks":mk('a-scr001',{3:'alert-withdraw'})},
  {"id":"alert-withdraw","label":"동의 철회","group":"알림","image":S('a-scr001-alert'),"marks":mk('a-scr001-alert'),
   "annotations":[{"n":1,"title":"알림 - 동의 철회","lines":[copy("알림 문구","약관 동의를 철회하면 팬톡 AI 연동이 함께 꺼지고, 팬톡의 주문 조회와 처리 요청이 바로 중단됩니다.\n철회하시겠습니까?")]},{"n":2,"title":"버튼 - 동의 철회","lines":["알림이 뜨는 버튼"]}]}]},"mobile":None},
 "annotations":[
  {"n":1,"title":"안내 상자","lines":["팬톡 기획서 1-2의 12항(관리자 상담창과의 관계)을 안내 상자로 노출",copy("안내 문구","- 연동을 사용하면 상점 구매자의 문의에 팬톡 AI가 답합니다. 답하려고 주문 정보를 조회하고, 구매자가 요청한 취소·반품 접수 등을 처리합니다.\n- 관리자 화면의 팬톡 상담창(블로그페이 고객센터와 판매자의 상담)은 이 설정과 관계없이 그대로 운영됩니다.")]},
  {"n":2,"title":"약관 동의","lines":["화면정의서 «정보 공유 동의»를 «약관 동의»로 표기. 동의 여부·약관 판본·동의 시각·동의한 관리자(마스킹) 노출",{"t":"[동의 내용 보기] : 동의한 판본의 약관 전문 팝업","go":{"sheet":"terms","label":"약관 전문"}}]},
  {"n":3,"title":"버튼 - 동의 철회","lines":["확인 알림 후 약관 동의와 연동을 함께 끔"],"opens":"alert-withdraw"}],
 "blocks":{"policyHtml":"policy/admin.html",
  "flow":[{"label":"연동 사용함 선택","sheet":"scr001","state":"default","n":2},{"label":"약관 동의 창","sheet":"scr002","state":"default","n":1},{"label":"약관 전문 확인","sheet":"terms","state":"default","n":2},{"label":"필수 동의 후 연동 켜기","sheet":"scr002","state":"default","n":3},{"label":"동의 이력 기록","sheet":"scr001","state":"default","n":2}],
  "questions":[Q("쟁점 6 · 사장님 오더","판매점 관리자 내 설정 화면 제외 오더가 <strong>이 화면(사용 여부·약관 동의만 있는 화면)</strong>까지 포함하는지. 제외되면 판매자 위탁 동의를 받을 위치를 다시 정해야 함"),
               Q("쟁점 2 · 재위탁 변경","재수탁자(AI사)가 바뀔 때 <strong>재동의</strong>를 받을지, <strong>통지 + 해지권</strong>으로 갈지")]}}

scr002={"id":"scr002","tab":"SCR-002 동의 창","icon":"shield","title":"팬톡 AI 연동 동의","menuPath":"환경설정 > 연동설정 > 팬톡 AI 연동 > 사용함 선택","kind":"new",
 "intro":["연동을 켤 때 뜨는 동의 창입니다. 화면정의서 SCR-002 구성(약관 요약 · 고지 자리 · 필수 동의 2개 · 판본)을 따르고 블로그페이 관리자 팝업 형식으로 옮겼습니다. "+INTRO_ONLY],
 "devices":{"pc":{"states":[{"id":"default","label":"동의 창","image":S('a-scr002'),"marks":mk('a-scr002')}]},"mobile":None},
 "annotations":[
  {"n":1,"title":"약관 요약","lines":["팬톡 기획서 1-2 약관 항목을 6줄로 요약. «광고·분석·AI 학습에 쓰지 않습니다»는 약관 제5조 제2항과 같은 내용 (쟁점 4)"]},
  {"n":2,"title":"개인정보 처리업무 위탁 안내","lines":["화면정의서의 «위탁·제3자 제공 고지 자리». 판매자 → ㈜유디아이디 위탁, AI 5개사 재위탁·국외 이전을 표로 고지 (쟁점 1·2)",copy("안내 문구","구매자 개인정보의 처리자는 판매자(상점)이며, 연동을 사용하면 아래 업무를 ㈜유디아이디(팬톡)에 맡기게 됩니다."),"{{이전 국가는 팬톡 회신 후 기재}}"]},
  {"n":3,"title":"(필수) 이용약관 및 위탁 동의","lines":["화면정의서 «정보 공유 동의»를 약관·위탁(재위탁·국외 이전 포함) 동의로 변경",copy("동의 문구","(필수) 팬톡 AI 상담 연동 서비스 이용약관 및 개인정보 처리업무 위탁(재위탁·국외 이전 포함)에 동의합니다."),{"t":"[전문보기] : 약관 전문 팝업","go":{"sheet":"terms","label":"약관 전문"}}]},
  {"n":4,"title":"(필수) 관리자 비밀번호 보관 동의","lines":["현행 연결 방식(팬톡이 관리자 비밀번호 보관)을 쓰는 동안만 노출. CS API로 전환하면 삭제 (쟁점 3)",copy("동의 문구","(필수) 블로그페이 관리자 비밀번호를 팬톡이 암호화해 보관하는 데 동의합니다. (CS API 연동 전까지)"),{"t":"[전문보기] : 약관 제8조","go":{"sheet":"terms","n":7,"label":"제8조"}}]},
  {"n":5,"title":"약관 판본","lines":["동의 기록에 판본을 남김. 약관 본문이 바뀌면 판본을 올리고 재동의"]}],
 "blocks":{"policyHtml":"policy/admin.html",
  "questions":[Q("쟁점 1 · 법적 구조","블로그페이·팬톡(같은 법인) 사이 이동을 내부 처리로 보고 <strong>판매자 → 유디아이디 위탁</strong>으로 정리해도 되는지"),
               Q("쟁점 3 · 관리자 비밀번호","팬톡이 블로그페이 관리자 비밀번호를 보관하는 것이 ISMS 인증·권한관리 통제상 허용되는지. 불가하면 <strong>CS API 전환 후 오픈</strong>")]}}

T=[("쟁점 6 · 직접 처리 범위","제3조 제3항","«회사가 정한 처리 종류»로 써서 기능별 허용(화면정의서 SCR-011)·일괄 처리(사장님 오더) 어느 쪽이든 문구를 바꾸지 않아도 되게 함"),
   ("쟁점 1 · 위탁 구조","제5조","판매자가 구매자 정보 처리업무를 회사에 위탁하는 구조. 처리 항목은 팬톡 기획서 1-1 «AI에게 넘기는 주문 정보» 기준"),
   ("쟁점 4 · 목적 외 이용 금지","제5조 제2항","광고·분석·AI 학습 금지. 이 조건이 깨지면 위탁이 아니라 제3자 제공이 됨"),
   ("쟁점 5 · 3차 처리 정보","제5조 표 3행","변경 배송지·환불계좌 등 3차 처리에서 새로 다루는 정보. 팬톡 회신 후 확정"),
   ("쟁점 2 · 재위탁·국외 이전","제6조","AI 5개사 재위탁에 판매자 동의를 받는 근거 조항. 변경 시 통지 + 해지권"),
   ("쟁점 7 · 자동화된 결정","제7조 제3항","처리 불가 시 사람(판매자·상담원) 연결 경로를 두어 완전 자동화 결정에서 벗어나게 함"),
   ("쟁점 3 · 인증 정보","제8조","CS API 인증키 원칙 + 전환 전 비밀번호 한시 보관 단서. CS API 전환 후 오픈하면 단서 삭제"),
   ("쟁점 5 · 보관·파기","제9조","위탁 종료 시 파기 원칙. 보관 기간은 팬톡 회신 후 기재. 분쟁 기록 3년 보존 의무는 판매자"),
   ("쟁점 9 · 상점 약관·방침","제10조 제1항","상점 이용약관·개인정보처리방침에 위탁·국외 이전 공개 의무와 블로그페이 기본 문구 제공"),
   ("쟁점 10 · 손해배상","제11조","회사 귀책은 배상, 판매자 등록 정보 오류는 면책. 약관규제법상 고의·중과실 면책 불가")]
terms={"id":"terms","tab":"약관 전문","icon":"book","title":"팬톡 AI 상담 연동 서비스 이용약관","menuPath":"SCR-002 [전문보기] · SCR-001 [동의 내용 보기]","kind":"new",
 "intro":["판매자가 동의하는 약관 전문입니다. 번호는 ISMS·법무 확인이 필요한 조항입니다. 노란 칸 [ ]은 팬톡 회신 후 채울 값입니다."],
 "devices":{"pc":{"states":[{"id":"default","label":"약관 전문","image":S('a-terms'),"marks":mk('a-terms')}]},"mobile":None},
 "annotations":[{"n":i+1,"title":f"{a} ({b})","lines":[c]} for i,(a,b,c) in enumerate(T)],
 "blocks":{"policyHtml":"policy/terms.html",
  "questions":[Q("팬톡 회신 대기","AI 5개사 <strong>이전 국가·연락처</strong>, 상담 기록 <strong>보관 기간</strong>, 3차 처리 정보 <strong>항목</strong>, 상담 기록 <strong>다운로드</strong> 제공 여부"),
               Q("약관 체계","블로그페이에 쇼핑몰 서비스 전반 약관이 공개되어 있지 않아 <strong>독립 약관</strong>으로 작성. 판매자↔유디아이디 기존 위탁 근거 문서가 있으면 그 부속 약관으로 둘지 확인")]}}

scr003={"id":"scr003","tab":"SCR-003 상점 연결","icon":"link","title":"블로그페이 상점 연결","menuPath":"팬톡 > 블로그페이 상점 연결 (fantalk.im/start/blogpay)","kind":"extend",
 "intro":["팬톡 현행 화면(2026.12.07 캡처)에 바꿀 문구만 넣었습니다. "+INTRO_ONLY,"위탁 동의는 블로그페이 관리자(SCR-002)에서 받으므로, 이 화면에는 비밀번호 보관 동의만 남기거나 CS API 전환 후 삭제합니다."],
 "devices":{"pc":None,"mobile":{"states":[{"id":"default","label":"상점 연결","image":S('f-scr003'),"marks":mk('f-scr003')}]}},
 "annotations":[
  {"n":1,"title":"처리 범위 안내","lines":["현행 «주문 조회와, 사장님이 허용한 배송지·연락처·배송 요청사항 변경만 합니다. 결제·환불은 하지 않습니다.»를 약관 기준 문구로 변경 (쟁점 6)",copy("변경 문구","주문 조회와 구매자 요청 접수·처리를 합니다. 처리 범위는 블로그페이 관리자에서 동의한 약관을 따릅니다.")]},
  {"n":2,"title":"(필수) 자격 보관 동의","lines":["팬톡 쪽 판매자 동의. 문구를 바꾸면 판본 v1 → v2. CS API 전환 후에는 항목 삭제 (쟁점 3)","현행 v1 : «(필수) 비밀번호를 암호화해 보관하고, 고객 문의에 답할 때 주문 조회에만 씁니다. 언제든 연결을 끊으면 지웁니다.»",copy("변경 문구(v2)","(필수) 블로그페이 관리자 비밀번호를 암호화해 보관하고, 구매자 문의 응대를 위한 주문 조회에만 씁니다. 연결을 끊거나 블로그페이 CS API 연동으로 바뀌면 바로 지웁니다.")]}],
 "blocks":{"policyHtml":"policy/fantalk.html",
  "questions":[Q("쟁점 3 · 오픈 시점","CS API 전환 <strong>전</strong>에 열면 비밀번호 보관 동의(v2)가 필요하고, <strong>후</strong>에 열면 동의 항목 삭제. 팬톡 전환 일정 확인 필요")]}}

scr008={"id":"scr008","tab":"SCR-008 고객 대화","icon":"phone","title":"고객 대화 · 본인 확인","menuPath":"구매자 > 상점 대화 링크 > 팬톡 웹챗","kind":"extend",
 "intro":["팬톡 현행 웹챗(2026.12.07 캡처)에 화면정의서 SCR-008 대화를 재현하고 바꿀 문구만 넣었습니다. "+INTRO_ONLY,"구매자에게는 체크 동의 없이 고지합니다 (쟁점 8). 상점명 wishnote는 샘플입니다."],
 "devices":{"pc":None,"mobile":{"states":[
  {"id":"default","label":"고객 대화","image":S('f-scr008'),"marks":mk('f-scr008',{3:'notice'})},
  {"id":"notice","label":"AI 상담 안내","group":"팝업","image":S('f-scr008-notice'),"marks":mk('f-scr008-notice'),
   "annotations":[
    {"n":1,"title":"처리하는 자","lines":["개인정보처리자 = 상점, 수탁자 = ㈜유디아이디(팬톡). 상점명 치환 (쟁점 1)"]},
    {"n":2,"title":"처리 목적·항목","lines":["상점 개인정보처리방침 제1조 «AI 상담» 행과 같은 내용"]},
    {"n":3,"title":"국외 이전","lines":["제28조의8 제2항 공개 항목(이전받는 자·국가·시기·방법·보유기간·이전 항목) 요약","{{국가·연락처·보유기간은 팬톡 회신 후 기재}}"]},
    {"n":4,"title":"국외 이전 거부 방법","lines":["거부 방법과 효과(AI 답변 미제공)를 함께 고지 (쟁점 8)",copy("안내 문구","AI 상담 대신 [상담원 연결] 또는 상점 1:1 문의를 이용해 주세요. 이 경우 AI 답변은 제공되지 않아요.")]},
    {"n":5,"title":"AI 학습·보관","lines":["학습 미사용(쟁점 4), 보관 기간(쟁점 5)"]},
    {"n":6,"title":"AI 답변 오류 신고","lines":["개인정보 처리방침 작성지침(2026.4)의 AI 부적절 답변 신고 방법 안내"]}]}]}},
 "annotations":[
  {"n":1,"title":"본인 확인 카드 안내문","lines":["휴대폰 번호의 이용 목적을 밝힘",copy("변경 문구","주문 확인을 위해 휴대폰 번호를 인증해 주세요. 인증한 번호는 주문자 정보와 대조하는 데에만 쓰여요.")]},
  {"n":2,"title":"하단 고지","lines":["현행 «문의 접수 시 이용약관 및 개인정보처리방침에 따라 정보가 수집·이용되며…»를 교체",copy("고지 문구","이 상담은 [상점명]이 ㈜유디아이디(팬톡)에 맡겨 AI가 답변하며, 답변을 만들기 위해 일부 주문 정보가 국외 AI 업체에 전달됩니다. 이용약관 · 개인정보처리방침 · AI 상담 안내"),
   {"t":"이용약관 → 상점 이용약관","go":{"sheet":"shop-terms","label":"상점 이용약관"}},{"t":"개인정보처리방침 → 상점 개인정보처리방침","go":{"sheet":"shop-privacy","label":"상점 개인정보처리방침"}}]},
  {"n":3,"title":"링크 - AI 상담 안내","lines":["클릭 시 AI 상담 개인정보 처리 안내 팝업"],"opens":"notice"}],
 "blocks":{"policyHtml":"policy/buyer.html",
  "questions":[Q("쟁점 8 · 구매자 고지 방식","체크 동의 없이 고지로 처리해도 되는지. 특히 국외 이전에 <strong>계약 이행 목적 위탁 + 처리방침 공개</strong> 경로를 적용할 수 있는지"),
               Q("팬톡 확인","고지 문구의 <strong>상점명 치환</strong>, 하단 링크를 <strong>상점 약관·방침</strong>으로 바꿀 수 있는지")]}}

shop_terms={"id":"shop-terms","tab":"이용약관","icon":"book","title":"상점 이용약관","menuPath":"쇼핑몰 > 하단 이용약관 (/userpage/agree_detail)","kind":"extend",
 "intro":["상점 기본 이용약관(전자상거래 표준약관)에 제4조의2(AI 상담 서비스)를 신설합니다. 파란 테두리가 추가분입니다."],
 "devices":{"pc":{"states":[{"id":"default","label":"이용약관","image":S('s-terms'),"marks":mk('s-terms')}]},"mobile":None},
 "annotations":[
  {"n":1,"title":"제4조의2 ① AI 상담 제공·위탁","lines":["AI 상담 제공 사실과 수탁자(㈜유디아이디(팬톡))를 밝힘 (쟁점 1·9)"]},
  {"n":2,"title":"제4조의2 ③ 처리 요청의 효력","lines":["AI 상담을 통한 취소·반품·교환 요청은 구매자 확인 후에만 처리하고, 직접 요청과 같은 효력 (쟁점 7)"]},
  {"n":3,"title":"제4조의2 ④ 답변과 약관의 관계","lines":["AI 답변이 운영정책·약관과 다르면 운영정책·약관을 따르되, 잘못된 안내로 생긴 손해는 상점이 관계법령에 따라 책임 (쟁점 10)","{{소비자에게 불리한 조항으로 보일 수 있어 법무 확인 필요}}"]},
  {"n":4,"title":"제4조의2 ⑤ 대체 수단","lines":["AI 상담 대신 상담원 연결·1:1 문의·고객센터 이용 가능 (쟁점 8 거부 방법과 연결)"]}],
 "blocks":{"policyHtml":"policy/shop.html","questions":[Q("쟁점 9 · 개정 방식","판매자 명의 약관에 블로그페이가 <strong>기본 문구로 일괄 추가</strong>해도 되는지, 7일 전 공지는 누가 하는지")]}}

shop_priv={"id":"shop-privacy","tab":"개인정보처리방침","icon":"shield","title":"상점 개인정보처리방침","menuPath":"쇼핑몰 > 하단 개인정보처리방침 (/userpage/agree_detail1)","kind":"extend",
 "intro":["상점 기본 개인정보처리방침에 AI 상담 관련 행·조항을 추가합니다. 파란 테두리가 추가분이며, 회색 띠는 중간 생략 구간입니다.","본부장 회의의 «블로그페이 방침 반영» 중 구매자 대상 반영처가 이 문서입니다. 블로그페이 본사 방침(판매자 대상)은 변경하지 않습니다."],
 "devices":{"pc":{"states":[{"id":"default","label":"개인정보처리방침","image":S('s-privacy'),"marks":mk('s-privacy')}]},"mobile":None},
 "annotations":[
  {"n":1,"title":"목차 추가","lines":["5-2. 개인정보의 국외 이전 / 5-3. AI 상담에 관한 사항"]},
  {"n":2,"title":"제1조 AI 상담 행 추가","lines":["AI 상담 · 필수 · 휴대전화번호(본인 확인), 상담 내용 · 문의 응대, 주문 조회 및 주문 처리 요청"]},
  {"n":3,"title":"제5조 위탁 행 추가","lines":["㈜유디아이디(팬톡) 위탁 1행 + AI 5개사 재위탁 1행. 재위탁 표기는 블로그페이 본사 방침 «(BGF네트웍스를 통한 재위탁)» 방식을 따름 (쟁점 1·2)"]},
  {"n":4,"title":"제5조의2 국외 이전 신설","lines":["제28조의8 제2항 공개 항목을 표로 기재 (쟁점 8)","{{국가·연락처·보유기간은 팬톡 회신 후 기재}}"]},
  {"n":5,"title":"국외 이전 거부 방법","lines":[copy("문구","국외 이전을 원하지 않는 고객은 AI 상담 대신 상담원 연결 또는 1:1 문의를 이용할 수 있으며, 이 경우 AI 답변은 제공되지 않습니다.")]},
  {"n":6,"title":"제5조의3 AI 상담에 관한 사항 신설","lines":["AI 학습 미사용(쟁점 4), 상담 기록 보관 기간(쟁점 5), 부적절 답변 신고 방법 (작성지침 2026.4)"]}],
 "blocks":{"policyHtml":"policy/shop.html","questions":[Q("쟁점 8 · 국외 이전 근거","동의 없이 <strong>처리방침 공개</strong>로 국외 이전을 처리할 수 있는지(제28조의8 제1항 제3호 가목)"),Q("쟁점 9 · 노출 조건","팬톡 AI 연동 <strong>사용 중인 상점에만</strong> 추가분을 노출할 수 있는지(개발 확인)")]}}

spec={"title":"팬톡 AI 연동 약관·고지 기획 (가안)","version":"1.0","date":"2026-12-07",
 "revisions":[{"version":"v1.0","date":"2026-12-07","reason":"-","changes":"최초 작성 (ISMS 검토 전 가안)","author":"최수빈","reviewer":"-"}],
 "chapters":[
  {"id":"overview","title":"개요","icon":"grid","sheets":[{"id":"overview-doc","type":"document","title":"개요","sections":[
    {"title":"개정이력","kind":"revisions","open":True},{"title":"작업 범위","kind":"html","htmlFile":"policy/ov-scope.html","open":True},
    {"title":"개인정보 처리 구조 (제안)","kind":"html","htmlFile":"policy/ov-structure.html","open":True},{"title":"약관·고지 노출 위치","kind":"html","htmlFile":"policy/ov-place.html","open":True},
    {"title":"쟁점 (ISMS·법무 확인)","kind":"html","htmlFile":"policy/ov-issues.html","open":True},{"title":"팬톡 확인 요청","kind":"html","htmlFile":"policy/ov-ask.html","open":False}]}]},
  {"id":"ch-admin","title":"블로그페이 관리자","icon":"layout","sheets":[scr001,scr002,terms]},
  {"id":"ch-fantalk","title":"팬톡 판매자","icon":"link","sheets":[scr003]},
  {"id":"ch-buyer","title":"구매자 웹챗","icon":"phone","sheets":[scr008]},
  {"id":"ch-shop","title":"상점 약관·방침","icon":"policy","sheets":[shop_terms,shop_priv]}]}
json.dump(spec,open('v1.0/spec.json','w'),ensure_ascii=False,indent=1);print('ok')
