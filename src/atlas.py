"""A3 observations from the Blender orthographic plan. All photo placements are vector clipping windows in PDF."""
from pathlib import Path
import math,sys,json,os,re,tempfile
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics as metrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from fontTools import subset
from fontTools.ttLib import TTFont as FT
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import Image
ROOT=next((Path(arg).resolve() for arg in sys.argv[1:] if not arg.startswith('--')),Path(__file__).resolve().parents[1])
TMP=Path(os.environ.get('DC_PDF_TMP',str(Path(tempfile.gettempdir())/'DC-plan-fonts')))
TMP.mkdir(parents=True,exist_ok=True)
OUT=ROOT/'output'/'pdf'
OUT.mkdir(parents=True,exist_ok=True)
TARGET=OUT/'双校区建筑校核图_A3.pdf'
draft=TMP/'proof.pdf'
if '--draft' in sys.argv:TARGET=draft
plan=ROOT/'renders/DC_10.png'
report=json.loads((ROOT/'模型核验.json').read_text('utf8'))
d={v['name'].removeprefix('定位 · '):v['xyz'] for v in json.loads((ROOT/'资料/定位点索引.json').read_text('utf8'))}
x0,y0=report['总平面边界_m']['左下']
x1,y1=report['总平面边界_m']['右上']
with Image.open(plan) as im:assert im.size==(2880,9000)
assert x1-x0==288 and y1-y0==900
wear=report['定位点数']
ink='#19332F'; muted='#556762';soft='#82938C';line='#C4CBC4';paper='#F9F8F3';white='#FFFFFF';gold='#B77339';rust='#9D432D';dark='#183C36';jade='#226258';olive='#635638';blue='#365F72'
face=Path(os.environ.get('DC_PLAN_FONT','C:/Windows/Fonts/NotoSansSC-VF.ttf'))
chars=Path(__file__).read_text('utf8')+''.join(d)+''.join(chr(i) for i in range(32,127))
cmap={}
import hashlib
for font,bold in [('plain',417),('bold',625)]:
    name=TMP/('Noto-'+str(bold)+'-'+hashlib.sha256(chars.encode('utf8')).hexdigest()[:8]+'.ttf')
    if not name.exists():
        f=FT(face)
        opt=subset.Options()
        opt.layout_features=[];opt.hinting=False
        sub=subset.Subsetter(options=opt);sub.populate(text=chars);sub.subset(f)
        if 'fvar' in f:instantiateVariableFont(f,{'wght':bold},inplace=True)
        family='DCCampusNotoSC'+str(bold)
        for r in f['name'].names:
            if r.nameID in (1,4,6,16):r.string=family.encode(r.getEncoding())
        for nid in (1,4,6):f['name'].setName(family,nid,3,1,0x409)
        f.save(name);f.close()
    f=FT(name);cmap[font]=set(f.getBestCmap());f.close()
    metrics.registerFont(TTFont(font,str(name)))
c=Canvas(str(TARGET),pagesize=(297*mm,420*mm),pageCompression=1)
c.setAuthor('EchoJohn and contributors | CC BY-NC-SA 4.0 | https://github.com/EchoJohn/dancheng-campus-blender')
c.setKeywords('Dancheng, Blender, https://creativecommons.org/licenses/by-nc-sa/4.0/')
c.setCreator('Blender / Dancheng Campus Atlas')
c.setTitle('郸城一高与郸城一中  |  双校区建筑校核图')
c.setSubject('A3 校园总平面及五幅分区详图。图上尺寸为 Blender 模型值，未经现场测绘。')
warnings=[]
def make(w,h):
    global W,H
    W=w;H=h
    c.setPageSize((w*mm,h*mm))
    c.setLineJoin(1);c.setLineCap(1)
    rect(0,0,w,h,paper)
def dot(x,y,r,co,edge=None,lw=.2):
    c.setFillColor(HexColor(co))
    if edge:c.setStrokeColor(HexColor(edge));c.setLineWidth(lw*mm)
    c.circle(x*mm,(H-y)*mm,r*mm,fill=1,stroke=int(bool(edge)))
