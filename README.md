# 森林圣域 · 萨莉亚之歌

**Saria’s Song · Sacred Forest Meadow**　｜　Blender 5.3.1 · Cycles

[下载 Blender 工程（70.3 MiB）](https://github.com/zhangchuancheng/sarias-song-blender/releases/download/v1.0.0/Sarias-Song.blend)　·　[六张原尺寸 PNG](https://github.com/zhangchuancheng/sarias-song-blender/releases/tag/v1.0.0)　·　[制作脚本](制作/)

[![林间的陶笛声，萨莉亚坐在树桩上闭眼吹奏，精灵停在左肩旁](gallery/04-sarias-song.jpg)](https://github.com/zhangchuancheng/sarias-song-blender/releases/download/v1.0.0/04-sarias-song.png)

穿过两棵老树之间的草地，沿着石阶就能望见森林神殿。萨莉亚坐在树桩边缘，右手中指和左手无名指轻轻抬起。把底座转到背面，可以看见藤蔓间的石刻和从岩缝垂下的树根。

## 绕着底座看一圈

| 01 · 收藏品全景 | 03 · 森林侧景 | 06 · 背面展示 |
|:---:|:---:|:---:|
| [![正面全景](gallery/01-diorama.jpg)](https://github.com/zhangchuancheng/sarias-song-blender/releases/download/v1.0.0/01-diorama.png) | [![森林侧景](gallery/03-forest-side.jpg)](https://github.com/zhangchuancheng/sarias-song-blender/releases/download/v1.0.0/03-forest-side.png) | [![背面石刻](gallery/06-back.jpg)](https://github.com/zhangchuancheng/sarias-song-blender/releases/download/v1.0.0/06-back.png) |

## 近看人物和陶笛

[![萨莉亚睁眼吹奏的特写](gallery/02-saria.jpg)](https://github.com/zhangchuancheng/sarias-song-blender/releases/download/v1.0.0/02-saria.png)

陶笛的吹嘴和笛身连成一个曲面，内部留有风道、发音窗和共鸣腔。正面有八个指孔和两个副孔，背面有两个拇指孔。笛尾最小的一对孔相互连通，供穿绳用。陶笛按静态雕像的比例建模，未做声学校音。

<details>
<summary>05 · 从树冠上方看整座森林</summary>

[![俯视全景](gallery/05-overhead.jpg)](https://github.com/zhangchuancheng/sarias-song-blender/releases/download/v1.0.0/05-overhead.png)

</details>

## 在 Blender 中查看

1. 直接用 Blender 打开 [Sarias-Song.blend](Sarias-Song.blend)。材质、铭牌和模型都在工程内，无需额外贴图或运行脚本。
2. 在顶栏切换场景。02、03 是睁眼造型，其他镜头为合眼造型。六个场景共用一套模型，修改几何或材质会影响全部镜头。
3. 按小键盘 `0` 退出相机视角，旋转查看模型。初始视口显示顶点颜色，按 `F12` 可查看带有釉面反光、雾气和景深的 Cycles 成片。

场景以厘米为单位。移动人物时，选择 `01 · Saria` 下的「萨莉亚 | 整体位移」，双手和陶笛会一起移动。

## 原尺寸下载

所有成片均为 16 位 RGB PNG。点击上面的预览或下表中的镜头名称，可单独下载对应的原图。

| 镜头 | 分辨率 | 采样上限 |
|---|---:|---:|
| [01 · 收藏品全景](https://github.com/zhangchuancheng/sarias-song-blender/releases/download/v1.0.0/01-diorama.png) | 3200 × 4000 | 288 |
| [02 · 萨莉亚特写](https://github.com/zhangchuancheng/sarias-song-blender/releases/download/v1.0.0/02-saria.png) | 3840 × 2160 | 384 |
| [03 · 森林侧景](https://github.com/zhangchuancheng/sarias-song-blender/releases/download/v1.0.0/03-forest-side.png) | 3200 × 4000 | 288 |
| [04 · 林间的陶笛声](https://github.com/zhangchuancheng/sarias-song-blender/releases/download/v1.0.0/04-sarias-song.png) | 3840 × 2160 | 384 |
| [05 · 俯视全景](https://github.com/zhangchuancheng/sarias-song-blender/releases/download/v1.0.0/05-overhead.png) | 3200 × 3200 | 288 |
| [06 · 背面展示](https://github.com/zhangchuancheng/sarias-song-blender/releases/download/v1.0.0/06-back.png) | 3200 × 4000 | 288 |

<details>
<summary>从 Python 脚本重建场景</summary>

以下命令在仓库根目录执行，使用 Blender 自带的 Python。请将 `blender` 换成本机可执行文件的路径，或将其加入 PATH。

验证仓库中的工程和六个机位

```sh
blender --background --factory-startup --disable-autoexec Sarias-Song.blend --python-exit-code 1 --python 制作/verify.py --
```

从空场景重建，默认写入 `制作/Rebuilt.blend`

```sh
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python-expr "import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)" --python 制作/build.py -- album Rebuilt 3200 288
```

单独渲染第 04 个镜头，输出到仓库根目录的 `成片` 文件夹

```sh
blender --background --factory-startup --disable-autoexec Sarias-Song.blend --python-exit-code 1 --python 制作/render.py -- full 4
```

重建和渲染脚本会拒绝覆盖同名输出。设置 `SARIA_TEMP` 可将重建工程写入指定的已有目录。重新生成铭牌时，若系统缺少 Garamond 字体，脚本会使用 Blender 的内置字体。仓库里的现成工程已经把文字转换成网格。

</details>

---

取材于《塞尔达传说：时之笛》的非官方同人作品。陶笛结构与持笛姿势参考 Pure Ocarinas 的[陶笛结构图](https://www.pureocarinas.com/ocarina-anatomy)和[持笛说明](https://pureocarinas.com/ocarina-tutorial/how-to-hold-an-ocarina?prefer_lang=en)。
