# 许可与署名

维护者 [IKUNHEIHIE](https://github.com/IKUNHEIHIE) · [OPPO A7x PBBM00 原生 Android 11 适配与刷机指南](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11)

## 原创内容

- `prepare.py`、`flash.py`、`maintainers/` 和 `tests/` 下的原创代码采用 GNU General Public License version 3 only（`GPL-3.0-only`），全文见 [LICENSE](LICENSE)。随附的生成资源中属于本项目的原创部分按相同条款提供。
- `README.md`、`docs/` 下原创教程、原创故障分析和原创发布说明采用[知识共享署名—相同方式共享 4.0 国际许可协议（CC BY-SA 4.0）](https://creativecommons.org/licenses/by-sa/4.0/deed.zh-hans)。转载或改编时请保留署名、原项目链接和许可链接，标注是否作过修改，并以相同或兼容的许可分享改编内容。
- 可使用以下署名格式。**《OPPO A7x PBBM00 原生 Android 11 适配与刷机指南》**，作者 [IKUNHEIHIE](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11)，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。改编时请补充改动说明。

## 上游与第三方内容

[v1.0.1 发布附件](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/tag/v1.0.1) 原样备份 PHH v300.l 的 `system-roar-arm64-ab-vanilla.img.xz`、`manifest.xml` 和 `patches.zip`，保留原始文件内容及内含的版权与许可声明。这三份文件不适用本项目针对原创脚本与文档的授权。详见[上游版本、源码位置和文件校验](docs/RESOURCES.md)。

原始 GSI 来自 [phhusson / treble_experimentations v300.l](https://github.com/phhusson/treble_experimentations/releases/tag/v300.l)，基于 [Android Open Source Project](https://source.android.com/docs/setup/about/licenses)。感谢 PHH、Treble 和 Android 社区。项目使用 [e2fsprogs](https://github.com/tytso/e2fsprogs)、[Android libsparse](https://android.googlesource.com/platform/system/core/+/master/libsparse/) 和 [Google Platform-Tools](https://developer.android.com/tools/releases/platform-tools) 处理和验证镜像。

上述项目、原始 Android 组件、设备固件、第三方工具、商标和引用片段归各自权利人所有，遵循各自的许可与使用条款。仓库的 GPL 和 CC 授权仅覆盖本项目有权授权的部分。任何对外再分发生成的整份系统镜像都须另外核对其组件许可和相应源代码义务。设备适配与实测不代表 OPPO、Google 或上游开发者的官方认可。
