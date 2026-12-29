# 许可与署名

维护者 [IKUNHEIHIE](https://github.com/IKUNHEIHIE) · [OPPO A7x PBBM00 原生 Android 11 适配与刷机指南](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11)

## 原创内容

- `prepare.py`、`flash.py`、`maintainers/` 和 `tests/` 下的原创代码采用 GNU General Public License version 3 only（`GPL-3.0-only`），全文见 [LICENSE](LICENSE)。随附的生成资源中属于本项目的原创部分按相同条款提供。
- `README.md`、`START-HERE.md`、`docs/` 下原创教程、原创故障分析和原创发布说明采用[知识共享署名—相同方式共享 4.0 国际许可协议（CC BY-SA 4.0）](https://creativecommons.org/licenses/by-sa/4.0/deed.zh-hans)。转载或改编时请保留署名、原项目链接和许可链接，标注是否作过修改，并以相同或兼容的许可分享改编内容。
- 可使用以下署名格式。**《OPPO A7x PBBM00 原生 Android 11 适配与刷机指南》**，作者 [IKUNHEIHIE](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11)，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。改编时请补充改动说明。

## 上游与第三方内容

[v1.1.0 GApps 成品包](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/tag/v1.1.0) 基于 PHH v300.l ARM64 AB GApps。除下述共用适配外，采用 [MindTheGapps 11.0.0 ARM64](https://github.com/MindTheGapps/11.0.0-arm64/releases/tag/MindTheGapps-11.0.0-arm64-20230922_081122) 收录的 Google 签名 Play 商店，调整配套原生库、权限清单和预编译缓存。见 [GApps 适配实现](maintainers/rebuild_gapps.py)与[输入清单](docs/RESOURCES.md)。

[Google 移动服务（GMS）](https://www.android.com/gms/)和 Google 应用为专有组件，不适用此仓库的 GPL 或 CC 许可。此版本的发布不向接收者转授再分发权。再次分发含这些组件的镜像前请自行确认授权。安装本包不代表设备通过 Google 认证。

[v1.0.2 预制包](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/tag/v1.0.2) 中的 `out/pbbm00-system.img` 是本项目修改后的 PHH AOSP 11 v300.l ARM64 AB Vanilla 系统。改动包括在 Android 启动配置中兼容样机的 ODM 清单、选择 Mali EGL 驱动、启用 ADB 认证、调整 USB 默认属性、停用补丁版本重映射与移除上游超级用户和远程控制组件。修改范围与实现见 [rebuild.py](maintainers/rebuild.py)，构建输入与对应版本见[资源清单](docs/RESOURCES.md)。

成品 ZIP 的 `third-party/` 文件夹附带 Apache License 2.0 全文，并从镜像中的 `/system/etc`、`/system/system_ext/etc`、`/system/product/etc` 原样导出各自的 `NOTICE.xml.gz` 供查阅。上游清单可能列出本适配版已移除的组件。该目录另附 [PHH 的源码版本清单](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/download/v1.0.1/manifest.xml)与[对应上游补丁](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/download/v1.0.1/patches.zip)，用于定位 [AOSP 源代码](https://android.googlesource.com/) 与 [PHH 的源码和构建脚本](https://github.com/phhusson/treble_experimentations/tree/4a95e7a81499a39bc58844edfa54d94e5c5f42d9)。这些第三方材料仍遵循原许可。

[v1.0.1 发布附件](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/tag/v1.0.1) 原样备份 PHH v300.l 的 `system-roar-arm64-ab-vanilla.img.xz`、`manifest.xml` 和 `patches.zip`，保留原始文件内容及内含的版权与许可声明。这三份文件不适用本项目针对原创脚本与文档的授权。详见[上游版本、源码位置和文件校验](docs/RESOURCES.md)。

原始 GSI 来自 [phhusson / treble_experimentations v300.l](https://github.com/phhusson/treble_experimentations/releases/tag/v300.l)，基于 [Android Open Source Project](https://source.android.com/docs/setup/about/licenses)。感谢 PHH、Treble 和 Android 社区。项目使用 [e2fsprogs](https://github.com/tytso/e2fsprogs)、[Android libsparse](https://android.googlesource.com/platform/system/core/+/master/libsparse/) 和 [Google Platform-Tools](https://developer.android.com/tools/releases/platform-tools) 处理和验证镜像。

上述项目、原始 Android 组件、设备固件、第三方工具、商标和引用片段归各自权利人所有，遵循各自的许可与使用条款。仓库的 GPL 和 CC 授权仅覆盖本项目有权授权的部分。任何对外再分发生成的整份系统镜像都须另外核对其组件许可和相应源代码义务。设备适配与实测不代表 OPPO、Google 或上游开发者的官方认可。
