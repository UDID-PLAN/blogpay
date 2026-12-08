# spec.json 생성. 실행 위치: requests/fantalk-rest-api
import json, re
M=json.load(open('materials/capture/marks.json'))
def mk(n, opens=None): return [dict(m, **({'opens':opens[m['n']]} if opens and m['n'] in opens else {})) for m in M[n]]
S=lambda n: f'screens/{n}.webp'
Q=lambda k,v: {"k":k,"v":re.sub(r"</?strong>","",v)}
cp=lambda t,c: {"t":t,"copy":c}
GOTO=lambda label,state: {"t":"클릭 시 이동 → ","go":{"sheet":"bp-terms","state":state,"label":label}}

T1='팬톡 AI 연동'
P_NEW="- 연동을 켜면 구매자 문의에 팬톡 AI가 답하며, 이를 위해 주문 정보를 조회합니다.\n- 답변 생성을 위해 외부 AI 서비스에 일부 정보가 국외로 전달될 수 있습니다.\n- 연동을 끄면 조회·처리가 즉시 중단됩니다."
scr001={"id":"bp-set","tab":T1,"title":T1,"menuPath":"환경설정 > 연동설정 > 팬톡 AI 연동","kind":"new","intro":["판매자가 팬톡 AI 연동을 켜는 화면과, [사용함] 선택 시 뜨는 동의 창",{"t":"블로그페이 설정 화면 제외 요청이 있었으나 현재 양쪽에 있음. 이 구조로 진행해도 되는지 확인 필요함","warn":True}],
 "devices":{"pc":{"states":[
  {"id":"default","label":"기본 화면","image":S('a-scr001'),"marks":[dict(m,pin='right') for m in mk('a-scr001',{1:'consent'})],
   "annotations":[
    {"n":1,"title":"팬톡 AI 연동 사용","lines":["약관 미동의 상태에서 [사용함] 선택 시 팬톡 AI 연동 동의 팝업 노출"],"opens":"consent"},
    {"n":2,"title":"버튼 - 동의 내용 보기","lines":[GOTO("동의한 판본의 서비스 이용약관","default")]},
    {"n":3,"title":"버튼 - 팬톡 설정 열기","lines":["클릭 시 팬톡에서 블로그페이 상점 연결 화면 노출",{"t":"클릭 시 이동 → ","go":{"sheet":"seller","state":"default","label":"블로그페이 상점 연결"}}]}]},
  {"id":"consent","label":"동의 창","image":S('a-scr002'),"marks":[dict(m,pin='right') for m in mk('a-scr002')],
   "annotations":[
    {"n":1,"title":"안내 문구","lines":[cp("안내 문구",P_NEW)]},
    {"n":2,"title":"전문 보기","lines":[GOTO("서비스 이용약관","default")]},
    {"n":3,"title":"관리자 비밀번호 보관 동의 [팬톡]","lines":["현행 로그인 방식에서만 쓰는 동의로, API 연동 후 삭제하는 것으로 제안함",{"t":"참고 : ","go":{"sheet":"bp-terms","n":5,"label":"이용약관 제5조 ①"}}]}]}]},"mobile":None},
 "annotations":[],
 "blocks":{
  }}

