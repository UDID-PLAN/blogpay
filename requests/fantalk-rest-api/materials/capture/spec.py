# spec.json 생성. 실행 위치: requests/fantalk-rest-api
import json, re
M=json.load(open('materials/capture/marks.json'))
def mk(n, opens=None): return [dict(m, **({'opens':opens[m['n']]} if opens and m['n'] in opens else {})) for m in M[n]]
S=lambda n: f'screens/{n}.webp'
Q=lambda k,v: {"k":k,"v":re.sub(r"</?strong>","",v)}
cp=lambda t,c: {"t":t,"copy":c}
GOTO=lambda label,state: {"t":"클릭 시 이동 → ","go":{"sheet":"bp-terms","state":state,"label":label}}

T1='팬톡 AI 연동'
P9="이 서비스는 ㈜유디아이디(블로그페이·팬톡)에 처리를 맡기며, 답변을 만들기 위해 Google LLC, OpenAI, Cohere, OpenRouter, Anthropic 등 외부 AI 업체에 일부 정보가 국외로 전달될 수 있습니다. 자세한 내용은 아래 [전문 보기]에서 확인할 수 있습니다."
P_ALL="- 연동을 켜면 상점 구매자의 문의에 팬톡 AI가 답합니다. 답하려고 주문 정보를 조회합니다.\n- 조회하는 정보: 주문·배송·결제(입금) 상태, 상품 정보, 회원 혜택, 상점 운영 정책. 받는 사람 주소·연락처는 AI 답변에 쓰이지 않습니다.\n- 구매자가 문자로 인증한 휴대폰 번호는 주문자 번호와 대조하는 데만 씁니다.\n- 문의 답변, 주문자 본인 확인, 구매자 요청 접수에만 씁니다. 광고·분석에 쓰지 않습니다.\n- 처음에는 구매자 요청을 접수해 판매자에게 전달만 합니다. 팬톡이 직접 처리하려면 처리 종류마다 따로 허용해야 합니다.\n- 답변을 만들 때 외부 AI 모델을 씁니다. 모델에는 위 조회 정보 범위만 넘깁니다.\n- 연동을 끄면 팬톡은 조회를 멈추고 맡긴 자격 정보를 지웁니다. 언제든 끌 수 있으며, 끄는 즉시 팬톡의 조회·처리 요청이 거절됩니다.\n- "+P9
scr001={"id":"bp-set","tab":T1,"title":T1,"menuPath":"환경설정 > 연동설정 > 팬톡 AI 연동","kind":"new","intro":["판매자가 팬톡 AI 연동을 켤 때 뜨는 동의 창입니다. 안내 문구를 변경합니다."],
 "devices":{"pc":{"states":[
  {"id":"consent","label":"팬톡 AI 연동 동의","image":S('a-scr002'),"marks":[dict(m,pin='right') for m in mk('a-scr002')],
   "annotations":[
    {"n":1,"title":"안내 문구 전체 - 수정 제안","lines":["현행 : 번호 목록 9항(9항 «위탁·제3자 제공 고지 문구 자리» 문구 미작성)",cp("제안 문구",P_ALL),"블로그페이 환경설정 안내 박스(상단 노란 안내와 같은 스타일)로 교체, 항목 앞 «-» 표기","{{수정 제안 : 안내 문구를 위 문구로 교체. 위탁(㈜유디아이디)과 재위탁·국외 이전(AI 업체)을 마지막 항목에 고지}}"]},
    {"n":2,"title":"전문 보기","lines":[GOTO("서비스 이용약관","default")]}]}]},"mobile":None},
 "annotations":[],
 "blocks":{
  "questions":[Q("내부 결정 · 화면 유지 여부","판매점 관리자 내 설정 화면 제외 방침에 <strong>이 화면</strong>이 포함되는지. 제외 시 판매자 위탁 동의 위치 재검토 필요"),Q("ISMS ① 처리 관계","블로그페이·팬톡(같은 법인) 간 이동을 내부 처리로 보고 <strong>판매자 → ㈜유디아이디 위탁</strong>으로 정리해도 되는지, 제3자 제공으로 보아야 하는지"),Q("ISMS 보조 · 관리자 비밀번호","비밀번호 없이 연결하는 방식(API)으로 <strong>전환하기 전 기간</strong>에 한해 팬톡의 관리자 비밀번호 보관을 허용할 수 있는지. 불가 시 전환 후 오픈"),Q("법무 · 재수탁자 변경","재수탁자 변경 시 <strong>재동의</strong> 또는 <strong>통지 + 해지권</strong>"),Q("팬톡 회신","호출 업체·이전 국가·연락처, AI사 계약의 <strong>학습 미사용 조항</strong>(동의 창 4항에 «AI 학습 미사용» 문구를 추가할지 결정하는 근거)")]}}

