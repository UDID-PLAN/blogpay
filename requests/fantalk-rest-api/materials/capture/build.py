# 실제 화면 캡처(Chrome, 원본 해상도) → 기획서용 webp + 마커(%). 실행 위치: requests/fantalk-rest-api
import json, os
from PIL import Image
C='materials/capture'; OUT='v1.0/screens'
for f in os.listdir(OUT): os.remove(os.path.join(OUT,f))
O=lambda n: Image.open(f'{C}/{n}.png').convert('RGB')
M={}
def save(name, im, marks):
    im.save(f'{OUT}/{name}.webp','WEBP',quality=90); W,H=im.size
    M[name]=[{"n":n,"x":round(a/W*100,2),"y":round(b/H*100,2),"w":round((c-a)/W*100,2),"h":round((d-b)/H*100,2)} for n,(a,b,c,d) in marks]
def pair(l,r):  # 좌우 절반 캡처 → 1920 폭
    L,R=O(l),O(r); cv=Image.new('RGB',(1920,L.height)); cv.paste(L,(0,0)); cv.paste(R,(960,0)); return cv
save('a-scr001', pair('a1L','a1R'), [(1,(454,334,1888,414)),(2,(910,346,976,378))])
save('a-scr001-alert', pair('a2L','a2R'), [(1,(731,14,1181,193)),(2,(910,346,976,378))])
save('a-scr002', pair('a3L','a3R'), [(1,(601,161,1311,317)),(2,(601,327,1311,528)),(3,(601,543,1311,585)),(4,(601,585,1311,626)),(5,(601,667,676,697))])
# 팬톡 상점 연결 : 원점 x 685.7, 스크롤 0 / 762
ox=560/ (1568/1920); a,b=O('f1'),O('f2'); cv=Image.new('RGB',(a.width,762+b.height),'white'); cv.paste(a.crop((0,0,a.width,762)),(0,0)); cv.paste(b,(0,762))
f=lambda r:(r[0]-ox,r[1],r[2]-ox,r[3])
save('f-scr003', cv, [(1,f((717,480,1189,520))),(2,f((717,1413,1189,1497)))])
# 웹챗 : 원점 (710.2, 17.1)
ox,oy=580/(1568/1920),14/(1568/1920); g=lambda r:(r[0]-ox,r[1]-oy,r[2]-ox,r[3]-oy)
save('f-scr008', O('w1'), [(1,g((731,816,1189,847))),(2,g((946,832,999,845)))])
N={1:(739,498,1181,536),2:(739,544,1181,602),3:(739,610,1181,706),4:(739,714,1181,772),5:(739,780,1181,818),6:(739,826,1181,865)}
save('f-scr008-notice', O('w2'), [(n,g(r)) for n,r in N.items()])
# 웹챗 본부장 제안안 UI (webchat.py 산출, 502x787) : 마커 = f-chat-rects.json
R=json.load(open(f'{C}/f-chat-rects.json'))
for nm,key,ks in [('f-chat-otp','otp',['c','m']),('f-chat-popup','popup',['s1','s2']),('f-chat-confirm','confirm',['k'])]:
    save(nm, O(nm), [(i+1,(R[key][k][0],R[key][k][1],458,R[key][k][3]) if k=='m' else tuple(R[key][k])) for i,k in enumerate(ks)])
json.dump(M,open(f'{C}/marks.json','w'),ensure_ascii=False,indent=1)
for k in M: print(k, Image.open(f'{OUT}/{k}.webp').size)
