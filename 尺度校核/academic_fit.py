"""教学区与综合楼外立面的比例核查。读图点位见 observations 函数。

坐标取自米制平面。影像为非量测相机拍摄，所得参数仅供外观复原。
需要 numpy、scipy。运行 python academic_fit.py 可打印联合结果与逐图剔除测试。
"""
import os,sys
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
from math import cos,sin
from functools import lru_cache
import numpy as np
from scipy.optimize import least_squares

# 对应建模时的檐口上缘、塔冠顶面和办公楼各退台的屋面收口。
keys=('S','ST','N','NI','NT','O6','O7','OT','SA','SO','LEVEL','OPEN','BLUE')
nominal=np.array([24.437,28.224,24.437,25.09,28.297,24.94,28.674,32.314,
                  21.13,27.555,3.9,7.31,16.04])
spread=np.array([3.,3.,3.,3.,3.,3.,3.,3.,2.,2.,.5,.9,1.3])
# X 取绝对值以利用两侧镜像关系。北角、挑檐可出现在屋顶主墙内侧，允许后缘独立浮动。
offsets={
 'xS':([27.51,27.66],.48), 'xSE':([37.58],.48),
 'xA':([76.34],.65), 'xN':([21.58],.48),
 'xNT':([31.86],.58), 'xNE':([37.37],.58),
 'xO':([11.9,12.17],.36), 'xOG':([28.94],.64),
 'xOT':([11.86],.47), 'xOE':([21.18],.47),
 'yST':([32.76],.60), 'ySB':([42.69],1.10),
 'yS':([36.42,36.52],.57),'ySA':([29.27],.66),
 'yNT':([79.55],.70), 'yNB':([86.67,86.77],.68),
 'yNR':([100.22],1.35), 'yOT':([149.98],.76),
}
# 图宽、高、每个坐标的基本读数不确定度，初值和相机高度约束。
data={
 'b37':(1899,1269,4.,[6.,8.,1.6,.99,.33,-.01,1370.],.3),
 'b38':(2000,1332,4.,[-4.,8.,1.6,-.93,.29,.012,1490.],.3),
 'b10':(2000,1332,3.,[0.,-21.,1.6,0.,.21,-.005,1330.],.32),
 'st51':(1334,1000,2.2,[.1,-10.,1.6,.0,.136,.017,880.],.32),
 'b28':(1899,1265,4.,[0.,44.,1.6,.0,.28,.0,1420.],.30),
 'st59':(640,427,1.55,[3.,27.,1.65,.0,.182,0.,440.],.34),
 'st44':(1333,1000,2.6,[-8.,-45.,12.,.051,-.038,0.,2160.],20.),
 'rear23':(852,480,2.3,[.5,219.,1.57,3.14,.12,-.01,506.],.28),
 'rear22':(1448,1088,5.3,[.5,213.,1.57,3.14,.23,.04,1050.],.36),
 'air68':(640,354,1.7,[0.,-90.,49.,0.,-.185,0.,459.],60.),
 'air05':(640,480,1.9,[0.,-148.,62.,0.,-.14,0.,480.],60.),
 'air63':(800,468,2.,[-213.,-143.,115.,.63,-.24,0.,755.],100.),
}