bp_terms={"id":"bp-terms","tab":"서비스 이용약관","title":"팬톡 AI 상담 연동 서비스 이용약관","menuPath":"환경설정 > 연동설정 > 팬톡 AI 연동 > 동의 창 [전문보기]","kind":"new","intro":[],
 "devices":{"pc":{"states":[
  {"id":"default","label":"서비스 이용약관","html":"pages/bp-terms.html", "css": "pages/page.css"}
  ]},"mobile":None},  # 관리자 비밀번호 보관 동의(가안, pages/bp-pw.html)는 기획서에서 숨김
 "annotations":[
  {"n":1,"title":"구매자 확인 [팬톡]","lines":["챗봇에서 **구매자 동의·처리 내용 확인**을 거치는 것을 전제로 약관 작성함",{"t":"참고 : ","go":{"sheet":"buyer-a","label":"구매자 챗봇 화면"}}]},
  {"n":2,"title":"팬톡 연계 구분 [ISMS]","lines":["팬톡과 블로그페이가 같은 법인이라, 현재 약관은 **팬톡과 연계·처리**하고 구매자에게는 **챗봇에서 별도 추가 동의**를 받는 구조로 작성함","이 구조가 적절한지, 같은 법인이어도 팬톡을 **위탁표에 별도 업체로 추가하거나 제3자 제공**으로 작성해야 하는지 확인 필요"]},
  {"n":3,"title":"국외 이전 [ISMS]","lines":["팬톡이 해외 AI 업체로 정보를 보내므로(국외 이전), 현재 약관은 **이전 항목을 표로 공개**하고 구매자에게는 **챗봇에서 국외 이전 동의**를 받는 구조로 작성함","이 구조(**약관 표 공개 + 구매자 챗봇 동의**)로 충분한지 확인 필요",{"t":"참고 : ","go":{"sheet":"buyer-a","state":"popup","n":2,"label":"구매자 챗봇 화면"}}]},
  {"n":4,"title":"이전 업체 [팬톡]","lines":["**이전 국가, 업체별 보관기간, AI 학습 미사용 여부** 확인 필요"]},
  {"n":5,"title":"관리자 비밀번호 [팬톡]","lines":["API 연동 이후에는 **관리자 비밀번호를 수집하지 않는 것**으로 명시함","팬톡에 API 연동 후 관리자 비밀번호 폐기를 제안함"]},
  {"n":6,"title":"상담 기록 보관 [팬톡]","lines":["파기 기준은 팬톡 이용 계약 종료일로 작성함","계약 유지 중 상담 기록 보관 기간 확인 필요"]},
  {"n":7,"title":"구매자 입력 정보 [팬톡]","lines":["처리 목적 달성 후 **파기·마스킹**하는 것으로 작성함","변경 배송지·환불 계좌 등 구매자 입력 정보의 **저장·파기 기준** 확인 필요"]}],
 "blocks":{}}

bp_priv={"id":"bp-privacy","tab":"개인정보처리방침","title":"블로그페이 개인정보처리방침","menuPath":"블로그페이 > 하단 개인정보처리방침 (blogpay.co.kr/submenu/payapp/member.html?tab=2)","kind":"extend","intro":["추가된 약관 내용은 노란색으로 하이라이트함"],
 "devices":{"pc":{"states":[{"id":"default","label":"개인정보처리방침","html":"pages/bp-privacy.html","css":"pages/page.css"}]},"mobile":None},
 "annotations":[
  {"n":1,"title":"처리 관계 [ISMS]","lines":["팬톡과 블로그페이가 같은 법인이라 재위탁 업체인 AI 모델사만 작성함","같은 법인이어도 팬톡을 위탁표에 별도 업체로 추가하거나 제3자 제공으로 등록하는 것이 안전한지 확인 필요"]},
  {"n":2,"title":"국외 이전 [팬톡]","lines":["이전 국가, 업체별 보관기간 확인 필요"]}],
 "blocks":{}}


T3='블로그페이 상점 연결'
scr003={"id":"seller","tab":"상점 연결","title":T3,"menuPath":"팬톡 > 블로그페이 상점 연결 (fantalk.im/start/blogpay)","kind":"extend","intro":["관리자 비밀번호 보관 동의 항목 삭제 필요"],
 "devices":{"pc":None,"mobile":{"states":[{"id":"default","label":"상점 연결","image":S('f-scr003'),"marks":mk('f-scr003')}]}},
 "annotations":[
  {"n":1,"title":"관리자 비밀번호 보관 동의 [팬톡]","lines":["API 연동 이후에는 관리자 비밀번호를 수집하지 않도록 약관에 정의함",{"t":"참고 : ","go":{"sheet":"bp-terms","n":5,"label":"이용약관 제5조 ①"}},"연동 이후 이 동의 항목 삭제 필요"]}],
 "blocks":{}}

