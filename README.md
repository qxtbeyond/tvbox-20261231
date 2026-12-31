# tvbox-20261231

TVBox / 影视仓 / OK影视用的自动更新配置仓库：每天定时抓取 `config/sources.json` 里的上游接口，校验后逐源镜像并聚合成一份可直接订阅的 JSON。

## 订阅地址（TVBox 设置 → 配置地址，粘贴后点确定）

| 用途 | 地址 | 说明 |
|---|---|---|
| 聚合单仓（raw） | https://raw.githubusercontent.com/qxtbeyond/tvbox-20261231/main/output/tvbox.json | 所有可用源的站点合并成一份，国内直连可能不稳 |
| 聚合单仓（jsDelivr） | https://cdn.jsdelivr.net/gh/qxtbeyond/tvbox-20261231@main/output/tvbox.json | 国内较稳，但 CDN 有缓存，更新可能滞后几小时 |
| 逐源镜像 | `https://raw.githubusercontent.com/qxtbeyond/tvbox-20261231/main/output/sources/<id>.json` | 某个源单独用，原样镜像，最不容易出问题 |
| 运行状态 | https://raw.githubusercontent.com/qxtbeyond/tvbox-20261231/main/output/status.json | 每个源最近一次成没成 |

`<id>` 取值见下表「源」一列对应的 `config/sources.json` 里的 `id`。

> 聚合配置的全局项（壁纸、规则、hosts 等）只取第一个可用源的；各站点的 `jar` 会在聚合时按它所属源补全或改写成绝对地址。某个站点在聚合里播不了，先试对应的逐源镜像。

## 源状态

<!-- STATUS:START -->

最近运行：2026-12-31 20:38:21（北京时间）

| 源 | 状态 | 站点数 | 本次抓取 | 说明 |
|---|---|---|---|---|
| 饭太硬 | ✅ 成功 | 49 | 2026-12-31 20:38:17 | https://qist.wyfc.qzz.io/fty.json |
| 王二小 | ✅ 成功 | 99 | 2026-12-31 20:38:17 | https://9280.kstore.vip/newwex.json |
| 老刘备 | ✅ 成功 | 234 | 2026-12-31 20:38:17 | https://raw.liucn.cc/box/m.json |
| 小马 | ✅ 成功 | 62 | 2026-12-31 20:38:21 | https://szyyds.cn/tv/x.json |
| 小盒子 | ✅ 成功 | 123 | 2026-12-31 20:38:21 | http://xhztv.top/xhz |
| 4K小盒子 | ✅ 成功 | 53 | 2026-12-31 20:38:21 | http://xhztv.top/4k.json |

聚合结果：534 个站点、79 条解析、22 组直播（去重后）。

<!-- STATUS:END -->

## 自动更新机制

- GitHub Actions 每天北京时间 05:30、17:30 各跑一次；也可以到 Actions 页面点 `Run workflow` 手动触发。
- 改了 `config/sources.json` 或 `scripts/update.py` 后推送会自动跑一次。
- 某个源抓取失败时沿用上次成功的镜像（状态显示「沿用缓存」），不会因为一个源挂掉影响其它源。
- 全部输出都在 `output/` 下：`tvbox.json`（聚合）、`sources/`（逐源镜像 + 来源记录）、`status.json`。

## 自己加源 / 换源

编辑 `config/sources.json`，每个源一个条目：

```json
{
  "id": "xxx",
  "name": "显示名称",
  "urls": ["主地址", "备用地址"]
}
```

`id` 只用英文小写和数字，会作为 `output/sources/<id>.json` 的文件名；`urls` 按顺序尝试，第一个成功的生效。

## 本地试跑

```bash
python3 scripts/update.py
```

只需要 Python 3.9+ 标准库，不装依赖。

## 说明

- 仓库里只存配置地址和抓取脚本，不存任何视频内容；所有上游接口都来自互联网公开分享，仅供个人学习测试，版权和合规责任由使用者自行承担。
- 定时任务可能延迟；仓库连续 60 天没有任何提交会被 GitHub 自动暂停定时，去 Actions 页点一下启用即可。