bp_terms={"id":"bp-terms","tab":"이용약관","title":"팬톡 AI 상담 연동 서비스 이용약관","menuPath":"환경설정 > 연동설정 > 팬톡 AI 연동 > 동의 창 [전문보기]","kind":"new","intro":["동의 창 [전문 보기]로 열리는 판매자용 이용약관과 관리자 비밀번호 보관 동의 전문입니다."],
 "devices":{"pc":{"states":[
  {"id":"default","label":"서비스 이용약관","html":"pages/bp-terms.html", "css": "pages/page.css"},
  {"id":"pw","label":"관리자 비밀번호 보관 동의 (가안)","html":"pages/bp-pw.html", "css": "pages/page.css",
   "annotations":[{"n":1,"title":"확인 필요","lines":["{{팬톡의 블로그페이 관리자 비밀번호 보관 허용 여부 ISMS 확인}}"]}]}]},"mobile":None},
 "annotations":[],
 "blocks":{"questions":[
  Q("내부 결정 · 직접 처리 허용 방식","<strong>안 1(회사 일괄)</strong> 또는 <strong>안 2(회원이 처리 종류별 선택)</strong>. 안 2는 처리 종류별 사용 방식과 금액 한도를 설정하는 구조"),
  Q("내부 결정 · 약관 체계","문자 서비스 이용약관 외에 팬톡 연동을 규율하는 공개 약관이 없어 독립 약관으로 작성. 판매자↔㈜유디아이디 기존 위탁 근거 문서가 있으면 그 <strong>부속 약관</strong>으로 둘지"),
  Q("내부 결정 · 시행일","약관 시행일 [ ]"),
  Q("팬톡 회신 · 보관 기간","기록별(상담 기록·처리 이력·분쟁 기록·거래 기록) <strong>보관 주체·기산점·기간</strong>. 현행 팬톡 방침은 웹챗 기록 계약 종료 후 30일·백업 37일, 블로그페이 방침은 소비자 분쟁 기록 3년·거래 기록 5년"),
  Q("팬톡 회신 · 이전·처리 항목","제5조 1항 ③ <strong>3차 처리 항목</strong>, 제6조 사별 <strong>이전 국가·연락처</strong>, AI사 <strong>학습 미사용 계약</strong> 여부")]}}

