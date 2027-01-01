#!/usr/bin/env python3
"""TVBox 配置自动抓取 / 校验 / 聚合脚本（仅用标准库）。

流程：
  1. 读取 config/sources.json 里的上游源（主地址 + 备用地址，逐个尝试）
  2. 抓取并清洗（去 BOM、去注释、处理字符串里的裸控制字符）后解析 JSON
  3. 校验结构（单仓：非空 sites；多仓：非空 urls）
  4. 成功的源写入 output/sources/<id>.json（标准化 JSON，作为逐源镜像）
     失败的源沿用上次成功的镜像，状态标记为 cached
  5. 把所有可用源聚合成 output/tvbox.json（站点去重、补全每个站点的 jar）
  6. 写 output/status.json，并刷新 README 状态表
"""
from __future__ import annotations

import json
import re
import socket
import ssl
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urljoin

ROOT = Path(__file__).resolve().parent.parent
CONFIG_FILE = ROOT / "config" / "sources.json"
OUT_DIR = ROOT / "output"
SRC_DIR = OUT_DIR / "sources"
README = ROOT / "README.md"

UA = "okhttp/3.15"
TIMEOUT = 20
RETRIES = 2
# 站点探活：只剔除确定性死亡（404/403/域名失效），超时等模糊失败一律保留
PROBE_TIMEOUT = 8
PROBE_WORKERS = 16
DEAD_HTTP_CODES = {401, 403, 404, 410}
TZ = timezone(timedelta(hours=8))  # 北京时间
# 线上仓库 raw 地址：kind=live 的直播列表源清洗后会另存到 output/lives/<id>.txt，
# 订阅里的直播地址就指向这里。
RAW_BASE = "https://raw.githubusercontent.com/qxtbeyond/tvbox-20261231/main"

MULTI_KEYS = ("urls",)


def now_str() -> str:
    return datetime.now(TZ).strftime("%Y-%m-%d %H:%M:%S")


def fetch(url: str) -> str:
    """抓取文本，失败抛异常。"""
    last = None
    ctx = ssl.create_default_context()
    for attempt in range(RETRIES):
        try:
            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": UA,
                    "Accept": "application/json,text/plain,*/*",
                    "Accept-Encoding": "identity",
                },
            )
            with urllib.request.urlopen(req, timeout=TIMEOUT, context=ctx) as resp:
                data = resp.read()
                if resp.headers.get("Content-Encoding", "").lower() == "gzip":
                    import gzip

                    data = gzip.decompress(data)
                if len(data) > 8 * 1024 * 1024:
                    raise ValueError("响应超过 8MB，放弃")
                return data.decode("utf-8-sig", errors="replace")
        except Exception as e:  # noqa: BLE001
            last = e
            if attempt + 1 < RETRIES:
                time.sleep(1.5)
    raise last  # type: ignore[misc]


def sanitize(text: str) -> str:
    """去掉注释（字符串外），转义/剔除字符串内的裸控制字符。"""
    out: list[str] = []
    i, n = 0, len(text)
    in_str = False
    while i < n:
        c = text[i]
        if in_str:
            if c == "\\":
                out.append(text[i : i + 2])
                i += 2
                continue
            if c == '"':
                out.append(c)
                in_str = False
                i += 1
                continue
            if c == "\n":
                out.append("\\n")
            elif c == "\r":
                out.append("\\r")
            elif c == "\t":
                out.append("\\t")
            elif ord(c) < 0x20:
                pass  # 丢弃其它控制字符
            else:
                out.append(c)
            i += 1
            continue
        if c == '"':
            in_str = True
            out.append(c)
            i += 1
            continue
        if c == "/" and i + 1 < n and text[i + 1] == "/":
            j = text.find("\n", i)
            i = n if j < 0 else j
            continue
        if c == "/" and i + 1 < n and text[i + 1] == "*":
            j = text.find("*/", i + 2)
            i = n if j < 0 else j + 2
            continue
        out.append(c)
        i += 1
    return "".join(out)


def parse_config(raw: str) -> dict:
    cleaned = sanitize(raw).strip()
    if not cleaned:
        raise ValueError("响应为空")
    cfg = json.loads(cleaned)
    if not isinstance(cfg, dict):
        raise ValueError("顶层不是 JSON 对象")
    return cfg


def validate(cfg: dict) -> tuple[str, list]:
    """返回 (kind, sites)。kind: single / multi / lives-only"""
    sites = cfg.get("sites")
    if isinstance(sites, list) and sites:
        good = [s for s in sites if isinstance(s, dict) and s.get("key") and s.get("name")]
        if not good:
            raise ValueError("sites 里没有同时带 key 和 name 的有效站点")
        return "single", good
    urls = cfg.get("urls")
    if isinstance(urls, list) and urls:
        return "multi", []
    lives = cfg.get("lives")
    if isinstance(lives, list) and lives:
        return "live", []
    raise ValueError("既没有非空 sites，也没有非空 urls")


