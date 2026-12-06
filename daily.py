# -*- coding: utf-8 -*-
"""
云端每日任务主程序（运行在 GitHub Actions 上，无需本机开机）

职责：
1. 读取文章池 article_pool.json（预置的逐句对照权威文章）
2. 按日期轮换，选出当天的一期（保证每天不同、优先最近未用过的）
3. 调用 build_gazette 的渲染器生成报纸风格 HTML
4. 写入 docs/index.html（GitHub Pages 托管）与 archive/ 存档
5. 如配置 SERVERCHAN_KEY，则把当期摘要推送到微信（Server酱）

环境变量：
    SERVERCHAN_KEY  Server酱 SendKey（可选，配了才推送微信）
    TZ              Asia/Shanghai（workflow 里设置）
"""
import os
import json
import html as htmlmod
import datetime
import urllib.request
import urllib.parse

import build_gazette as gz
from push_state import is_pushed, mark_pushed

BASE = os.path.dirname(os.path.abspath(__file__))
POOL_FILE = os.path.join(BASE, "article_pool.json")
DOCS_DIR = os.path.join(BASE, "docs")
ARCHIVE_DIR = os.path.join(BASE, "archive")
STATE_FILE = os.path.join(BASE, ".last_articles.json")

WEEK_ZH = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]


def load_pool():
    with open(POOL_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data["articles"], data.get("gloss", {})


def pick_articles(all_articles, n, today):
    """轮换选文章：优先选最近没有用过的，保证每天尽量不同。"""
    last = []
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, "r", encoding="utf-8") as f:
                last = json.load(f).get("titles", [])
        except Exception:
            last = []
    # 用标题做唯一键
    key = lambda a: a.get("title_en", "")
    fresh = [a for a in all_articles if key(a) not in last]
    pool = fresh if len(fresh) >= n else all_articles
    # 以日期为种子做稳定伪随机排序，同一天多次运行结果一致
    seed = int(today.strftime("%Y%m%d"))
    indexed = sorted(range(len(pool)), key=lambda i: ((i * 2654435761 + seed) % 1000003, i))
    chosen = [pool[i] for i in indexed[:n]]
    # 若不足 n 篇则从全集补足
    if len(chosen) < n:
        for a in all_articles:
            if key(a) not in [key(c) for c in chosen]:
                chosen.append(a)
            if len(chosen) >= n:
                break
    return chosen[:n]


def save_state(chosen):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump({"titles": [a.get("title_en", "") for a in chosen]}, f, ensure_ascii=False)


def render(articles, gloss, today, issue_no):
    gz.GLOSS = gloss
    gz.ARTICLES = articles
    gz.ISSUE = "%03d" % issue_no
    gz.EDITION_DATE_EN = today.strftime("%A, %B %d, %Y").upper()
    gz.EDITION_DATE_ZH = "%d年%d月%d日 · %s" % (
        today.year, today.month, today.day, WEEK_ZH[today.weekday()])
    return gz.build_html(articles)


def write_outputs(page_html, today):
    os.makedirs(DOCS_DIR, exist_ok=True)
    os.makedirs(ARCHIVE_DIR, exist_ok=True)
    with open(os.path.join(DOCS_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(page_html)
    with open(os.path.join(ARCHIVE_DIR, "index_%s.html" % today.strftime("%Y-%m-%d")),
              "w", encoding="utf-8") as f:
        f.write(page_html)
    print("WROTE docs/index.html + archive/%s" % today.strftime("%Y-%m-%d"))


def push_serverchan(sendkey, title, articles, read_url):
    """通过 Server酱把当期摘要推送到微信。"""
    lines = ["### 环球健康读报 · 今日 %d 篇" % len(articles), ""]
    for i, a in enumerate(articles, 1):
        lines.append("**%d. %s**" % (i, a.get("title_zh", "")))
        lines.append("> %s · %s" % (a.get("title_en", ""), a.get("source", "")))
        # 取第一条要点作为一句话看点
        hl = a.get("highlights") or []
        if hl:
            lines.append("- 看点：%s" % hl[0][1])
        lines.append("")
    lines.append("---")
    lines.append("**完整逐句对照版（报纸排版）**：[点此阅读](%s)" % read_url)
    lines.append("")
    lines.append("*每句英文下方附中文翻译，出自权威机构，供英文学习之用。*")
    desp = "\n".join(lines)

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
    all_articles, gloss = load_pool()
    n = min(5, len(all_articles))
    chosen = pick_articles(all_articles, n, today)

    # 期号：从 2019-01-01 起算的天数，保证每天递增且稳定
    issue_no = (today - datetime.date(2019, 1, 1)).days + 1
    page_html = render(chosen, gloss, today, issue_no)
    write_outputs(page_html, today)
    save_state(chosen)

    if is_pushed("health", today):
        print("ALREADY PUSHED today, skip.")
        return

    sendkey = os.environ.get("SERVERCHAN_KEY", "").strip()
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    if sendkey:
        read_url = os.environ.get("READ_URL", "").strip()
        if not read_url and repo:
            owner = repo.split("/")[0]
            read_url = "https://%s.github.io/%s/" % (owner, repo.split("/")[-1])
        title = "环球健康读报 · %s" % today.strftime("%m月%d日")
        ok = push_serverchan(sendkey, title, chosen, read_url or "（阅读链接待配置 GitHub Pages）")
        if ok:
            mark_pushed("health", today)
            print("PUSH CONFIRMED, state marked.")
        else:
            print("PUSH NOT CONFIRMED, state NOT marked; guard may retry.")
    else:
        print("SERVERCHAN_KEY not set, skip push.")


if __name__ == "__main__":
    main()
