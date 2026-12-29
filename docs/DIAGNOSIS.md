# 从循环重启到桌面：这台 A7x 遇到了什么

[安装教程](INSTALL.md) · [版本与构建](RESOURCES.md)

## 先按现象找入口

| 现象 | 先看什么 | 下一步 |
| --- | --- | --- |
| 背光黑屏，电脑看不到设备 | `fastboot devices` 是否只显示一台设备 | 无传输时重接线、换直连端口，检查 Windows 设备管理器。问号、空白或型号不符都停止。背光亮不代表一定在 Fastboot |
| 手机显示 Orange State | 是否随后出现动画、桌面、重复标志或 Recovery | [AOSP 启动流程](https://source.android.com/docs/security/features/verifiedboot/boot-flow)将橙色警告与解锁状态关联。记录后续现象，不用上锁消除提示 |
| `Sending` 或 `Writing` 报错 | 最后成功的是哪一个分区、哪一步 | 保持当前模式。确认命令已经结束后再排查线材、驱动和校验值。写入未完整成功时切勿直接重启 |
| 已完成 system，userdata 处理失败 | 是否已经出现 `Erasing 'userdata' OKAY` | 若擦除已成功，应当按资料已丢失处理。能稳定回 Fastboot、有备份并接受清空时，排除问题后可重新从只读检查开始完整安装。切勿改刷其他机型的 data |
| 每隔几十秒响一次 USB 连接声 | 能否看见重复的 OPPO 标志 | USB 接口切换也会断连。单凭提示音无法判断重启。已授权时对比 `adb shell cat /proc/uptime` 前后读数 |
| 两轮标志后进 ColorOS 恢复模式 | 是系统启动失败，还是按键一直按住 | 不按音量键正常重启一次。再次复现就停止反复重启。记录菜单及错误，按教程回 Fastboot 核对镜像和底包 |
| Android 已出现桌面，ADB 无设备 | 是否开启调试、授权、安装对应驱动 | 先用屏幕验证。公开版不含诊断专用的早期 ADB。没有调试接口不能证明开机失败 |
| 找不到 Play 商店 | 核对下载的 ZIP 及系统哈希 | Vanilla 默认不带 Google 服务。需要切换时按安装教程备份并清空安装 GApps，不要混刷两版文件 |
| 商店能打开，但无法登录、下载或显示设备未认证 | 区分网络状态、账号提示和认证提示 | 核实日期、时间、网络和具体错误。查看 [Google 认证说明](https://support.google.com/googleplay/answer/7165974?hl=zh-Hans)。本机未验证在线功能，不要为此回锁或反复清空数据 |
| 人脸解锁不可用 | `facedata` 路径权限错误 | 样机确实出现过。不要为尝试修它而关闭 SELinux 或开放整个数据目录权限 |

## 实测过程与证据边界

以下来自同一台已解锁 PBBM00 的多轮启动，摘录去掉了时间戳、序列号和无关信息。版本先后并不代表兼容性排名。

### 1. Android 9 和 10 的密钥错误

Android 9 v123 在整盘加密和文件级加密两种情况下，都尝试使用刚创建的密钥并失败。一次启动依次出现以下关键行。

```text
vold: begin failed, code -33
vold: Error starting keymaster signature transaction: -33
Cryptfs: Cannot create encrypted master key
Cryptfs: Error enabling encryption after framework is shutdown, no data changed, restarting system
```

[Keymaster 3.0 错误码](https://android.googlesource.com/platform/hardware/interfaces/+/master/keymaster/3.0/types.hal)中 `-33` 为 `INVALID_KEY_BLOB`。这里的失败发生在 vold 使用密钥时，尚未进入桌面。没有足够证据断定存储芯片或安全硬件损坏。

Android 10 v222 首先遇到另一个问题。厂商 `/odm/etc/vintf/manifest.xml` 读取被拒绝，服务注册后仍无法找到接口声明。样机的只读 ODM 挂载点缺少预期安全标签。适配在 `on early-init` 阶段执行 `umount /odm`，露出这份 GSI 已有的 `/odm/etc -> /vendor/odm/etc` 链接。[VINTF 清单](https://source.android.com/docs/core/architecture/vintf/objects)可读后，Keymaster 已能工作到下一步，但 `begin` 仍返回 `-33`。这也说明清单问题和密钥问题需要分开判断。没有刷写 ODM 分区。

Android 11 v313 的早期尝试曾停在启动标志，没有取得足够日志，不能把它归到相同错误。最后选用 v300.l，镜像实际补丁为 2021-01-05，和样机启动镜像记录的月份相同。新系统保留真实补丁值，去掉 PHH 的 `fixSPL` 调用。选择这版后创建密钥成功，后续重启再次使用成功。

```text
TEE_Begin exiting with 0
TEE_Finish exiting with 0
vold: Wrote system DE key reference to:/data/unencrypted/ref
```

同时改变了系统版本、补丁和存储服务。日期相符是选包线索，无法据此证明它单独消除了 `-33`。无需停用加密、修改安全硬件或伪造补丁日期。

### 2. 加密成功仍然回到恢复模式

已有数据分区上，诊断标记推进到 `/data/misc` 附近后停止。此前尝试过多版 GSI，未确定究竟是哪一个目录或并发服务造成问题。经允许清空数据，写入本项目随附的空白 ext4 镜像后，首个用户初始化完成，Zygote 开始运行。

空白镜像中的 `convert_fbe` 用于这台旧机的加密初始化选择，参见 [Android 9 fs_mgr 逻辑](https://android.googlesource.com/platform/system/core/+/refs/tags/android-security-9.0.0_r70/fs_mgr/fs_mgr.cpp#740)。镜像没有用户密钥，实际加密状态仍以启动后属性为准。反复擦除无法修复接下来遇到的图形驱动问题。

### 3. Zygote 已启动，SurfaceFlinger 却崩溃

从崩溃栈首帧找到了图形驱动入口。

```text
#00 /vendor/lib64/egl/libGLES_MEOW.so (getTLS_init()+32)
#01 /vendor/lib64/egl/libGLES_MEOW.so (load_file()+40)
```

厂商分区已有 `libGLES_mali.so`。在 GSI 的 `/system/build.prop` 中设置 `ro.hardware.egl=mali` 后，系统直接使用这套驱动，桌面出现。适配没有复制、替换手机的专有 GPU 库。

### 4. 如何判断真正启动成功

诊断版首次启动时检查到以下状态。之后主动重启一次，约 37 秒时再次读到 `sys.boot_completed=1`、图形服务运行、开机动画停止。机主确认能解锁、滑动和打开设置。这个耗时仅作样本记录。

```text
sys.boot_completed=1
ro.hardware.egl=mali
GLES: ARM, Mali-G72 MP3, OpenGL ES 3.2
ro.crypto.state=encrypted
ro.crypto.type=file
ro.adb.secure=1
SELinux=Enforcing
user 0=RUNNING_UNLOCKED
foreground=com.android.launcher3
```

一次重启后 USB 调试曾间歇断开，手机仍可操作。没有做多日稳定性和全硬件验收。安装教程把上述经过简化为一次清空安装，未在真机上重走简化后的整套流程。

### 5. GApps v1.1.0 如何验证

PHH GApps 原包里的 Play 商店 22.4.25 声明了 v2/v3 签名，Android SDK 的 `apksigner` 按 Android 11 校验时却未找到对应签名块。改用 [MindTheGapps 的 Android 11 ARM64 版本](https://github.com/MindTheGapps/11.0.0-arm64/releases/tag/MindTheGapps-11.0.0-arm64-20230922_081122) 中通过 v3 校验的 Play 商店 20.4.33，证书与原商店的 v1 签名证书一致。没有自行重签或关闭系统验签。

同一台 PBBM00 清空安装后完成 Google 设置向导，进入 Launcher3，正常重启后再次进入桌面。重启前后打开 Play 商店均进入未登录页，重新读取的四个 APK 摘要与构建时一致。两次启动都读到了文件加密、Mali-G72 MP3 和 SELinux Enforcing。

| 组件 | 系统包名 | 实测版本 |
| --- | --- | --- |
| Google Play 服务 | `com.google.android.gms` | 20.39.15 |
| Google 服务框架 | `com.google.android.gsf` | 11-6684105 |
| Play 商店 | `com.android.vending` | 20.4.33 |
| Google 设置向导 | `com.google.android.setupwizard` | 230.336637521 |

实机验证覆盖了发布镜像与空白数据镜像。公开刷写工具的设备检查、确认和失败分支另用模拟设备验证。账号登录、在线下载、Play 保护机制认证、Play Integrity 和长期稳定性尚未验证。

## 有日志时怎样反馈

仅在手机已同意这台电脑的 USB 调试时，可沿用[安装教程](INSTALL.md)的 `$adb`、`$id` 变量，在本地筛选近期错误。

```powershell
& $adb -s $id logcat -b all -d -t 1500 | Select-String 'begin failed|Keymaster|vold|Cryptfs|SurfaceFlinger|libGLES|Fatal signal|facedata'
```

如果开机早期无法授权，记录重启周期、是否能进 Recovery、最后一次成功的写入步骤即可。请勿通过关闭认证来收集日志。提交 Issue 前逐行人工检查，只发必要片段。不要公开完整 `logcat`、`getprop`、崩溃转储、账户、序列号、IMEI、MAC、无线网络名称、ADB 密钥或手机分区备份。