def split_jar(value: str) -> tuple[str, str]:
    """把 'x.jar;md5;abc' 拆成 ('x.jar', ';md5;abc')。"""
    idx = value.find(";")
    if idx < 0:
        return value, ""
    return value[:idx], value[idx:]


def resolve_ref(value: str, base_url: str) -> str:
    """把配置里的相对路径转成绝对 URL；csp_ 等非路径写法保持原样。"""
    v = value.strip()
    if not v:
        return v
    low = v.lower()
    if low.startswith(("http://", "https://", "clan://", "file://", "content://")):
        return v
    path, suffix = split_jar(v)
    if path.lower().startswith("csp_") or "/" not in path and "." not in path:
        return v
    if path.startswith(("./", "../", "/")) or re.search(r"\.(jar|js|py|json|txt)$", path, re.I):
        abs_path = urljoin(base_url, path)
        return abs_path + suffix
    return v


def resolve_ext(obj, base_url: str):
    """递归改写 ext 里嵌套的相对路径（如 ./lib/token.json、./json/bili.json）。"""
    if isinstance(obj, dict):
        return {k: resolve_ext(v, base_url) for k, v in obj.items()}
    if isinstance(obj, list):
        return [resolve_ext(v, base_url) for v in obj]
    if isinstance(obj, str) and obj.strip().startswith(("./", "../")):
        return resolve_ref(obj, base_url)
    return obj


def is_valid_live(name: str, url: str) -> bool:
    """直播线路清洗：剔除空地址、本地代理/本地文件、成人内容。"""
    low = url.lower()
    if "://" not in low:
        # 形如 "yqk" 的专用协议标记（type=3 一起看）保留，其余无协议的丢弃
        return low in ("yqk",)
    if low.startswith(("file:", "content:")) or "127.0.0.1" in low or "localhost" in low:
        return False
    text = f"{name} {low}".lower()
    bad_words = (
        "adult", "livex", "🔞", "色播", "传媒", "hsck", "麻豆",
        "18+", "live18", "pron", "jable", "丝袜", "伦理", "福利",
    )
    if any(w in text for w in bad_words) or name.strip().upper() == "AV":
        return False
    return True


def probe_site(site: dict) -> bool:
    """单站点探活。返回 False 表示确定失效（应剔除），True 表示活着或无法判断。"""
    api = site.get("api")
    if not isinstance(api, str) or not api.strip():
        return True
    api = api.strip()
    # csp_/drpy 等插件类站点没有 HTTP 接口，跳过探测
    if not api.lower().startswith(("http://", "https://")):
        return True
    stype = site.get("type", 0)
    if isinstance(stype, int) and stype not in (0, 1):
        return True
    ctx = ssl.create_default_context()

    def once() -> bool:
        req = urllib.request.Request(api, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=PROBE_TIMEOUT, context=ctx) as resp:
            resp.read(4096)
            return True

    for attempt in range(2):  # 判死需两次确认，防止服务器状态抖动误杀
        try:
            return once()
        except urllib.error.HTTPError as e:
            dead = e.code in DEAD_HTTP_CODES  # 5xx 等视为临时故障，保留
        except urllib.error.URLError as e:
            reason = getattr(e, "reason", None)
            # 域名解析失败 / 端口拒绝连接 → 确定失效；超时等模糊失败 → 保留
            dead = isinstance(reason, (socket.gaierror, ConnectionRefusedError))
        except Exception:
            return True
        if not dead:
            return True
        if attempt == 0:
            time.sleep(1)
    return False


def probe_sites(sites: list[dict]) -> tuple[list, list]:
    """并发探活，返回 (存活站点列表, 失效站点列表)。"""
    alive: list[dict] = []
    dead: list[dict] = []
    with ThreadPoolExecutor(PROBE_WORKERS) as ex:
        results = list(ex.map(probe_site, sites))
    for site, ok in zip(sites, results):
        (alive if ok else dead).append(site)
    return alive, dead


