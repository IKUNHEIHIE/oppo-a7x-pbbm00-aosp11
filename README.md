# OPPO A7x 国行 PBBM00 · 原生 Android 11 刷机指南

在一台已解锁的 OPPO A7x 上，基于 PHH AOSP 11 v300.l 适配了厂商硬件清单和 Mali-G72 图形驱动。实机进入 Launcher3 桌面，主动重启后仍能解锁、滑动和打开设置。文件级加密保持开启。

**[下载 v1.0.1 工具包](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/download/v1.0.1/A7x-PBBM00-v1.0.1.zip)** · [完整刷机教程](docs/INSTALL.md) · [卡开机与故障排查](docs/DIAGNOSIS.md) · [资源、哈希与重建方法](docs/RESOURCES.md)

**上游失效时仍可制作系统。** [本仓库的 v1.0.1 Release](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/tag/v1.0.1) 单独保存了 [PHH v300.l 原包](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/download/v1.0.1/system-roar-arm64-ab-vanilla.img.xz)、源码版本清单和上游补丁。`python prepare.py --download` 会在上游下载或校验失败时改用备份。只用本仓库可运行 `python prepare.py --mirror`。两条路径校验相同的 SHA-256，生成的系统与 v1.0.0 一致。

计划离线使用时，请同时保存工具包、原包和 [SHA256SUMS.txt](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/download/v1.0.1/SHA256SUMS.txt)，并提前准备 Python 和 Platform-Tools。**不要直接刷入 PHH 原包或上游 patches.zip**，请按[离线步骤](docs/INSTALL.md)生成适配镜像。

> [!CAUTION]
> 仅供已有回退方案的备用机实验。安装会覆盖 `system`、清空 `userdata`，包括内部存储的相册、应用、聊天记录和本机验证器。没有备份、无法确认机型或未解锁就停在这里。保留原厂启动链，刷入本项目后不要重新锁定引导加载程序。

## 先确认是不是同一台机器

| 项目 | 唯一实测配置 |
| --- | --- |
| 手机 | OPPO A7x，国行 PBBM00，MT6771 |
| 原机版本记录 | `PBBM00_11_C.22_241125`，原厂 vendor 补丁 2020-11-05，VNDK 28 |
| Fastboot | `product=oppo6771_18011`，`unlocked=yes`，`battery-soc-ok=yes` |
| 分区大小（十六进制字节） | `system=d4000000`，`userdata=1b8abfbe00` |
| 系统 | PHH AOSP 11 v300.l，ARM64 AB Vanilla，`RQ1A.210105.003`，补丁 2021-01-05 |

仅凭“A7x”、SoC 或相近商品名无法判断适用性。特别是不同容量的机型，勿复用这份空白数据镜像。这里的 `AB` 是上游 GSI 文件名的一部分，实机写入的分区名是 `system`。

## 哪些已经验证过

| 版本 | 结果 |
| --- | --- |
| 本机诊断版 | 一台真机完成首次开机和一次正常重启，检测到 Mali-G72 MP3、SELinux Enforcing、文件加密和用户解锁。调试连接有过间歇断开。 |
| v1.0.1 社区公开版 | 从原包重新制作，保留关键适配，去掉专用 ADB 公钥、早期调试服务和强制 USB 配置。两次独立重建结果一致，已做文件系统、补丁还原和模拟刷写检查。**尚未在真机重新刷入公开版。** |

**未覆盖的功能**包括通话、蜂窝数据、相机、Wi-Fi、蓝牙、指纹、GPS、充电、休眠和长期稳定性。人脸数据目录曾出现权限错误。此系统使用旧版 userdebug/test-keys，安全补丁较早，请避免用于支付、重要账户或保存敏感资料。

## 怎么用

1. 先看[安装前检查与回退准备](docs/INSTALL.md)，确认已解锁、有备份、能回 Fastboot。
2. 下载上方 ZIP 并解压。它带有补丁、空白数据镜像、脚本和文档。Windows 电脑装好 64 位 Python 3.11 或更新版本后，在工具包根目录运行 `python prepare.py --download`。这步只在电脑上工作。可改用[离线原包](docs/RESOURCES.md)。
3. 按[完整教程](docs/INSTALL.md)用官方 Platform-Tools 做只读检查，核对全部结果后再决定是否清空安装。不要单独刷入 PHH 原包、补丁文件或空白镜像。

## 三个少走弯路的结论

- 看到 Orange State 先记录后续画面。它表示引导加载程序处于解锁状态。实机在这个画面之后仍能正常进入桌面。
- Android 9 和 10 曾出现 `vold: begin failed, code -33`。在这台手机上，换用 v300.l 并处理硬件清单后能创建和复用密钥。**补丁日期是否为唯一原因仍未证实**。
- 如果已经看到 Zygote 启动，却在 `libGLES_MEOW.so` 的 `getTLS_init()` 崩溃，继续清数据帮不上定位。实机用 `ro.hardware.egl=mali` 选用原厂 Mali 驱动后才进桌面。详见[故障链与脱敏记录](docs/DIAGNOSIS.md)。

## 共享与反馈

欢迎在 [Issues](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/issues) 补充验证结果。请写明机型、原厂底包、分区大小和失败阶段，删除序列号、IMEI、MAC、账号和密钥。感谢 [phhusson 与 Treble 社区](https://github.com/phhusson/treble_experimentations/releases/tag/v300.l)、[AOSP](https://source.android.com/) 和 e2fsprogs 维护者。本项目由社区独立整理，与 OPPO 无官方隶属关系。

原创脚本采用 [GPL-3.0-only](LICENSE)，原创教程采用 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.zh-hans)。第三方内容另见[许可与署名](NOTICE.md)。
