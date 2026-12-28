"""Scale cross-check using independent oblique views of the southern campus."""
from math import sin,cos,radians,atan2
import json, numpy as np
from pathlib import Path
from scipy.optimize import least_squares
class Camera:
    def __init__(self,f,cx,cy,d,xyz,yaw,pitch,roll):
        self.xyz=np.asarray(xyz)
        self.center=np.array((cx,cy));self.d=d;self.f=f
        yaw,pitch,roll=map(radians,(yaw,pitch,roll))
        c,s=cos(yaw),sin(yaw)
        F=np.array((s*cos(pitch),-c*cos(pitch),-sin(pitch)))
        R=np.array((-c,-s,0.))
        D=np.cross(F,R)
        self.matrix=np.array((R*cos(roll)+D*sin(roll),D*cos(roll)-R*sin(roll),F))
    def project(self,xyz):
        p=(np.asarray(xyz)-self.xyz)@self.matrix.T
        p=p[...,0:2]/p[...,2:]
        return self.center+p*self.f*(1.+self.d*np.sum(p*p,axis=-1,keepdims=True))
    def unproject(self,p,i,value):
        n=(np.asarray(p)-self.center)/self.f; u=n.copy()
        for _ in range(5):u=n/(1.+self.d*np.sum(u*u,axis=-1,keepdims=True))
        ray=u@self.matrix[:2]+self.matrix[2]
        return self.xyz+ray*((value-self.xyz[i])/ray[...,i])[...,None]
params=np.array([20.68,22.72,28.91,25.01,23.16,16.021,3.91,1.08,3.44,
                 10,75,60,0,16.01,0,467,0,
                 3.0,-43,1.68,-.3,-4.,2.,1300,0.,
                 4.0,-51,1.65,-2.,-13.,-.8,1610,0.,
                 -28.,-268,1.6,180,-2.5,0,2210,0.,
                 .31,-15.,1.64,.0,-4.,.0,995,0.])
scales=np.array([1.36,1.8,1.8,1.45,1.7,.401,.216,.262,.49,
                 22,35,21,7,7,2,100,.051,
                 9.,9.,.31,8,5,4,325,.079,
                 8.,13.,.33,9,9,4,380,.073,
                 14.,21.,.33,6,5,2,285,.047,
                 2.,7.,.32,1.5,4.,.7,141.,.065])
