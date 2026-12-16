// 팬톡 에이전트 화면 캡처용 오버레이 (팬톡 실제 페이지 DOM 위에 #mockRoot 주입). 사용: __mock('login'|'signup'|'task0'|'task1'|'change'|'done'); __marks() → {H, marks:[[n,x,y,w,h]]}
(()=>{
const ff=getComputedStyle(document.body).fontFamily;
const css=`#mockRoot{position:fixed;inset:0;z-index:2147483000;background:#f3f3f3;font-family:${ff};color:#262626;overflow:hidden;font-size:14px;letter-spacing:0}
#mockRoot *{box-sizing:border-box;margin:0;padding:0}
#mockRoot .pn{position:absolute;left:50%;width:580px;margin-left:-290px;background:#fff;border-radius:24px;padding:28px 32px 30px;box-shadow:0 6px 24px rgba(0,0,0,.07)}
#mockRoot .stp{display:flex;gap:6px}
#mockRoot .stp div{flex:1;border-top:3px solid #e5e5e5;padding-top:9px;font-size:12px;color:#a3a3a3;line-height:16px;white-space:nowrap}
#mockRoot .stp .ok{border-color:#9ca3af;color:#737373}#mockRoot .stp .on{border-color:#262626;color:#262626;font-weight:700}
#mockRoot .hd{margin-top:20px}#mockRoot .hd.t0{margin-top:0}
#mockRoot h1{font-size:24px;line-height:32px;font-weight:700}
#mockRoot .sd{font-size:14px;line-height:22px;color:#737373;margin-top:4px}
#mockRoot .shp{display:flex;align-items:center;gap:12px;background:#fafafa;border:1px solid #ebebeb;border-radius:14px;padding:0 14px;height:60px;margin-top:16px}
#mockRoot .ic{width:34px;height:34px;border-radius:10px;background:#eef0ff;color:#4f46e5;font-weight:700;display:flex;align-items:center;justify-content:center;font-size:13px;flex:none}
#mockRoot .ic.g{background:#f3f3f5;color:#737373}
#mockRoot .shp b{display:block;font-size:14px;line-height:19px}#mockRoot .shp span{display:block;font-size:13px;color:#737373;line-height:18px}
#mockRoot .cd{margin-top:13px;border:1px solid #ebebeb;border-radius:16px;padding:20px 22px 24px}
#mockRoot .cd h2{font-size:20px;line-height:26px;font-weight:700}
#mockRoot .gb{margin-top:16px;height:37px;border:1px solid #d4d4d4;border-radius:999px;display:flex;align-items:center;justify-content:center;gap:8px;font-size:13px;font-weight:700}
#mockRoot .gb i{font-style:normal;color:#4285f4;font-weight:700}
#mockRoot .dv{margin-top:12px;display:flex;align-items:center;gap:10px;font-size:11px;color:#a3a3a3;line-height:14px}#mockRoot .dv:before,#mockRoot .dv:after{content:"";flex:1;height:1px;background:#e5e5e5}
#mockRoot .lb{margin-top:12px;font-size:13px;font-weight:700;line-height:16px}
#mockRoot .in{margin-top:5px;height:36px;border:1px solid #d4d4d4;border-radius:10px;padding:0 13px;line-height:34px;font-size:14px;color:#a3a3a3;display:flex;justify-content:space-between;align-items:center}
#mockRoot .in svg{width:16px;height:16px}
#mockRoot .hn{margin-top:4px;font-size:11px;color:#737373;line-height:14px}
#mockRoot .lk{margin-top:10px;font-size:13px;line-height:16px;color:#4f46e5}
#mockRoot .ck{margin-top:11px;display:flex;align-items:center;gap:8px;font-size:13px;line-height:17px}
#mockRoot .ck i{width:17px;height:17px;border:1.5px solid #a3a3a3;border-radius:5px;flex:none;background:#fff}
#mockRoot .pill{margin-top:10px;height:42px;border-radius:999px;background:#262626;color:#fff;font-size:14px;font-weight:700;display:flex;align-items:center;justify-content:center}
#mockRoot .pill.w{background:#fff;color:#262626;border:1px solid #d4d4d4}
#mockRoot .ft{margin-top:11px;text-align:center;font-size:12.5px;color:#737373;line-height:16px}#mockRoot .ft b{color:#4f46e5;font-weight:700}
#mockRoot .tm{margin-top:14px;border:1px solid #ebebeb;border-radius:12px;padding:6px 13px}
#mockRoot .tm .r{display:flex;align-items:flex-start;gap:9px;padding:7px 0;font-size:13px;line-height:17px}
#mockRoot .tm .r.a{font-weight:700;border-bottom:1px solid #ebebeb;padding:8px 0 9px;margin-bottom:2px}
#mockRoot .tm .r i{width:17px;height:17px;border:1.5px solid #a3a3a3;border-radius:5px;flex:none;background:#fff}
#mockRoot .tm .r div{flex:1}#mockRoot .tm .r small{display:block;font-size:11px;color:#737373;line-height:15px;margin-top:2px}
#mockRoot .tm .r u{text-decoration:none;color:#a3a3a3;font-size:14px;line-height:17px}
#mockRoot .lg{display:flex;gap:8px;margin-top:16px}
#mockRoot .lg div{flex:1;background:#fafafa;border:1px solid #ebebeb;border-radius:12px;padding:12px 13px;height:67px}
#mockRoot .lg b{display:block;font-size:13px;line-height:18px}#mockRoot .lg span{display:block;font-size:11px;line-height:15px;color:#737373;margin-top:3px}
#mockRoot .tb{margin-top:12px;border:1px solid #ebebeb;border-radius:12px;overflow:hidden}
#mockRoot .tb .h{height:28px;background:#fafafa;display:flex;justify-content:space-between;align-items:center;padding:0 14px;font-size:12px;font-weight:700;color:#737373}
#mockRoot .tb .r{height:33px;border-top:1px solid #f0f0f0;display:flex;justify-content:space-between;align-items:center;padding:0 14px;font-size:13px}
#mockRoot .sg{width:190px;height:24px;border:1px solid #d4d4d4;border-radius:999px;display:flex;overflow:hidden;margin-right:-1px}
#mockRoot .sg span{flex:1;display:flex;align-items:center;justify-content:center;font-size:11px;color:#737373;border-left:1px solid #e5e5e5;white-space:nowrap}#mockRoot .sg span:first-child{border-left:0}
#mockRoot .sg span.s{background:#262626;color:#fff;font-weight:700;border-color:#262626}
#mockRoot .bn{margin-top:12px;height:35px;border:1px solid #fed7aa;background:#fff7ed;color:#9a3412;border-radius:10px;padding:0 13px;font-size:13px;line-height:33px}
#mockRoot .lm{margin-top:12px}
#mockRoot .lm .row{display:flex;align-items:center;gap:8px;font-size:13px}#mockRoot .lm .row b{margin-right:4px}
#mockRoot .lm .box{width:96px;height:32px;border:1px solid #d4d4d4;border-radius:10px;text-align:right;padding:0 12px;line-height:30px;font-size:13px;background:#fff}#mockRoot .lm .box.d{background:#f3f3f3;border-color:#e5e5e5}
#mockRoot .lm ul{margin-top:8px;padding-left:16px;font-size:12px;line-height:18px;color:#737373;list-style:disc}#mockRoot .lm li{margin:0;padding:0}
#mockRoot .bt{display:flex;gap:10px;margin-top:12px}#mockRoot .bt .pill{flex:1;margin-top:0}
#mockRoot .cd2{margin-top:16px;border:1px solid #ebebeb;border-radius:16px;padding:12px}
#mockRoot .li{display:flex;align-items:center;gap:14px;height:58px;padding:0 10px;border-radius:12px}#mockRoot .li.s{background:#f5f5ff}
#mockRoot .li b{font-size:15px;line-height:20px}#mockRoot .li span.sb{display:block;font-size:12px;color:#737373;line-height:16px;margin-top:2px}
#mockRoot .tg{display:inline-block;font-size:11px;font-weight:700;padding:2px 8px;border-radius:999px;background:#ecfdf5;color:#047857;margin-left:8px;line-height:15px}
#mockRoot .big{margin-top:16px}`;
const STEPS=(n)=>`<div class="stp" data-m="1">${['1. 계정 연결','2. 워크스페이스','3. 업무 설정','4. 자료 준비','5. 답변 테스트'].map((t,i)=>`<div class="${i+1<n?'ok':i+1===n?'on':''}">${t}</div>`).join('')}</div>`;
const HD=(t,s,c='')=>`<div class="hd ${c}"><h1>${t}</h1><p class="sd">${s}</p></div>`;
const SHOP=`<div class="shp" data-m="3"><div class="ic">샘</div><div><b>샘플몰</b><span>sample.shop.blogpay.co.kr</span></div></div>`;
const EYE=`<svg viewBox="0 0 24 24" fill="none" stroke="#9ca3af" stroke-width="1.8"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>`;
const GB=`<div class="gb" data-m="4"><i>G</i>구글로 계속하기</div><div class="dv">또는 이메일로 계속하기</div>`;
const F=(l,p,e)=>`<div class="lb">${l}</div><div class="in"><span>${p}</span>${e?EYE:''}</div>`;
const TASKS=['주문 정보 변경','주문 전체취소','주문 부분취소','주문 부분취소 철회','교환/반품 신청','환불 계좌 입력','현금영수증 발급','현금영수증 취소','정기결제 구독 취소'];
const MODES=['사용 안함','요청 접수만','자동 처리'];
const SEL1=[1,2,1,0,1,2,2,0,0];
const LEG=`<div class="lg" data-m="LG">${[['사용 안함','AI의 해당 업무 처리 제한'],['요청 접수만','요청 접수까지만 수행'],['자동 처리','조건이 맞으면 AI가 바로 처리']].map(a=>`<div><b>${a[0]}</b><span>${a[1]}</span></div>`).join('')}</div>`;
const TB=(sel,n)=>`<div class="tb" data-m="${n}"><div class="h"><span>AI 업무</span><span>처리 방식</span></div>${TASKS.map((t,i)=>`<div class="r"><span>${t}</span><div class="sg">${MODES.map((m,j)=>`<span class="${sel[i]===j?'s':''}">${m}</span>`).join('')}</div></div>`).join('')}</div>`;
const AG=(n)=>`<div class="ck" data-m="${n}"><i style="background:#262626;border-color:#262626"></i>(필수) 선택한 업무의 처리에 동의합니다</div>`;
const AGU=(n)=>`<div class="ck" data-m="${n}"><i></i>(필수) 선택한 업무의 처리에 동의합니다</div>`;
const BN=`<div class="bn" data-m="BN">자동 처리를 선택한 업무는 AI가 바로 처리합니다. 처리 범위와 한도를 다시 확인하세요.</div>`;
const LM=(on,n)=>`<div class="lm" data-m="${n}"><div class="row"><b>자동 처리 한도</b><div class="box ${on?'':'d'}">${on?'50,000':''}</div><span>원</span></div><ul><li>설정 금액 이하의 건은 자동 처리되며, 초과하면 요청 접수로 처리됩니다.</li><li>자동 처리를 하나라도 선택하면 반드시 입력해야 합니다.</li></ul></div>`;
const S={
login:()=>STEPS(1)+HD('팬톡 AI 시작하기','팬톡 계정으로 로그인하거나 새 계정을 만들어 주세요.').replace('class="hd "','class="hd" data-m="2"')+SHOP+`<div class="cd"><h2>팬톡 로그인하기</h2>${GB}<div data-m="5">${F('이메일','example@email.com')}${F('비밀번호','비밀번호를 입력하세요',1)}<div class="lk">비밀번호를 잊으셨나요?</div><div class="ck"><i></i>로그인 상태 유지</div></div><div class="pill" data-m="6">로그인</div><div class="ft">계정이 없으신가요? <b data-m="7">무료로 가입하기</b></div></div>`,
signup:()=>STEPS(1)+HD('팬톡 AI 시작하기','팬톡 계정으로 로그인하거나 새 계정을 만들어 주세요.').replace('class="hd "','class="hd" data-m="2"')+SHOP+`<div class="cd"><h2>팬톡 시작하기</h2>${GB}<div data-m="5">${F('이름','홍길동')}${F('이메일','example@email.com')}${F('비밀번호','비밀번호를 입력하세요',1)}<div class="hn">8자 이상, 대문자·소문자·숫자 포함</div>${F('비밀번호 확인','비밀번호를 다시 입력하세요',1)}</div><div class="tm" data-m="6"><div class="r a"><i></i>모두 동의합니다</div><div class="r"><i></i><div>(필수) 서비스 이용약관 동의</div><u>›</u></div><div class="r"><i></i><div>(필수) 개인정보 수집·이용 동의</div><u>›</u></div><div class="r"><i></i><div>(선택) 마케팅 정보 수신 동의<small>새 기능 소식과 활용 팁을 이메일·문자로 보내드려요. 동의하지 않아도 가입할 수 있어요.</small></div><u>›</u></div></div><div class="pill" style="margin-top:12px" data-m="7">가입하기</div><div class="ft">이미 계정이 있으신가요? <b data-m="8">로그인</b></div></div>`,
task0:()=>STEPS(3)+HD('AI 업무 설정','AI에 맡길 업무와 업무별 처리 방식을 선택해 주세요.').replace('class="hd "','class="hd" data-m="2"')+LEG.replace('LG','3')+TB([1,1,1,1,1,1,1,1,1],4)+LM(0,5)+AGU(6)+`<div class="pill" style="margin-top:12px" data-m="7">다음</div>`,
task1:()=>STEPS(3)+HD('AI 업무 설정','AI에 맡길 업무와 업무별 처리 방식을 선택해 주세요.').replace('class="hd "','class="hd" data-m="2"')+LEG.replace('LG','3')+TB(SEL1,4)+BN.replace('BN','5')+LM(1,6)+AG(7)+`<div class="pill" style="margin-top:12px" data-m="8">다음</div>`,
change:()=>HD('AI 업무 설정','AI에 맡길 업무와 업무별 처리 방식을 선택해 주세요.','t0').replace('class="hd t0"','class="hd t0" data-m="1"')+LEG.replace('LG','2')+TB(SEL1,3)+BN.replace('BN','4')+LM(1,5)+AG(6)+`<div class="bt"><div class="pill w" data-m="7">취소</div><div class="pill" data-m="8">저장</div></div>`,
done:()=>`<div class="stp">${[1,2,3,4,5].map(i=>`<div class="ok">${['1. 계정 연결','2. 워크스페이스','3. 업무 설정','4. 자료 준비','5. 답변 테스트'][i-1]}</div>`).join('')}</div>`+HD('팬톡 AI 연동 완료','이제 쇼핑몰에서 팬톡 AI가 고객 문의에 응대합니다.').replace('class="hd "','class="hd" data-m="1"')+`<div class="cd2" data-m="2"><div class="li s"><div class="ic">샘</div><div><b>샘플몰</b><span class="sb">쇼핑몰 · sample.shop.blogpay.co.kr</span></div></div><div class="li"><div class="ic g">워</div><div><b>샘플몰</b><span class="sb">연동 워크스페이스</span></div></div></div><div class="pill big" data-m="3">확인</div>`
};
window.__mock=(name,top=24)=>{document.getElementById('mockRoot')?.remove();document.getElementById('mockCss')?.remove();const s=document.createElement('style');s.id='mockCss';s.textContent=css;document.head.appendChild(s);const r=document.createElement('div');r.id='mockRoot';r.innerHTML=`<div class="pn" style="top:${top}px">${S[name]()}</div>`;document.body.appendChild(r);return name};
window.__marks=()=>{const pn=document.querySelector('#mockRoot .pn').getBoundingClientRect();const H=Math.ceil(pn.bottom+24);const out=[];document.querySelectorAll('#mockRoot [data-m]').forEach(e=>{const r=e.getBoundingClientRect();out.push([+e.dataset.m,+(((r.left-338)/1244*100).toFixed(1)),+((r.top/H*100).toFixed(1)),+((r.width/1244*100).toFixed(1)),+((r.height/H*100).toFixed(1))])});return JSON.stringify({H,panelBottom:pn.bottom,marks:out.sort((a,b)=>a[0]-b[0])})};
return 'ok'})();
// 설정 충돌 알림: 설정 변경 화면 + 시스템 알림 (conflict)
(()=>{const o=window.__mock;window.__mock=(n,t)=>{if(n!=='conflict')return o(n,t);o('change',t);const pn=document.querySelector('#mockRoot .pn');const st=document.createElement('style');st.textContent='#mockRoot .sc{position:absolute;inset:0;border-radius:24px;background:rgba(0,0,0,.32)}#mockRoot .dl{position:absolute;left:36px;top:230px;width:508px;background:#fff;border-radius:24px;padding:26px 24px 24px;box-shadow:0 12px 40px rgba(0,0,0,.2)}#mockRoot .dl h3{font-size:17px;line-height:24px;font-weight:700}#mockRoot .dl p{margin-top:16px;font-size:13.5px;line-height:19px;color:#737373}#mockRoot .dl .ok{margin:22px 0 0 auto;width:64px;height:38px;border-radius:999px;background:#262626;color:#fff;font-size:14px;font-weight:700;display:flex;align-items:center;justify-content:center}';document.head.appendChild(st);pn.insertAdjacentHTML('beforeend','<div class="sc"></div><div class="dl"><h3 data-m="1">설정 변경 안내</h3><p data-m="1">최신 설정이 반영되어 입력하신 내용은 저장되지 않았습니다.<br>변경된 설정을 확인한 후 다시 저장해 주세요.</p><div class="ok" data-m="2">확인</div></div>');return n}})();
