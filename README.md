# 海晏堂 · 四面观

**圆明园西洋楼的一个昼夜**　·　42 秒　·　10 个镜头　·　2560 × 1280　·　60 fps

[![西池晨光。胶片烧开后，弧梯与十二生肖水钟在晨光中显现](docs/img/west.jpg)](https://raw.githubusercontent.com/sjxxiaojun/haiyantang/main/docs/preview.mp4)

[观看完整短片 · 960 × 480 / 60 fps](https://raw.githubusercontent.com/sjxxiaojun/haiyantang/main/docs/preview.mp4)　 ·　[从空场景生成模型](#生成模型)　 ·　[复刻提示词](PROMPTS.md)　 ·　[技术说明](docs/BUILD.md)　 ·　[商用与署名](NOTICE.md)

镜头从西池正中开始。黑白胶片被灼出一个小孔，先露出水钟上方的一点暖色，然后才看清整座楼。再见到同一条轴线，已经入夜，视线降到水面，宫灯的倒影被落水打碎。

| 落日 · 铜马与龙首 | 星夜 · 西池 |
| --- | --- |
| ![铜马眼睑的亮边与前景飞沫](docs/img/bronze.jpg) | ![星光、宫灯与水弧](docs/img/night.jpg) |
| 树影掠过铸铜，焦点留在眉眼和喷口。 | 灯光留在门洞和水里，屋脊沉入夜色。 |

这是对乾隆年间海晏堂的**三维艺术复原**。尺度、色彩、纹饰和十二道水柱同喷的调度含创作推断。黑白片头为模拟胶片效果。作品不作为测绘报告、历史影像或机械水钟的实证。

## 生成模型

在 Linux 下准备好带 NumPy 的 Blender 4.3.2、Bash 和 FFmpeg。下载仓库后在根目录执行下列命令，模型构建不需要网络、显卡、Embree 或额外下载的三维资产。

```bash
git clone https://github.com/sjxxiaojun/haiyantang.git
cd haiyantang
bash run.sh model
blender build/Haiyantang_Final.blend
```

程序从空场景建造建筑、池岸、兽首、园林和水花，最后写入声音与分镜。生成的 `.blend` 可独立打开。仓库发布建模源码，下载 ZIP 后需要运行上面的建模命令。想先看画面，可以直接打开 [清晨](assets/frames/03.png)、[落日](assets/frames/10.png)、[星夜](assets/frames/11.png) 三张原始光影样片。

| 在 Blender 中看什么 | 场景 | 跳到哪一帧 |
| --- | --- | --- |
| 含立体声的 42 秒剪辑 | 00 | 1 起 |
| 西窗反光、北池飞沫、环园 | 03 | 296、502、763 |
| 马首眼睑与嘴边水滴 | 10 | 566 |
| 水盘的二次溅射 | 11 | 945 |

## 重制成片

建模工程以 24 fps 剪辑。正式版通过 C++ 和 Embree 在 60 fps 的时间点重新计算相机、反射、遮挡和水花。三个特写或主景复用已审定的 Cycles 样片，并结合三维几何重投影。直接在 Blender 中按渲染动画可以查看场景动画，完整的胶片、反光和飞沫效果请用下列命令。依赖、耗时、续跑及修改模型后的注意事项见 [构建说明](docs/BUILD.md)。

```bash
bash run.sh preview 60   # 先做 14 张小样，含北池、铜首、星夜的相邻帧
bash run.sh render 60    # 生成并检查 2520 帧的成片
bash run.sh check 60     # 可单独复查现有文件
```

输出为 `build/render60/Haiyantang-60fps.mp4`。将参数改成 `24` 可制作 1920 × 960 版。仓库内的 [在线预览](https://raw.githubusercontent.com/sjxxiaojun/haiyantang/main/docs/preview.mp4) 来自定稿缩小转码，不参与重制。

## 三处决定画面质感的改动

### 玻璃先看倒影能否穿过木棂

![同机位试渲，两排分别为不同时间，左列旧曲面，右列共面](docs/img/windows.jpg)

同一条云带过了木棂就拐弯，问题出在每格玻璃的曲率和法线。定稿把 116 处窗洞逐樘校平，保留木棂、拱形亮子与里面的帘影。横移时玻璃里的树影有自己的速度。旧形状保存在「原曲面 · 仅供对照」形态键中，默认值为零。[看成片中的宫窗](docs/img/windows-final.jpg) · [玻璃几何](model/rig/flat.py) · [反射采样](film/fps60/panes.cpp)

### 飞沫要逐颗看

[打开水花慢放对照 · 上方旧版，下方定稿](https://raw.githubusercontent.com/sjxxiaojun/haiyantang/main/docs/water.mp4)。盯住水弧以外的一粒亮点，跟到它回落。定稿清除了旧底图里的悬空水滴，再按各自的出生时间计算抛物线、反弹和遮挡。袍袖上的附着水珠可以停留。[几何节点](model/rig/hydraulics.py) · [逐帧飞沫](film/fps60/spray.h)

### 把第四面留给最后一圈

![连续环绕的高位画面，水池、连廊和屋顶的关系一目了然](docs/img/orbit.jpg)

开场只看西、南、东三面。近看西窗、南檐、东楼额饰、北池和西池铜首后，再用 12.5 秒连续绕园一周。北面由此得到了两次不同的展示。第一次看水怎样流，第二次看它在整座园子里的位置。[逐镜时间表与焦距](PROMPTS.md#镜头表) · [相机轨迹](film/fps60/direct.py)

## 复制这段提示词开始复刻

```text
请在 sjxxiaojun/haiyantang 仓库里复刻《海晏堂 · 四面观》。先读 README.md、
PROMPTS.md 和 docs/BUILD.md，确认 Blender、FFmpeg、Python、G++ 与 Embree 的版本。
保留原始素材和默认相机，在新的 BUILD_DIR 工作。先运行 bash run.sh model，
再运行 bash run.sh preview 60。回传 03 清晨、10 铜首、11 星夜和西窗横移的实渲，
另把北池、铜首、星夜的相邻帧并排给我看。逐项指出玻璃反射是否连贯、铜首高光
是否服从体积、自由飞沫是否在运动、暗部是否仍有层次。不要用概念图冒充渲染结果。
沿用西南东三面总景、五个局部、完整环绕和星夜收尾，保持原声与镜头时长。
小样通过后执行 bash run.sh render 60 并复查音画，交付可编辑工程、成片和校验报告。
遇到缺失依赖或失败就说明停在哪一步，不用旧视频插帧替代。
```

[**打开完整提示词手册**](PROMPTS.md) · 包含从零创作的总提示词、两张概念样片、三张审片、两轮修改、分镜、故障诊断和锁版交付。

## 许可

© 2026 [sjxxiaojun](https://github.com/sjxxiaojun)。代码采用 [MIT](LICENSE)，原创模型、提示词、图文、音频及影像采用 [CC BY 4.0](licenses/CC-BY-4.0.txt)。允许署名商用与改编。引用时请保留[相应的许可与署名](NOTICE.md)。