def regress(vals,report=False):
    observations=[]
    Z,T,O,S,B,u,L,H,A=vals[:9]
    r=list((vals-params)/scales)
    cams=[]
    for j,(w,h) in enumerate([(720,405),(1400,1200),(2560,1445),(2560,1920),(1066,800)]):
        x,y,z,yaw,pitch,roll,f,d=vals[9+j*8:17+j*8]
        camera=Camera(f,w/2,h/2+(405 if j==0 else 0),d,[x,y,z],yaw,pitch,roll)
        cams.append(camera)
        P=[]
        def point(x,y,z,a,b,sigma):
            P.append((x,y,z,a,b,sigma))
        def eave(y,z,xlo,xhi,aa,bb,sigma):
            point(xhi,y,z,*aa,sigma);point(xlo,y,z,*bb,sigma)
        if j==0:
            eave(-75.92,Z,35.4,103.75,(59,626),(261,624),1.78)
            eave(-75.92,Z,-103,-34.55,(470,620),(674,617),1.63)
            eave(-89.85,Z,35.4,103.75,(83,615),(270,612),1.97)
            eave(-89.85,Z,-103,-34.55,(466,609),(652,605),1.96)
            eave(-118.5,Z,35.79,103.7,(122,593),(282,591),1.92)
            eave(-118.5,Z,-102.9,-35.18,(450,587),(609,586),1.83)
            eave(-76.2,T,94.2,103.6,(61,621),(84,621),1.84)
            eave(-76.2,T,-103,-94.2,(645,612),(673,611),1.95)
            point(35.4,-75.92,0,266,686,2.64)
            point(-34.55,-75.92,0,464,677,3.)
            point(25.,-113.18,0.,306,647,2.)
            point(-24.2,-113.18,0.,425,642,2.)
            eave(-113.18,O,.31-u,.31+u,(325,577),(405,576),1.88)
            eave(-113.18,S,-24.44,25.16,(302,587),(424,584),2.)
            eave(-119.65,B,-35.18,35.79,(277,587),(451,584),2.2)
        elif j==1:
            eave(-113.18,O,.31-u,.31+u,(362,199),(955,163),3.1)
            eave(-113.18,S,-24.44,25.16,(214,274),(1122,222),3.7)
            eave(-119.65,B,-35.18,35.79,(75,315),(1274,248),3.27)
            eave(-113.55,0.,-23.92,24.71,(231,721),(1121,688),5.3)
            eave(-119.65,A,-34.72,35.3,(98,662),(1284,621),6.6)
            point(35.79,-118.5,Z,83,373,4.)
            point(-35.18,-118.5,Z,1270,306,4.)
            point(39.92,-118.5,T,21,337,6.2)
            for i,(a,b) in enumerate(((668,609),(665,542),(663,467),(660,390),(658,322),(657,249))):
                if i==6:break
                point(.31,-113.74,L*(i+1)+H,a,b,5.97)
        elif j==2:
            eave(-113.18,O,.31-u,.31+u,(958,667),(1811,675),3.7)
            eave(-113.18,S,-24.44,25.16,(729,758),(2044,776),3.7)
            eave(-119.65,B,-35.18,35.79,(518,800),(2258,826),3.8)
            eave(-118.5,Z,35.79,44.88,(315,884),(519,887),7.)
            eave(-118.5,Z,-44.48,-35.18,(2249,909),(2468,910),6.)
            eave(-118.5,T,39.77,44.43,(310,825),(439,828),5.7)
            eave(-118.5,T,-43.83,-38.75,(2343,853),(2477,856),5.7)
            for i,(a,b) in enumerate(((1376,1293),(1376,1189),(1379,1080),(1382,975),(1383,874),(1384,767))):
                point(.31,-113.74,L*(i+1)+H,a,b,4.9)
        elif j==3:
            eave(-132.17,Z,-35.18,-102.9,(31,898),(1207,900),4.31)
            eave(-132.83,B,35.79,-35.18,(1202,845),(2327,845),4.72)
            eave(-122.11,O,.31+u,.31-u,(1475,822),(1952,822),4.95)
            eave(-129.1,T,-94.22,-102.9,(66,869),(233,870),7.12)
            eave(-129.1,T,-39.14,-43.8,(1065,873),(1148,873),5.2)
            eave(-129.1,T,44.43,39.75,(2340,874),(2422,874),7.2)
            point(-34.81,-132.47,0.,1212,1241,9.2)
            point(-30,-132.47,0.,1304,1247,13.)
            point(-24.77,-132.47,0.,1390,1242,10.8)
            point(25.,-132.47,0.,2169,1243,11.3)
            point(-24.72,-132.47,B-2.12,1387,881,4.93)
            point(25.,-132.47,B-2.12,2140,881,5.76)
        else:
            eave(-113.18,O,.31-u,.31+u,(367,81),(711,80),1.92)
            eave(-113.18,S,-24.44,25.16,(278,120),(797,120),1.86)
            eave(-119.65,B,-35.18,35.79,(194,138),(886,137),1.89)
            eave(-118.5,Z,35.79,44.88,(111,172),(198,172),3.4)
            eave(-118.5,Z,-44.48,-35.18,(882,172),(970,170),3.4)
            eave(-118.5,T,39.77,44.43,(109,148),(162,148),2.82)
            eave(-118.5,T,-43.83,-38.75,(917,148),(971,147),2.82)
            for i,(a,b) in enumerate(((537,328),(538,292),(538,248),(538,208),(539,166),(539,127))):
                point(.31,-113.74,L*(i+1)+H,a,b,2.35)
        points=np.array(P)
        q=camera.project(points[:,:3]);b=points[:,3:5]
        dxy=(q-b)/points[:,5:]
        r.extend(dxy.ravel())
        if report:
            observations.append({'取点数':len(b),'相机位置_m':cams[-1].xyz.round(4).tolist(),
                '焦距_px':round(float(f),3),'逐坐标投影均方根_px':round(float(np.mean((q-b)**2)**.5),5)})
    if report:return observations
    return np.array(r)
def report():
    fit=least_squares(regress,params,loss='soft_l1')
    return {'标准层距等几何参数':fit.x[:9].round(5).tolist(),'各视角':regress(fit.x,True)}
if __name__=='__main__': print(json.dumps(report(),ensure_ascii=False,indent=2))
