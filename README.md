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

最近运行：2027-01-02 10:09:19（北京时间）

| 源 | 状态 | 站点数 | 本次抓取 | 说明 |
|---|---|---|---|---|
| 饭太硬 | ✅ 成功 | 49 | 2027-01-02 10:08:51 | https://qist.wyfc.qzz.io/fty.json |
| 王二小 | ✅ 成功 | 99 | 2027-01-02 10:08:51 | https://9280.kstore.vip/newwex.json |
| 老刘备 | ✅ 成功 | 234 | 2027-01-02 10:08:51 | https://raw.liucn.cc/box/m.json |
| 小马 | ✅ 成功 | 62 | 2027-01-02 10:08:52 | https://szyyds.cn/tv/x.json |
| 小盒子 | ✅ 成功 | 123 | 2027-01-02 10:08:56 | http://xhztv.top/xhz |
| 4K小盒子 | ✅ 成功 | 53 | 2027-01-02 10:08:56 | http://xhztv.top/4k.json |
| QSTV-自用电视 | ✅ 成功 | 154 | 2027-01-02 10:08:56 | https://qist.wyfc.qzz.io/dianshi.json |
| QSTV-家庭电视 | ✅ 成功 | 153 | 2027-01-02 10:08:56 | https://qist.wyfc.qzz.io/jsm.json |
| QSTV-JS源 | ✅ 成功 | 222 | 2027-01-02 10:08:56 | https://qist.wyfc.qzz.io/js.json |
| QSTV-0821 | ✅ 成功 | 77 | 2027-01-02 10:08:56 | https://qist.wyfc.qzz.io/0821.json |
| QSTV-0825 | ✅ 成功 | 135 | 2027-01-02 10:08:56 | https://qist.wyfc.qzz.io/0825.json |
| QSTV-0826 | ✅ 成功 | 54 | 2027-01-02 10:08:56 | https://qist.wyfc.qzz.io/0826.json |
| QSTV-0827 | ✅ 成功 | 32 | 2027-01-02 10:08:56 | https://qist.wyfc.qzz.io/0827.json |
| QSTV-367 | ✅ 成功 | 106 | 2027-01-02 10:08:56 | https://qist.wyfc.qzz.io/367.json |
| QSTV-香雅情 | ✅ 成功 | 49 | 2027-01-02 10:08:57 | https://qist.wyfc.qzz.io/XYQ.json |
| QSTV-9918 | ✅ 成功 | 74 | 2027-01-02 10:08:57 | https://qist.wyfc.qzz.io/9918.json |
| QSTV-99188 | ✅ 成功 | 74 | 2027-01-02 10:08:57 | https://qist.wyfc.qzz.io/99188.json |
| tvbox-live | ✅ 成功 | 11 | 2027-01-02 10:08:57 | https://raw.githubusercontent.com/115937252/tvbox-live/main/tvbox-live.json |
| JX聚合 | ✅ 成功 | 133 | 2027-01-02 10:08:57 | https://raw.githubusercontent.com/artistnian-droid/jx/main/JX.json |
| CLUN-自用 | ✅ 成功 | 110 | 2027-01-02 10:08:57 | https://raw.githubusercontent.com/cluntop/tvbox/main/box.json |
| CLUN-张佬 | ✅ 成功 | 30 | 2027-01-02 10:08:57 | https://raw.githubusercontent.com/cluntop/tvbox/main/aa.json |
| CLUN-fun | ✅ 成功 | 87 | 2027-01-02 10:08:58 | https://raw.githubusercontent.com/cluntop/tvbox/main/fun.json |
| CLUN-PG | ✅ 成功 | 79 | 2027-01-02 10:08:58 | https://raw.githubusercontent.com/cluntop/tvbox/main/jsm.json |
| CLUN-wv | ✅ 成功 | 15 | 2027-01-02 10:08:58 | https://raw.githubusercontent.com/cluntop/tvbox/main/wv.json |
| citfhw-api | ✅ 成功 | 37 | 2027-01-02 10:08:58 | https://raw.githubusercontent.com/citfhw/tvbox/main/api.json |
| citfhw-csm | ✅ 成功 | 6 | 2027-01-02 10:08:58 | https://raw.githubusercontent.com/citfhw/tvbox/main/csm.json |
| 星港FreeTV | ✅ 成功 | 6 | 2027-01-02 10:08:58 | https://raw.githubusercontent.com/wangjiayun110-art/iptv-web/master/xinggang-tvb |
| TVBox.org官方 | ✅ 成功 | 160 | 2027-01-02 10:08:59 | https://raw.githubusercontent.com/hengge345666/tvbox-subs/main/mirror/tvboxorg.j |
| 高天流云JS | ✅ 成功 | 297 | 2027-01-02 10:08:59 | https://raw.githubusercontent.com/hengge345666/tvbox-subs/main/mirror/gao_js.jso |
| 香雅情 | ✅ 成功 | 48 | 2027-01-02 10:08:59 | https://raw.githubusercontent.com/hengge345666/tvbox-subs/main/mirror/xyq/XYQTVB |
| C88 | ✅ 成功 | 91 | 2027-01-02 10:08:59 | https://raw.githubusercontent.com/hengge345666/tvbox-subs/main/mirror/c88_box.js |
| 嗷呜 | ✅ 成功 | 88 | 2027-01-02 10:08:59 | https://9763.kstore.vip/aowu.json |
| Easy | ✅ 成功 | 120 | 2027-01-02 10:08:59 | https://raw.githubusercontent.com/EasyXC/EasyTVbox/main/easytv.jpg |
| 小何 | ✅ 成功 | 72 | 2027-01-02 10:09:00 | https://jihulab.com/z-blog/xh2/-/raw/main/t.json |
| QIST潇洒 | ✅ 成功 | 106 | 2027-01-02 10:09:00 | https://raw.githubusercontent.com/qist/tvbox/master/xiaosa/api.json |
| 东篱 | ✅ 成功 | 93 | 2027-01-02 10:09:00 | https://raw.githubusercontent.com/chitue/dongliTV/main/api.json |
| 无名 | ✅ 成功 | 100 | 2027-01-02 10:09:01 | https://6800.kstore.vip/fish.json |
| noimank | ✅ 成功 | 64 | 2027-01-02 10:09:01 | https://gitlab.com/noimank/tvbox/-/raw/main/tvbox1.json |
| 肥猫 | ✅ 成功 | 43 | 2027-01-02 10:09:01 | https://raw.githubusercontent.com/58285474/tvbox/main/output/feimao.json |
| dxawi | ✅ 成功 | 48 | 2027-01-02 10:09:01 | https://raw.githubusercontent.com/58285474/tvbox/main/output/dxawi.json |
| tvbox-harvest | ✅ 成功 | 13 | 2027-01-02 10:09:01 | https://raw.githubusercontent.com/evenbsies/tvbox-harvest/main/data/tvbox/index. |
| 菜妮丝 | ✅ 成功 | 37 | 2027-01-02 10:09:02 | https://tv.xn--yhqu5zs87a.top |
| 动漫城 | ✅ 成功 | 27 | 2027-01-02 10:09:02 | https://www.yingm.cc/dm/dm.json |
| 刺刺音乐 | ✅ 成功 | 20 | 2027-01-02 10:09:03 | https://d.kstore.dev/download/4684/hgrc.json |
| 环宇轩 | ✅ 成功 | 44 | 2027-01-02 10:09:03 | https://raw.githubusercontent.com/xnftv/xnf/main/hyxuan.json |
| 天微 | ✅ 成功 | 97 | 2027-01-02 10:09:03 | https://play.iptv365.org/%E5%A4%A9%E5%BE%AE/api.json |
| 采集 | ✅ 成功 | 19 | 2027-01-02 10:09:04 | http://zhangqun1818.serv00.net/zq/api.json |
| 夏天微风 | ✅ 成功 | 46 | 2027-01-02 10:09:04 | https://11405.kstore.space/xiaye/qk4k.json |
| the1323实测源 | ✅ 成功 | 14 | 2027-01-02 10:09:05 | https://the1323.github.io/tvbox/tv.json |
| ZBTV直播 | ✅ 成功 | 0 | 2027-01-02 10:09:05 | https://raw.githubusercontent.com/LIUJEI/ZBTV/main/api/live.json |
| 自建直播源 | ✅ 成功 | 0 | 2027-01-02 10:09:05 | https://raw.githubusercontent.com/dslichen/tvbox-live/main/output/api.json |

聚合结果：2103 个站点、250 条解析、137 组直播（去重后）。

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