T8='구매자 대화·본인 확인'
MP="블로그페이 판매몰 > 상점 대화 링크 > 팬톡 챗봇"
CONF_ST=lambda case: {"id":"confirm","label":"실행 전 확인","image":S(f'f-chat-{case}-confirm'),"marks":mk(f'f-chat-{case}-confirm'),
 "annotations":[{"n":1,"title":"실행 전 확인 카드","lines":["처리 전 요청 내용을 확인하는 카드 노출, [확인 후 실행] 클릭 시에만 처리",{"t":"참고 : ","go":{"sheet":"bp-terms","n":1,"label":"이용약관 제3조 ②"}}]}]}
scr008a={"id":"buyer-a","tab":T8,"title":T8,"menuPath":MP,"kind":"extend","intro":[],
 "devices":{"pc":None,"mobile":{"states":[
  {"id":"default","label":"본인 확인·동의","image":S('f-chat-a-otp'),"marks":[dict(m,pin='right') if m['n']==3 else m for m in mk('f-chat-a-otp',{3:'popup'})]},
  {"id":"popup","label":"상세 고지 팝업","image":S('f-chat-a-popup'),"marks":mk('f-chat-a-popup'),
   "annotations":[
    {"n":1,"title":"1. 개인정보 수집·이용 (필수) [팬톡]","lines":[cp("고지 문구","• 처리자: [상점명] (수탁자: ㈜유디아이디(블로그페이·팬톡))\n• 목적: 본인 확인, 문의 응대, 주문 관련 요청 접수·처리\n• 항목: 인증용 휴대폰 번호, 상담 내용, 주문 정보(주문번호·상품·결제·배송·취소 상태 등), 요청 처리에 필요한 입력 정보(변경 배송지, 환불 계좌 등)\n• 보유기간: 상담 기록은 [OO]까지, 상점의 팬톡 이용 계약 종료 후 30일 이내 파기(백업 최대 37일). 분쟁·거래 기록은 관계 법령에서 정한 기간\n• 동의 거부 시: AI 상담의 주문 조회·처리를 이용할 수 없음"),"상담 기록 보관 기간 확인 필요",{"t":"참고 : ","go":{"sheet":"bp-terms","n":6,"label":"이용약관 제6조 ②"}}]},
    {"n":2,"title":"2. 개인정보 국외 이전 (필수) [팬톡]","lines":[cp("고지 문구","• 이전받는 자: Google, OpenAI, Cohere, OpenRouter, Anthropic (연락처는 각 업체 개인정보처리방침에 안내된 문의처)\n• 이전 국가: [OO]\n• 이전 항목: 상담 내용, 답변 생성에 필요한 주문·상품·결제·배송 정보(이름·주소·연락처 제외)\n• 이전 목적·시기·방법: AI 답변 생성 요청 시 네트워크를 통해 전송\n• 이용 제한·보유기간: 답변 생성 목적 범위 내에서만 이용, AI 학습에 이용하지 않음 / 보유기간 [OO]\n• 거부 방법 및 영향: 동의하지 않으면 AI 상담을 이용할 수 없으며, 상담원 연결 또는 1:1 문의를 이용할 수 있음"),"이전 국가·보유기간 확인 필요"]},
    {"n":3,"title":"버튼","lines":["[동의하고 닫기] 클릭 시 동의 체크 후 닫기, [닫기] 클릭 시 동의 없이 닫기"]}]},
  CONF_ST('a')]}},
 "annotations":[
    {"n":1,"title":"본인 확인·동의 카드","lines":["주문 관련 요청 시 본인 확인 카드와 필수 동의 체크박스 노출"]},
    {"n":2,"title":"(필수) 동의 체크 [팬톡] [ISMS]","lines":["팬톡 챗봇에 인증번호 발송 전 필수 동의 단계 추가 필요","팬톡 연계·국외 이전 동의를 챗봇 필수 동의로 받는 구조가 적절한지 확인 필요",{"t":"참고 : ","go":{"sheet":"bp-terms","label":"팬톡 AI 상담 연동 서비스 이용약관"}}]},
    {"n":3,"title":"링크 - 상세 보기","lines":["클릭 시 상세 고지 팝업 노출"],"opens":"popup"}],
 "blocks":{}}


