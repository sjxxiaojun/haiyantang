# 从空场景到发行文件

[首页](../README.md)　·　[分镜与复刻提示词](../PROMPTS.md)　·　[版权与署名](../NOTICE.md)

## 选择要跑的部分

| 目标 | 命令 | 完成后打开 |
| --- | --- | --- |
| 只看三维模型 | `bash run.sh model` | `build/Haiyantang_Final.blend` |
| 导出几何、计算遮蔽、编译渲染器 | `bash run.sh prepare 60` | `build/render60/cache/export.log` |
| 对照所有镜头 | `bash run.sh preview 60` | `build/render60/preview/` 中的 14 张 PNG |
| 生成 2K60 高码率成片并验收 | `bash run.sh render 60` | `build/render60/Haiyantang-60fps.mp4` |
| 用已有的八段无声文件重新封装 | `bash run.sh assemble 60` | 同上 |
| 只检查现有成片 | `bash run.sh check 60` | 终端里的帧数、音轨、切点报告 |

以仓库根目录为工作目录。默认 60 fps，渲染命令也支持 24 fps。两者共享模型，输出目录独立。模型内部总时间线固定为 24 fps。若只是查看光影，可直接打开仓库里的三张 PNG 和两段 MP4。

### 实测环境

使用 x86-64 Linux，Blender 4.3.2，FFmpeg 7.1.6，Python 3.12，G++ 14.2 和 Embree 4。其他系统和 Blender 大版本没有实测。建议至少留出 6 GB 临时空间。建模需要数分钟，正式渲染通常更久，取决于 CPU 和内存。以下代码块用于逐项确认运行环境。

**仅建模**需要 Bash、带 NumPy 的 Blender 和能解码 FLAC 的 FFmpeg。不要在普通 Python 中直接运行导入 bpy 的脚本。

```bash
blender -b --factory-startup --python-exit-code 1 --python-expr 'import bpy,numpy;print(bpy.app.version_string,numpy.__version__)'
ffmpeg -version
bash run.sh model
```

**渲染或预览**还需要系统 Python 3、C++17、OpenMP、Embree 4 运行库、GNU coreutils，以及支持 libx264 的 FFmpeg 和 ffprobe。渲染器按 Linux 的 `libembree4.so.4` 链接，直接用 CPU 追踪光线。

```bash
python3 tests/cameras.py
g++ --version
ldconfig -p | grep libembree4
ffmpeg -hide_banner -encoders | grep libx264
ffprobe -version
bash run.sh preview 60
```

仅需检查指定版本时，可以用 `BLENDER=/opt/blender/blender bash run.sh model` 覆盖可执行文件路径。请改成自己机器上的绝对路径。脚本使用后台模式、独立的临时目录和默认启动设置。

### 输出目录和重跑

```bash
export BUILD_DIR="$PWD/build/test-01"
export THREADS=6
bash run.sh model
PREVIEW_WIDTH=1280 bash run.sh preview 60
bash run.sh render 60
```

- `BUILD_DIR` 不设时使用仓库下的 `build/`。同名预览和影片会更新。不同版本放在不同目录，避免同时向同一路径写入。
- `THREADS` 控制 Blender 与主要渲染阶段，`CXX` 可指定编译器。小样宽度可取 480 至 2560 之间的 4 的倍数，默认 960。全片使用固定的发行尺寸。
- 已有 `.blend` 时默认复用。修改了建模脚本后执行 `REBUILD=1 bash run.sh model`。手改的工程请另存一份，这条命令会重新生成同名模型。
- 同一版本中断后可用 `RESUME=1 bash run.sh render 60` 复用完整的已完成分段。续跑检查帧数，无法判断内容是否已更改。换过灯光、模型或镜头后请换新目录或完整重渲。
- 默认运行会进行完整解码和验收。分段文件均在 `movie/` 下。缓存和编译产物只在本机使用，换机器后应重新生成。

## 模型与电影怎样衔接

