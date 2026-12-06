# -*- coding: utf-8 -*-
"""
云端每日热点速览（运行在 GitHub Actions 上，无需本机开机）

职责：
1. 抓取国内多个平台热搜（复用 hot_search.py 的接口逻辑）
2. 跨平台对比，找出同时在多个平台出现的热点
3. 生成适合手机阅读的 markdown 摘要
4. 通过 Server酱推送到微信

环境变量：
    SERVERCHAN_KEY   Server酱 SendKey（配了才推送微信）
    TZ               Asia/Shanghai
"""
import os
import json
import datetime
import urllib.request
import urllib.parse
from push_state import is_pushed, mark_pushed

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
WEEK_ZH = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]


def fetch_json(url, timeout=15):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def fetch_text(url, timeout=15):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", errors="replace")


# --- 各平台热搜（失败返回空列表，由上层跳过）---
def weibo(limit=20):
    data = fetch_json("https://weibo.com/ajax/side/hotSearch")
    items = data.get("data", {}).get("realtime", [])
    return [{"title": x.get("word", ""), "hot": x.get("num", 0), "label": x.get("label_name", "")}
            for x in items[:limit] if x.get("word")]


def zhihu(limit=20):
    data = fetch_json("https://www.zhihu.com/api/v3/feed/topstory/hot-lists/total?limit=50")
    out = []
    for x in data.get("data", [])[:limit]:
        t = x.get("target", {}).get("title", "")
        if t:
            out.append({"title": t, "hot": x.get("detail_text", "")})
    return out


def baidu(limit=20):
    html = fetch_text("https://top.baidu.com/board?tab=realtime")
    import re
    matches = re.findall(r'"word":"([^"]+)"[^}]*"hotScore":"?(\d+)"?', html)
    return [{"title": m[0], "hot": int(m[1])} for m in matches[:limit]]


def bilibili(limit=20):
    data = fetch_json("https://api.bilibili.com/x/web-interface/popular?ps=50&pn=1")
    return [{"title": x.get("title", ""), "hot": x.get("stat", {}).get("view", 0),
             "author": x.get("owner", {}).get("name", "")}
            for x in data.get("data", {}).get("list", [])[:limit]]


def toutiao(limit=20):
    data = fetch_json("https://www.toutiao.com/hot-event/hot-board/?origin=toutiao_pc")
    return [{"title": x.get("Title", ""), "hot": x.get("HotValue", 0)}
            for x in data.get("data", [])[:limit]]


def tieba(limit=20):
    data = fetch_json("https://tieba.baidu.com/hottopic/browse/topicList")
    return [{"title": x.get("topic_name", ""), "hot": x.get("discuss_num", 0)}
            for x in data.get("data", {}).get("bang_topic", {}).get("topic_list", [])[:limit]]


def kr36(limit=20):
    import re
    html = fetch_text("https://36kr.com/hot-list/catalog")
    return [{"title": t} for t in re.findall(r'"templateMaterial":\{[^}]*"widgetTitle":"([^"]+)"', html)[:limit]]


PLATFORMS = [("微博", weibo), ("知乎", zhihu), ("百度", baidu), ("B站", bilibili),
             ("今日头条", toutiao), ("贴吧", tieba), ("36氪", kr36)]


def collect_all(limit=10):
    """抓取所有平台，返回 (成功数据 dict, 失败平台名列表)"""
    data, failed = {}, []
    for name, fn in PLATFORMS:
        try:
            items = fn(limit)
            if items:
                data[name] = items
            else:
                failed.append(name)
        except Exception as e:
            failed.append(name)
            print("SKIP %s: %s" % (name, repr(e)[:100]))
    return data, failed


def cross_platform(data, topn=8):
    """找出跨平台重复出现的话题"""
    topics = {}
    for plat, items in data.items():
        for it in items:
            key = it["title"].strip()
            if key:
                topics.setdefault(key, []).append(plat)
    cross = [(t, ps) for t, ps in topics.items() if len(ps) >= 2]
    cross.sort(key=lambda x: -len(x[1]))
    return cross[:topn]


def fmt_hot(v):
    if not v:
        return ""
    if isinstance(v, str):
        return v
    try:
        v = int(v)
    except Exception:
        return str(v)
    if v >= 100000000:
        return "%.1f亿" % (v / 100000000)
    if v >= 10000:
        return "%.1f万" % (v / 10000)
    return str(v)


def build_digest(data, failed, cross, today):
    lines = ["### 全网热点速览 · %d月%d日 %s" % (today.month, today.day, WEEK_ZH[today.weekday()]), ""]

    if cross:
        lines.append("**跨平台热点**（多个平台同时出现）")
        for t, ps in cross[:6]:
            lines.append("- %s　`%s`" % (t, "、".join(ps)))
        lines.append("")

    lines.append("**各平台热榜 TOP 10**")
    for plat, items in data.items():
        lines.append("")
        lines.append("**%s**" % plat)
        for i, it in enumerate(items[:10], 1):
            hot = fmt_hot(it.get("hot"))
            suffix = " · %s" % hot if hot else ""
            lines.append("%d. %s%s" % (i, it["title"], suffix))

    if failed:
        lines.append("")
        lines.append("---")
        lines.append("*以下平台本次抓取失败，已跳过：%s*" % "、".join(failed))
    return "\n".join(lines)


def push_serverchan(sendkey, title, desp):
    url = "https://sctapi.ftqq.com/%s.send" % sendkey
    data = urllib.parse.urlencode({"title": title, "desp": desp, "template": "markdown"}).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = resp.read().decode("utf-8", "ignore")
            print("PUSH RESULT:", body[:300])
            try:
                return json.loads(body).get("code") == 0
            except Exception:
                return '"code":0' in body.replace(" ", "") or "SUCCESS" in body
    except Exception as e:
        print("PUSH FAILED:", repr(e))
        return False


def main():
    tz = datetime.timezone(datetime.timedelta(hours=8))
    today = datetime.datetime.now(tz).date()

    data, failed = collect_all(limit=10)
    total = sum(len(v) for v in data.values())
    print("COLLECTED %d platforms, %d items; failed=%s" % (len(data), total, failed))
    if total == 0:
        print("NO DATA AT ALL - skip push")
        return

    cross = cross_platform(data)
    desp = build_digest(data, failed, cross, today)

    if is_pushed("hot", today):
        print("ALREADY PUSHED today, skip.")
        return

    sendkey = os.environ.get("SERVERCHAN_KEY", "").strip()
    if sendkey:
        title = "全网热点速览 · %s" % today.strftime("%m月%d日")
        ok = push_serverchan(sendkey, title, desp)
        if ok:
            mark_pushed("hot", today)
            print("PUSH CONFIRMED, state marked.")
        else:
            print("PUSH NOT CONFIRMED, state NOT marked; guard may retry.")
    else:
        print("SERVERCHAN_KEY not set, skip push.")
        print(desp[:2000])


if __name__ == "__main__":
    main()