shop_terms={"id":"shop-terms","tab":"상점 이용약관","title":"상점 이용약관","menuPath":"쇼핑몰 > 하단 이용약관 (/userpage/agree_detail)","kind":"extend",
 "intro":["추가된 약관 내용은 노란색으로 하이라이트함"],
 "devices":{"pc":{"states":[{"id":"default","label":"상점 이용약관","html":"pages/shop-terms.html", "css": "pages/page.css"}]},"mobile":None},
 "annotations":[],
 "blocks":{}}
shop_priv={"id":"shop-privacy","tab":"상점 개인정보처리방침","title":"상점 개인정보처리방침","menuPath":"쇼핑몰 > 하단 개인정보처리방침 (/userpage/agree_detail1)","kind":"extend","intro":["추가된 약관 내용은 노란색으로 하이라이트함"],
 "devices":{"pc":{"states":[{"id":"default","label":"상점 개인정보처리방침","html":"pages/shop-privacy.html", "css": "pages/page.css"}]},"mobile":None},
 "annotations":[
  {"n":1,"title":"기본 방침 반영 [ISMS]","lines":["상점이 개인정보처리자이고 ㈜유디아이디가 수탁자라, AI 상담 사용 여부와 관계없이 **제5조 위탁표의 AI 상담·AI 답변 생성 행**과 **제5조의2 국외 이전 문구**를 상점 기본 방침에 넣는 것으로 작성함","AI 상담을 쓰지 않는 상점 방침에도 이 위탁·국외 이전 문구가 노출되는 것이 문제없는지 확인 필요","국외 이전을 상점이 자기 방침에 공개하는 것이 맞는지 확인 필요"]},
  {"n":2,"title":"국외 이전 [팬톡]","lines":["이전 국가, 업체별 보관기간 확인 필요"]}],
 "blocks":{}}
shop_chapter={"id":"ch-shop","title":"블로그페이 쇼핑몰 (구매자)","icon":"book","sheets":[shop_terms,shop_priv]}

spec={"title":"팬톡 AI 연동 약관 고지","version":"1.0","date":"2026-12-07",
 "revisions":[{"version":"v1.0","date":"2026-12-07","reason":"-","changes":"최초 작성","author":"최수빈","reviewer":"-"}],
 "chapters":[
  {"id":"overview","title":"개요","icon":"grid","sheets":[{"id":"overview-doc","type":"document","title":"개요","sections":[{"title":"개정이력","kind":"revisions","open":True},{"title":"적용 기준","kind":"html","htmlFile":"policy/ov-summary.html","open":False},{"title":"ISMS 확인 필요 항목","kind":"html","htmlFile":"policy/ov-isms.html","open":True}]}]},
  {"id":"ch-bp","title":"블로그페이 관리자 (판매자)","icon":"layout","sheets":[scr001,bp_terms]},
  {"id":"ch-bppriv","title":"블로그페이 개인정보처리방침 (판매자)","icon":"shield","sheets":[bp_priv]},
  shop_chapter,
  {"id":"ch-seller","title":"팬톡 상점 연결 (판매자)","icon":"link","sheets":[scr003]},
  {"id":"ch-buyer","title":"팬톡 챗봇 (구매자)","icon":"phone","sheets":[scr008a]}]}
json.dump(spec,open('v1.0/spec.json','w'),ensure_ascii=False,indent=1);print('ok')
