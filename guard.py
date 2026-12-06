# -*- coding: utf-8 -*-
"""独立巡检器：检查当天三条推送是否成功，缺哪条就补触发哪条。

由 cron-job.org 每小时外部触发，不依赖 GitHub Actions 自带调度。
推送脚本只有在 Server酱 API 明确返回 code=0 后才会写 .push_state.json，
所以这里读到的状态就是真实送达状态。
"""
import os
import datetime
import subprocess

from push_state import is_pushed

TZ = datetime.timezone(datetime.timedelta(hours=8))

# (状态键, workflow 文件名, 计划北京时间小时, 分钟)
JOBS = [
    ("health", "daily.yml", 8, 30),
    ("hot", "hot.yml", 10, 0),
    ("policy", "policy.yml", 10, 30),
]


def main():
    now = datetime.datetime.now(TZ)
    today = now.date()
    repo = os.environ.get("GITHUB_REPOSITORY", "lijianjun0424/health-gazette")
    force = os.environ.get("GUARD_FORCE", "").lower() in ("1", "true", "yes")

    print("GUARD CHECK at %s, repo=%s" % (now.isoformat(), repo))

    for key, workflow, hour, minute in JOBS:
        if is_pushed(key, today):
            print("[%s] already pushed today, skip." % key)
            continue

        target = datetime.datetime.combine(today, datetime.time(hour, minute), TZ)
        if not force and now < target:
            print("[%s] not due yet (target %s), skip." % (key, target.strftime("%H:%M")))
            continue

        print("[%s] MISSING -> dispatch %s" % (key, workflow))
        result = subprocess.run(
            ["gh", "workflow", "run", workflow, "--repo", repo],
            capture_output=True,
            text=True,
            env=os.environ.copy(),
        )
        print("  gh exit=%s stdout=%s stderr=%s" % (
            result.returncode,
            (result.stdout or "").strip()[:300],
            (result.stderr or "").strip()[:300],
        ))

    print("GUARD DONE")


if __name__ == "__main__":
    main()
