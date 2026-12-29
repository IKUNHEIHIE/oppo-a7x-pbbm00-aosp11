# 资源清单与离线复现

[返回首页](../README.md) · [刷机流程](INSTALL.md) · [故障分析](DIAGNOSIS.md)

## v1.0.2 成品镜像包

在 [预制版发布页](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/tag/v1.0.2) 选 [A7x-PBBM00-Android11-v1.0.2.zip](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/download/v1.0.2/A7x-PBBM00-Android11-v1.0.2.zip) 和本版 [SHA256SUMS.txt](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/download/v1.0.2/SHA256SUMS.txt)。先核对 ZIP，再解压。压缩包里已有两份镜像，保留其位置，执行 `python prepare.py --verify` 后按[安装教程](INSTALL.md)核对设备。无需下面的 PHH 原包、源码清单或上游补丁。

| 路径 | 文件大小（字节） | 用途 |
| --- | ---: | --- |
| `out/pbbm00-system.img` | 2,282,325,564 | 已适配的 Android 11 公开版 system，Fastboot 使用的 sparse 文件 |
| `assets/userdata-blank.img` | 541,292 | 仅在清空安装时用于样机对应容量的 userdata 分区 |

两份文件的 SHA-256 与下方 v1.0.1 表中对应项完全相同。v1.0.2 只改变交付方式与文档，不改变系统、刷写逻辑或数据分区布局。已有可用系统无需重复安装。**Source code 自动生成的 ZIP 不含成品镜像。**

## v1.0.1 的输入与输出

本版将 PHH v300.l 的三个上游文件原样存入 [GitHub Releases](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/tag/v1.0.1)。工具包、原包及两份参考资料的发布校验值见 [SHA256SUMS.txt](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/download/v1.0.1/SHA256SUMS.txt)。**从预编译 GSI 复现只需工具包和原包**。`manifest.xml` 与 `patches.zip` 供源码审阅，不能直接交给 fastboot 或 Recovery。