def rule(x,y,u,v,co=line,lw=.2):
    c.setStrokeColor(HexColor(co));c.setLineWidth(lw*mm)
    c.line(x*mm,(H-y)*mm,u*mm,(H-v)*mm)
def rect(x,y,w,h,bg=None,outline=None,lw=.2,r=0):
    if bg:c.setFillColor(HexColor(bg))
    if outline:c.setStrokeColor(HexColor(outline));c.setLineWidth(lw*mm)
    c.roundRect(x*mm,(H-y-h)*mm,w*mm,h*mm,r*mm,stroke=int(bool(outline)),fill=int(bool(bg)))
def tw(t,z=10,f='plain'):return metrics.stringWidth(str(t),f,z)/mm
def txt(x,y,t,z=10,f='plain',co=ink,align='left',limit=0):
    # All text coordinates use the baseline, referenced to the top-left of the physical page.
    t=str(t);n=tw(t,z,f)
    assert all(ord(k) in cmap[f] for k in t),[k for k in t if ord(k) not in cmap[f]]
    if limit and n>limit+.1:warnings.append(('long',t,round(n,1),limit))
    l=x if align=='left' else x-n if align=='right' else x-.5*n
    if l<-.1 or l+n>W+.1 or not 0<=y<=H:warnings.append(('outside',t))
    c.setFillColor(HexColor(co));c.setFont(f,z);c.drawString(l*mm,(H-y)*mm,t)
    return n
def para(x,y,t,w,z=10,gap=5.45,co=muted,face='plain'):
    l='';parts=re.findall(r'[a-zA-Z0-9]+(?:[.][0-9]+)?|.',t)
    for u in parts:
        if tw(l+u,z,face)>w and u not in '，。；！、）”》】' and l:
            txt(x,y,l,z,face,co);l='';y+=gap
        l+=u
    if l:txt(x,y,l,z,face,co)
    return y
def crop(path,x,y,w,h,iw,ih,cutx=.5,cuty=.5):
    c.saveState()
    p=c.beginPath()
    p.rect(x*mm,(H-y-h)*mm,w*mm,h*mm)
    c.clipPath(p,stroke=0,fill=0)
    k=max(w/iw,h/ih)
    width=iw*k;height=ih*k
    c.drawImage(str(path),(x-(width-w)*cutx)*mm,(H-y-h-(height-h)*(1-cuty))*mm,width*mm,height*mm)
    c.restoreState()
def shot(k,x,y,w,h,cut=.5):
    p=ROOT/('thumbs/DC_%02d.jpg'%k)
    with Image.open(p) as im:iw,ih=im.size
    crop(p,x,y,w,h,iw,ih,.5,cut)
def north(x,y,co=ink):
    # The vertical arrow is model +Y. True north is slightly east of this axis.
    txt(x,y-1,'N',9.3,'bold',co,'center')
    p=c.beginPath();p.moveTo(x*mm,(H-y-.7)*mm)
    for dx,dy in [(-2.3,8.4),(0.,6.85),(2.3,8.4)]:p.lineTo((x+dx)*mm,(H-y-dy)*mm)
    p.close();c.setStrokeColor(HexColor(co));c.setFillColor(HexColor(co));c.setLineWidth(.33*mm);c.drawPath(p,fill=0,stroke=1)
    p=c.beginPath();p.moveTo(x*mm,(H-y-.7)*mm);p.lineTo((x-2.3)*mm,(H-y-8.4)*mm);p.lineTo(x*mm,(H-y-6.85)*mm);p.close();c.drawPath(p,fill=1,stroke=1)
def scale(x,y,k=1.,co=ink):
    step=25 if k==1 else 50
    for i in range(4):
        rect(x+i*k*step,y,k*step,1.53,co if not i%2 else paper,co,.17)
    for i in (0,1,2,4):txt(x+i*k*step,y-1.47,str(i*step)+(' m' if i==4 else ''),8,'bold',co,'center')