bp_priv={"id":"bp-privacy","tab":"개인정보처리방침","title":"블로그페이 개인정보처리방침","menuPath":"블로그페이 > 하단 개인정보처리방침 (blogpay.co.kr/submenu/payapp/member.html?tab=2)","kind":"extend","intro":["블로그페이 개인정보처리방침에 팬톡 AI 연동 관련 내용을 추가합니다."],
 "devices":{"pc":{"states":[{"id":"default","label":"개인정보처리방침","html":"pages/bp-privacy.html","css":"pages/page.css"}]},"mobile":None},
 "annotations":[
  {"n":1,"title":"제1조 개인정보의 처리 목적 - 4호 추가","lines":[cp("신설 문구","4.팬톡 AI 상담 연동 서비스 제공\n팬톡 AI 상담 연동을 위한 상점 연결 및 주문 조회, 연동 동의 기록 관리를 목적으로 개인정보를 처리합니다."),"판매자 약관 제8조 2항(관리자 비밀번호 한시 보관)을 유지하는 동안 적용. 비밀번호 없는 연동 방식으로 전환하면 목적 재검토"]},
  {"n":2,"title":"제5조 개인정보처리 위탁 - 표 행 추가","lines":["수탁업체 : ㈜유디아이디(팬톡) / 위탁업무 내용 : 구매자 문의 응대(AI 상담), 주문 조회 및 처리 요청 접수","수탁업체 : (㈜유디아이디(팬톡)를 통한 재위탁) Google LLC, OpenAI, Cohere, OpenRouter, Anthropic / 위탁업무 내용 : AI 답변 생성","재위탁 표기는 현행 «(BGF네트웍스를 통한 재위탁)» 방식을 따름","{{확인 필요(ISMS ①) : 같은 법인(블로그페이·팬톡) 간 이동을 위탁으로 표기하는 것이 적정한지, 본사 방침에 반영하지 않아도 되는지}}"]},
  {"n":3,"title":"제5조의2 개인정보의 국외 이전 (신설)","lines":[cp("신설 문구","회사는 AI 상담 답변 생성을 위하여 아래와 같이 개인정보 처리업무를 국외에 위탁합니다.\n- 이전받는 자(연락처) : Google LLC, OpenAI, Cohere, OpenRouter, Anthropic [각 사 연락처]\n- 이전 국가 : [ ]\n- 이전 항목 : 상담 내용, 주문 정보(이름·주소·연락처 제외)\n- 이전 시기·방법 : AI 상담 답변 생성 시 네트워크를 통해 전송\n- 이용 목적·보유기간 : AI 답변 생성 / [처리 후 즉시 삭제 또는 ○일]\n국외 이전을 원하지 않는 회원은 블로그페이 관리자에서 팬톡 AI 연동을 사용안함으로 설정할 수 있으며, 이 경우 AI 상담은 제공되지 않습니다."),"{{확인 필요(ISMS ②) : 본사 방침에 국외 이전 고지가 필요한지(구매자 동의·고지와 별개)}}"]},
  {"n":4,"title":"노란 음영 - 팬톡 회신 후 입력","lines":["제5조의2 이전받는 자 연락처, 이전 국가, 이용 목적·보유기간"]}],
 "blocks":{"questions":[
  Q("ISMS · 반영 여부","위 변경안(제1조 4호, 제5조 위탁 행, 제5조의2)을 <strong>블로그페이 개인정보처리방침에 반영하는 것이 적정한지</strong>. 반영하지 않아도 되는 경우 이 변경안 삭제"),
  Q("ISMS ① 처리 관계","블로그페이→팬톡 이동을 <strong>위탁</strong>으로 표기할지, 제3자 제공 등 다른 구조로 볼지. 같은 법인 내 이동이라 본사 방침에 수탁업체로 적지 않아도 되는지"),
  Q("ISMS ② 국외 이전 고지","본사 방침의 국외 이전 고지가 구매자 동의·고지(상점 방침·웹챗)와 별개로 필요한지"),
  Q("팬톡 회신","이전 국가, 각 사 연락처, 국외 이전 보유기간"),
  Q("내부 결정 · 시행일","시행일·변경공고일 [ ] (시행 7일 전 공고)")]}}

T3='블로그페이 상점 연결'
scr003={"id":"seller","tab":T3,"title":T3,"menuPath":"팬톡 > 블로그페이 상점 연결 (fantalk.im/start/blogpay)","kind":"extend","intro":["팬톡의 블로그페이 상점 연결 화면에 처리 범위 안내와 자격 보관 동의 문구를 추가합니다."],
 "devices":{"pc":None,"mobile":{"states":[{"id":"default","label":"상점 연결","image":S('f-scr003'),"marks":mk('f-scr003')}]}},
 "annotations":[
  {"n":1,"title":"처리 범위 안내","lines":[cp("변경 문구","주문 조회와 구매자 요청 접수·처리를 합니다. 처리 범위는 블로그페이 관리자에서 동의한 약관을 따릅니다.")]},
  {"n":2,"title":"(필수) 자격 보관 동의","lines":[cp("변경 문구(v2)","(필수) 블로그페이 관리자 비밀번호를 암호화해 보관하고, 구매자 문의 응대를 위한 주문 조회에만 씁니다. 연결을 끊거나 비밀번호 없이 연결하는 방식으로 바뀌면 바로 지웁니다."),"비밀번호 없이 연결하는 방식으로 전환된 후 이 항목 삭제","{{확인 필요(팬톡 회신) : 비밀번호 없이 연결하는 방식으로의 전환 일정. 전환 전에 오픈하면 이 동의 문구 필요}}"]}],
 "blocks":{"policyHtml":"policy/fantalk.html","questions":[Q("팬톡 회신 · 연결 방식 전환 일정","비밀번호 없이 연결하는 방식으로 전환하기 <strong>전</strong> 오픈 시 자격 보관 동의 필요, <strong>후</strong> 오픈 시 항목 삭제")]}}

