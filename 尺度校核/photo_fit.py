"""用公开校园斜视照片作比例复核。无相机标定或测量控制点，结果有系统误差。

仅在拟合中使用场景相对量。先把宿舍西山墙南角设为原点，对齐影像屋檐线。
按建筑转角及圈号重复位置拟合针孔投影，楼层数来自白色与红色分界。
压缩过的图片带有较明显的镜头畸变。重复点的定位误差具有相关性。
"""
from math import sin, cos

import numpy as np
from scipy.optimize import least_squares

PITCH = 38.55
DEPTH = 18.08
# 参数编号：每次图像的相机 x,y,z,方位角,偏仰角,侧倾,f,k1, 主点 x,y
# 不保留或输出相机绝对位置。
photos = {
    'baike46': (1920, 1440, [-20., -21., 1.6, .37, .19, -.012, 1720., 0., 0., 0.]),
    'st_dorm1_013': (1536, 2048, [-74., -2., 1.6, .80, -.17, .077, 1550., 0., 0., 0.]),
    'baike45': (1920, 1440, [-33., -47., 1.6, .67, -.075, -.005, 1500., 0., 0., 0.]),
    'baike36': (1899, 1265, [-32., -13., 1.6, .74, .12, 0., 1400., 0., 0., 0.]),
}


def project(pts, camera, sensor):
    x, y, z, a, p, r, f, k, u, v = camera
    w, h = sensor[:2]
    forward = np.array([sin(a)*cos(p), cos(a)*cos(p), sin(p)])
    right = np.array([cos(a), -sin(a), 0])
    down = np.cross(forward, right)
    diff = np.array(pts) - np.array([x, y, z])
    xy = np.stack((diff @ (cos(r)*right - sin(r)*down), diff @ (sin(r)*right+cos(r)*down)), 1)
    xy /= (diff @ forward)[:, None]
    return (xy * (1. + k*np.sum(xy**2, axis=1)[:,None]))*f + np.array([w/2+u, h/2+v])