def pict(x,y,co=ink):
    for i in range(5):
        h=(5.2,7.66,9.12,7.66,5.2)[i]
        a=x+i*3.61
        rect(a,y-h,3.61,h,None,co,.36)
        for j in range(2):rule(a+.72,y-1.76-j*1.67,a+2.89,y-1.76-j*1.67,co,.28)
        if h>7:rule(a+.72,y-5.15,a+2.89,y-5.15,co,.28)
    rule(x-.88,y,x+18.96,y,co,.51)
def footer(n=1):
    j=H-11
    rule(14,j-1,W-14,j-1,ink,.32)
    txt(14,j+4.3,'郸城一高与郸城一中    /    校园路双校区',8.9,'bold',dark)
    txt(W/2,j+4.3,'影像估建，单位为米。A3 原大打印 100%    ·    EchoJohn 和项目贡献者    /    CC BY-NC-SA 4.0',8.4,'plain',muted,'center')
    txt(W-14,j+4.3,'DC     /     '+str(n).zfill(2)+'    /    06',9,'bold',dark,'right')
    c.showPage()
def model(x,y,w,h,xwest,ynorth,k):
    # Exactly k paper millimetres per metre in both directions. No cropping of source bitmap files.
    assert -148.5001<=xwest and xwest+w/k<=139.5001 and ynorth<=505.001 and ynorth-h/k>=-395.001
    c.saveState()
    p=c.beginPath();p.rect(x*mm,(H-y-h)*mm,w*mm,h*mm);c.clipPath(p,fill=0,stroke=0)
    c.drawImage(str(plan),(x+(x0-xwest)*k)*mm,(H-y-(ynorth-y0)*k)*mm,(x1-x0)*k*mm,(y1-y0)*k*mm)
    c.restoreState();rect(x,y,w,h,None,ink,.24)
    return lambda u,v:(x+(u-xwest)*k,y+(ynorth-v)*k)
def marker(x,y,t,color=ink,rad=3.27):
    dot(x,y,rad,color,paper,.46)
    txt(x,y+.99,t,8.15,'bold',white,'center')
def tag(x,y,t,color=ink,z=10.75,stroke=white):
    w=tw(t,z,'bold')+6.26;h=6.86
    rect(x-w/2,y-h/2,w,h,color,stroke,.33,1.18)
    txt(x,y+1.25,t,z,'bold',white,'center')
def leader(transform,p,q,t,co=ink):
    x,y=transform(*p);u,v=transform(*q)
    rule(x,y,u,v,'#2B3737',.88);rule(x,y,u,v,white,.45)
    dot(x,y,1.28,co,white,.4)
    tag(u,v,t,co,10.1)
def dim(transform,p,q,v,caption,k=1):
    # Dimension witness lines and arrows in screen coordinates. For vertical segments.
    x,y=transform(*p);z,w=transform(*q);u=transform(v,0)[0]
    direction=1 if y<w else -1
    for a,b,dy in [(x,y,direction),(z,w,-direction)]:
        for col,lw in ((ink,.9),(paper,.42)):rule(a,b,u+(1 if u>a else -1)*1.6,b,col,lw)
        dot(a,b,1.06,paper,ink,.33)
    rule(u,y,u,w,ink,1.12);rule(u,y,u,w,paper,.52)
    for a,dy in [(y,direction),(w,-direction)]:
        for s in (-1,1):
            rule(u,a,u+s*1.06,a+dy*2.92,ink,.94);rule(u,a,u+s*1.06,a+dy*2.92,white,.54)
    tag(u,(y+w)/2,caption,blue,9.71)

