# 郸城一高与郸城一中

**Dancheng Campus in Blender**　双校区外观复原

[![双校区全景](docs/images/DC_01.jpg)](https://echojohn.github.io/dancheng-campus-blender/)

**[在线预览彩色 3D 模型](https://echojohn.github.io/dancheng-campus-blender/)**　·　[下载精细版 Blender 工程](https://github.com/EchoJohn/dancheng-campus-blender/releases/download/v1.0.0/dancheng-campus-1.0.0.blend)

> 受 GitHub 预览限制，在线模型简化了门窗、植被和材质。[站内单色预览](docs/model/campus.stl)的文件上限为 [10 MB](https://docs.github.com/en/repositories/working-with-files/using-files/working-with-non-code-files#3d-file-viewer)。

两座校园共用一个可编辑的 Blender 工程。

**渲染示例**　[《这个赛道怎么能没有郸城一高》](https://v.douyin.com/K-nRNqtEx9c/)

## 下载 v1.0.0

| 用途 | 下载 | 约占空间 |
| --- | --- | ---: |
| 在 Blender 里编辑两座校园 | [单独的 Blender 工程](https://github.com/EchoJohn/dancheng-campus-blender/releases/download/v1.0.0/dancheng-campus-1.0.0.blend) | 382 MB |
| 只看模型和分区，浏览器离线打开 | [随身图册，含 80 幅主图和 8 幅详图](https://github.com/EchoJohn/dancheng-campus-blender/releases/download/v1.0.0/dancheng-campus-1.0.0-gallery.html) | 40 MB |
| 打印总平面与五张分区图 | [六页 A3 校核图](https://github.com/EchoJohn/dancheng-campus-blender/releases/download/v1.0.0/dancheng-campus-1.0.0-A3.pdf) | 62 MB |
| 获取工程、可检索图册、高清图、源码和贴图 | [完整包](https://github.com/EchoJohn/dancheng-campus-blender/releases/download/v1.0.0/dancheng-campus-1.0.0-full.zip) | 1.28 GB |

完整版解压后进入“双校区”，用浏览器打开“校园图册.html”。选择“查找模型”，选定建筑，点“构件材质”即可查看实际材质槽并复制 Blender 物件名。单独的工程内嵌贴图与环境图，可以直接打开。[发行页](https://github.com/EchoJohn/dancheng-campus-blender/releases/tag/v1.0.0) · [SHA-256 校验值](https://github.com/EchoJohn/dancheng-campus-blender/releases/download/v1.0.0/SHA256SUMS.txt)

## 校园里有什么

| 郸城一高 · 校园路北侧 | 郸城一中 · 校园路南侧 |
| --- | --- |
| ![一高南门](docs/images/DC_02.jpg) | ![一中北门](docs/images/DC_44.jpg) |
| 南门校名石、学子广场、四栋教学楼和综合办公楼 | 北门校名墙、旗台、至善楼、崇德楼、复兴楼和行健楼 |
| ![状元桥、双池及三座亭子](docs/images/DC_07.jpg) | ![风华苑北面入口](docs/images/DC_60.jpg) |
| 状元桥与双池、三亭、桃李苑和东餐厅 | 风华苑、星海楼与其余三排公寓 |
| ![一高跑道和足球场](docs/images/DC_08.jpg) | ![一中运动场地和球架](docs/images/DC_63.jpg) |
| 跑道、足球场、西看台、球场与六排公寓 | 跑道内侧的篮球、排球、乒乓球区及操场南端楼群 |

[更多静态视角](docs/GALLERY.md) · [工程使用说明](使用说明.md) · [精度与资料](精度与资料.md) · [反馈和参与](CONTRIBUTING.md)

## 在 Blender 中查看

- **场景 01** 从双校区全景开始。切到“建筑编辑 · 隐藏植栽和车辆”视图层，可以减少编辑楼体时屏幕上的物件。
- **场景 02** 从西向东看校园路。**场景 03** 从路上看向一中北门。三场景引用相同的建筑与道路。
- **材质与光照** 可在材质预览或渲染视图中查看。18 组 PBR 贴图和一张 HDR 环境图已经打包。实体视图显示材质代表色。
- **局部调整** 在大纲中搜索“定位 · 一中 · 风华苑”或“定位 · 自强楼”。在物体属性中调节外墙与屋面的旧化程度。两座田径场也有独立的磨损参数。

本版用 Blender 5.3.1 制作。校内及校园路共有 9,345 个网格物件。校外建筑和植被用于还原街景里的远近关系，可以单独隐藏。

## 从源码重建

克隆本仓库或下载源码压缩包并解压。贴图和环境光随仓库提供。检查资源需要 Python 3.10 或更新版本，建模由 Blender 自带的 Python 和 NumPy 完成。

```shell
python build_campus.py --check-only
python build_campus.py --verify
```

默认在 `build/` 中写出一个工程和核验报告。先前生成的文件会保留。重新生成时，用 `--output build/review` 指定新的空目录。带空格的路径需要引号。

Windows 默认使用系统字体目录内的 `simkai.ttf`、`simsun.ttc`、`simhei.ttf`、`times.ttf` 和 `arialbd.ttf`。也可用 `--font-dir` 指向存有上述字体的目录，或用下列方式选用一款含简体中文和拉丁字母的字体，文件需自行合法取得。

```shell
python build_campus.py --font "/path/to/NotoSansSC-VF.ttf" --output build/noto --verify
```

工具会查找 PATH 中的 Blender、Windows 的 5.3 默认安装目录及 macOS 的应用程序目录。其他安装位置用 `--blender` 指定。换用字体会改变文字轮廓及网格统计。模型核验会重新打开生成的工程，检查几何、贴图、UV、道路及单体控制。

| 想改什么 | 从哪里开始 |
| --- | --- |
| 几何、文字和定位 | [构建入口](src/build.py) · [几何工具](src/dc.py) · [一中总入口](src/south.py) |
| 贴图、玻璃和雨痕 | [材质来源](资料/材质与纹理.md) · [绑定规则](src/bindings.py) · [单体调节](src/wear_controls.py) |
| 教学楼和运动场的比例 | [照片拟合](尺度校核/) · [一中教学楼](资料/一中教学与办公楼.md) · [操场位置与尺寸](资料/一中后区与运动场.md) |
| 静态视角和图册 | [视角定义](src/dual_views.py) · [完整复建步骤](资料/复建说明.md) |

## 如何理解比例

工程采用米制，1 个 Blender 单位等于 1 米。两院以一高南门校名石花坛中心为共同原点。根据[两院航拍](https://www.vjshi.com/watch/8753679.html)、[校园与球场照片](https://zhuanlan.zhihu.com/p/531497148)、不同季节的公开影像和建筑立面交叉估算位置与高度。

这是非官方的校园外观复原，未取得竣工图和测量控制网。清晰主楼轮廓的平面位置按约 1 至 3 米量级的判读差异理解，遮挡处可能更大。未逐室建造室内空间。图上尺寸对应模型，不能用作工程测量或权属认定。

## 许可

代码采用 [GNU GPL 3.0](LICENSE)（GPL-3.0-only）。

原创模型、图册、效果图、图纸及说明文字采用 [CC BY-NC-SA 4.0](LICENSES/CC-BY-NC-SA-4.0.txt)。仅限非商业使用。分享时须署名、附许可链接并注明改动，分享改编作品时须遵守相同方式共享条款。

原始材质与环境图保留 CC0。字体、第三方标志、校名题字和外部参考照片的权利另列于[来源与授权说明](NOTICE.md)。请勿暗示校方认可使用者的改编作品。

---

**English** · An unofficial, editable reconstruction of two neighboring school grounds in Dancheng, Henan. Both sites share one metric coordinate system, including the road between them. For a local build, run `python build_campus.py --check-only` followed by `python build_campus.py --font "/path/to/CJK-font.ttf" --verify`. The tested Blender version is 5.3.1. Geometry was estimated from public imagery and is unsuitable for surveying.

Code is licensed under GPL-3.0-only. The original model, artwork, drawings, and documentation are licensed under CC BY-NC-SA 4.0. Credit EchoJohn and contributors, link to the license, indicate changes, and share adaptations under the same terms. Commercial use of this content requires separate permission. See [NOTICE.md](NOTICE.md) for third-party assets.
