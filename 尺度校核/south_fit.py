"""郸城一中北门与操场南端高层的图像复核，可在普通 Python 中运行。
依赖 NumPy 和 SciPy。输入是手工取点和若干扫描行的色带宽度，不需原图。
相机焦距以像素计。所有结果是带先验约束的形体估计，不能据此认定实际工程尺寸。
"""
from pathlib import Path
import numpy as np, json
from scipy.optimize import least_squares
from math import cos,sin,radians
here=Path(__file__).resolve().parent
class Cam:
    def __init__(self,params,cx,cy):
        x,y,z,yaw,pitch,roll,f,coef=params
        a,b,c=map(radians,(yaw,pitch,roll))
        F=np.array((sin(a)*cos(b),-cos(a)*cos(b),sin(b)))
        R=np.array((-cos(a),-sin(a),0.));D=np.cross(F,R)
        self.M=np.array((R*cos(c)+D*sin(c),D*cos(c)-R*sin(c),F))
        self.e=np.array([x,y,z]);self.c=np.array([cx,cy]);self.f=f;self.k=coef
    def project(self,p):
        r=(np.array(p)-self.e)@self.M.T; q=r[...,:2]/r[...,2:]
        return self.c+self.f*q*(1+self.k*np.sum(q*q,axis=-1,keepdims=True))
    def ray(self,p):
        u=(p-self.c)/self.f;r=u.copy()
        for _ in range(9):r=u/(1+self.k*np.sum(r*r,axis=-1,keepdims=True))
        return r@self.M[:2]+self.M[2]
    def plane(self,p,ref,normal):
        v=self.ray(np.asarray(p));k=((np.array(ref)-self.e)@normal)/(v@normal)
        return self.e+v*k[...,None]
# x,y of bottom midpoint, stone width, height, batter, row of rails, pitch, span, rail height, lateral rails along y
nom=[.27,-43.64,16.20,2.06,.31,-32.14,1.66,1.364,.44,8.3,
 .15,-26.57,1.69,.45,-2.46,-.07,889,.042,
 4.,-13.,1.58,-8.,3.4,0.,856.,-.01,
 9.6,-35.5,1.6,-31.,-3.,0.,1550.,.0]
sig=[.34,.47,.158,.057,.16,.52,.118,.104,.057,.167,
 .9,2.7,.21,1.4,2.,.7,94,.047,
 4.,4.3,.27,6.,3.,.76,127.,.041,
 2.4,2.3,.3,12.,3.,1.5,249.,.034]