def features(geom, scene):
    height, floor, rise, sign_y, sign_z, sign_spacing, depth, pitch = geom
    # 角点从斜视远图的屋面与墙面交点读取。旗杆、灯具、植被不作控制点。
    rows = []
    def add(i, x, y, z, uv, sigma=2.):
        rows.append(((x,y+pitch*(i-1),z), uv, sigma))

    def roof(i, south, north):
        if south:
            add(i, 0, 0, height, south, 2.4)
        if north:
            add(i, 0, depth, height, north, 2.4)

    def sign(i, *known):
        for j,uv in enumerate(known):
            if uv:
                add(i, -.04, sign_y, sign_z+(3-j)*sign_spacing, uv, 2.25)

    if scene=='baike46':
        roof(1, None, (896,310))
        roof(2, (632,508), (485,616))
        roof(3, (374,697), (301,747))
        roof(4, (240,794), (196,826))
        roof(5, (160,854), None)
        add(1, 7.4, 0, height, (1597,69), 7.)
        add(1, 14.8, 0, height, (1775,160), 8.)
        add(2, 7.4, 0, height, (796,539), 7.)
        add(1, 0, 0, rise+5*floor, (1393,184), 4.)
        add(1, 0, 0, rise+floor, (1442,926), 4.)
        add(1, 0, depth, rise+floor, (897,978), 4.)
        add(2, 0, 0, rise+5*floor, (628,631), 3.)
        add(2, 0, 0, rise+floor, (615,1009), 4.)
        add(3, 0, 0, rise+5*floor, (367,783), 3.)
        add(1, 0, 0, .21, (1466,1152), 8.)
        add(1, 0, depth, .21, (898,1120), 7.)
        add(2, 0, 0, .21, (612,1115), 8.)
        sign(1, (1240,210), (1246,351), (1252,513), (1263,676))
        sign(2, (590,622), (586,700), (583,789), (579,879))
        sign(3, (351,768), (345,822), (341,884), (337,945))
    elif scene=='baike45':
        roof(1, (832,78), (619,147))
        roof(2, (455,204), (340,241))
        roof(3, (241,276), (169,298))
        roof(4, (103,321), (55,336))
        roof(5, (9,352), None)
        for j,uv in enumerate(((950,111),(1055,141),(1157,167),(1241,190),
                               (1317,209),(1385,227),(1448,243),(1509,259))):
            add(1,7.4*(j+1),0,height,uv,7.)
        add(2,7.4,0,height,(561,222),5.)
        add(1, 0, 0, rise+5*floor, (830,197), 3.)
        add(2, 0, 0, rise+5*floor, (456,289), 3.)
        add(3, 0, 0, rise+5*floor, (242,341), 3.)
        add(4, 0, 0, rise+5*floor, (105,375), 3.)
        add(2, 0, 0, rise+floor, (459,520), 3.)
        add(3, 0, 0, rise+floor, (245,521), 3.)
        add(4, 0, 0, rise+floor, (110,521), 3.)
        sign(1,(776,178),(775,249),(774,328),(774,404))
        sign(2,(427,272),(427,324),(428,380),(429,438))
        sign(3,(224,326),(224,366),(225,412),(226,455))
    elif scene=='baike36':
        roof(1, (1686,157), (1197,312))
        roof(2, (856,423), (644,495))
        roof(3, (477,552), (367,586))
        roof(4, (267,624), (204,647))
        roof(5, (141,668), None)
        roof(6, (49,699), None)
        add(1, 0, 0, rise+5*floor, (1707,308), 4.)
        add(2, 0, 0, rise+5*floor, (856,522), 4.)
        add(3, 0, 0, rise+5*floor, (475,622), 4.)
        add(1, 0, 0, rise+floor, (1755,770), 4.)
        add(2, 0, 0, rise+floor, (855,816), 4.)
        add(3, 0, 0, rise+floor, (464,833), 4.)
        add(1, 0, 0, .21, (1769,902), 4.)
        add(2, 0, 0, .21, (854,894), 4.)
        add(3, 0, 0, .21, (462,885), 4.)
        add(2, 7.4, 0, height, (960,455), 5.)
        sign(1,(1568,298),(1574,390),(1586,502))
        sign(2,(801,510),(801,571),(802,643))
    else:
        roof(2, (1126,416), (848,447))
        roof(3, (611,472), (439,488))
        roof(4, (283,505), (166,516))
        roof(5, (60,529), None)
        # 两个大窗之间的红色实墙轴线，向屋檐延伸。第二处檐口色差小，降权。
        for j,uv in enumerate(((357,522),(425,538))):
            add(4, 7.4*(j+1), 0, height, uv, 6.)
        add(2, 7.4, 0, height, (1178,444), 6.)
        add(2, 0, 0, rise+5*floor, (1116,516), 3.)
        add(3, 0, 0, rise+5*floor, (606,552), 3.)
        add(4, 0, 0, rise+5*floor, (281,569), 3.)
        add(5, 0, 0, rise+5*floor, (58,581), 3.)
        sign(2, (1049,494), (1043,557), (1035,624), (1028,691))
        sign(3, (566,529), (563,579), (560,631), (558,683))
        sign(4, (254,552), (253,593), (252,635), (251,677))
        sign(5, (40,567), (39,601), (39,636), (38,672))
    return tuple(map(np.array,zip(*rows)))


# 依次为女儿墙顶部高度、层高、基座及首层加高、楼号距南墙、楼号高度、
# 字距、楼体进深及中心距。标称值为 Blender 成品中采用的尺寸。
nominal = [23.673, 3.60, .40, 4.115, 9.40, 3.55, 18.40, PITCH]


def solve(used, fixed=False):
    def residual(unknown, debug=False):
        geo = nominal if fixed else unknown[-len(nominal):]
        z, storey, rise, sign_y, sign_z, spacing, depth, pitch = geo
        errors=[(z-6*storey-rise-1.15)/.4,(rise-.50)/.24,
                (depth-DEPTH)/.43, (pitch-PITCH)/.22, (storey-spacing)/.20]
        for i, code in enumerate(used):
            camera = unknown[i*10:10*i+10]
            errors.extend([(camera[2]-1.58)/.21,camera[7]/.045,camera[8]/25,camera[9]/25])
            xyz,uv,sigma = features(geo,code)
            fit = project(xyz,camera,photos[code])
            errors.extend(((fit-uv)/sigma[:,None]).flatten())
            if debug:
                print(code,'RMS pixel residual',round(np.mean((fit-uv)**2)**.5,2))
                if debug==2:
                    print(np.concatenate((uv, (fit-uv).round(1)),axis=1))
        return np.array(errors)
    initial = sum([photos[name][-1] for name in used],[]) + ([] if fixed else nominal)
    result = least_squares(residual, initial, loss='soft_l1', x_scale='jac',max_nfev=500)
    print('Model values' if fixed else 'Best fit',np.round(nominal if fixed else result.x[-8:],3))
    residual(result.x, debug=1)


if __name__=='__main__':
    solve(tuple(photos), fixed=True)
    solve(tuple(photos))
    for name in photos:
        solve([name])
