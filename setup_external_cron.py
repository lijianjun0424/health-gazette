# -*- coding: utf-8 -*-
"""在 cron-job.org 创建/更新一个外部心跳任务，每小时触发 GitHub 巡检器。

用法：
  CRONJOB_API_KEY=你的cronjob_api_key python setup_external_cron.py

GITHUB_TOKEN 可不填：脚本会自动读取本机 Git 凭据管理器里的 GitHub token。
若本机没有可用凭据，再设置 GITHUB_TOKEN 环境变量（需 Actions:write 权限）。
脚本只输出 jobId，不会把 token 打印出来。
"""
import os
import json
import subprocess
import urllib.request
import urllib.error

API = "https://api.cron-job.org"
TITLE = "Health Push Guard - Hourly"
REPO = "lijianjun0424/health-gazette"
WORKFLOW = "guard.yml"
DISPATCH_URL = "https://api.github.com/repos/%s/actions/workflows/%s/dispatches" % (REPO, WORKFLOW)


def require(name):
    value = os.environ.get(name, "").strip()
    if not value:
        raise SystemExit("缺少环境变量 %s" % name)
    return value


def get_github_token():
    value = os.environ.get("GITHUB_TOKEN", "").strip()
    if value:
        return value
    try:
        p = subprocess.run(
            ["git", "credential", "fill"],
            input="protocol=https\nhost=github.com\n\n",
            text=True,
            capture_output=True,
        )
        for line in (p.stdout or "").splitlines():
            if line.startswith("password="):
                return line.split("=", 1)[1]
    except Exception:
        pass
    raise SystemExit("缺少 GitHub token：请设置 GITHUB_TOKEN，或确保本机已登录 GitHub。")


def api(method, path, api_key, payload=None):
    headers = {
        "Content-Type": "application/json",
        "Authorization": "Bearer " + api_key,
    }
    data = None
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(API + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8", "ignore")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "ignore")
        raise SystemExit("cron-job.org API 失败 HTTP %s: %s" % (e.code, body[:500]))
    except Exception as e:
        raise SystemExit("cron-job.org API 请求失败: %r" % (e,))


def build_job(github_token):
    return {
        "job": {
            "url": DISPATCH_URL,
            "enabled": True,
            "saveResponses": True,
            "title": TITLE,
            "requestMethod": 1,  # POST
            "extendedData": {
                "headers": {
                    "Accept": "application/vnd.github+json",
                    "Authorization": "Bearer " + github_token,
                    "Content-Type": "application/json",
                    "X-GitHub-Api-Version": "2022-11-28",
                },
                "body": json.dumps({"ref": "main"}),
            },
            "schedule": {
                "timezone": "Asia/Shanghai",
                "expiresAt": 0,
                "hours": [8, 9, 10, 11, 12, 13, 14],
                "minutes": [35],
                "mdays": [-1],
                "months": [-1],
                "wdays": [-1],
            },
        }
    }


def main():
    api_key = require("CRONJOB_API_KEY")
    github_token = get_github_token()

    jobs = api("GET", "/jobs", api_key).get("jobs", [])
    existing = next((j for j in jobs if j.get("title") == TITLE), None)

    if existing:
        job_id = existing["jobId"]
        api("PATCH", "/jobs/%s" % job_id, api_key, build_job(github_token))
        action = "updated"
    else:
        result = api("PUT", "/jobs", api_key, build_job(github_token))
        job_id = result.get("jobId")
        action = "created"

    print("cron-job.org job %s: jobId=%s" % (action, job_id))

    try:
        history = api("GET", "/jobs/%s/history" % job_id, api_key)
        predictions = history.get("predictions", [])
        if predictions:
            import datetime
            print("下次执行时间（北京时间）：")
            for ts in predictions[:3]:
                print("  " + datetime.datetime.fromtimestamp(ts, datetime.timezone(datetime.timedelta(hours=8))).strftime("%Y-%m-%d %H:%M:%S"))
    except Exception:
        pass


if __name__ == "__main__":
    main()