T8='고객 대화·본인 확인'
MP="블로그페이 판매몰 > 상점 대화 링크 > 팬톡 웹챗"
CONF_ST=lambda case: {"id":"confirm","label":"실행 전 확인","image":S(f'f-chat-{case}-confirm'),"marks":mk(f'f-chat-{case}-confirm'),
 "annotations":[{"n":1,"title":"실행 전 확인 카드","lines":["구매자가 요청한 처리(주문 취소·배송지 변경 등)는 모두 이 확인을 거침","요청 종류·주문번호, 변경 후 내용 노출","[확인 후 실행] 클릭한 건만 처리, [취소] 클릭 시 처리 안 함"]}]}
scr008a={"id":"buyer-a","tab":"케이스 A. 체크 동의","title":T8+" (케이스 A. 체크 동의)","menuPath":MP,"kind":"extend","intro":["구매자가 주문 관련 요청을 하면 본인 확인·동의 카드가 노출됩니다."],
 "devices":{"pc":None,"mobile":{"states":[
  {"id":"default","label":"본인 확인·동의","image":S('f-chat-a-otp'),"marks":[dict(m,pin='right') if m['n']==2 else m for m in mk('f-chat-a-otp',{2:'popup'})]},
  {"id":"popup","label":"상세 고지 팝업","image":S('f-chat-a-popup'),"marks":mk('f-chat-a-popup'),
   "annotations":[
    {"n":1,"title":"1. 개인정보 수집·이용 및 주문 연계 (필수)","lines":[cp("고지 문구","• 처리 주체: 주식회사 유디아이디 (블로그페이·팬톡)\n• 목적: 주문자 본인 확인(SMS OTP), 상점 구매자 AI 주문·배송·결제 문의 응대 및 요청 주문 처리(접수·직접 처리)\n• 항목: 인증용 휴대폰 번호, 상담 대화, (3차 요청 시) 변경 수령인·주소·연락처 및 주문 연계 정보\n• 보유: 계약 종료 후 30일(백업 37일), 계약 중 [팬톡 확정 보관 기간], 분쟁 기록 3년·거래 기록 5년\n• 거부권: 동의 거부 시 AI 웹챗 주문 조회·처리 불가"),"{{수정 제안 : 처리 주체를 «[상점명] (수탁자 ㈜유디아이디(블로그페이·팬톡))» 형태로 바꿔 상점 약관·방침의 «처리자 = 상점, 수탁자 = ㈜유디아이디»와 통일}}"]},
    {"n":2,"title":"2. 개인정보 국외 이전 (필수)","lines":[cp("고지 문구","• 항목: 허용 범위 주문 정보 및 상담 내용\n• 업체·국가: [Google, OpenAI, Cohere, OpenRouter, Anthropic 중 실제 호출 업체·국가·연락처]\n• 방법·목적: 상담 요청 시 암호화 실시간 API 전송 / AI 답변 생성(학습 미사용 보장)\n• 거부 방법: 동의 거부 또는 웹챗 미이용"),"{{확인 필요(팬톡 회신) : 상점명 치환, 계약 중 보관 기간(기록별 주체·기산점), 호출 업체·이전 국가·연락처, «학습 미사용 보장» 근거(AI사 계약 조항)}}","[동의하고 닫기] 클릭 시 동의 체크 선택 후 닫기, [닫기] 클릭 시 동의 없이 닫기"]}]},
  CONF_ST('a')]}},
 "annotations":[
    {"n":1,"title":"(필수) 동의 체크","lines":[cp("동의 문구","[필수] AI 주문 조회·처리 상담을 위한 개인정보 수집·이용 및 해외 AI 모델 국외 이전에 동의합니다. [상세 보기]"),"체크 전 [필수 동의 후 인증번호 받기] 비활성","동의 후 SMS 인증번호 발송, 인증 유효시간 24시간","{{확인 필요(ISMS ②) : 구매자 체크 동의를 받을지, 상점 약관·방침 고지로 갈음할지}}"]},
    {"n":2,"title":"링크 - 상세 보기","lines":["클릭 시 상세 고지 팝업 노출"],"opens":"popup"}],
 "blocks":{"policyHtml":"policy/buyer-a.html",
  "questions":[Q("ISMS ② 구매자 동의·고지","웹챗 본인 확인 단계에서 <strong>체크 동의</strong>를 받을지, 상점 약관·방침 <strong>고지</strong>로 처리할지. 국외 이전에 <strong>계약 이행 목적 위탁 + 처리방침 공개</strong> 경로 적용 가능 여부"),
               Q("팬톡 회신","동의 문구·상세 고지의 <strong>상점명 치환</strong>, 계약 중 보관 기간(기록별 주체·기산점), 호출 업체·국가·연락처, «학습 미사용 보장» 근거, 주문 관련 요청 시 카드를 노출하는 시점")]}}

