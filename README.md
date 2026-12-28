# MomoNeko · 桃桃与橘子

自用的 Linux XCursor 主题。桃桃平时托着脸发呆，选文字时翻书，等程序响应就抱着橘子睡一会儿。

![桃桃与橘子的光标预览](momo.png)

21 种造型，73 个光标名称，含两组等待动画。提供 24、30、32、36、40、48、60、64、96 px，推荐 64 px。

## 安装

在仓库根目录运行，或单独下载 [MomoNeko.tar.gz](MomoNeko.tar.gz) 后在下载目录运行：

```sh
mkdir -p ~/.local/share/icons
tar -xzf MomoNeko.tar.gz -C ~/.local/share/icons
```

在桌面设置里选择 MomoNeko。用 niri 的话，修改现有的 `cursor` 配置块：

```kdl
cursor {
    xcursor-theme "MomoNeko"
    xcursor-size 64
}
```

X11 应用如果仍显示旧光标，可以在启动应用前设置 `XCURSOR_THEME=MomoNeko` 和 `XCURSOR_SIZE=64`，再重新打开应用。

## 自己改

素材在 `poses/`，角色图由 AI 生成。需要 Python 3、Pillow、rsvg-convert 和 libXcursor。Arch Linux 上可以这样重新生成主题和预览：

```sh
sudo pacman -S --needed python python-pillow librsvg libxcursor
python momo.py
tar --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner -czf MomoNeko.tar.gz MomoNeko
```

## 可选的右键表情

普通主题由应用选择光标。想让桃桃在按下右键时鼓脸，需要额外修改合成器。附带的 [补丁](patches/niri-right-click.patch) 针对 [SHORiN 版 niri 的 20cb4ef5](https://github.com/SHORiN-KiWATA/niri/commit/20cb4ef5)，只在使用 MomoNeko 时启用。轻点至少显示 200 毫秒，长按则持续到松开。

在对应版本的 niri 源码根目录用 `git apply /path/to/niri-right-click.patch` 应用补丁，再按上游说明编译安装。只想用主题可以跳过这一步。

## 许可

[GPL-3.0-or-later](LICENSE)