def fit(values,report=False):
    cx,y,width,h,bat,ry,pitch,span,zr,xr=values[:10]
    R=list((values-nom)/sig)
    cams=[];rms=[]
    for n,center in enumerate(((533,400),(533.5,400),(1024,768))):
        camera=Cam(values[10+n*8:18+n*8],*center)
        cams.append(camera)
        data=[]
        def mark(x,y,z,pt,s=1.):data.append((x,y,z,*pt,s))
        def roof(v,z,x1,x2,pts,s=3.1):
            for x,p in zip((x1,x2),pts):
                if p is not None:mark(x,v,z,p,s)
        chart=(
            [(124.5,343.6),(947.5,344.9),(116,448),(958,450.6)],
            [(285.5,437.3),(727.9,438.6),(281.6,497.7),(732.5,493.8)],
            [(167,457.4),(1783,506.3),(185.5,766.9),(1802,692.3)])[n]
        roof(y-bat,h,width/2+cx,cx-width/2,chart[:2],(1.8,1.3,2.5)[n])
        roof(y,.008,width/2+cx,cx-width/2,chart[2:],(1.8,1.2,3.2)[n])
        if n==0:
            roof(-113.18,28.683,16.75,-16.13,[(367,81.3),(710.8,80.7)],2.06)
            roof(-113.18,24.88,25.16,-24.44,[(279.5,120.7),(800,120.5)],2.13)
            roof(-119.65,24.84,35.79,-35.18,[(194,137.5),(886,136.8)],2.53)
            roof(-118.5,21.165,35.79,-35.18,[(201,171.3),(879,172)],3.56)
            roof(-89.85,21.165,35.4,-34.55,[(40,73.2),(1044,74.8)],6.1)
            for i,(p,q) in enumerate([(87,277),(320,506),(551,738),(784,980)]):
                for sign,a in ((1,p),(-1,q)):
                    mark(cx+pitch*(1.5-i)+sign*span/2,ry,.0,(a,613.9+1.5*i),2.86)
            mark(cx-pitch*1.5,ry,zr,(880.,554.7),4.15)
            mark(cx+pitch*1.5,ry,zr,(181.,549.),4.15)
        elif n==1:
            roof(-113.18,28.683,16.75,-16.13,[(268,200.5),(560,215.5)],2.1)
            roof(-113.18,24.88,25.16,-24.44,[(184.5,230.7),(631.,251.5)],2.81)
            roof(-119.65,24.84,35.79,-35.18,[(95.2,240.),(695.5,267.5)],2.53)
            roof(-75.92,21.165,35.4,-34.55,[None,(891.,196.3)],4.)
            roof(-89.85,21.165,35.4,-34.55,[None,(800,240)],3.51)
            for i,(p,q) in enumerate([(246,307),(322,382),(397,454),(469,525),(538,592),(605,658),(671,722),(736,785),(798,846),(859,905)]):
                for sign,a in ((1,p),(-1,q)):
                    mark(cx+pitch*(4.5-i)+sign*span/2,ry,.0,(a,529-1.17*i),2.)
            mark(cx+pitch*4.5,ry,zr,(276,507.4),2.52)
            mark(cx-pitch*4.5,ry,zr,(882,502.4),2.52)
        else:
            # tile intersections along the central horizontal cut in the third row
            for i,(a,b) in enumerate(((277,647),(369,647),(457,645),(542,644),(621,643),(701,642),(778,641),(849,640),(915,639),(980,639),(1044,636),(1104,635),(1162,634),(1217,634),(1271,633),(1324,632),(1375,632),(1424,631),(1471,630),(1517,629),(1561,629),(1604,628),(1645,627),(1686,627),(1725,627))):
                mark(cx+width*(.5-(i+1)/27),y-.384*bat,.008+.384*(h-.008),(a,b),3.6)
        P=np.array(data)
        p=camera.project(P[:,:3])
        R.extend(((p-P[:,3:5])/P[:,5:]).ravel())
        if report:
            rms.append([n+1,len(P),float(np.sqrt(np.mean((p-P[:,3:5])**2)))])
    return rms if report else R

measure=json.loads((here/'一中拟合取点.json').read_text('utf8'))
pts=np.array(measure['内望门房_像素xy'])
red=np.array(measure['南楼九条色带_中心x行y宽度px'])
prior=np.array([-11.6,-104.,12.,168.,-9.,0.,1200,.0,-32.05,32.,16.96,-16.19,5.09,-51.29,11.52,3.18,7.49])
rear_sig=np.array([9.,12.,4.5,12.,6.,1.,260,.043,.82,1.,.35,.2,.12,.25,.47,.36,.46])
def calc(p,info=False):
 x,y,z,ya,pit,ro,f,k,w1,e1,e0,w0,H,A,h,t,b=p
 cam=Cam(p[:8],960,540)
 chart=[]
 for u in [2.072,.012]:
  for xx in [-7.658,8.504]:chart.append((xx,-44.77,u))
 chart.extend([(w0,A,H),(w0,A,0),(w1,A,H),(w1,A,0),
 (e0,A,b),(e0,A,0),(e1,A,H),(e1,A,0),(e0,A,h),(e0,-44.7,h),(e0+t,A,h),(-8.02,-.16,2.21),(8.02,-.16,2.21)])
 est=cam.project(chart)
 weights=np.array([2.7,2.,2.,3.,2.,4.,2.,4.,1.8,4.,2.,3.,1.6,2.,2.1,5.2,5.2])
 if info:return np.sqrt(np.mean((est-pts)**2))
 return list(((p-prior)/rear_sig))+list(((est-pts)/weights[:,None]).ravel())