def full():
    make(297,420)
    c.bookmarkPage('overview')
    c.addOutlineEntry('01  双校区建筑总平面','overview',level=0,closed=False)
    pict(14.83,24.7)
    txt(39.2,23.44,'郸城一高与郸城一中',25.8,'bold')
    txt(39.5,31.6,'校园路双校区    /    建筑总平面',11.6,'plain',muted)
    north(230,19)
    txt(283,21.7,'01  /  06',18.7,'bold',rust,'right')
    txt(283,30.27,'A3       1 : 2500',11,'bold',ink,'right')
    rule(14,36,283,36,ink,.42)
    t=model(14,42,115.2,360,x0,y1,.4)
    # The marker numbers are an index to the drawings rather than school door numbers.
    pts=[(-54,390),(73,394),(-41,284),(-77,213),(0,218),(77,213),(0,146.3),(-63,92),
         (0,92.62),(-64.79,40),(64.79,40),(0,0),(.423,-43.698),(69.575,-82.885),(-68.775,-82.885),
         (-69.04,-125.335),(.31,-123),(69.74,-125.34),(62,-174.22),(-39.26,-245),(62.16,-270),(-42,-355)]
    names=['田径场与足球场','六排公寓','篮球场','桃李苑','状元桥与双池','东餐厅','综合办公楼',
           '明德楼','未来雕塑','自强楼','卓越楼','一高南门','一中北门','至善楼','崇德楼','行健楼','办公楼','复兴楼',
           '风华苑','田径场与球场','四排公寓','南端高层']
    def jump(i,x,y,w=3.62):
        page=2 if i<=3 else 3 if i<=9 else 4 if i<=13 else 5 if i<=19 else 6
        c.linkRect('',f's{page}',((x-3.6)*mm,(H-y-3.6)*mm,(x+w)*mm,(H-y+3.6)*mm),relative=0,thickness=0)
    for i,(x,y) in enumerate(pts,1):
        marker(*t(x,y),str(i).zfill(2),jade if i<=12 else rust)
        jump(i,*t(x,y))
    tag(*t(77,-21.47),'校园路',blue,9.25)
    shot(74,140,42,143,79,.46)
    txt(140,128.2,'从西向东看校园路，左为一高，右为一中。',9.8,'plain',muted)
    txt(283,128.2,'图册 74',9.8,'bold',muted,'right')
    def index(x,y,title,start,end,co):
        rule(x,y,283,y,line,.26)
        txt(x,y+9,title,14.6,'bold',co)
        txt(283,y+8.5,'位置索引',9.6,'plain',muted,'right')
        n=math.ceil((end-start+1)/2)
        for i in range(start,end+1):
            u=x+3.55+(i-start)//n*74.5
            v=y+18+((i-start)%n)*9.45
            marker(u,v,str(i).zfill(2),co,3.38)
            jump(i,u,v,58.)
            txt(u+6.64,v+1.32,names[i-1],11.38,'plain',ink,limit=59)
    index(140,134.2,'一高  /  校园路北',1,12,jade)
    index(140,208.7,'一中  /  校园路南',13,22,rust)
    rule(140,273,283,273,line,.27)
    txt(140,282.7,'分区图索引',14.1,'bold',ink)
    txt(283,282.7,'A3     1 : 1000',10.5,'bold',muted,'right')
    for i,(label,nm) in enumerate([('一高运动与生活区','西看台 / 田径场 / 六排公寓'),('一高教学与园景','综合楼 / 餐厅 / 状元桥'),('校园路两侧','南北校门 / 两院前场 / 车棚'),
                                      ('一中教学与餐厅','四座教学楼 / 办公楼 / 风华苑'),('一中运动与生活区','球场 / 星海楼 / 南端高层')],2):
        y=292.8+9.3*(i-2)
        txt(140,y,str(i).zfill(2),10.8,'bold',jade if i<4 else blue if i==4 else rust)
        txt(150.7,y,label,11,'bold')
        txt(283,y,nm,10,'plain',muted,'right')
        c.linkRect('',f's{i}',(140*mm,(H-y-1.9)*mm,283*mm,(H-y+5.1)*mm),relative=0,thickness=0)
    rule(140,335.8,283,335.8,line,.26)
    txt(140,345.2,'怎样读这套图',13.3,'bold')
    y=para(140,354.1,'点击圆点或名称可看分区图，编号只用于查图。图面上方沿两院中轴向北，约为真北偏西 1.86°。一高校名石花坛中心为坐标原点。',142.5,10.6,gap=5.65)
    y=para(140,y+7.3,'地面照片、俯视影像与航拍摄于不同年份。围墙、背立面和校外街坊均含估计。图册中可展开各视角的公开资料与估测范围。',142.5,10.6,gap=5.65)
    scale(142,398.8,.4)
    txt(283,400.45,'纸上 40 mm = 模型 100 m',9.6,'bold',muted,'right')
    footer()
