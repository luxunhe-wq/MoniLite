# MoniLite · Linux 服务器监控与 Docker 容器监控面板

[![Tests](https://github.com/luxunhe-wq/MoniLite/actions/workflows/ci.yml/badge.svg)](https://github.com/luxunhe-wq/MoniLite/actions/workflows/ci.yml)
[![Docker Compose](https://img.shields.io/badge/deploy-Docker%20Compose-2496ED?logo=docker&logoColor=white)](#快速安装)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](#python-直接启动)

**MoniLite 是一个轻量的 Linux 单机监控面板。** 在电脑或手机上查看 CPU、内存、磁盘、网络和 Docker 容器，从资源卡片进入进程排行、目录分析或网卡详情。管理员可以设置阈值，关闭网页后仍能收到告警。

**A lightweight, self-hosted Linux dashboard** for live resource charts, Docker containers, listening ports and disk usage. Configure threshold alerts via WeCom, ServerChan or an HTTPS webhook. The responsive web UI supports light and dark themes.

支持 Docker Compose 或 Python 直接部署。Python 依赖只有 psutil，前端无需构建或外部 CDN。趋势数据在内存中保留 1 小时，暂不支持多机汇总或长期存储。

[快速安装](#快速安装) · [功能](#功能) · [告警通知与微信接入](#告警通知与微信接入) · [升级说明](docs/upgrading.md)

## 页面预览

概览页集中展示资源用量、主机状态和容器列表。点击趋势图上方的 **5 分钟、15 分钟、1 小时** 可切换时间范围，右上角可切换明暗主题。

![MoniLite Linux 服务器监控面板：CPU、内存、磁盘、网络与 Docker 实时概览](docs/screenshots/overview-light.png)

<details>
<summary>深色主题 · 服务器概览</summary>

![MoniLite 深色服务器监控仪表盘](docs/screenshots/overview-dark.png)

</details>

<details>
<summary>登录与账号申请</summary>

首次访问时创建管理员账号。已有管理员后，成员可以从登录页申请加入，审核通过后即可登录。

![MoniLite 桌面登录页：账号、密码和申请加入入口](docs/screenshots/login.png)

</details>

<details>
<summary>Docker 容器与端口管理</summary>

按状态筛选容器，查看 CPU、内存、网络 I/O 和进程数。端口页可按协议或绑定范围筛选，查看对应的服务、进程和容器。

![Docker 容器监控：运行状态和资源用量](docs/screenshots/docker.png)

![端口管理：TCP、UDP、绑定地址和关联服务](docs/screenshots/ports.png)

</details>

<details>
<summary>磁盘占用分析与内存排查</summary>

按目录定位磁盘占用，查看大文件；内存详情提供用量趋势、Swap 与进程排行。

![磁盘分析：读写趋势、文件系统、目录排行和占用比例](docs/screenshots/disk-analysis.png)

![Linux 内存监控：内存趋势、Swap 与进程占用排行](docs/screenshots/memory.png)

</details>

<details>
<summary>告警通知 · 阈值与推送渠道</summary>

管理员可以分别设置 CPU、内存和磁盘阈值，指定持续时间和重复通知间隔，并查看最近的发送结果。[配置企业微信、Server酱或 Webhook](#告警通知与微信接入)

![告警通知：推送渠道、阈值、持续时间和发送记录](docs/screenshots/alerts.png)

</details>

### 手机登录与监控

<p align="center">
  <img src="docs/screenshots/login-mobile.png" width="42%" alt="MoniLite 手机登录页">
  <img src="docs/screenshots/overview-mobile.png" width="42%" alt="手机概览：资源卡片和最近 5 分钟的 CPU 与内存趋势">
</p>

以上图片由 Chromium 截取自项目实际界面。为保护服务器隐私，[截图脚本](tests/capture_screenshots.py)使用临时账号和示例监控数据，目录分析只扫描临时文件。正常部署时显示本机采集的数据。

## 部署方式

| 方式 | 使用者需要什么 | 启动方式 |
| --- | --- | --- |
| 拉取源码并构建 | Git、Docker Engine、Docker Compose | `docker compose up -d --build` |
| 拉取已发布镜像 | Docker Engine、Docker Compose、`compose.yaml` | 配置 `MONILITE_IMAGE` 后使用 `--no-build --pull always` |
| Python 直接运行 | Python 3.9+、psutil；Docker 监控还需 Docker CLI | `python3 server.py --host 127.0.0.1` |

**现在即可使用源码构建部署。** GHCR 镜像需先完成发布并设为公开，镜像拉取步骤见 [GitHub Actions 发布镜像](#github-actions-发布镜像)。默认网页端口为 **8080**。

## 快速安装

在装有 Docker Engine 和 Docker Compose 插件的 Linux 服务器上执行：

```bash
git clone https://github.com/luxunhe-wq/MoniLite.git MoniLite
cd MoniLite
echo 'MONILITE_HOST=127.0.0.1' >> .env
docker compose up -d --build
```

启动后在本机打开 **`http://127.0.0.1:8080`**，首次访问时创建管理员账号。没有默认账号或密码。上述命令将监听地址保存在新仓库的 `.env` 中；已有安装请编辑原文件，保留其他配置。需要从手机或其他设备访问时，可通过 Tailscale Serve 将本机服务共享到自己的 Tailscale 私网。

8080 被占用时，将启动命令改为：

```bash
MONILITE_PORT=9090 docker compose up -d --build
```

此时访问 `http://127.0.0.1:9090`。常用命令：

```bash
docker compose ps                  # 检查运行状态
docker compose logs -f --tail 100  # 查看日志
git pull --ff-only                # 拉取最新代码
docker compose up -d --build      # 更新容器，保留账号数据
docker compose down               # 停止，保留账号数据
```

| 环境 | 使用方式与验证状态 |
| --- | --- |
| Linux x86-64 / amd64 | 源码构建及 Docker 部署已验证 |
| Linux ARM64 / aarch64 | Dockerfile 支持本机构建；尚未在 ARM64 服务器实测 |
| ARM32、x86 32 位 | 暂不提供预构建镜像 |

账号存储在 Docker 数据卷中；请勿执行 `docker compose down -v`，以免删除账号。详细部署和镜像拉取方式见下文。

## 启动

### Docker Compose（推荐用于分发）

Compose 使用宿主机网络，未指定监听地址时默认绑定 `0.0.0.0`。以下示例均假定已按[快速安装](#快速安装)在 `compose.yaml` 同目录的 `.env` 中设置 `MONILITE_HOST=127.0.0.1`。在项目目录执行：

```bash
docker compose up -d --build
```

访问 `http://127.0.0.1:8080`，首次访问创建管理员账号。无需安装 Python、Node.js 或数据库，镜像包含 Python、psutil 和 Docker CLI。首次构建需要联网下载基础镜像和依赖。

如果默认端口已被占用：

```bash
MONILITE_PORT=9090 docker compose up -d --build
```

此时访问 `http://127.0.0.1:9090`。端口由 `MONILITE_PORT` 控制，无需添加 `ports` 映射。如需长期使用新端口，将 `MONILITE_PORT=9090` 另起一行写入 `.env`。

从旧版 kong 升级时，请先按[升级说明](docs/upgrading.md)停掉旧容器并指定原有数据卷，保留账号和设置。

账号数据库保存在命名数据卷 `monilite_monilite-data`，容器重启、更新及普通 `docker compose down` 均会保留。配置自动重启和健康检查：

```bash
docker compose ps
docker compose logs -f --tail 100
# 拉取最新代码后更新镜像及容器，保留账号数据
docker compose up -d --build
# 停止并移除容器，保留账号数据
docker compose down
```

不要执行 `docker compose down -v`，它会删除账号数据卷。备份前停止服务，再复制数据卷中的完整数据库目录。容器数据与原生启动的 `data/` 目录相互独立，不会自动迁移已有账号。

Compose 已设置宿主机 PID / 网络 / UTS 命名空间、只读宿主机根目录 `/host`、Docker Socket 和进程读取权限。CPU、内存、网络、监听端口、进程归属、系统名称与磁盘目录均读取宿主机，界面保留宿主机原始路径。容器根文件系统只读，仅数据库卷及临时目录可写。为读取宿主机其他用户的进程归属，使用 `SYS_PTRACE` / `DAC_READ_SEARCH`，并设置 `apparmor:unconfined`，避免 Ubuntu 等系统上的 Docker 默认 AppArmor 策略阻止读取宿主机进程。

该部署方式面向 Linux 上的 rootful Docker Engine；Docker Desktop 监控的是其 Linux 虚拟机，rootless Docker 和用户命名空间重映射不作为完整宿主机监控的支持环境。默认 Socket 路径为 `/var/run/docker.sock`。启用 SELinux 的服务器需按本机策略允许所需读取；不要对 `/` 添加 `:z` 或 `:Z` 重标记。

应用仅执行查询命令，但挂载 Docker Socket 本身提供 Docker API 权限，`read_only` 挂载不会把 API 限制为只读。部署在你信任的服务器上，首次初始化在可信网络完成。通过 HTTPS 反向代理访问时设置 `MONILITE_SECURE_COOKIE=1`；仅 HTTP 时保持默认 `0`。可用 `MONILITE_HOST=127.0.0.1` 限制为本机访问。

### 分发已构建镜像

仓库提供镜像构建文件，默认构建本地镜像 `monilite:local`。发布者可以给镜像添加自己的仓库地址并推送（下方 `YOUR_ACCOUNT` 为示例，需要替换）：

```bash
docker build -t YOUR_ACCOUNT/monilite:1.0.0 .
docker push YOUR_ACCOUNT/monilite:1.0.0
```

镜像发布后，使用者只需下载本项目的 `compose.yaml`，无需下载源码。在该文件所在目录执行：

```bash
MONILITE_IMAGE=YOUR_ACCOUNT/monilite:1.0.0 docker compose up -d --no-build --pull always
```

也可将 `MONILITE_IMAGE=YOUR_ACCOUNT/monilite:1.0.0` 写入同目录的 `.env`，以后执行相同命令即可拉取更新并重建容器。私有镜像需先 `docker login`。本项目的 GHCR 发布地址和操作见下文；镜像发布前请使用源码构建方式。

也可通过离线镜像包分发，无需镜像仓库。发布者导出镜像：

```bash
docker save monilite:local | gzip > monilite-image-linux-amd64.tar.gz
```

使用者将镜像包和 `compose.yaml` 放在同一目录，执行：

```bash
docker load -i monilite-image-linux-amd64.tar.gz
docker compose up -d --no-build --pull never
```

离线包仅支持构建时的 CPU 架构，文件名应与实际架构一致；上面的文件名适用于 Linux amd64 构建。

Dockerfile 支持通过 Buildx 构建 Linux amd64 / arm64 镜像；多架构发布示例：

```bash
docker buildx build --platform linux/amd64,linux/arm64 -t YOUR_ACCOUNT/monilite:1.0.0 --push .
```

### GitHub Actions 发布镜像

项目包含自动测试工作流，以及发布到 GitHub Container Registry（GHCR）的多架构工作流。仓库维护者可在 GitHub 的 **Actions → Publish Docker image → Run workflow** 手动构建发布，或推送 `v1.0.0` 这样的版本标签触发发布。

工作流使用 GitHub 自动提供的 `GITHUB_TOKEN`，不需要在项目中保存密码或个人令牌。发布目标为 `ghcr.io/luxunhe-wq/monilite`，包含 `linux/amd64` 和 `linux/arm64`。首次发布后，在 GitHub 的 Packages 设置中将镜像包设为公开，其他人才能免登录拉取。源码仓库公开不代表镜像包自动公开。

**完成发布并设为公开后**，用户可以只下载 Compose 文件并启动，无需本机构建：

```bash
mkdir -p MoniLite
cd MoniLite
curl -fL https://raw.githubusercontent.com/luxunhe-wq/MoniLite/main/compose.yaml -o compose.yaml
MONILITE_HOST=127.0.0.1 MONILITE_IMAGE=ghcr.io/luxunhe-wq/monilite:latest docker compose up -d --no-build --pull always
```

访问 `http://127.0.0.1:8080`。如需更改端口，可在启动命令前再加 `MONILITE_PORT=9090`。将 `MONILITE_HOST`、`MONILITE_IMAGE` 和 `MONILITE_PORT` 保存到同目录 `.env` 后，更新时执行 `docker compose up -d --no-build --pull always` 即可。镜像发布前请使用源码构建方式；ARM64 构建成功并不等同于已经在 ARM64 实机上验证全部监控功能。

### Python 直接启动

需要 Python 3.9+，支持 Linux。Docker 监控需要本机 Docker CLI 和读取 Docker 的权限。

```bash
cd MoniLite
python3 -m pip install -r requirements.txt
python3 server.py --host 127.0.0.1 --port 8080
```

访问 `http://127.0.0.1:8080`，首次访问按照引导自行设置管理员账号和密码。没有预置账户。可通过 `--host`、`--port` 或 `MONILITE_HOST`、`MONILITE_PORT` 更改监听地址。

## 账户与权限

- **首次初始化**：仅允许创建一次首位管理员，并自动登录；并发初始化也只会有一个请求成功。
- **登录与注册**：账号为 3–32 位字母、数字、下划线、点或短横线，首位不能是点或短横线；密码为 10–128 个字符。注册账号默认是待审核成员，管理员通过审核后才可登录。
- **成员**：登录后查看监控、导出报告、调整自己的浏览器偏好和修改自己的密码。
- **管理员**：在「设置 → 用户管理」审核申请、创建用户、修改权限、停用账号、重置密码、删除用户，以及开启或关闭注册。
- **会话**：登录有效期为 12 小时。退出登录、账号停用或删除、角色变化、密码重置均会撤销相应会话。修改自己的密码后当前设备保持登录，其他设备需重新登录。
- **管理员保护**：禁止删除、停用或降级当前登录管理员，并确保至少保留一名可登录管理员。

密码使用随机盐及 PBKDF2-SHA256（600,000 次）存储；数据库仅存储会话令牌的哈希。Cookie 为 HttpOnly、SameSite=Lax；修改接口验证 CSRF 与来源，登录接口限制尝试频率。监控 API 需要有效登录，用户管理接口额外验证管理员权限。

账户与设置持久化在 SQLite 中。直接启动时默认保存在项目 `data/` 目录，可用 `MONILITE_DATA_DIR` 自定义；systemd 服务保存在 `/var/lib/monilite/`。备份时停止服务后复制完整数据目录，恢复时保持目录权限。不要删除数据库，否则账户与初始化状态会丢失。数据目录已加入 `.gitignore`。

## 功能

- **概览**：四张指标卡显示 CPU、内存、磁盘和网络的当前数值与近期走势。下方提供服务器信息、容器状态和常用排查入口。
- **快速搜索**：点击顶栏搜索按钮或按 `Ctrl+K`（Mac 上为 `⌘K`），查找页面、容器、端口或服务。
- **资源详情**：概览中的 CPU、内存、磁盘、网络卡片可直接点击，进入对应详情。详情按资源分类，不再重复概览的四张指标卡。
- **CPU / 内存**：核心用量、负载、Swap 和占用较高的进程；内存排行独立按全量进程的内存用量计算。
- **磁盘分析**：管理员可按目录分析实际磁盘占用，逐级进入子目录，查看大文件排行、文件属性与修改时间，复制完整路径、筛选或导出分析快照。
- **网络**：吞吐量趋势、各网卡状态、IP、实时速率和累计收发。
- **Docker**：容器搜索、状态筛选、CPU / 内存 / 网络 / 磁盘消耗、端口和详情。
- **端口管理**：查看 TCP 监听、UDP 未连接的绑定端口和 Docker 发布映射，按协议、绑定范围、端口或服务搜索；点击查看 PID、用户、可执行文件、systemd 服务及容器归属。CPU / 内存资源详情仍保留进程占用排行。
- **显示与刷新**：登录页和面板右上角都能切换深浅主题。设置页可调整刷新间隔、暂停刷新和修改浏览器内的资源提醒阈值。这些偏好只保存在当前浏览器。
- **后台告警**：管理员配置 CPU、内存和磁盘超限阈值、持续时间及重复通知间隔，通过企业微信群机器人、Server酱 Turbo（个人微信）或 HTTPS Webhook 接收通知；关闭网页后仍持续检测。
- **项目入口**：点击 MoniLite 标志、页脚品牌或设置中的「GitHub 项目」，在新标签页查看源码、反馈问题或收藏项目。
- **账户管理**：首次访问创建管理员，登录页可切换密码可见性或申请加入。管理员负责注册审核、用户权限及密码管理。
- **报告**：导出包含当前指标、Docker 和历史趋势的 JSON 文件。

系统每 2 秒采集一次，历史趋势在内存中保留 1 小时；重启服务后重新积累。Docker 独立每 10 秒采集，端口独立每 5 秒采集，故障不影响系统指标。界面支持最近 5 分钟、15 分钟、1 小时趋势，并可悬停查看具体采样。

## 告警通知与微信接入

以管理员登录，打开左侧导航栏的 **告警通知**：

1. 选择接收渠道并填写凭据。
2. 为 CPU、内存、磁盘设置阈值和单项开关，调整持续时间与重复通知间隔。
3. 点击「保存配置」，再点击「发送测试通知」验证接收。
4. 勾选「开启告警推送」并保存。测试通知在推送关闭时也能发送。

| 渠道 | 如何配置 | 接收位置 |
| --- | --- | --- |
| 企业微信群机器人 | 在支持群机器人的企业微信群中添加机器人，复制 `https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=…` 地址 | 对应企业微信群 |
| Server酱 Turbo | 在 [Server酱](https://sct.ftqq.com/) 获取 `SCT` 开头的 SendKey，按服务指引绑定微信接收渠道 | 第三方服务绑定的个人微信接收渠道；额度、费用与消息形式由该服务决定 |
| 通用 Webhook | 填写第三方接收端的 HTTPS URL，接收 POST JSON | 自建服务或支持此消息格式的第三方平台 |

企业微信机器人发到企业微信群，个人微信需通过 Server酱等服务接入。当前版本支持 Server酱 Turbo 的 SCT SendKey，不支持旧版 SCK Key 或其他 SendKey 格式。

默认关闭推送，默认阈值为 CPU 80%、内存 90%、磁盘 90%；**严格超过**阈值并持续 60 秒后发送。持续时间可设为 0–3600 秒，0 表示下一轮检测立即触发；重复通知间隔可设为 60–86400 秒，默认 900 秒（15 分钟）。持续超限时按间隔重复通知，失败也按同一间隔重试。恢复到阈值及以下会结束本次告警，后续超限重新计时。每个磁盘挂载点独立检测；数据超过 10 秒未更新时暂停判断并重置连续超限计时。

通知包含服务器名称、指标、当前值、阈值、持续时间和采集时间。通用 Webhook 示例：

```json
{
  "kind": "alert",
  "metric": "cpu",
  "mount": "",
  "hostname": "my-server",
  "value": 93.5,
  "threshold": 80,
  "duration_seconds": 60,
  "timestamp": 1791792000,
  "title": "MoniLite · CPU 使用率超限",
  "message": "MoniLite 资源告警\n服务器：my-server\n指标：CPU 使用率\n当前值：93.5%\n阈值：80%\n持续时间：60 秒"
}
```

配置与最近 100 条发送记录保存在现有账号数据卷，重启及更新后保留；连续超限计时与重复间隔状态在重启后重新积累。渠道凭据保存在服务器数据库中，不返回给浏览器；同一渠道留空保留原凭据，填写新值替换。切换渠道需要填写新凭据，删除凭据需同时关闭推送。凭据不写入浏览器偏好或发送结果。

规则判断与消息发送在独立后台线程中执行，第三方接口故障不阻塞监控采集。HTTPS 请求超时设为 5 秒，不跟随重定向；发送结果可在页面手动刷新查看。「发送成功」表示接收接口接受消息，最终微信送达情况以第三方渠道为准。测试通知每个管理员每分钟最多 3 次。

「偏好设置 → 资源提醒」只控制当前浏览器的页面提示；后台告警阈值在导航栏「告警通知」中单独配置。告警依赖 MoniLite 服务持续运行和服务器能够访问通知渠道；本版本不发送恢复通知。

切换标签页、锁屏或浏览器休眠后，返回页面会自动获取最新数据并恢复定时刷新；网络中断后也会自动重试。超时请求不会阻塞后续刷新，过期响应不会覆盖新数据。手动暂停自动刷新时保持暂停。

CPU 总使用率为所有逻辑核心的平均值；进程和 Docker CPU 按单核统计，可能超过 100%。内存使用量为总量减去可用内存。网络汇总排除桥接、容器接口和常见隧道接口以减少重复统计，各接口仍单独展示。文件系统按设备去重，不重复列出绑定挂载。Docker 内存比例基于容器限制。磁盘 I/O 使用 psutil 的块设备累计统计，包含底层设备与逻辑设备时可能重复。

端口清单以宿主机网络命名空间为范围，按地址、端口和协议区分，TCP 只收集监听状态，UDP 只收集未连接的绑定端点（可能包含临时使用 UDP 的程序）。Docker 通过实际发布配置识别容器映射，未发布的 `EXPOSE` 端口不列入。桥接容器内部端口不单独扫描；宿主机网络模式的容器通常显示为进程。读取权限不足或进程退出可能导致归属信息缺失；UDP 已绑定和 Docker 已发布不保证应用正在接收请求。绑定范围不等同于公网可达性，仍需结合防火墙、路由与安全组判断。所有操作均只读，不关闭端口或终止服务。

目录分析只读取元数据，不读取文件内容或执行删除。后台按需扫描，结果缓存 5 分钟，可点击「重新扫描」刷新。按实际分配的磁盘块统计，与文件逻辑大小可能不同；不跟随符号链接、跳过虚拟目录和其他文件系统，硬链接只计一次。单次扫描设有 25 秒及 800,000 条目的预算，深度与当前目录条目数量也有限制；达到上限或遇到无法读取的内容时明确标记为部分结果，可以进入具体子目录继续分析。最多展示当前目录占用最高的 200 项和已扫描范围内最大的 50 个文件。

目录统计不包含已删除但仍被进程打开的文件、文件系统元数据等，因此可能与 `df` 的已用空间不同。目录路径和文件信息只对管理员开放，普通成员仍可查看资源指标。

## 后台服务

本仓库提供以 `/opt/monilite` 为安装目录的 systemd 示例。安装前将 `deploy/monilite.service` 的 `ExecStart` 中的监听参数改为 `--host 127.0.0.1`。安装在其他目录时，同时修改 `WorkingDirectory` 和 `ExecStart` 的路径；使用虚拟环境时将 Python 路径改成虚拟环境解释器。服务通过 `StateDirectory` 为账号数据库提供独立、可写的持久化目录。

```bash
sudo cp deploy/monilite.service /etc/systemd/system/monilite.service
sudo systemctl daemon-reload
sudo systemctl enable --now monilite
systemctl status monilite
journalctl -u monilite -f
```

更新源码后需要重启后端：systemd 部署执行 `sudo systemctl restart monilite`（沿用旧服务名时执行 `sudo systemctl restart kong`）；Docker 部署执行 `docker compose up -d --build`。只刷新浏览器不会让 Python 进程重新加载后端代码。

监控接口和文本静态资源支持 gzip 压缩。浏览器获取监控数据的超时为 30 秒，适用于较慢连接及 Tailscale 中继访问；临时断网或恢复前台后会自动重试。失败时页面会显示超时、网络请求失败或接口状态，便于判断问题。服务健康状态可通过 `/api/health` 查看。

需要本机和 Docker 读取权限。首次初始化在本机完成。使用 Tailscale Serve 通过 HTTPS 访问时，可设置 `MONILITE_SECURE_COOKIE=1` 以启用 Secure Cookie；仅使用 HTTP 时保持默认值。

## API 与验证

`GET /api/metrics?seconds=300` 返回当前指标和指定时段的历史；范围最大 3600 秒，需要登录 Cookie。

`GET /api/auth/status` 返回是否已经初始化、是否开放注册和当前登录状态。

`POST /api/auth/setup`、`POST /api/auth/login`、`POST /api/auth/register` 接收 JSON `username` 与 `password`。初始化和登录返回会话 Cookie 与 CSRF 令牌；注册仅提交待审核申请。

`POST /api/auth/logout`、`POST /api/auth/password`、`GET /api/admin/users`、`POST /api/admin/users`、`PATCH /api/admin/users/{id}`、`DELETE /api/admin/users/{id}`、`PATCH /api/admin/settings` 提供账户及管理功能。除公开的初始化、登录与注册接口外，修改请求需要登录 Cookie 和 `X-CSRF-Token`。

`GET /api/admin/alerts` 返回脱敏告警配置、当前超限项和最近发送结果。`PATCH /api/admin/alerts` 支持更新 `enabled`、`channel`（`wecom` / `serverchan` / `webhook`）、`credential`、`clear_credential`、`duration_seconds`、`repeat_seconds` 和 `rules`；每项规则包含 `enabled` 与 `threshold`，指标为 `cpu`、`memory`、`disk`。`POST /api/admin/alerts/test` 接收空 JSON 对象并向已保存渠道发送测试通知。以上接口仅对管理员开放，修改与测试请求需要 CSRF。

`POST /api/storage/scan` 接收 JSON `path`（绝对目录路径）和可选的 `force`（布尔值），异步创建或复用目录分析任务；`GET /api/storage/scan?id=任务ID` 获取进度及结果。两者均要求管理员权限，创建任务同时验证 CSRF；任务按登录用户隔离。

`GET /api/health` 返回采集健康状态，数据超过 10 秒未更新时返回 HTTP 503。

```bash
python3 -m unittest discover -s tests -v
```

可选的浏览器端检查：

```bash
python3 -m pip install playwright
python3 -m playwright install chromium
python3 tests/browser_smoke.py
python3 tests/browser_alerts.py
python3 tests/browser_refresh.py
```

可通过 `MONILITE_TEST_BROWSER` 指定已有 Chromium 路径。浏览器检查启动独立的临时服务器和数据库，不创建或修改实际网站账号。覆盖管理员初始化、注册审核、权限、密码和用户管理，以及监控交互、报告导出、断线恢复、手机布局与旧版浏览器兼容；截图保存在 `.runtime/`。

更新 README 预览图时，安装上述 Playwright、Chromium 和中文字体后执行：

```bash
python3 tests/capture_screenshots.py
```

脚本仅在 `127.0.0.1` 的临时端口启动服务，使用示例主机、容器、端口和进程数据，将桌面与手机截图写入 `docs/screenshots/`。无需登录运行中的面板，也不需要 Docker 权限。

`browser_refresh.py` 额外验证请求卡住、迟到响应、页面恢复与断网重连，并实际冻结浏览器页面 125 秒，确认无需重新加载即可继续更新。

Docker 部署检查（需要本机 Docker、Compose 和 psutil）：

```bash
docker compose build
python3 tests/docker_smoke.py
python3 tests/docker_alerts.py
```

该检查使用独立的 Compose 项目、临时端口及账号数据卷，验证宿主机指标、监听端口与进程归属、Docker 发现、磁盘目录分析、只读挂载及容器重建后的登录保留，结束后仅清理测试容器和测试数据卷。

`docker_alerts.py` 使用临时容器和数据库，验证后台告警触发、凭据脱敏、发送失败记录及重启持久化；只向测试容器自己的 `127.0.0.1:9` 尝试连接，不发送实际第三方通知。可通过 `MONILITE_TEST_IMAGE` 指定待验证镜像，默认 `monilite:local`。

后端使用 Python 标准库 HTTP 服务与 psutil；前端为原生 HTML、CSS、JavaScript 和 SVG 图表，无需 Node.js 或前端构建。
