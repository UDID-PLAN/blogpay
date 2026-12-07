# 실제 화면(Chrome) 캡처 프레임 → 기획서용 webp + 마커(%) 생성. 실행 위치: requests/fantalk-rest-api
import json, os
from PIL import Image
C='materials/capture'; OUT='v1.0/screens'
K=1568/1920  # CSS px → 캡처 px
for f in os.listdir(OUT): os.remove(os.path.join(OUT,f))
M={}
def save(name, im, marks):
    im.convert('RGB').save(f'{OUT}/{name}.webp','WEBP',quality=90)
    W,H=im.size
    M[name]=[{"n":n,"x":round(x0/W*100,2),"y":round(y0/H*100,2),"w":round((x1-x0)/W*100,2),"h":round((y1-y0)/H*100,2)} for n,(x0,y0,x1,y1) in marks]
def px(r, dx=0, dy=0):  # CSS rect → 캡처 px (크롭 원점 보정)
    return tuple(round(v*K) - (dx if i%2==0 else dy) for i,v in enumerate(r))
O=lambda n: Image.open(f'{C}/{n}.png')
# 관리자 (하단 16px 커서 영역 제외)
cr=lambda im: im.crop((0,0,1568,728))
save('a-scr001', cr(O('a-scr001')), [(1,px([200,170,1888,244])),(2,px([454,334,1888,414])),(3,px([910,346,976,378]))])
save('a-scr001-alert', cr(O('a-scr001-alert')), [(1,px([731,14,1181,193])),(2,px([910,346,976,378]))])
save('a-scr002', cr(O('a-scr002')), [(1,px([601,161,1311,317])),(2,px([601,327,1311,528])),(3,px([601,543,1311,585])),(4,px([601,585,1311,626])),(5,px([601,667,676,697]))])
# 약관 전문 (모달 스크롤 0/860/1442 이어 붙이기)
X0,X1=410,1150; segs=[('t0',0,860),('t1',860,1442),('t2',1442,2340)]
H=round(2340*K); canvas=Image.new('RGB',(X1-X0,H),'white'); y=0
for n,a,b in segs:
    s=O(n); off={'t0':0,'t1':860,'t2':1442}[n]
    top=round((a-off)*K); bot=round((b-off)*K); part=s.crop((X0,top,X1,bot)); canvas.paste(part,(0,round(a*K))); 
T={1:[551,491,1226,506],2:[551,636,1361,999],3:[551,895,1361,919],4:[552,850,1361,895],5:[551,1013,1361,1273],6:[551,1435,1109,1450],7:[551,1469,1361,1566],8:[551,1580,1361,1678],9:[551,1723,1358,1762],10:[551,1827,1361,1924]}
save('a-terms', canvas, [(n,px(r,X0,0)) for n,r in T.items()])
# 팬톡 상점 연결 (스크롤 0/762)
X0,X1=round(680*K),round(1230*K); H=round(1673*K); cv=Image.new('RGB',(X1-X0,H),'white')
cv.paste(O('f3a').crop((X0,0,X1,round(762*K))),(0,0)); cv.paste(O('f3b').crop((X0,0,X1,744)),(0,round(762*K)))
save('f-scr003', cv, [(1,px([717,480,1189,520],X0,0)),(2,px([717,1413,1189,1497],X0,0))])
# 웹챗
X0,Y0,X1,Y1=round(700*K),round(10*K),round(1220*K),round(900*K)
save('f-scr008', O('w-default').crop((X0,Y0,X1,Y1)), [(1,px([750,370,1072,406],X0,Y0)),(2,px([731,816,1189,847],X0,Y0)),(3,px([980,832,1034,845],X0,Y0))])
N={1:[739,498,1181,536],2:[739,544,1181,602],3:[739,610,1181,706],4:[739,714,1181,772],5:[739,780,1181,818],6:[739,826,1181,865]}
save('f-scr008-notice', O('w-notice').crop((X0,Y0,X1,Y1)), [(n,px(r,X0,Y0)) for n,r in N.items()])
# 상점 이용약관 (sy 702)
X0,Y0,X1,Y1=310,40,1260,740
save('s-terms', O('s-terms').crop((X0,Y0,X1,Y1)), [(1,px([407,323,1507,346],X0,Y0)),(2,px([407,369,1507,414],X0,Y0)),(3,px([407,414,1507,437],X0,Y0)),(4,px([407,437,1507,460],X0,Y0))])
# 상점 개인정보처리방침 : 3구간 이어 붙이기(가운데 생략 띠)
X0,X1=310,1260; parts=[(O('p1'),40,240),(O('p2'),40,590),(O('p3'),40,640)]
gap=24; Hs=sum(b-a for _,a,b in parts)+gap*2; cv=Image.new('RGB',(X1-X0,Hs),'white'); y=0; offs=[]
from PIL import ImageDraw
for i,(im,a,b) in enumerate(parts):
    cv.paste(im.crop((X0,a,X1,b)),(0,y)); offs.append(y-a); y+=b-a
    if i<2:
        d=ImageDraw.Draw(cv); d.rectangle((0,y,X1-X0,y+gap),fill=(243,244,246)); d.line((0,y+gap//2,X1-X0,y+gap//2),fill=(200,200,200)); y+=gap
o1,o2,o3=offs
save('s-privacy', cv, [(1,(330-X0,85+o1,1232-X0,122+o1)),(2,(330-X0,488+o2,1232-X0,535+o2)),(3,(330-X0,226+o3,1232-X0,287+o3)),(4,(329-X0,350+o3,1235-X0,500+o3)),(5,(329-X0,512+o3,1235-X0,532+o3)),(6,(329-X0,548+o3,1235-X0,630+o3))])
json.dump(M,open(f'{C}/marks.json','w'),ensure_ascii=False,indent=1)
for k in M: print(k, Image.open(f'{OUT}/{k}.webp').size, len(M[k]))