def layout(p):
 e,w,y,z1,z2,h,q,m,side=p[:9]
 qz=z2+9*h+q;mod=(e-w)/10
 points=[(e+.28,y+.22,qz),(w-.28,y+.22,qz),
   (e+.193,y+.17,z2),(w-.193,y+.17,z2),
   (e,y,0),(w,y,0.),(e-5*mod+.3,y+.22,qz+m),(e-7*mod-.3,y+.22,qz+m)]
 for x,fac in zip((e-mod*2.198,w+mod*1.799),(2.331,2.455)):
  for dx in (fac,-fac):points.append((x+dx,y+.22,qz+side))
 return points
def cam(p):
 from math import degrees
 x,y,z,ya,ip,r,f,k=p[:8]
 return Cam([x,y,z,degrees(ya),degrees(ip),-degrees(r),f,k],p[18],p[19])
def tower():
 from scipy.optimize import least_squares
 # Fix ten bays and nine red vertical bands independently of ground level.
 f0=measure['南楼初始相机与中心']
 a=np.array(f0[:8]+[0.]*10+f0[8:])
 front=np.array([-.214,-85.452,-349.075,4.853,10.039,3.679,1.292,3.504,1.608])
 def fn(f,extra=False):
  p=a.copy()
  p[:8]=f[:8]
  p[9:18]=front
  c=cam(p)
  residual=100.
  control=np.array(measure['南楼轮廓_像素xy'])
  control[1]=[1168.8,214.]
  control[3]=[1182.5,429.4]
  control[0]=[675.,266.]
  mask=c.project(layout(p[9:18]))-control
  u=c.plane(red[...,:2],[0,-348.789,0],[0,1,0])[...,0]
  err=u-front[0]+np.arange(1,10)*(front[0]-front[1])/10
  ref=np.array([-85.11,-165.27,1.81,.4744,.129,-.048,1017.66,-.124])
  sig=np.array([9.,12.,.57,.05,.043,.034,194,.152])
  total=np.r_[mask.ravel()/1.57,(err/.46).ravel(),(f[:8]-ref)/sig]
  if extra:return mask,err
  return total
 r=least_squares(fn,a[:8],loss='soft_l1',x_scale='jac',f_scale=1.62,max_nfev=250)
 mask,err=fn(r.x,True)

 c=cam(np.concatenate((r.x,a[8:])))
 delta=np.stack([red[...,2]*.5,np.zeros_like(red[...,2])],axis=-1)
 left=c.plane(red[...,:2]-delta,[0,-348.789,0],[0,1,0])[...,0]
 right=c.plane(red[...,:2]+delta,[0,-348.789,0],[0,1,0])[...,0]
 return {'轮廓点数':len(mask),'扫描行数':len(red),'重投影中位距离_px':round(float(np.median(np.linalg.norm(mask,axis=1))),4),
         '色带中心相对等分线RMS_m':round(float(np.sqrt(np.mean(err**2))),4),
         '由东至西九条色带宽度中位数_m':np.abs(np.median(right-left,axis=0)).round(4).tolist(),
         '屋顶标高估值_m':round(front[4]+9*front[5]+front[6],4),'十开间总面宽_m':round(front[0]-front[1],4)}

def main():
 p=least_squares(fit,nom,loss='soft_l1',f_scale=1.34,ftol=1e-9,max_nfev=600)
 r=least_squares(calc,prior,loss='soft_l1')
 answers=dict(校名墙=dict(zip(['中心横坐标_m','正面下缘纵坐标_m','宽度_m','顶标高_m','上口后移_m','护栏纵坐标_m','护栏节距_m','护栏跨度_m','护栏顶高_m'],p.x[:9].round(5).tolist())),
       三视角取点与像素误差=[{'次序':k,'点数':count,'坐标均方根_px':round(rms,3)} for k,count,rms in fit(p.x,True)],
       门房校内侧={'取点数':len(pts),'坐标均方根_px':round(float(calc(r.x,True)),3),'门房后缘纵坐标_m':round(float(r.x[13]),4),'东侧高部顶标高_m':round(float(r.x[14]),4)},
       南楼=tower())
 print(json.dumps(answers,ensure_ascii=False,indent=2))
 return answers

if __name__=='__main__':main()
