"""Ground-plane camera fit against the 2022 public field photograph."""
import numpy as np
import json
from scipy.optimize import least_squares
from math import cos,sin,pi
W,H=4032,3024
def param():
    C=[]
    def add(px,py,x,y,crop):
        a,b,s=crop
        C.append((a+(px-8)/s,b+(py-8)/s,x,y))
    v=(520,1936,.49)
    for i,(a,b,c,d) in enumerate([
        ((221,85),(383,82),(91,287),(296,282)),
        ((471,80),(634,76),(408,280),(612,275)),
        ((721,74),(880,74),(723,273),(926,271)),
        ((968,73),(1127,73),(1035,271),(1237,270)),
        ((1214,73),(1378,73),(1349,269),(1550,269))]):
        x=-39.26+13.8*(i-2)
        for k,p in enumerate((a,b,c,d)):
            add(*p,x+(4.5 if k%2 else -4.5),-278.65+(9 if k<=1 else -9),v)
    b=(920,1182,.62)
    for i,(u,v0) in enumerate([(342,202),(591,201),(845,198),(1095,197),
                               (240,396),(577,391),(909,388),(1244,388)]):
        x=-39.26+17.81*((i%4)-1.5)
        y=-216.1 if i<4 else -250.24
        add(u,v0,x,y,b)
    for u,v0,i,k in [(694,144,1,1),(737,144,2,-1),(928,144,2,1),
                      (728,264,1,1),(777,264,2,-1),(983,264,2,1),
                      (709,297,1,1),(757,296,2,-1),(998,296,2,1),
                      (1049,296,3,-1),(726,507,1,1),(787,506,2,-1),(1090,506,2,1)]:
        x=-39.26+17.81*(i-1.5)+k*7.5
        y=-202.1 if v0<220 else -230.1 if v0<280 else -236.24 if v0<350 else -264.24
        add(u,v0,x,y,b)
    U,V,X,Y=np.array(C).T
    def project(p):
        x,y,h,az,pitch,tilt,f,k,kk=p
        dx,dy,dz=X-x,Y-y,-h
        f1=dx*cos(az)-dy*sin(az)
        s=dx*sin(az)+dy*cos(az)
        d=s*cos(pitch)+dz*sin(pitch)
        z=dz*cos(pitch)-s*sin(pitch)
        u,v=(f1*cos(tilt)-z*sin(tilt))/d,(f1*sin(tilt)+z*cos(tilt))/d
        r=u*u+v*v
        fac=f*(1+k*r+kk*r*r)
        return np.r_[W*.5+fac*u-U,H*.5-fac*v-V]
    q=least_squares(project,(-41,-351,39,-.03,-.28,.02,3345,.01,.00),
                    loss='soft_l1',f_scale=5)
    return q.x,q.fun
def ground(p,u,v,z0=0):
    x,y,h,az,pitch,tilt,f,k,kk=p
    du,dv=(u-W*.5)/f,(H*.5-v)/f
    xx,yy=du,dv
    for _ in range(12):
        r=xx*xx+yy*yy
        xx,yy=du/(1+k*r+kk*r*r),dv/(1+k*r+kk*r*r)
    x1=xx*cos(tilt)+yy*sin(tilt)
    z1=yy*cos(tilt)-xx*sin(tilt)
    y1=cos(pitch)-z1*sin(pitch)
    dz=sin(pitch)+z1*cos(pitch)
    dx=x1*cos(az)+y1*sin(az)
    dy=-x1*sin(az)+y1*cos(az)
    return np.array([x+(z0-h)*dx/dz,y+(z0-h)*dy/dz])
def report():
    p,r=param()
    dist=np.linalg.norm(r.reshape(2,-1),axis=0)
    return {"取点总数":len(dist),"影像分辨率":[W,H],"逐坐标绝对偏差中位数_px":round(float(np.median(abs(r))),4),
            "平面投影距离中位数_px":round(float(np.median(dist)),4),"点位误差九十分位_px":round(float(np.percentile(dist,90)),4),
            "拟合相机位置_m":np.round(p[:3],4).tolist(),"估算焦距_px":round(float(p[6]),2),
            "角度参数_rad":np.round(p[3:6],6).tolist(),"径向系数":np.round(p[7:],6).tolist()}
if __name__=="__main__":print(json.dumps(report(),ensure_ascii=False,indent=2))