def observations(name):
    points=[]
    # 直线只量法向残差。端点可被凸出的门厅、树木和屋檐截断。
    def pt(x,y,z,u,v,r=1,dy=None):
        key,factor,offset=z if isinstance(z,tuple) else ((z,1.,0.) if isinstance(z,str) else ('S',0.,z))
        pts=(x,y,offset,keys.index(key),factor,u,v,r)
        if dy is None:points.extend([(*pts,1.,0.),(*pts,0.,1.)])
        else:points.append((*pts,-dy/(1+dy**2)**.5,1/(1+dy**2)**.5))
    def line(x1,x2,y,z,u,v,U,V,r=1.):
        slope=(V-v)/(U-u)
        for x in [x1,x2]:
            pt(x,y,z,u,v,r,slope)
    def duo(x,y,z,west,east,r=1):
        for s,uv in [(-1,west),(1,east)]:
            if uv:pt(s*x,y,z,*uv,r)
    if name=='b37':
        # 从西南看卓越楼，前缘梯塔、地面与远排相互约束。
        pt(27.51,32.76,'ST',532,53)
        pt(37.58,32.76,'ST',798,208)
        pt(27.51,42.69,'ST',377,190,1.5)
        pt(27.51,32.76,.08,435,1255)
        pt(37.58,32.76,.08,794,1238)
        pt(27.51,42.69,.08,254,1237,1.6)
        line(43,73,36.42,'S',798,401,1438,701)
        line(43,73,36.42,.075,820,1221,1360,1181,1.4)
        line(43,73,36.42,('LEVEL',5.,-.14),828,577,1336,770,2.)
        line(43,73,36.42,('LEVEL',1.,-.14),828,1093,1336,1101,1.7)
        pt(76.34,29.27,'SA',1511,684,1.8)
        pt(76.34,36.52,'SA',1340,722,1.9)
        pt(76.34,29.27,.05,1576,1179,1.8)
        pt(76.34,36.52,.05,1378,1181,1.9)
        # 外端梯塔转角呈曲面，受附体遮挡，不能确认具体墙面，略去。
        pt(31.86,79.55,'NT',76,580,1.4)
        pt(37.37,79.55,'NT',172,605,1.4)
        pt(31.86,86.67,'NT',19,626,1.8)
        line(38.5,46,86.77,'N',150,720,308,750,1.2)
        line(38.5,46,86.77,.07,76,1212,238,1206,1.9)
    elif name=='b38':
        # 从东南看自强楼。
        pt(-27.51,32.76,'ST',1079,191)
        pt(-37.58,32.76,'ST',871,320)
        pt(-27.51,42.69,'ST',1258,302,1.6)
        pt(-27.51,32.76,.08,1074,1283,1.4)
        pt(-37.58,32.76,.08,820,1271,1.2)
        pt(-27.51,42.69,.08,1306,1290,1.9)
        # 梯塔后侧折墙缺乏明确的平面对应，转角未取。
        line(-74,-41,36.42,'S',336,770,859,513)
        line(-74,-41,36.42,.075,391,1240,823,1262,1.8)
        pt(-37.37,79.55,'NT',1594,662,1.2)
        pt(-31.86,79.55,'NT',1680,640,1.2)
        pt(-31.86,86.67,'NT',1757,683,1.7)
        pt(-21.58,79.55,'NI',1917,666)
        line(-51,-40,86.77,'N',1345,829,1608,777,1.2)
        line(-51,-40,86.77,.075,1358,1255,1605,1264,2.)
    elif name=='b10':
        duo(27.51,32.76,'ST',(346,287),(1669,278))
        duo(37.58,32.76,'ST',(139,294),(1888,282))
        duo(27.51,42.69,'ST',(428,369),(1593,362),1.5)
        line(-45,-41,36.42,'S',0,416,119,413,1.7)
        line(41,45,36.42,'S',1907,403,1999,404,1.7)
        duo(21.58,79.55,'NI',(712,637),(1306,635))
        duo(31.86,79.55,'NT',(579,588),(1435,584))
        duo(37.37,79.55,'NT',(523,588),(1497,585))
        duo(21.58,100.22,'NI',(757,684),(1264,684),1.7)
        line(-48,-39,86.77,'N',404,661,517,661)
        line(39,48,86.77,'N',1502,658,1621,658)
        duo(11.9,134.4,'O6',(910,762),(1117,761),1.6)
        duo(11.9,134.4,'O7',(909,727),(1114,726),1.5)
        duo(21.18,149.98,'OT',(842,706),(1184,705))
        duo(11.86,149.98,'OT',(920,706),(1108,705))
    elif name=='st51':
        duo(27.51,32.76,'ST',(137,104),(1181,120))
        duo(27.51,42.69,'ST',(206,175),(1113,189),1.5)
        duo(21.58,79.55,'NI',(438,391),(880,397))
        duo(31.86,79.55,'NT',(336,351),(981,360))
        duo(37.37,79.55,'NT',(290,350),(1027,360))
        duo(21.58,100.22,'NI',(472,426),(845,431),1.6)
        line(-47,-39,86.77,'N',191,405,286,406)
        line(39,47,86.77,'N',1031,416,1122,417)
        duo(11.9,134.4,'O6',(586,485),(736,489),1.25)
        line(-25,-14,134.4,'O7',474,457,587,459,1.4)
        line(14,25,134.4,'O7',734,461,844,463,1.4)
        duo(21.18,149.98,'OT',(538,444),(787,448))
        duo(11.86,149.98,'OT',(593,445),(732,447))
        duo(12.17,133.91,'BLUE',(584,539),(738,541),1.3)
    elif name=='b28':
        duo(21.58,79.55,'NI',(194,191),(1719,192))
        duo(21.58,100.22,'NI',(425,461),(1486,466),1.75)
        duo(21.58,100.22,.07,(336,1105),(1563,1114),2.8)
        duo(11.90,134.4,'O6',(788,722),(1137,725))
        duo(11.90,134.4,.09,(777,1094),(1153,1102),1.15)
        duo(3.97,134.93,.12,(897,1096),(1023,1097),1.35)
        duo(3.97,134.93,'OPEN',(899,986),(1018,987),1.9)
        duo(28.94,134.4,'O6',(554,720),(1372,724),1.6)
        line(-32,-13,134.4,'O7',397,670,797,672)
        line(13,32,134.4,'O7',1136,674,1514,676)
        duo(21.18,149.98,'OT',(697,656),(1229,659),1.15)
        duo(11.86,149.98,'OT',(815,657),(1110,658),1.15)
    elif name=='st59':
        duo(21.58,79.55,'NI',(101,134),(405,129))
        duo(21.58,100.22,'NI',(145,165),(385,161),1.65)
        duo(31.86,79.55,'NT',(33,108),(469,103))
        duo(37.37,79.55,'NT',None,(501,103))
        duo(21.58,79.55,.08,(88,314),(415,309),2.0)
        line(38,47,86.77,'N',506,146,620,145,1.25)
        duo(11.90,134.4,'O6',(237,211),(326,210))
        duo(11.90,134.4,.09,(234,303),(328,303),1.35)
        duo(12.17,133.91,'BLUE',(236,242),(327,241),1.2)
        line(-29,-13,134.4,'O7',144,197,236,197)
        line(13,29,134.4,'O7',328,197,384,196)
        duo(21.18,149.98,'OT',(212,190),(355,188))
        duo(11.86,149.98,'OT',(244,190),(324,189))
    elif name=='st44':
        pt(-37.58,32.76,'ST',5,101,1.35)
        pt(-27.51,32.76,'ST',211,103,1.35)
        pt(-27.51,42.69,'ST',223,115,1.9)
        duo(21.58,79.55,'NI',(360,222),(1045,222))
        duo(21.58,100.22,'NI',None,(993,231),1.45)
        pt(31.86,79.55,'NT',1200,161)
        pt(37.37,79.55,'NT',1273,161)
        pt(31.86,86.67,'NT',1169,169,1.6)
        duo(21.58,79.55,.08,(364,615),(1047,616),2.)
        duo(11.9,134.4,'O6',(505,255),(792,255))
        duo(11.9,134.4,.09,(507,554),(792,554),1.3)
        duo(3.97,134.93,'OPEN',(598,462),(698,462),1.5)
        duo(12.17,133.91,'BLUE',(503,360),(796,358))
        duo(21.18,149.98,'OT',(393,160),(884,159))
        duo(11.86,149.98,'OT',(501,160),(775,159))
        line(-29,-14,134.4,'O7',362,205,504,206)
        line(14,28,134.4,'O7',791,205,995,204)
    elif name=='rear23':
        # 从北向南，西侧对应画面右方。双塔嵌于七层退台前。
        duo(21.18,160.46,'OT',(609,44),(273,46))
        duo(11.86,160.46,'OT',(534,44),(346,46))
        duo(11.90,158.30,'O6',(531,115),(346,115),1.4)
        duo(28.94,158.30,'O6',(672,117),(209,118),1.6)
        duo(28.94,158.30,.10,(679,314),(203,316),2.3)
        line(-51,-24,158.3,'O7',612,84,844,86)
        line(24,51,158.3,'O7',2,87,266,85)
        line(-46,-30,158.3,.12,676,313,834,315,2.)
        line(30,46,158.3,.12,22,314,196,313,2.)
    elif name=='rear22':
        duo(21.18,160.46,'OT',(1093,151),(307,122),1.2)
        duo(11.86,160.46,'OT',(922,150),(488,130),1.2)
        duo(11.90,158.30,'O6',(916,307),(479,296),1.4)
        duo(28.94,158.30,'O6',(1236,315),(162,275),1.75)
        duo(28.94,158.30,.10,(1266,804),(116,790),2.3)
        line(-39,-24,158.3,'O7',1098,245,1445,260,1.4)
        line(24,38,158.3,'O7',3,202,276,213,1.5)
        line(-34,-22,158.3,.12,1144,788,1348,806,2.8)
        line(22,34,158.3,.12,31,786,272,797,2.8)
    elif name=='air68':
        duo(27.51,32.76,'ST',(213,251),(418,250),1.3)
        duo(37.58,32.76,'ST',(172,250),(456,250),1.3)
        duo(27.51,32.76,.1,(218,348),(412,347),1.4)
        line(-70,-41,36.42,'S',23,258,171,260,1.45)
        line(41,70,36.42,'S',458,259,600,257,1.45)
        duo(21.58,79.55,'NI',(259,212),(369,211))
        duo(31.86,79.55,'NT',(231,200),(399,200),1.4)
        duo(37.37,79.55,'NT',(217,200),(411,199),1.4)
        duo(21.58,79.55,.1,(262,272),(365,271),2.5)
        line(-74,-40,86.77,'N',127,205,213,205)
        line(40,74,86.77,'N',414,205,515,206)
        duo(102.15,86.67,'SO',(46,202),(575,199),1.5)
        line(-72,-17,134.4,'O7',151,176,287,175)
        line(17,72,134.4,'O7',341,175,478,175)
        duo(11.9,134.4,.1,(289,229),(338,229))
        duo(12.17,133.91,'BLUE',(288,197),(339,197))
    elif name=='air05':
        duo(27.51,32.76,'ST',(251,272),(387,274),1.3)
        duo(37.58,32.76,'ST',(225,272),(414,274),1.3)
        duo(27.51,32.76,.1,(254,334),(383,336),1.35)
        line(-70,-41,36.42,'S',78,274,226,276,1.2)
        line(41,70,36.42,'S',414,279,560,282,1.2)
        duo(21.58,79.55,'NI',(275,242),(361,244))
        duo(31.86,79.55,'NT',(256,235),(382,236),1.4)
        duo(37.37,79.55,'NT',(246,235),(392,236),1.4)
        duo(21.58,79.55,.1,(278,287),(358,289))
        line(-74,-40,86.77,'N',125,236,242,239)
        line(40,74,86.77,'N',391,240,515,243)
        duo(102.15,86.67,'SO',(109,233),(529,238),2.4)
        duo(76.75,134.4,'O7',(187,207),(446,211))
        duo(11.9,134.4,.1,(296,257),(338,258),1.2)
        duo(12.17,133.91,'BLUE',(298,230),(338,231))
    elif name=='air63':
        # 斜航拍，位置由长基线角点和已复核的宿舍屋顶约束。
        duo(27.51,32.76,'ST',(449,305),(527,277),1.2)
        duo(37.58,32.76,'ST',(432,310),(539,274),1.2)
        duo(27.51,32.76,.1,(449,356),(527,332),1.5)
        duo(102.15,36.36,'SO',(314,350),(613,259),2.)
        duo(21.58,79.55,'NI',(399,282),(462,262),1.35)
        duo(37.37,79.55,'NT',(376,286),(484,252),1.9)
        duo(102.15,86.67,'SO',(252,309),None,1.55)
        duo(76.75,134.4,'O7',(259,273),(459,231))
        duo(76.75,158.3,'O7',(235,260),(439,225),1.4)
        pt(37.9,268.5,23.67,312,220,1.4)
        pt(37.9,461.25,23.67,235,191,1.7)
    return np.array(points)