scr008b={"id":"buyer-b","tab":"케이스 B. 고지","title":T8+" (케이스 B. 고지)","menuPath":MP,"kind":"extend","intro":["체크 동의 없이 하단 고지로 처리하는 방식입니다. 화면은 케이스 A와 같고 하단 안내 줄만 다릅니다."],
 "devices":{"pc":None,"mobile":{"states":[
  {"id":"default","label":"하단 고지","image":S('f-chat-b-otp'),"marks":[dict(m,pin='right') if m['n']==2 else m for m in mk('f-chat-b-otp',{2:'notice'})]},
  {"id":"notice","label":"AI 상담 안내","image":S('f-chat-b-popup'),"marks":mk('f-chat-b-popup'),
   "annotations":[
    {"n":1,"title":"처리하는 자","lines":["개인정보처리자 = 상점(상점명 치환), 수탁자 = ㈜유디아이디(팬톡)"]},
    {"n":2,"title":"처리 목적·항목","lines":["상점 개인정보처리방침 제1조 «AI 상담» 행과 동일"]},
    {"n":3,"title":"국외 이전","lines":["이전받는 자·국가·시기·방법·보유기간·이전 항목 공개"]},
    {"n":4,"title":"국외 이전 거부 방법","lines":[cp("안내 문구","AI 상담 대신 [상담원 연결] 또는 상점 1:1 문의를 이용해 주세요. 이 경우 AI 답변은 제공되지 않아요.")]},
    {"n":5,"title":"AI 학습·보관","lines":["{{확인 필요(팬톡 회신) : 상점명 치환, 국가·연락처·보유기간(3번), 상담 기록 보관 기간}}"]},
    {"n":6,"title":"AI 답변 오류 신고","lines":["답변 하단 [👎] 또는 [상담원 연결]"]}]},
  CONF_ST('b')]}},
 "annotations":[
    {"n":1,"title":"하단 고지 - 수정 제안","lines":["현행 : 문의 접수 시 이용약관 및 개인정보처리방침에 따라 정보가 수집·이용되며, 처리 결과 안내 등 정보성 알림을 받으실 수 있습니다.",cp("제안 문구","이 상담은 [상점명]이 ㈜유디아이디(팬톡)에 맡겨 AI가 답변하며, 답변을 만들기 위해 일부 주문 정보가 국외 AI 업체에 전달됩니다. 이용약관 · 개인정보처리방침 · AI 상담 안내"),{"t":"이용약관 → ","go":{"sheet":"shop-terms","label":"상점 이용약관"}},{"t":"개인정보처리방침 → ","go":{"sheet":"shop-privacy","label":"상점 개인정보처리방침"}},"본인 확인 카드에는 동의 체크 없음","{{수정 제안 : 현행 안내를 위 문구로 교체. 체크 동의 없이 고지만 하는 방식으로 케이스 A와 택일(확정 전)}}"]},
    {"n":2,"title":"링크 - AI 상담 안내","lines":["클릭 시 AI 상담 개인정보 처리 안내 팝업"],"opens":"notice"}],
 "blocks":{"policyHtml":"policy/buyer-b.html",
  "questions":[Q("ISMS ② 국외 이전 근거","체크 동의 없이 <strong>계약 이행 목적 위탁 + 처리방침 공개</strong> 경로 적용 가능 여부(상점 개인정보처리방침 제5조의2와 같은 쟁점)"),
               Q("팬톡 회신","고지 문구의 <strong>상점명 치환</strong>, 보관 기간, 호출 업체·국가·연락처")]}}

