# -*- coding: utf-8 -*-
"""
云端每日国家政策与时事解读（运行在 GitHub Actions 上，无需本机开机）

数据来源（全部为中国政府网官方公开数据）：
  1. 最新政策文件：https://www.gov.cn/zhengce/zuixin/ZUIXINZHENGCE.json
  2. 官方政策解读：https://www.gov.cn/zhengce/jiedu/ZCJD_QZ.json

职责：
1. 抓取上述两个官方 JSON 列表
2. 取最近几天发布的内容，去重、分类、排序
3. 生成结构化简报：每条含标题、发布机构线索、日期、原文链接
   - "深度解读"部分直接引用官方发布的解读文章标题与链接（比 AI 生成更权威、可溯源）
4. 通过 Server酱推送到微信

原则：只依据官方公开信息，客观中立，不编造、不评论敏感议题。

环境变量：
    SERVERCHAN_KEY   Server酱 SendKey
    TZ               Asia/Shanghai
"""
import os
import json
import re
import datetime
import urllib.request
import urllib.parse
from push_state import is_pushed, mark_pushed

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
WEEK_ZH = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]

SOURCES = {
    "政策文件": "https://www.gov.cn/zhengce/zuixin/ZUIXINZHENGCE.json",
    "政策解读": "https://www.gov.cn/zhengce/jiedu/ZCJD_QZ.json",
}


def fetch_json(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read().decode("utf-8", "ignore")
    return json.loads(raw)


def normalize(items):
    """统一字段：title / date / url / kind"""
    out = []
    for x in items:
        title = (x.get("TITLE") or "").strip()
        url = (x.get("URL") or "").strip()
        date = (x.get("DOCRELPUBTIME") or "").strip()[:10]
        if not title or not url:
            continue
        out.append({"title": title, "date": date, "url": url})
    return out


def recent(items, days=5):
    """只保留最近 N 天内的条目"""
    today = datetime.date.today()
    kept = []
    for it in items:
        try:
            d = datetime.datetime.strptime(it["date"], "%Y-%m-%d").date()
        except Exception:
            continue
        if 0 <= (today - d).days <= days:
            kept.append(it)
    return kept


def infer_agency(title):
    """从标题里提取发布机构/主题线索（不编造，只做文本匹配）"""
    agencies = [
        "中共中央办公厅", "国务院办公厅", "国务院", "中共中央",
        "国家发展改革委", "教育部", "科技部", "工业和信息化部", "公安部",
        "民政部", "司法部", "财政部", "人力资源社会保障部", "自然资源部",
        "生态环境部", "住房城乡建设部", "交通运输部", "水利部", "农业农村部",
        "商务部", "文化和旅游部", "国家卫生健康委", "中国人民银行", "审计署",
        "海关总署", "税务总局", "市场监管总局", "金融监管总局", "中国证监会",
        "最高人民法院", "最高人民检察院", "水利部", "林业草原局", "退役军人事务部",
    ]
    for a in agencies:
        if a in title:
            return a
    if "国常会" in title or "国务院常务会议" in title:
        return "国务院常务会议"
    return ""


def build_brief(policies, jiedu, today, days):
    lines = ["### 国家政策与时事解读 · %d月%d日 %s" % (today.month, today.day, WEEK_ZH[today.weekday()]), ""]
    lines.append("> 来源：中国政府网（gov.cn）官方公开数据 · 近 %d 天" % days)
    lines.append("")

    if not policies and not jiedu:
        lines.append("近 %d 天官方暂无新增发布。" % days)
        return "\n".join(lines)

    # 一、最新政策文件
    if policies:
        lines.append("**一、最新政策文件（%d 条）**" % len(policies))
        for it in policies[:8]:
            lines.append("")
            lines.append("**%s**" % it["title"])
            meta = []
            if it["date"]:
                meta.append(it["date"])
            ag = infer_agency(it["title"])
            if ag:
                meta.append(ag)
            if meta:
                lines.append("　`%s`" % " · ".join(meta))
            lines.append("　[阅读原文](%s)" % it["url"])
        lines.append("")

    # 二、官方政策解读
    if jiedu:
        lines.append("")
        lines.append("---")
        lines.append("")
        lines.append("**二、官方政策解读（%d 条）**" % len(jiedu))
        lines.append("*以下为官方权威机构发布的解读文章，点击可阅读全文：*")
        for it in jiedu[:8]:
            lines.append("")
            lines.append("- **%s**" % it["title"])
            lines.append("  %s · [阅读解读](%s)" % (it["date"], it["url"]))
        lines.append("")

    lines.append("---")
    lines.append("*本简报仅汇编中国政府网公开发布的政策信息及官方解读，客观呈现，不含主观评论。政策以原文为准。*")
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
    days = 5

    raw_policies, raw_jiedu = [], []
    failures = []
    for name, url in SOURCES.items():
        try:
            data = fetch_json(url)
            items = normalize(data)
            if name == "政策文件":
                raw_policies = items
            else:
                raw_jiedu = items
            print("FETCH %s OK: %d items" % (name, len(items)))
        except Exception as e:
            failures.append(name)
            print("FETCH %s FAILED: %s" % (name, repr(e)[:100]))

    policies = recent(raw_policies, days)
    jiedu = recent(raw_jiedu, days)
    # 按日期倒序
    policies.sort(key=lambda x: x["date"], reverse=True)
    jiedu.sort(key=lambda x: x["date"], reverse=True)

    print("RECENT policies=%d jiedu=%d failures=%s" % (len(policies), len(jiedu), failures))
    if not policies and not jiedu:
        print("NO DATA - skip push")
        return

    desp = build_brief(policies, jiedu, today, days)

    if is_pushed("policy", today):
        print("ALREADY PUSHED today, skip.")
        return

    sendkey = os.environ.get("SERVERCHAN_KEY", "").strip()
    if sendkey:
        title = "国家政策与时事解读 · %s" % today.strftime("%m月%d日")
        ok = push_serverchan(sendkey, title, desp)
        if ok:
            mark_pushed("policy", today)
            print("PUSH CONFIRMED, state marked.")
        else:
            print("PUSH NOT CONFIRMED, state NOT marked; guard may retry.")
    else:
        print("SERVERCHAN_KEY not set, skip push.")
        print(desp[:2500])


if __name__ == "__main__":
    main()