def spread(n,title,side,northing,k,scene,caption,cells,pairs,note):
    global t,col
    make(420,297);col=jade if n<4 else rust if n>4 else blue
    c.bookmarkPage('s'+str(n))
    c.addOutlineEntry('0'+str(n)+'  '+title,'s'+str(n),level=0)
    pict(14.85,22,col)
    txt(39.6,22.5,title,23.6,'bold')
    txt(270,21.68,side,11,'plain',muted,'right')
    rule(14,29.6,406,29.6,ink,.4)
    north(290,16,col)
    txt(359,21.68,'A3      1 : 1000',12.2,'bold',ink,'right')
    txt(406,22.1,f'{n:02}  /  06',18.4,'bold',col,'right')
    t=model(14,39.5,256,232,-132.5,northing,1.)
    for x in range(-125,124,5):
        u,v=t(x,northing)
        long=x%50==0
        h=2.28 if long else 1.28 if x%25==0 else .71
        rule(u,v-h,u,v,ink if long else soft,.24 if long else .14)
        if long:txt(u,v-3.1,'X '+str(x),7.9,'bold',muted,'center')
    for y in range(northing-231,northing):
        if y%5:continue
        u,v=t(123.5,y)
        long=y%50==0
        h=2.04 if long else 1.3 if y%25==0 else .71
        rule(u,v,u+h,v,ink if long else soft,.24 if long else .14)
        if long:txt(u+2.87,v+.94,str(y),7.7,'bold',muted)
    scale(14,279.54,1.,ink)
    txt(270,281.21,'北向沿 Y 轴    /    边注坐标与尺寸单位均为米',9,'plain',muted,'right')
    rule(283,39.5,283,281.1,line,.29)
    shot(k,290,39.5,116,67,.47)
    txt(290,113.9,caption,10.3,'bold',ink,limit=90)
    txt(406,113.9,f'图册 {k:02}',9.8,'plain',muted,'right')
    rule(290,120.4,406,120.4,line,.26)
    txt(290,131.2,'模型尺寸',13.34,'bold',col)
    for i,(a,b) in enumerate(cells):
        y=142.14+i*9.27
        txt(290,y,a,10.68,'plain',ink,limit=62)
        txt(406,y,b,11.12,'bold',col,'right',limit=57)
        rule(290,y+2.77,406,y+2.77,line,.14)
    txt(290,191.03,'分区判读',13.27,'bold',col)
    y=194.87
    for i,(a,b) in enumerate(pairs,1):
        txt(290,y+5.4,a,10.85,'bold',ink,limit=115)
        y=para(290,y+11.04,b,115.67,10.02,gap=5.5)+4.52
    if y>259.35:warnings.append(('page notes',n,y))
    rule(290,261.13,406,261.13,line,.22)
    txt(290,269.5,'相邻图幅',9.27,'bold',col)
    for pos,pg in enumerate(scene.split('、')):
        u=310+pos*14.5
        txt(u,269.5,pg,9.7,'bold',col)
        rule(u,270.78,u+4.42,270.78,col,.23)
        c.linkRect('','s'+str(int(pg)),((u-4)*mm,(H-273)*mm,(u+9)*mm,(H-263)*mm),relative=0,thickness=0)
    txt(406,269.5,'返回总图  01',9.37,'bold',muted,'right')
    c.linkRect('','overview',(357*mm,(H-272)*mm,406*mm,(H-263)*mm),relative=0,thickness=0)
    last=para(290,276.13,note,115.89,8.57,gap=4.48)
    if last>281:warnings.append(('bottom',n,last))
def tags(items):
    for it in items:
        x,y,caption,*opts=it
        tag(*t(x,y),caption,*(opts or [col,10.45]))
