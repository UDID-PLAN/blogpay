// 블로그페이 관리자 [팬톡 AI > 연동 및 동의 설정] 캡처용 목업 생성 (실제 관리자 스타일 값 기준)
import fs from 'node:fs';
const F = `Pretendard,"Noto Sans CJK KR","Noto Sans KR","Noto Sans CJK JP",sans-serif`;
const css = `
*{box-sizing:border-box}body{margin:0;font-family:${F};font-size:14px;color:#334155;background:#f1f5f9}
.top{background:#222e3c;height:98px;color:#fff;position:relative}
.top .logo{position:absolute;left:24px;top:14px;font-size:30px;font-weight:300;letter-spacing:-1px;color:#fff}.top .logo i{font-size:11px;color:#ef4444;font-style:italic;vertical-align:super}
.top .u{position:absolute;left:645px;top:18px;font-size:13px;font-weight:600;white-space:nowrap}
.top .b{position:absolute;top:15px;height:26px;padding:0 9px;border:1px solid #64748b;font-size:12px;line-height:24px;color:#cbd5e1;border-radius:3px;background:#2d3b4b}
.top .pill{position:absolute;left:870px;top:13px;height:30px;border-radius:15px;background:#2d3b4b;font-size:12px;line-height:30px;padding:0 16px;color:#e2e8f0;white-space:nowrap}
.top .srch{position:absolute;left:1114px;top:11px;width:140px;height:34px;border-radius:4px;background:#3a4859;font-size:12px;line-height:34px;padding-left:36px;color:#cbd5e1}
.top .c1{position:absolute;left:1268px;top:11px;height:34px;padding:0 14px;line-height:34px;background:#4dc3d6;color:#fff;font-size:12px;font-weight:600;border-radius:3px}
.top .c2{position:absolute;left:1380px;top:11px;height:34px;padding:0 14px;line-height:34px;background:#8b5cf6;color:#fff;font-size:12px;font-weight:600;border-radius:3px}
.gnb{position:absolute;left:0;top:58px;height:40px;display:flex;font-size:13px}
.gnb span{padding:0 28px;line-height:40px;color:#e2e8f0;white-space:nowrap}.gnb span.on{background:#26364a;box-shadow:inset 0 -3px 0 #3b82f6;font-weight:700;color:#fff}
.new{display:inline-block;background:#ef4444;color:#fff;font-size:9px;font-weight:700;line-height:14px;padding:0 4px;border-radius:2px;margin-left:5px;vertical-align:1px}
.wrap{display:flex;min-height:calc(1100px - 98px)}
.lnb{width:200px;flex:none;background:#fff;border-right:1px solid #e2e8f0}
.lnb h3{margin:0;padding:0 16px;height:56px;line-height:56px;font-size:16px;font-weight:700;color:#0f172a;border-bottom:1px solid #e2e8f0}
.lnb .g{font-size:11px;color:#94a3b8;font-weight:600;padding:16px 16px 6px}
.lnb .i{height:42px;line-height:42px;padding:0 16px;font-size:13px;color:#475569;border-bottom:1px solid #f1f5f9;position:relative}
.lnb .i.on{background:#eff6ff;color:#2563eb;font-weight:700;box-shadow:inset 3px 0 0 #3b82f6}
.lnb .bd{position:absolute;right:16px;top:12px;background:#ef4444;color:#fff;border-radius:9px;min-width:20px;height:20px;line-height:20px;text-align:center;font-size:11px;font-weight:700}
.main{flex:1;padding:24px 32px 48px;min-width:0}
.hd{display:flex;justify-content:space-between;align-items:center;margin-bottom:18px}
.hd h1{margin:0;font-size:22px;font-weight:700;color:#0f172a}
.btn{display:inline-block;height:34px;line-height:32px;padding:0 14px;border:1px solid #cbd5e1;background:#fff;border-radius:4px;font-size:12px;font-weight:600;color:#334155;white-space:nowrap}
.btn.p{background:#2563eb;border-color:#2563eb;color:#fff}.btn.d{background:#fff;border-color:#ef4444;color:#ef4444}.btn.x{background:#f1f5f9;color:#94a3b8;border-color:#e2e8f0}
.warn{background:#fefce8;border:1px solid #fde68a;border-radius:4px;padding:14px 18px;line-height:24px;color:#78350f;font-size:13px;margin-bottom:18px}
.card{background:#fff;border:1px solid #e2e8f0;border-radius:4px;margin-bottom:18px}
.ch{display:flex;justify-content:space-between;align-items:center;padding:0 18px;height:48px;border-bottom:1px solid #e2e8f0;font-size:15px;font-weight:700;color:#0f172a}
.ch small{font-size:12px;font-weight:400;color:#64748b}
.row{display:flex;border-bottom:1px solid #e2e8f0;min-height:50px}.row:last-child{border:0}
.row .k{width:200px;flex:none;background:#f8fafc;padding:0 16px;display:flex;align-items:center;font-weight:700;color:#0f172a;font-size:13px}
.row .v{flex:1;display:flex;align-items:center;justify-content:space-between;padding:0 18px;font-size:13px}
.rd label{margin-right:26px;font-weight:600}.rd i{display:inline-block;width:14px;height:14px;border:1px solid #94a3b8;border-radius:50%;vertical-align:-3px;margin-right:6px;background:#fff}.rd i.on{border:4px solid #2563eb}
.hint{font-size:12px;color:#64748b}
.tag{display:inline-block;height:22px;line-height:22px;padding:0 9px;border-radius:3px;font-size:11px;font-weight:700;color:#fff;margin-right:8px}
.g1{background:#16a34a}.r1{background:#ef4444}.a1{background:#f59e0b}.n1{background:#e2e8f0;color:#475569;border:1px solid #cbd5e1}.s1{background:#64748b}
.sub{display:flex;justify-content:space-between;padding:12px 18px;font-size:12px;color:#475569;border-bottom:1px solid #e2e8f0}
table{border-collapse:collapse;width:100%}th{background:#f8fafc;font-size:12px;color:#0f172a;height:42px;border-bottom:1px solid #e2e8f0;padding:0 14px}
td{height:48px;border-bottom:1px solid #e2e8f0;padding:0 14px;font-size:13px}tr:last-child td{border:0}
.cn{text-align:center}.hl{background:#f8fafc;color:#0f172a;font-weight:700}
.empty{padding:34px;text-align:center;color:#64748b;font-size:13px}
.scrim{position:fixed;inset:0;background:rgba(15,23,42,.62)}
.modal{position:fixed;left:50%;top:230px;width:520px;margin-left:-260px;background:#fff;border-radius:6px;box-shadow:0 12px 40px rgba(0,0,0,.3)}
.modal .mh{display:flex;justify-content:space-between;align-items:center;padding:0 22px;height:64px;border-bottom:1px solid #e2e8f0;font-size:16px;font-weight:700;color:#0f172a}
.modal .mb{padding:22px;font-size:13px;line-height:24px}.modal .mf{padding:14px 22px;border-top:1px solid #e2e8f0;display:flex;justify-content:flex-end;gap:8px}
.tbox{background:#f8fafc;border:1px solid #e2e8f0;border-radius:4px;padding:14px 16px;line-height:26px}
`;
const gnb = ['주문관리','상품관리','SMS관리','매출관리','회원관리','혜택관리','환경설정','부가서비스','팬톡 AI','편의기능','제휴서비스','이용안내','즐겨찾기'];
const items = [['배송지·주문 정보 변경','ORDER_INFO_UPDATE','환불 계좌 입력','REFUND_ACCOUNT_UPDATE'],['주문 취소 (전체)','ORDER_CANCEL_FULL','현금영수증 발급 신청','CASH_RECEIPT_ISSUE'],['주문 취소 접수 (부분)','ORDER_CANCEL_PARTIAL','현금영수증 취소','CASH_RECEIPT_CANCEL'],['교환/반품 신청 접수','EXCHANGE_RETURN_REQUEST','정기결제 구독 취소','SUBSCRIPTION_CANCEL'],['주문 취소 철회','ORDER_CANCEL_WITHDRAW',null,null]];
const MODE = {OFF:['n1','사용 안함'],REQUEST_ONLY:['a1','요청 접수만'],APPROVE_THEN_EXECUTE:['r1','승인 후 실행'],AUTO:['g1','자동 실행']};
const cfg3 = {ORDER_INFO_UPDATE:'APPROVE_THEN_EXECUTE',ORDER_CANCEL_FULL:'AUTO',ORDER_CANCEL_PARTIAL:'REQUEST_ONLY',EXCHANGE_RETURN_REQUEST:'APPROVE_THEN_EXECUTE',ORDER_CANCEL_WITHDRAW:'OFF',REFUND_ACCOUNT_UPDATE:'AUTO',CASH_RECEIPT_ISSUE:'AUTO',CASH_RECEIPT_CANCEL:'OFF',SUBSCRIPTION_CANCEL:'OFF'};
const cfg0 = Object.fromEntries(Object.keys(cfg3).map(k=>[k,'OFF']));
const badge = m => `<span class="tag ${MODE[m][0]}" style="margin:0">${MODE[m][1]}</span>`;
function page(o){
 const cfg=o.cfg, rows=items.map((r,i)=>`<tr id="r${i}"><td style="width:25%">${r[0]}</td><td class="cn" style="width:25%;border-right:1px solid #e2e8f0">${badge(cfg[r[1]])}</td><td style="width:25%">${r[2]??''}</td><td class="cn">${r[3]?badge(cfg[r[3]]):''}</td></tr>`).join('');
 const hist = o.hist.length? `<table id="hist"><tr><th style="width:15%">변경 일시</th><th style="width:10%">약관 판본</th><th style="width:15%">처리 내용</th><th style="width:15%">처리 관리자</th><th>비고</th></tr>${o.hist.map(h=>`<tr><td class="cn">${h[0]}</td><td class="cn">${h[1]}</td><td class="cn"><span class="tag ${h[2]}" style="margin:0">${h[3]}</span></td><td class="cn">sam***</td><td>${h[4]}</td></tr>`).join('')}</table>` : `<table id="hist"><tr><th style="width:15%">변경 일시</th><th style="width:10%">약관 판본</th><th style="width:15%">처리 내용</th><th style="width:15%">처리 관리자</th><th>비고</th></tr></table><div class="empty" id="histEmpty">변경 이력이 없습니다.</div>`;
 const consent = o.consent? `<span class="tag g1">동의함</span><span>약관 판본 <b>v3.0</b> · 2026-12-14 14:20 · 동의 관리자 <b>sam***</b></span>` : `<span class="tag s1">동의 안 함</span><span style="color:#64748b">${o.revoked?'철회 완료 · 2026-12-14 15:02':'팬톡 AI 연동을 시작하면 팬톡 에이전트에서 약관에 동의합니다.'}</span>`;
 const consentBtn = o.consent? `<span><span class="btn" id="btnTerms">약관 보기</span> <span class="btn d" id="btnRevoke">동의 철회</span></span>` : `<span class="btn p" id="btnStart">팬톡 AI 연동 시작 ↗</span>`;
 const modal = o.modal==='revoke'? `<div class="scrim"></div><div class="modal"><div class="mh">정보 공유 동의 철회<span style="font-weight:400;color:#64748b">✕</span></div><div class="mb">정보 공유 동의를 철회하면 <b>팬톡 AI 연동 사용도 함께 꺼집니다.</b><br>계속할까요?</div><div class="mf"><span class="btn" id="mCancel">취소</span><span class="btn p" id="mOk">확인</span></div></div>`
  : o.modal==='terms'? `<div class="scrim"></div><div class="modal" style="width:620px;margin-left:-310px"><div class="mh">팬톡 AI 연동 정보 공유 약관 (v3.0)<span style="font-weight:400;color:#64748b">✕</span></div><div class="mb"><div class="tbox">1. 상점 구매자 문의 응대를 위해 주문·배송·결제 상태를 조회합니다.<br>2. 구매자 문자 인증(SMS OTP) 번호는 주문자 대조에만 사용합니다.<br>3. 3차 직접 처리는 판매자가 팬톡 에이전트에서 별도 허용한 항목만 실행합니다.<br>4. 언제든 연동을 끄면 조회·처리 요청이 즉시 차단됩니다.</div></div><div class="mf"><span class="btn p" id="mClose">닫기</span></div></div>`:'';
 return `<!doctype html><meta charset="utf-8"><style>${css}</style><body>
<div class="top"><div class="logo">blogpay.<i>Pro</i></div><div class="u">홍길동(sample)님</div><span class="b" style="left:790px">정보수정</span><span class="b" style="left:850px;display:none"></span><span class="pill">메모장 &nbsp; 일정관리 &nbsp; API 연동안내</span><span class="srch">메뉴검색</span><span class="c1">BASIC 바로가기</span><span class="c2">마이픽셀 관리자 ›</span>
<div class="gnb">${gnb.map(g=>g==='팬톡 AI'?`<span class="on" id="gnbAi">팬톡 AI<em class="new">NEW</em></span>`:`<span>${g}</span>`).join('')}</div></div>
<div class="wrap"><div class="lnb" id="lnb"><h3>팬톡 AI</h3><div class="g">연동 관리</div><div class="i on" id="lnb1">연동 및 동의 설정</div><div class="g">주문 요청 · 감사</div><div class="i" id="lnb2">AI 주문 요청 · 처리${o.badge?`<span class="bd">${o.badge}</span>`:''}</div><div class="i" id="lnb3">전체 감사 로그 · 추적</div></div>
<div class="main"><div class="hd"><h1>연동 및 동의 설정</h1><span class="btn" id="btnList">AI 주문 요청 · 처리 목록 →</span></div>
<div class="warn" id="warn">• 연동을 켜면 상점 구매자의 문의에 팬톡 AI가 답하고, 허용된 범위 안에서 주문 정보를 조회·처리합니다.<br>• <b>관리자 화면의 블로그페이 고객센터 상담창</b>은 이 설정과 관계없이 그대로 유지됩니다.</div>
<div class="card" id="cBase"><div class="ch">기본 연동 및 정보 공유 동의</div>
<div class="row" id="rUse"><div class="k">팬톡 AI 연동 사용</div><div class="v"><span class="rd"><label><i class="${o.use?'on':''}"></i>사용함</label><label><i class="${o.use?'':'on'}"></i>사용안함</label></span><span class="hint">사용안함 시 팬톡 API 호출 즉시 거절 (403 / 2203)</span></div></div>
<div class="row" id="rConsent"><div class="k">정보 공유 동의</div><div class="v"><span>${consent}</span>${consentBtn}</div></div></div>
<div class="card" id="cAllow"><div class="ch">팬톡 에이전트 직접 처리 허용 현황 (읽기 전용)<span class="btn ${o.consent?'p':'x'}" id="btnAgent">팬톡 에이전트에서 설정 변경 ↗</span></div>
<div class="sub"><span>3차 직접 처리 허용 범위와 자동 한도는 팬톡 에이전트에서 변경하며, 저장 즉시 자동 동기화됩니다.</span><span id="ver">설정 판본 <b style="color:#2563eb">${o.ver}</b> · 자동 한도 <b>${o.limit}</b></span></div>
<table id="allow"><tr><th style="width:25%;text-align:left">3차 기능 (9종)</th><th style="width:25%">현재 허용 상태</th><th style="width:25%;text-align:left">3차 기능 (9종)</th><th>현재 허용 상태</th></tr>${rows}</table></div>
<div class="card" id="cHist"><div class="ch">동의 및 연동 변경 이력<small>동의 · 철회 시각과 관리자 자동 기록</small></div>${hist}</div>
</div></div>${modal}</body>`;
}
const H = (d,v,c,t,r)=>[d,v,c,t,r];
const states = {
 'a-link-before': {use:false,consent:false,cfg:cfg0,ver:'v0 (미설정)',limit:'0원',hist:[],badge:0},
 'a-link-done': {use:true,consent:true,cfg:cfg3,ver:'v3',limit:'50,000원',badge:4,hist:[H('2026-12-14 14:20:18','v3.0','g1','동의 및 연동 켬','팬톡 에이전트에서 약관 동의 후 연동 활성화')]},
 'a-link-done-new': {use:true,consent:true,cfg:cfg0,ver:'v0 (미설정)',limit:'0원',badge:0,hist:[H('2026-12-14 14:20:18','v3.0','g1','동의 및 연동 켬','팬톡 에이전트에서 약관 동의 후 연동 활성화')]},
 'a-link-off': {use:false,consent:true,cfg:cfg3,ver:'v3',limit:'50,000원',badge:4,hist:[H('2026-12-14 15:02:11','v3.0','s1','연동 끔','연동 해제 — 팬톡 API 즉시 거절(2203)'),H('2026-12-14 14:20:18','v3.0','g1','동의 및 연동 켬','팬톡 에이전트에서 약관 동의 후 연동 활성화')]},
 'a-link-revoked': {use:false,consent:false,revoked:true,cfg:cfg3,ver:'v3',limit:'50,000원',badge:4,hist:[H('2026-12-14 15:02:11','v3.0','r1','동의 철회 · 연동 끔','동의 철회에 따른 연동 자동 해제'),H('2026-12-14 14:20:18','v3.0','g1','동의 및 연동 켬','팬톡 에이전트에서 약관 동의 후 연동 활성화')]},
 'a-link-revoke': {use:true,consent:true,cfg:cfg3,ver:'v3',limit:'50,000원',badge:4,modal:'revoke',hist:[H('2026-12-14 14:20:18','v3.0','g1','동의 및 연동 켬','팬톡 에이전트에서 약관 동의 후 연동 활성화')]},
 'a-link-terms': {use:true,consent:true,cfg:cfg3,ver:'v3',limit:'50,000원',badge:4,modal:'terms',hist:[H('2026-12-14 14:20:18','v3.0','g1','동의 및 연동 켬','팬톡 에이전트에서 약관 동의 후 연동 활성화')]},
};
for (const [k,o] of Object.entries(states)) fs.writeFileSync(k+'.html', page(o));
console.log(Object.keys(states).join(' '));