1. [建模入口](../tools/build_scene.sh) 逐步运行 [建筑与园林](../model/architecture/create.py)、[金属、石作与三套光照](../model/surfaces/start.py)，最后合并场景。脚本保留早期 40 秒的中间搭建步骤，随后由 [定稿剪辑](../model/rig/recut.py) 改成 42 秒。请从统一入口运行。
2. [平整玻璃](../model/rig/flat.py) 和 [飞沫几何节点](../model/rig/hydraulics.py) 写入模型。声音从 `assets/audio/mix.flac` 无损解码后打包。打开工程后选场景 00 看连剪，选 03、10、11 改三套光照。界面默认打开 03。
3. [几何导出](../film/export.py) 写入世界网格、实例变换和喷口，随后 [bake.cpp](../film/bake.cpp) 烘焙环境遮蔽。程序利用材质编号与集合识别水、玻璃和树木。若自行改了这些名称，请同步更新导出规则。
4. [相机调度](../film/fps60/direct.py) 按每个镜头首尾分别映射时间。24 fps 使用 1008 帧，60 fps 重新计算 2520 个采样点。60 fps 的日景程序最多利用同一镜头前后各七帧的路径采样，避免把上一镜带到下一镜。
5. 三张 2304 × 1152 的彩色审定样片参与 [开场、铜首和星夜](../film/fps60/hero.cpp) 的几何重投影、遮罩及后期。其余日景由 [tour.cpp](../film/fps60/tour.cpp) 根据三维数据渲染。西窗使用 [panes.cpp](../film/fps60/panes.cpp) 处理玻璃，水花由 [spray.h](../film/fps60/spray.h) 等代码计算。水流基于运动轨迹、折射近似与深度遮挡，未做全场流体模拟。
6. 十个镜头按处理方式分为八段编码。南、东总景同属 elevations，南檐、东楼局部同属 cornice。每段通过帧数检查才进入拼接。最终直接复制 `assets/audio/master.m4a` 里的 AAC，不重复压缩混音。[原创声音脚本](../film/sound.py) 可在独立目录下用 NumPy 和 SciPy 重做分轨，输出到该目录的 movie 文件夹。

**自行改稿时要注意**　模型的 Blender 动画、场景灯光与电影的外部渲染器有各自的参数。大改建筑、光照或主镜头后，需要重做相应的三张样片、同步基准相机与日景着色程序。仅移动 Blender 里的相机不会改变 C++ 读取的轨迹。若用原样片做大幅度移动，边缘可能露出原先被遮挡的区域。需要完全自由的镜头时，直接用场景几何在 Cycles 中重新取景。

## 用什么判断重建成功

| 检查 | 本次公开版的实测记录 |
| --- | --- |
| 从空场景构建 | Blender 4.3.2 完成，三套光照、十个镜头、1008 帧和内嵌音轨通过检查 |
| 窗玻璃 | 116 处窗洞，共 116580 个顶点。旧网格沿厚度方向最大跨度 16.392 mm，校平后为 0 |
| 几何与喷口 | 渲染器读取 8204685 个三角形，导出几何、12 个生肖喷口和两套相机数据与定稿相同 |
| 水流 | 176 条阶梯水流、97 条海贝水流、108 条水盘溢流、50 条侧池水流，另有 12 道生肖喷泉 |
| 飞沫 | 在场景 03 / 10 / 11 从第 495 / 566 / 944 帧起测，自由滴顶点相邻帧位移中位数约 216.4 / 48.3 / 196.4 mm |
| 环绕 | 24 fps 下 300 帧，60 fps 下 750 帧。展开后的方位角单向增加，累计 360° |
| 小样 | 24 和 60 fps 两套程序各渲染 14 张，覆盖十镜，包含北池、铜首、星夜的连续帧 |
| 母版 | 原八段重新封装后文件与定稿逐字节一致。实测 491209325 字节，视频约 93.29 Mb/s，42 秒，60 fps，2520 帧，AAC 48 kHz 双声道 |

本次发布验证包括从零建模、两套预览渲染、原分段重封装和整片解码。没有重新计算全部 2520 帧。不同机器的浮点运算、遮蔽采样与编码器可能产生微小差异。本机重算的 5713205 个遮蔽值中有 267 个与旧缓存不同。不要把整片文件的字节一致性作为跨平台验收条件。

```bash
# 在仓库根目录执行。若设置了 BUILD_DIR，请替换工程路径。
blender -b build/Haiyantang_Final.blend --python-exit-code 1 -P film/verify_flow.py -P film/validate.py
python3 tests/cameras.py
bash run.sh check 60
```

[电影检查](../tests/movie.py) 会完整解码并核对音频载荷、视频规格、时间戳和相邻画面差异。九处最大亮度变化在定稿中对应 270、473、675、885、1035、1185、1335、1530、2280 帧。自定义灯光和转场会影响这个排序，遇到提示请对照镜头表人工复核。检查飞沫应另看 [节点位移测试](../film/verify_flow.py) 与 [局部慢放](water.mp4)。

## 排查常见问题

| 症状 | 处理 |
| --- | --- |
| 找不到 bpy | 从根目录运行 `bash run.sh model`，由 Blender 加载场景脚本 |
| 有 Blender 但序列编辑器接口报错 | 对齐到实测的 4.3.2 版本，并检查自带 NumPy |
| 链接器找不到 Embree | 核对 4.x 动态库文件名和搜索路径。仅做模型可先运行 model |
| 小样没有使用手改的相机 | 同步修改 `model/rig/direct.py` 和 `film/fps24`、`film/fps60` 下的 direct.py，再运行相机测试 |
| 内存不足或空间紧张 | 减少 THREADS，先做低分辨率小样，确保正式输出和临时缓存有各自空间 |
| 改了素材后仍看到旧片 | 切换 BUILD_DIR，重新生成模型与分段，关掉 RESUME |