def project(xyz,cam,wh):
    x,y,z,a,p,r,f,k,du,dv=cam
    v=xyz-np.array([x,y,z])
    look=np.array([sin(a)*cos(p),cos(a)*cos(p),sin(p)])
    right=np.array([cos(a),-sin(a),0])
    down=np.array([sin(a)*sin(p),cos(a)*sin(p),-cos(p)])
    m=np.array([cos(r)*right-sin(r)*down,sin(r)*right+cos(r)*down])
    uv=(v @ m.T)/(v @ look)[:,None]
    return f*uv*(1+k*np.sum(uv**2,axis=1)[:,None])+np.array([wh[0]*.5+du,wh[1]*.5+dv])


@lru_cache(maxsize=32)
def first_pose(name):
    return solve([name],fixed=True)


def solve(used,fixed=False,verbose=0,rigid=False):
    extras=0 if rigid else len(offsets)
    m=0 if fixed else len(keys)+extras
    init=np.r_[nominal,np.zeros(extras)]
    prior=np.r_[spread,np.array([e[1] for e in offsets.values()])[:extras]]
    obs=[]
    for i,name in enumerate(used):
        raw=observations(name)
        idx=raw[:,3].astype(int)
        xyz=raw[:,:3].copy()
        change=np.zeros((len(raw),3,m))
        if fixed:
            xyz[:,2]+=nominal[idx]*raw[:,4]
        else:
            change[np.arange(len(idx)),2,idx]=raw[:,4]
            if extras:
                for j,(key,(values,_)) in enumerate(offsets.items()):
                    axis=int(key[0]=='y')
                    factor=np.isin(abs(xyz[:,axis]),values).astype(float)
                    if not axis:factor*=np.sign(xyz[:,axis])
                    change[:,axis,len(keys)+j]=factor
        obs.append((name,raw,idx,xyz,change))
    n=len(used)
    initial=np.array([v for name in used for v in [*data[name][3],0.,0.,0.]]+([] if fixed else list(init)))
    nrows=sum(len(o[1])+4 for o in obs)+m
    def camera_penalty(name):
        w,h,sig,q0,sz=data[name]
        return np.array([sz,.045,.018*w,.022*h])
    def fn(q,report=0):
        geo=q[10*n:]
        residual=np.empty(nrows)
        row=0
        for i,(name,raw,idx,orig,change) in enumerate(obs):
            cam=q[10*i:10*i+10]
            w,h,sig,q0,sz=data[name]
            xyz=orig+change@geo
            uv=project(xyz,cam,(w,h))
            err=np.sum((uv-raw[:,5:7])*raw[:,8:],axis=1)
            local=err/(raw[:,7]*sig)
            residual[row:row+len(raw)]=local
            row+=len(raw)
            residual[row:row+4]=(cam[[2,7,8,9]]-[q0[2],0,0,0])/camera_penalty(name)
            row+=4
            if report:
                print(name,'RMS',round(np.mean(err**2)**.5,2),'med',round(np.median(abs(err)),2),
                      'bad',sum(abs(local)>3),len(err),'f',round(cam[6]),'z',round(cam[2],1))
            if report>1:
                print('pose',cam.round(3))
                for j in np.where(abs(local)>(.01 if report>2 else 2.4))[0]:
                    print(keys[idx[j]],xyz[j].round(2),raw[j,5:7].round(0),'proj',uv[j].round(1),'err',round(err[j],2))
        if not fixed:residual[row:]=(geo-init)/prior
        return residual
    def jac(q):
        geo=q[n*10:]
        row=0
        mat=np.zeros((nrows,len(q)))
        for i,(name,raw,idx,orig,change) in enumerate(obs):
            cam=q[10*i:10*i+10]
            w,h,sig,q0,sz=data[name]
            xyz=orig+change@geo
            uv=project(xyz,cam,(w,h))
            normal=raw[:,8:]/(raw[:,7,None]*sig)
            for j in range(10):
                c=cam.copy()
                delta=max(1.,abs(c[j]))*1.e-7
                c[j]+=delta
                col=np.sum((project(xyz,c,(w,h))-uv)*normal,axis=1)/delta
                mat[row:row+len(raw),i*10+j]=col
                if j<3 and m:mat[row:row+len(raw),10*n:]-=col[:,None]*change[:,j,:]
            row+=len(raw)
            mat[row+np.arange(4),i*10+np.array([2,7,8,9])]=1./camera_penalty(name)
            row+=4
        if m:mat[row:,10*n:]=np.diag(1./prior)
        return mat
    # 每张图对应一套独立相机参数，先完成单图匹配再做多图联合优化。
    if n>1:
        for i,name in enumerate(used):
            initial[10*i:10*i+10]=first_pose(name)
    # 像素观测采用软 L1 损失。控制点位置及相机高度保留平方损失，
    # 避免单张透视画面的局部特征将屋脊深度拉到与卫星图矛盾的位置。
    robust=np.zeros(nrows,dtype=bool)
    offset=0
    for _,raw,*_ in obs:
        robust[offset:offset+len(raw)]=True
        offset+=len(raw)+4
    def loss(raw):
        rho=np.stack((raw,np.ones_like(raw),np.zeros_like(raw)))
        r=np.sqrt(1.+raw[robust])
        rho[0,robust]=2*(r-1.)
        rho[1,robust]=1/r
        rho[2,robust]=-.5/r**3
        return rho
    result=least_squares(fn,initial,jac=jac,loss=loss,x_scale='jac',xtol=2.e-7,ftol=2.e-7,max_nfev=160)
    if verbose:fn(result.x,verbose)
    if fixed:return result.x
    if extras and verbose:print('Plan adjustments',dict(zip(offsets,result.x[-extras:].round(2).tolist())))
    return result.x[10*n:10*n+len(keys)]


if __name__=='__main__':
    used=[q for q in sys.argv if q in data] or list(data)
    verbose=3 if '-vv' in sys.argv else 2 if '-v' in sys.argv else 1
    print('Current',dict(zip(keys,nominal.tolist())))
    rigid='rigid' in sys.argv
    joint=solve(used,verbose=verbose,rigid=rigid)
    print('Fitted',dict(zip(keys,joint.round(3).tolist())))
    if 'drop' in sys.argv and len(used)>1:
        tests=[]
        for omitted in used:
            q=solve([k for k in used if k!=omitted],rigid=rigid)
            tests.append(q)
            print('Except',omitted,q.round(2))
        print('Range',np.min(tests,axis=0).round(2),np.max(tests,axis=0).round(2))