def aggregate(items: list[dict]) -> dict:
    """items: [{id, name, url, cfg}] 按顺序聚合为单仓配置。"""
    sites: list[dict] = []
    seen_sites: set[str] = set()
    parses: list[dict] = []
    seen_parses: set[tuple] = set()
    lives: list[dict] = []
    seen_lives: set[str] = set()
    globals_: dict = {}

    for it in items:
        cfg = it["cfg"]
        base = it["url"]
        spider = cfg.get("spider") if isinstance(cfg.get("spider"), str) else ""
        spider_path, _ = split_jar(spider) if spider else ("", "")
        spider_abs = resolve_ref(spider_path, base) if spider_path else ""

        for s in cfg.get("sites") or []:
            if not isinstance(s, dict):
                continue
            key = s.get("key")
            name = s.get("name")
            if not key or not name or key in seen_sites:
                continue
            site = dict(s)
            jar = site.get("jar")
            if isinstance(jar, str) and jar.strip():
                site["jar"] = resolve_ref(jar, base)
            elif spider_abs:
                # 站点没有单独指定 jar，就补上它所属源的全局 spider
                site["jar"] = spider_abs
            ext = site.get("ext")
            if isinstance(ext, str) and ext.strip().startswith(("./", "../")):
                site["ext"] = resolve_ref(ext, base)
            elif isinstance(ext, (dict, list)):
                site["ext"] = resolve_ext(ext, base)
            api = site.get("api")
            if isinstance(api, str) and api.strip().startswith(("./", "../")):
                site["api"] = resolve_ref(api, base)
            seen_sites.add(key)
            sites.append(site)

        for p in cfg.get("parses") or []:
            if not isinstance(p, dict) or not p.get("url"):
                continue
            sig = (p.get("name"), p.get("type"), p.get("url"))
            if sig in seen_parses:
                continue
            seen_parses.add(sig)
            parses.append(p)

        for lv in cfg.get("lives") or []:
            if not isinstance(lv, dict):
                continue
            name = str(lv.get("name") or "").strip()
            url = str(lv.get("url") or "").strip()
            if not name or not url:
                continue
            if isinstance(lv.get("url"), str) and url.startswith(("./", "../")):
                lv = dict(lv)
                lv["url"] = url = resolve_ref(url, base)
            if not is_valid_live(name, url):
                continue
            # 按播放列表地址去重（同名不同地址的保留）
            key = url.rstrip("/").lower()
            if key in seen_lives:
                continue
            seen_lives.add(key)
            lives.append(lv)

        for k in ("wallpaper", "logo", "notice", "rules", "hosts"):
            if k not in globals_ and cfg.get(k):
                globals_[k] = cfg[k]

    if not sites:
        raise ValueError("没有任何可用站点")

    out: dict = {}
    if globals_.get("wallpaper"):
        out["wallpaper"] = globals_["wallpaper"]
    if globals_.get("logo"):
        out["logo"] = globals_["logo"]
    if globals_.get("notice"):
        out["notice"] = globals_["notice"]
    out["sites"] = sites
    if parses:
        out["parses"] = parses
    if lives:
        out["lives"] = lives
    for k in ("rules", "hosts"):
        if globals_.get(k):
            out[k] = globals_[k]
    return out


def load_sources() -> list[dict]:
    data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    sources = data.get("sources")
    if not isinstance(sources, list) or not sources:
        raise ValueError("config/sources.json 里没有 sources 列表")
    for s in sources:
        if not s.get("id") or not s.get("urls"):
            raise ValueError(f"sources.json 条目缺 id 或 urls: {s}")
    return sources


def update_readme(status: dict) -> None:
    if not README.exists():
        return
    text = README.read_text(encoding="utf-8")
    start, end = "<!-- STATUS:START -->", "<!-- STATUS:END -->"
    if start not in text or end not in text:
        return
    lines = [start, "", f"最近运行：{status['updated_at']}（北京时间）", ""]
    lines.append("| 源 | 状态 | 站点数 | 本次抓取 | 说明 |")
    lines.append("|---|---|---|---|---|")
    label = {"ok": "✅ 成功", "cached": "🟡 沿用缓存", "failed": "❌ 失败"}
    for s in status["sources"]:
        note = s.get("error") or s.get("url") or ""
        note = str(note).replace("|", "/")[:80]
        lines.append(
            f"| {s['name']} | {label.get(s['status'], s['status'])} | {s.get('sites', 0)} "
            f"| {s.get('time', '-')} | {note} |"
        )
    agg = status.get("aggregate", {})
    lines.append("")
    lines.append(
        f"聚合结果：{agg.get('sites', 0)} 个站点、{agg.get('parses', 0)} 条解析、"
        f"{agg.get('lives', 0)} 组直播（去重后）。"
    )
    lines.append("")
    lines.append(end)
    new_text = text[: text.index(start)] + "\n".join(lines) + text[text.index(end) + len(end) :]
    README.write_text(new_text, encoding="utf-8")


