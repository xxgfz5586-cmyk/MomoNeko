# MomoNeko · 桃桃与橘子、棠棠与小鹤

三套自用的 Linux XCursor 光标。桃桃等程序响应时会抱着橘猫打盹，棠棠怀里则睡着一只小鹤。

下图从上到下依次是桃桃、棠棠水彩版、棠棠糖果版，尺寸均为 64 px。

![三套光标在浅色和深色背景下的对比](compare.png)

| 主题 | 配置名 | 造型 / 光标名称 | 下载 |
| --- | --- | --- | --- |
| 桃桃与橘子 | `MomoNeko` | 21 / 73 | [MomoNeko.tar.gz](MomoNeko.tar.gz?raw=true) |
| 棠棠与小鹤 · 水彩版 | `TangHe` | 28 / 123 | [TangHe.tar.gz](TangHe.tar.gz?raw=true) |
| 棠棠与小鹤 · 糖果版 | `TangHePop` | 28 / 123 | [TangHePop.tar.gz](TangHePop.tar.gz?raw=true) |

三套都有两组等待动画，支持 24、30、32、36、40、48、60、64、96 px。推荐 64 px。

## 安装

在下载目录运行下面的命令。这里以糖果版为例，换成表格里的其他文件名即可安装对应主题。三套可以并排安装。

```sh
mkdir -p ~/.local/share/icons
tar -xzf TangHePop.tar.gz -C ~/.local/share/icons
```

在桌面设置里选择主题。用 niri 的话，修改现有的 `cursor` 配置块。

```kdl
cursor {
    xcursor-theme "TangHePop"
    xcursor-size 64
}
```

如果 X11 应用仍显示旧光标，检查 `XCURSOR_THEME` 和 `XCURSOR_SIZE` 是否与新设置一致，再重新打开应用。

## 预览

### 桃桃与橘子

![桃桃与橘子](momo.png)

### 棠棠与小鹤 · 水彩版

![水彩版](tanghe/tanghe.png)

[表情大图](tanghe/portraits.png) · [等待动画](tanghe/waiting.webp)

### 棠棠与小鹤 · 糖果版

![糖果版](tanghe-pop/pop.png)

[表情大图](tanghe-pop/portraits.png) · [等待动画](tanghe-pop/waiting.webp)

## 自己改

角色素材由 AI 生成，分别放在各脚本旁的 `poses/` 目录。生成光标和预览需要 Python 3、Pillow、rsvg-convert 和 libXcursor。Arch Linux 可运行 `sudo pacman -S --needed python python-pillow librsvg libxcursor` 安装依赖。

在仓库根目录按需运行以下命令。

```sh
python momo.py
(cd tanghe && python tanghe.py)
(cd tanghe-pop && python pop.py)
```

生成的主题目录分别是 `MomoNeko/`、`tanghe/TangHe/` 和 `tanghe-pop/TangHePop/`。例如，重新打包糖果版可以运行：

```sh
tar --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner -czf TangHePop.tar.gz -C tanghe-pop TangHePop
```

## 可选的右键表情

普通主题由应用选择光标。想让角色在按下右键时鼓脸，需要额外修改合成器。[右键补丁](patches/niri-right-click.patch) 针对 [SHORiN 版 niri 的 20cb4ef5](https://github.com/SHORiN-KiWATA/niri/commit/20cb4ef5)，支持表格中的三套主题。轻点至少显示 200 毫秒，长按则持续到松开。

在未应用旧补丁的对应版本 niri 源码根目录运行 `git apply /path/to/niri-right-click.patch`，再按上游说明编译安装。只想用主题可以跳过这一步。

## 许可

[GPL-3.0-or-later](LICENSE)