shop_terms={"id":"shop-terms","tab":"이용약관","title":"상점 이용약관","menuPath":"쇼핑몰 > 하단 이용약관 (/userpage/agree_detail)","kind":"extend",
 "intro":["상점 이용약관에 AI 상담 서비스 조항을 신설합니다."],
 "devices":{"pc":{"states":[{"id":"default","label":"이용약관","html":"pages/shop-terms.html", "css": "pages/page.css"}]},"mobile":None},
 "annotations":[
  {"n":1,"title":"제4조의2 AI 상담 서비스 (신설)","lines":[cp("신설 문구","제4조의2(AI 상담 서비스)\n① “몰”은 이용자의 문의에 답변하기 위하여 인공지능(AI)을 이용한 상담 서비스(이하 “AI 상담”이라 함)를 제공할 수 있으며, AI 상담 업무는 ㈜유디아이디(팬톡)에 위탁하여 운영합니다.\n② AI 상담은 “몰”이 등록한 운영정책과 이용자의 주문 정보를 바탕으로 답변하며, 주문 정보를 안내하기 전에 휴대전화 문자 인증으로 이용자 본인 여부를 확인합니다.\n③ 이용자가 AI 상담을 통해 주문 취소·반품·교환 등을 요청하는 경우 요청 내용은 접수되어 “몰”에 전달됩니다. “몰”이 직접 처리를 제공하는 처리 종류에 한하여, 처리할 내용을 이용자에게 보여 주고 이용자가 확인한 경우에만 처리합니다.\n④ AI 상담의 답변이 “몰”의 운영정책 또는 이 약관과 다른 경우에는 운영정책 및 이 약관을 따릅니다. 다만, AI 상담의 잘못된 안내로 이용자에게 손해가 발생한 경우 “몰”은 관계법령에 따라 책임을 집니다.\n⑤ 이용자는 AI 상담 대신 상담원 연결, 1:1 문의 또는 고객센터를 이용할 수 있습니다.\n⑥ AI 상담에서 처리하는 개인정보에 관한 사항은 “몰”의 개인정보처리방침에 따릅니다."),"{{확인 필요(ISMS ②) : 상점 약관에 수탁자를 밝히는 방식이 적정한지 (①)}}","{{확인 필요(법무) : 요청 접수와 직접 처리의 효력 (③) - «이용자가 직접 요청한 것과 같은 효력» 문구는 보류. 추가 여부 법무 확인 후 결정}}","{{확인 필요(법무) : 약관규제법상 소비자 불리 조항 여부 (④)}}"]}],
 "blocks":{"questions":[Q("ISMS ② 수탁자 표기","상점 약관에 수탁자(㈜유디아이디)를 밝히는 방식이 적정한지"),Q("법무 · 요청 접수와 직접 처리의 효력","«이용자가 직접 요청한 것과 같은 효력» 문구는 보류. 추가 여부와 문구 법무 확인"),Q("법무 · 소비자 불리 조항","제4조의2 ④ 책임 문구가 약관규제법상 문제 소지가 없는지")]}}