def draw():
    full()
    spread(2,'一高运动与生活区','郸城一高  /  校园北端',495,8,'03','八道运动场与东侧公寓',
      [('第一道测量线周长','400.00 m'),('内缘半径','36.50 m'),('足球场白线范围','96 × 68 m'),('标准道宽','1.22 m'),('公寓楼排中心距','38.55 m')],
      [('田径场与看台','西侧看台设五跨张拉膜顶，向东面向跑道。足球场白线外还保留草坪缓冲带。'),
       ('场地布置','南侧七片与东侧三片篮球场分组布置。乒乓球区的球台数量依据影像估计。'),
       ('六排公寓','从南向北排列。前两排山墙楼名为照片推读，其他楼只使用可辨编号。')],
       '公寓间距按相邻定位点计算。建筑两端的连楼与窗外空调会影响净空距离。')
    tags([(-52,467,'八道田径场'),(-51,389,'足球场'),(-107,389,'西看台'),(-44,284,'篮球场'),(10,434,'球台区'),(10,351,'篮球场')])
    for i in range(6):
        x,y,_=d[str(i+1)+'号学生公寓']
        tag(*t(x-10,y),str(i+1)+' 号公寓',jade,10)
    dim(t,(-19.5,342),(-19.5,438),-12.81,'96.00 m')
    dim(t,(73.65,393.35),(73.65,431.90),97.42,'38.55 m')
    footer(2)
    spread(3,'一高教学与园景','郸城一高  /  中轴及两侧',284,7,'02、04','双池、状元桥与三亭',
      [('两餐厅定位点间距','154.00 m'),('状元桥位置','Y = 218.00 m'),('综合楼定位点','Y = 146.35 m'),('雕塑造型高度','约 11.04 m'),('配楼至后排外缘','约 4.45 m')],
      [('前庭与综合楼','“未来”雕塑对着综合办公楼的中轴。楼后是两处水池，桥北为亭子和弧形藤架。'),
       ('东西餐厅','西侧读作桃李苑。东侧名称尚未完全辨清，因此图中保留方位称呼。'),
       ('教学内院','两侧配楼北端和后排教学楼之间保留露天通道。前排教学楼见图 04。')],
       '外缘间距取构件整体边界。墙身、屋檐和散水的净距可能不同。')
    tags([(-77,214,'桃李苑'),(77,214,'东餐厅'),(0,248,'三亭与藤架'),(0,147,'综合办公楼'),(-91,145,'报告厅'),
          (-62,90,'明德楼'),(62,90,'致远楼')])
    leader(t,(0,218),(-17,202),'状元桥',jade)
    leader(t,(0,92.62),(-17,108),'未来雕塑',jade)
    leader(t,(0,112.8),(17,121),'旗台',jade)
    leader(t,(-94.4,76.64),(-69,67),'露天间隔',blue)
    leader(t,(94.4,76.64),(69,67),'露天间隔',blue)
    footer(3)

    spread(4,'校园路两侧','郸城一高南门  /  郸城一中北门',122,75,'03、05','从西北上方对照两院入口',
      [('两校定位点间距','43.70 m'),('沥青车行面宽','16.96 m'),('一高校名石面宽','16.04 m'),('一中校名墙面宽','16.16 m'),('一中校名墙顶标高','2.07 m')],
      [('两座校名石','从校园路向北看一高，向南看一中。北院花坛中心为原点。一中的基点取墙面下沿中点的地面投影。'),
       ('两侧步道与坡面','校门铺地向车行面渐降。沥青面不含两边步道。门前旧横带按可见外形分节建造。'),
       ('一高前后两排','内院外侧保留低配楼，配楼到后排之间未建短廊。照片无法确定的背面细节依同类构造补足。')],
       '从一中门前面向校园时，左为东侧的至善楼，右为西侧的崇德楼。图面固定上北下南。')
    tags([(-64.79,40,'自强楼',jade,11),(64.79,40,'卓越楼',jade,11),(-61.7,90,'明德楼',jade,11),(61.7,90,'致远楼',jade,11),
          (-94.4,62,'西配楼',jade,9.32),(94.4,62,'东配楼',jade,9.32),(-72,2,'西车棚',jade,9.15),(74,2,'东车棚',jade,9.15),
          (-73,-21.47,'校 园 路',blue,11.2),(-69,-82.9,'崇德楼',rust,11),(69.58,-82.9,'至善楼',rust,11),
          (75,-49.7,'东车棚',rust,9.1),(0,65.1,'学子广场',jade,10.15)])
    dim(t,(0,0),(.423,-43.698),23.6,'43.70 m')
    dim(t,(76,-12.99),(76,-29.95),91.,'16.96 m')
    leader(t,(0,0),(-22,12),'一高南门',jade)
    leader(t,(.423,-43.698),(-22,-57.4),'一中北门',rust)
    leader(t,(.642,-90.498),(19.4,-100),'一中旗台',rust)
    leader(t,(0,92.62),(-18.5,108.26),'未来雕塑',jade)
    footer(4)
    spread(5,'一中教学与餐厅','郸城一中  /  校门、广场与后院',-26,50,'04、06','一中北门、教学组团与办公楼',
      [('前后排楼中心纵距','42.45 m'),('教学楼层高','约 3.93 m'),('办公楼中段主檐','约 28.68 m'),('风华苑外包范围','84.40 × 44.16 m'),('星海楼定位点','Y = -225.21 m')],
      [('四座教学楼','东侧前后为至善楼和复兴楼，西侧为崇德楼和行健楼。前、后排之间有露天铺地。'),
       ('七层与六层','办公楼北面中段较高，两翼逐级降低。两边通道上方为原有楼体，向南通向餐厅与球场。'),
       ('餐厅后方','风华苑南边的横路通向东侧巷道。门排、边墙和路边小屋依轮廓估建。')],
       '层高是标准层的模型取值。前后排的纵距按建筑定位点的 Y 坐标计算。')
    tags([(-68.775,-82.885,'崇德楼'),(53.8,-82.885,'至善楼'),(-69.04,-125.335,'行健楼'),(53.8,-125.335,'复兴楼'),(.31,-123,'办公楼'),
          (62,-174.22,'风华苑'),(-39.26,-189,'球台区'),(62.16,-225.21,'星海楼'),(-38.6,-232.2,'篮球场'),(.43,-44,'一中北门')])
    leader(t,(.642,-90.498),(19,-76.47),'旗台',rust)
    leader(t,(108.71,-198.4),(85,-207),'东侧通道',blue)
    leader(t,(-43.947,-148.738),(-59.21,-163),'沿场低房',rust)
    dim(t,(69.575,-82.885),(69.745,-125.335),95.86,'42.45 m')
    footer(5)
    spread(6,'一中运动与生活区','郸城一中  /  运动场与南端楼群',-157,63,'05','从南端楼顶俯看球场',
      [('第一道测量线周长','400.00 m'),('内缘半径','37.65 m'),('每段直道长度','约 80.78 m'),('公寓前两排间距','44.05 m'),('南端主楼正面宽','85.24 m')],
      [('弯道与内场','中间建有两排共八片篮球场，南侧并列五片排球场，北弯安排乒乓球台。器材位置可能改变。'),
       ('公寓与主路','四排公寓的西山墙朝向操场。第一排可认出“星海楼”和楼号，后三排只保留编号。'),
       ('操场南端高层','北立面为十组分间，上有九层浅色窗带。楼的用途与临街立面细节仍待核对。')],
       '两座校园的跑道各自拟合。直段和弯道半径不同，模型按第一道测量线闭合。')
    tags([(-40,-185,'乒乓球区'),(-39.26,-233.2,'篮球场'),(-39.26,-278.65,'排球场'),(-39.26,-314,'八道田径场'),
          (62,-174.22,'风华苑'),(44.8,-225.21,'星海楼'),(44.8,-269.26,'二号公寓'),(44.8,-313.47,'三号公寓'),(44.8,-357.83,'四号公寓'),
          (-43,-358.27,'南端高层'),(11.,-384,'公园北路',blue,9.49)])
    leader(t,(15.68,-249.42),(36.1,-241.16),'林荫主路',blue)
    leader(t,(-88.2,-359.4),(-95,-343.7),'切角附楼',rust)
    dim(t,(62.16,-225.21),(62.16,-269.26),94.87,'44.05 m')
    footer(6)
    if warnings:raise ValueError(warnings)
    c.save()
    print('A3 observations',TARGET,TARGET.stat().st_size,'check',warnings,flush=True)
if __name__=='__main__':draw()
