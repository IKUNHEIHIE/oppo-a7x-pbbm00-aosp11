# OPPO A7x 国行 PBBM00 · 原生 Android 11 刷机指南

在一台已解锁的 OPPO A7x 上，基于 PHH AOSP 11 v300.l 适配了厂商硬件清单和 Mali-G72 图形驱动。实机进入 Launcher3 桌面，主动重启后仍能解锁、滑动和打开设置。文件级加密保持开启。

**[完整刷机教程](docs/INSTALL.md)** · [卡开机与故障排查](docs/DIAGNOSIS.md) · [资源与重建方法](docs/RESOURCES.md) · [所有发布版本](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases)

## 选择一个 Android 11 成品包

| 版本 | 适合谁 | 电脑下载 | 校验 |
| --- | --- | --- | --- |
| **GApps v1.1.0** | 需要 Google Play 服务、Google 服务框架和 Play 商店 | [下载 GApps ZIP](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/download/v1.1.0/A7x-PBBM00-Android11-GApps-v1.1.0.zip) | [SHA-256](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/download/v1.1.0/SHA256SUMS.txt) |
| **Vanilla v1.0.2** | 希望使用不带 Google 服务的原版 | [下载 Vanilla ZIP](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/download/v1.0.2/A7x-PBBM00-Android11-v1.0.2.zip) | [SHA-256](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/download/v1.0.2/SHA256SUMS.txt) |

两份 ZIP 均含适配好的系统镜像、空白数据镜像、刷写工具与中文教程。任选一份，在电脑上完整解压到独立目录。**两个包内部的镜像同名，切勿覆盖解压或混用脚本。** 无需编译、下载原包或另刷 Google 服务。GitHub 自动生成的 Source code 不含成品镜像。

两个版本基于同一代系统。正在用 Vanilla 且不需要 Google 服务，可以继续使用。切换版本请先备份，再按[清空安装流程](docs/INSTALL.md)操作。原来的 [Vanilla 制作工具及上游备份](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/tag/v1.0.1)仍可下载。

> [!CAUTION]
> ZIP 只供电脑解压，不能在 Recovery 里安装。仅供已有回退方案的备用机实验。安装会覆盖 `system`、清空 `userdata`，包括内部存储的相册、应用、聊天记录和本机验证器。没有备份、无法确认机型或未解锁就停在这里。保留原厂启动链，刷入本项目后不要重新锁定引导加载程序。

## 先确认是不是同一台机器

| 项目 | 唯一实测配置 |
| --- | --- |
| 手机 | OPPO A7x，国行 PBBM00，MT6771 |
| 原机版本记录 | `PBBM00_11_C.22_241125`，原厂 vendor 补丁 2020-11-05，VNDK 28 |
| Fastboot | `product=oppo6771_18011`，`unlocked=yes`，`battery-soc-ok=yes` |
| 分区大小（十六进制字节） | `system=d4000000`，`userdata=1b8abfbe00` |
| 系统 | PHH AOSP 11 v300.l，ARM64 AB，GApps 或 Vanilla，`RQ1A.210105.003`，补丁 2021-01-05 |

仅凭“A7x”、SoC 或相近商品名无法判断适用性。特别是不同容量的机型，勿复用这份空白数据镜像。这里的 `AB` 是上游 GSI 文件名的一部分，实机写入的分区名是 `system`。

## 哪些已经验证过

| 版本 | 结果 |
| --- | --- |
| GApps v1.1.0 | **发布镜像与实机刷入文件逐字节相同。** 完成 Google 首次设置、进入 Launcher3，正常重启后再次进入桌面。重启前后均能打开 Play 商店到未登录页。Mali-G72 MP3、文件加密和 SELinux Enforcing 正常。未测试 Google 账号登录、应用下载、Play 保护机制认证或 Play Integrity。 |
| Vanilla 本机诊断版 | 一台真机完成首次开机和一次正常重启，检测到 Mali-G72 MP3、SELinux Enforcing、文件加密和用户解锁。调试连接有过间歇断开。 |
| Vanilla v1.0.0 至 v1.0.2 公开版 | 从原包重新制作，去掉专用 ADB 公钥、早期调试服务和强制 USB 配置。两次独立重建结果一致，已做文件系统、补丁还原和模拟刷写检查。**尚未在真机重新刷入此公开版。** |

**未覆盖的功能**包括通话、蜂窝数据、相机、Wi-Fi、蓝牙、指纹、GPS、充电、休眠和长期稳定性。人脸数据目录曾出现权限错误。此系统使用旧版 userdebug/test-keys，安全补丁较早，请避免用于支付、重要账户或保存敏感资料。

## 怎么用

1. 先看[安装前检查与回退准备](docs/INSTALL.md)，确认已解锁、有备份、能回 Fastboot。
2. 下载预制镜像包，核对校验值并完整解压。Windows 电脑装好 64 位 Python 3.11 或更新版本后，在解压目录运行 `python prepare.py --verify`。这个命令只校验现成文件，不制作系统，不连接手机。
3. 按[完整教程](docs/INSTALL.md)用官方 Platform-Tools 做只读检查，核对全部结果后再决定是否清空安装。不要单独刷入 PHH 原包、补丁文件或空白镜像。

## 三个少走弯路的结论

- 看到 Orange State 先记录后续画面。它表示引导加载程序处于解锁状态。实机在这个画面之后仍能正常进入桌面。
- Android 9 和 10 曾出现 `vold: begin failed, code -33`。在这台手机上，换用 v300.l 并处理硬件清单后能创建和复用密钥。**补丁日期是否为唯一原因仍未证实**。
- 如果已经看到 Zygote 启动，却在 `libGLES_MEOW.so` 的 `getTLS_init()` 崩溃，继续清数据帮不上定位。实机用 `ro.hardware.egl=mali` 选用原厂 Mali 驱动后才进桌面。详见[故障链与脱敏记录](docs/DIAGNOSIS.md)。

## 共享与反馈

欢迎在 [Issues](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/issues) 补充验证结果。请写明机型、原厂底包、分区大小和失败阶段，删除序列号、IMEI、MAC、账号和密钥。感谢 [phhusson 与 Treble 社区](https://github.com/phhusson/treble_experimentations/releases/tag/v300.l)、[AOSP](https://source.android.com/) 和 e2fsprogs 维护者。本项目由社区独立整理，与 OPPO 无官方隶属关系。

原创脚本采用 [GPL-3.0-only](LICENSE)，原创教程采用 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.zh-hans)。第三方内容另见[许可与署名](NOTICE.md)。