shop_priv={"id":"shop-privacy","tab":"개인정보처리방침","title":"상점 개인정보처리방침","menuPath":"쇼핑몰 > 하단 개인정보처리방침 (/userpage/agree_detail1)","kind":"extend",
 "intro":["상점 개인정보처리방침에 AI 상담 처리 내용을 추가합니다."],
 "devices":{"pc":{"states":[{"id":"default","label":"개인정보처리방침","html":"pages/shop-privacy.html", "css": "pages/page.css"}]},"mobile":None},
 "annotations":[
  {"n":1,"title":"목차 추가","lines":["5-2. 개인정보의 국외 이전","5-3. AI 상담에 관한 사항"]},
  {"n":2,"title":"제1조 수집항목 표 - AI 상담 행 추가","lines":["구분 : AI 상담 / 필수","수집항목 : 휴대전화번호(본인 확인), 상담 내용","이용목적 : 문의 응대, 주문 조회 및 주문 처리 요청"]},
  {"n":3,"title":"제5조 위탁 표 - 행 추가","lines":["구매자 문의 응대(AI 상담), 주문 조회 및 처리 요청 접수 : ㈜유디아이디(팬톡)","(㈜유디아이디를 통한 재위탁) AI 답변 생성 : Google LLC, OpenAI, Cohere, OpenRouter, Anthropic","재위탁 표기는 블로그페이 개인정보처리방침의 «(BGF네트웍스를 통한 재위탁)» 방식을 따름"]},
  {"n":4,"title":"제5조의2 개인정보의 국외 이전 (신설)","lines":[cp("신설 문구","회사는 AI 상담 답변 생성을 위하여 아래와 같이 개인정보 처리업무를 국외에 위탁합니다.\n- 이전받는 자(연락처) : Google LLC, OpenAI, Cohere, OpenRouter, Anthropic [각 사 연락처]\n- 이전 국가 : [ ]\n- 이전 항목 : 상담 내용, 주문 정보(이름·주소·연락처 제외)\n- 이전 시기·방법 : AI 상담 답변 생성 시 네트워크를 통해 전송\n- 이용 목적·보유기간 : AI 답변 생성 / [처리 후 즉시 삭제 또는 ○일]\n국외 이전을 원하지 않는 고객은 AI 상담 대신 상담원 연결 또는 1:1 문의를 이용할 수 있으며, 이 경우 AI 답변은 제공되지 않습니다."),"{{확인 필요(ISMS ②) : 동의 없이 처리방침 공개로 처리 가능한지(개인정보 보호법 제28조의8 제1항 제3호 가목, 계약 이행 목적 위탁)}}"]},
  {"n":5,"title":"제5조의3 AI 상담에 관한 사항 (신설)","lines":[cp("신설 문구","① AI 상담 내용은 인공지능 모델 학습에 이용되지 않습니다.\n② 상담 기록은 [ ]일간 보관한 후 파기합니다.\n③ AI 상담의 부적절한 답변은 상담 화면의 신고 기능 또는 상담원 연결을 통해 신고할 수 있습니다.")]},
  {"n":6,"title":"노란 음영 - 팬톡 회신 후 입력","lines":["제5조의2 이전받는 자 연락처, 이전 국가, 이용 목적·보유기간","제5조의3 상담 기록 보관 기간(기록별 보관 주체·기산점)"]}],
 "blocks":{"questions":[Q("ISMS ② 국외 이전 근거","동의 없이 <strong>처리방침 공개</strong>로 처리할 수 있는지 (제28조의8 제1항 제3호 가목, 계약 이행 목적 위탁)"),Q("팬톡 회신","이전 국가·연락처·보유기간, 상담 기록 보관 기간")]}}
shop_chapter={"id":"ch-shop","title":"블로그페이 쇼핑몰 (구매자 약관)","icon":"book","sheets":[shop_terms,shop_priv]}

spec={"title":"팬톡 AI 연동 약관 고지","version":"1.0","date":"2026-12-07",
 "revisions":[{"version":"v1.0","date":"2026-12-07","reason":"-","changes":"최초 작성","author":"최수빈","reviewer":"-"}],
 "chapters":[
  {"id":"overview","title":"개요","icon":"grid","sheets":[{"id":"overview-doc","type":"document","title":"개요","sections":[{"title":"개정이력","kind":"revisions","open":True},{"title":"공통 정책","kind":"html","htmlFile":"policy/ov-summary.html","open":True}]}]},
  {"id":"ch-bp","title":"블로그페이 관리자 (판매자 동의)","icon":"layout","sheets":[scr001,bp_terms]},
  {"id":"ch-bppriv","title":"블로그페이 개인정보처리방침","icon":"shield","sheets":[bp_priv]},
  shop_chapter,
  {"id":"ch-seller","title":"팬톡 상점 연결 (판매자)","icon":"link","sheets":[scr003]},
  {"id":"ch-buyer","title":"팬톡 웹챗 (구매자 상담)","icon":"phone","sheets":[scr008a,scr008b],"flow":[[{"label":"본인 확인·동의 (케이스 A)","sheet":"buyer-a","state":"default","n":1},{"label":"상세 고지 팝업","sheet":"buyer-a","state":"popup"},{"label":"실행 전 확인","sheet":"buyer-a","state":"confirm","n":1}],[{"label":"하단 고지 (케이스 B)","sheet":"buyer-b","state":"default","n":1},{"label":"AI 상담 안내 팝업","sheet":"buyer-b","state":"notice"},{"label":"실행 전 확인","sheet":"buyer-b","state":"confirm","n":1}]]}]}
json.dump(spec,open('v1.0/spec.json','w'),ensure_ascii=False,indent=1);print('ok')