def main() -> int:
    sources = load_sources()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    SRC_DIR.mkdir(parents=True, exist_ok=True)

    status_sources: list[dict] = []
    agg_items: list[dict] = []
    for src in sources:
        sid = str(src["id"])
        sname = str(src.get("name", sid))
        ok = False
        info = {"id": sid, "name": sname, "status": "failed", "sites": 0, "parses": 0,
                "lives": 0, "url": "", "error": "", "time": "-", "kind": ""}
        for url in src["urls"]:
            url = str(url).strip()
            if not url:
                continue
            try:
                cfg = parse_config(fetch(url))
                kind, sites = validate(cfg)
                mirror = SRC_DIR / f"{sid}.json"
                mirror.write_text(json.dumps(cfg, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
                fetched_at = now_str()
                (SRC_DIR / f"{sid}.meta.json").write_text(
                    json.dumps({"url": url, "time": fetched_at}, ensure_ascii=False), encoding="utf-8"
                )
                info.update(
                    status="ok", url=url, error="", sites=len(sites), kind=kind,
                    parses=len(cfg.get("parses") or []), lives=len(cfg.get("lives") or []),
                    time=fetched_at,
                )
                ok = True
                print(f"[ok]   {sid:<10} {url}  sites={len(sites)}")
                break
            except Exception as e:  # noqa: BLE001
                info["error"] = f"{type(e).__name__}: {e}"
                print(f"[fail] {sid:<10} {url}  {info['error']}")
        if ok:
            agg_items.append({"id": sid, "name": sname, "url": info["url"], "cfg": cfg})
        else:
            # 沿用上次成功的镜像
            mirror = SRC_DIR / f"{sid}.json"
            if mirror.exists():
                try:
                    old = json.loads(mirror.read_text(encoding="utf-8"))
                    kind, sites = validate(old)
                    meta_file = SRC_DIR / f"{sid}.meta.json"
                    old_url = _source_url(src)
                    old_time = "上次成功"
                    if meta_file.exists():
                        try:
                            meta = json.loads(meta_file.read_text(encoding="utf-8"))
                            old_url = meta.get("url") or old_url
                            old_time = (meta.get("time") or old_time) + "（沿用）"
                        except Exception:  # noqa: BLE001
                            pass
                    info.update(status="cached", sites=len(sites), kind=kind, url=old_url, time=old_time,
                                parses=len(old.get("parses") or []), lives=len(old.get("lives") or []))
                    agg_items.append({"id": sid, "name": sname, "url": old_url, "cfg": old})
                except Exception as e:  # noqa: BLE001
                    info["error"] += f"；旧缓存也不可用: {e}"
            else:
                info.update(error=info["error"] + "；且没有旧缓存")
        status_sources.append(info)

    agg_meta = {"sites": 0, "parses": 0, "lives": 0, "probe_removed": 0}
    if agg_items:
        try:
            merged = aggregate(agg_items)
            dead: list = []
            # 探活：剔除确定性失效的站点（404/403/域名失效），模糊失败保留
            try:
                alive, dead = probe_sites(merged["sites"])
                if dead:
                    merged["sites"] = alive
                    print(f"[probe] 剔除失效站点 {len(dead)} 个，保留 {len(alive)} 个")
                agg_meta["probe_removed"] = len(dead)
            except Exception as e:  # noqa: BLE001
                print(f"[warn] 站点探活跳过: {e}")
            (OUT_DIR / "tvbox.json").write_text(
                json.dumps(merged, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
            )
            agg_meta["sites"] = len(merged["sites"])
            agg_meta["parses"] = len(merged.get("parses") or [])
            agg_meta["lives"] = len(merged.get("lives") or [])
            if dead:
                (OUT_DIR / "removed_sites.json").write_text(
                    json.dumps(
                        [{"key": s.get("key"), "name": s.get("name"), "api": s.get("api")}
                         for s in dead],
                        ensure_ascii=False, indent=1,
                    ) + "\n",
                    encoding="utf-8",
                )
        except Exception as e:  # noqa: BLE001
            print(f"[warn] 聚合失败: {e}")

    status = {"updated_at": now_str(), "sources": status_sources, "aggregate": agg_meta}
    (OUT_DIR / "status.json").write_text(
        json.dumps(status, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    update_readme(status)
    print(f"聚合: sites={agg_meta['sites']} parses={agg_meta['parses']} lives={agg_meta['lives']}")
    count = sum(1 for s in status_sources if s["status"] == "ok")
    print(f"成功 {count}/{len(status_sources)}")
    return 0 if agg_items else 1


def _source_url(src: dict) -> str:
    for u in src.get("urls", []):
        if str(u).strip():
            return str(u).strip()
    return ""


if __name__ == "__main__":
    sys.exit(main())
