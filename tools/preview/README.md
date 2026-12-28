# 生成三维预览

页面部署在 GitHub Pages，发布目录为主分支的 `docs`。界面和渲染器使用原生 JavaScript 和 WebGL 2。模型、缩略图和着色器均随项目托管。外部视频仅在点击链接后打开。

## 从已保存的 Blender 工程构建

在仓库根目录执行以下命令。使用 Blender 5.3.1、Python 3.11 或更新版本，确保 `blender` 可从命令行启动。将下载的单独工程放在当前目录或替换第一条建模命令中的工程路径。

```shell
python -m pip install numpy scipy Pillow
blender -b --factory-startup --disable-autoexec dancheng-campus-1.0.0.blend -t 6 -noaudio --python-exit-code 1 -P tools/preview/extract.py -- build/preview
python tools/preview/simplify.py build/preview
python tools/preview/pack.py build/preview
python tools/preview/markings.py build/preview
```

脚本只读取工程，在 `build/preview` 生成中间数据，覆盖 `docs/model` 内的预览资源。发布前请检查差异，并验证两份解压后的 GLB 文件。加载顺序、材质分类和坐标转换见 [geometry.js](../../docs/viewer/geometry.js) 和 [engine.js](../../docs/viewer/engine.js)。

## 两种预览的区别

- [GitHub 文件预览](../../docs/model/campus.stl)采用二进制 STL。[GitHub 的预览上限是 10 MB](https://docs.github.com/en/repositories/working-with-files/using-files/working-with-non-code-files#3d-file-viewer)。查看器决定颜色和网格背景。此版优先保留主要体块，部分运动线用浅浮雕表示，仅供观察布局。
- [彩色网页](https://echojohn.github.io/dancheng-campus-blender/)先加载概览。选择「增强细节」或进入近景可按需加载更多构件。每档模型是 gzip 压缩的独立 GLB，采用 `KHR_mesh_quantization` 和线性顶点色。球场线条由原模型白色标记面投影生成。支持拖动旋转、右键平移、滚轮缩放及触控操作。
- 预览中采用原模型的基础色，简化了树冠、窗框、设备和远景环境。模型按公开影像估建，不能用于工程测量。完整节点材质与高精度几何请在 [Blender 工程](https://github.com/EchoJohn/dancheng-campus-blender/releases/tag/v1.0.0) 中查看。

预览生成代码和网页程序采用 [GPL-3.0-only](../../LICENSE)。模型、派生的预览几何、渲染图及原创说明采用 [CC BY-NC-SA 4.0](../../LICENSES/CC-BY-NC-SA-4.0.txt)。[署名和第三方素材说明](../../NOTICE.md)。