| 资源 | 大小（字节） | 获取方式 |
| --- | ---: | --- |
| PHH `system-roar-arm64-ab-vanilla.img.xz` | 487,760,608 | [本仓库备份](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/download/v1.0.1/system-roar-arm64-ab-vanilla.img.xz) · [上游直链](https://github.com/phhusson/treble_experimentations/releases/download/v300.l/system-roar-arm64-ab-vanilla.img.xz) |
| `manifest.xml` | 184,819 | [源码版本清单](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/download/v1.0.1/manifest.xml) · [上游](https://github.com/phhusson/treble_experimentations/releases/download/v300.l/manifest.xml) |
| `patches.zip` | 142,143 | [PHH 源码补丁](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/download/v1.0.1/patches.zip) · [上游](https://github.com/phhusson/treble_experimentations/releases/download/v300.l/patches.zip) |
| 解压后的 PHH 稀疏系统镜像 | 1,569,591,708 | `prepare.py` 临时解压生成 |
| `assets/pbbm00.delta.xz` | 92,652 | 随 [v1.0.1 工具包](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/tag/v1.0.1) 提供，须与指定原包一起使用 |
| `assets/userdata-blank.img` | 541,292 | 本次真机初始化使用的电脑生成空白 ext4 稀疏镜像。仅适用与样机大小一致的 userdata |
| `out/pbbm00-system.img` | 2,282,325,564 | `prepare.py` 在本地还原的公开版 system。展开后 2,560 MiB |
| Android SDK Platform-Tools | 随版本变化 | [Google 下载页](https://developer.android.com/tools/releases/platform-tools) · [ADB 文档](https://developer.android.com/tools/adb) |
| Python 3.11+ | 64 位 | [Python 官网](https://www.python.org/downloads/)，仅使用标准库 |

SHA-256 的输入是表中对应的文件本身，按以下文件名识别。原包校验值来自实际下载文件，未取得上游签名背书。哈希可识别损坏或版本差异，请同时核对来源。

```text
6d6b0e0202f8252ac74eadf2fc3c3bdce66ec484471b3140e2c99c69ceb197f4  system-roar-arm64-ab-vanilla.img.xz
518c68ddb502058eaa8a33da4e64c61c998cd395be337bff9efd808ef53a3a19  manifest.xml
3ba52a5c39a8155214ba0ad93ae76790abf63e05266107ecc64fa7a61041570a  patches.zip
35e444e02ff8e0b84dcb1ff1974a8ddd0bad79d69afb2cd47543d7e7028581d4  system-roar-arm64-ab-vanilla.img
6679d789a6cfa36921475909785576e733c201fa3fdef870c2089c1dc299e53f  assets/pbbm00.delta.xz
5bdb124a5d05edbeaf6a70daf9198cbbb7a7468ccbd392eee1e87bb92677f0b5  assets/userdata-blank.img
814a89d19d40e7c28dcc1359aed5ec405a1add66ec87fc28694ac63d1cd72412  out/pbbm00-system.img
```

## 备份来源与适用范围

源自 [phhusson/treble_experimentations 的 v300.l 发布页](https://github.com/phhusson/treble_experimentations/releases/tag/v300.l)，发布于 2021-01-06。上游标签指向 [4a95e7a8](https://github.com/phhusson/treble_experimentations/tree/4a95e7a81499a39bc58844edfa54d94e5c5f42d9)，对应的 [构建脚本](https://github.com/phhusson/treble_experimentations/blob/4a95e7a81499a39bc58844edfa54d94e5c5f42d9/build.sh) 选择了 AOSP `android-11.0.0_r27`。备份的清单记录了 796 个源码项目及其版本。源码项目仍在原托管位置，备份不含整个 Android 源码树。

如需长期存档，保存本页列出的三份上游文件、工具包 ZIP 和校验文件。只有 PHH 的 ARM64 AB Vanilla 这份压缩包能通过脚本校验。不要使用名字相近的 VNDKLite 或 GApps 版本。断网时用[本地原包流程](INSTALL.md)即可复现 v1.0.0 与 v1.0.1 的同一系统输出。未安装相应工具的电脑还需提前从官方渠道准备 Python 和 Platform-Tools。

## 为什么采用补丁

首次实机成功的本地调试副本含专用电脑公钥和启动早期日志服务，不适合直接分享。公开版从上游原包独立重建，没有向原诊断镜像删文件再打包。这样也避免了遗留在已释放数据块中的授权信息。

- [公开制作脚本](../maintainers/rebuild.py)在三处属性文件启用 `ro.adb.secure=1`，将上游默认 USB 配置改为 `none`，不植入 ADB 公钥，不额外启动早期 adbd。userdebug 系统可能自行调整 USB 模式，请在手机上实际检查。
- 移除 PHH 的 su、超级用户管理应用、远程控制脚本及对应启动项，保留原始补丁日期。保留针对本机的 ODM 清单处理和 Mali 驱动选择。没有将系统变为正式签名的量产版。
- [补丁生成器](../maintainers/make_delta.py)在 PHH 稀疏镜像中寻找可复用块与上游文本，生成 XZ 压缩的复制和插入指令。[用户端工具](../prepare.py)仅从已校验的映射文件复制指定字节，拒绝越界或长度错误，最后检查成品 SHA-256。补丁不作为程序执行。
- 空白数据镜像的 ext4 根目录只有 `lost+found` 和零字节 `convert_fbe`。稀疏头为 28,879,867 个 4 KiB 块，取样机分区容量整除块大小。**不能将这个文件当作个人备份，也不能用在另一种容量上。**

## 维护者复现（可选，无需连接手机）

普通用户只用 [安装教程](INSTALL.md)。以下步骤用于审核补丁生成过程，需在 Ubuntu 24.04 或相同的 WSL 发行版执行。参考环境为 Python 3.12、e2fsprogs 1.47.0、android-sdk-libsparse-utils 34.0.4。临时目录和工作目录合计建议预留至少 12 GiB。工具检查输入哈希，仅操作本地文件，不需要挂载设备。

在仓库根目录放好上述原版 `.img.xz`。先确认哈希，安装依赖后使用普通用户运行脚本。请使用空的 `out/review` 目录。

```bash
sudo apt-get install python3 e2fsprogs android-sdk-libsparse-utils xz-utils
sha256sum system-roar-arm64-ab-vanilla.img.xz
mkdir -p out/review
xz -dkc system-roar-arm64-ab-vanilla.img.xz > out/review/upstream.img
python3 maintainers/rebuild.py out/review/upstream.img out/review/public.img
python3 maintainers/make_delta.py out/review/upstream.img out/review/public.img out/review/patch.xz
sha256sum out/review/public.img out/review/patch.xz
python3 prepare.py --source system-roar-arm64-ab-vanilla.img.xz
cmp out/review/public.img out/pbbm00-system.img
python3 -m unittest discover -s tests -v
```

脚本先核对原始 ext4 几何，扩容并解除共享块，保留所改文件的权限与 SELinux 标签。对固定几何的超级块时间字段作规范化处理，以便比较两次构建。通过 `e2fsck -fn` 检查后转回 Android sparse，再还原并比对字节。脚本只适配指定输入，不可套用其他镜像。

本次相同工具链中两次独立重建的 system 字节一致，Windows 上的自动下载和还原也得到同一 SHA-256。不同版本的文件系统或压缩工具可能影响输出。若校验不符，请核对工具链与输入，勿改写哈希来绕过检查。

模拟测试不会调用真实 fastboot。它们覆盖设备选择、五项属性、校验失败、交互取消、写入失败后停止、允许写入的分区和补丁边界。测试通过只代表工具行为符合预期。

## 进一步阅读

[AOSP 关于 GSI 与旧版 Keymaster 的说明](https://source.android.com/docs/core/tests/vts/gsi) · [AOSP VINTF 对象](https://source.android.com/docs/core/architecture/vintf/objects) · [e2fsprogs](https://github.com/tytso/e2fsprogs) · [Android sparse 文件格式](https://android.googlesource.com/platform/system/core/+/master/libsparse/sparse_format.h)

大体积上游原包单独存放于 Release 附件中，不包含在代码或工具包 ZIP 内。没有上传原厂 OPPO 分区、个人数据、诊断日志或预授权调试镜像。第三方资源保留各自的原始许可，详见[许可与署名](../NOTICE.md)。
