# -*- coding: utf-8 -*-
"""巡检补发器：检查当天三条推送是否成功，缺哪条就【直接调用脚本补发】。

与旧版不同：旧版用 gh workflow run 去派发别的 workflow，那需要 GitHub
再调度一次（免费版可能跳过）；新版在本次运行内直接执行推送脚本，
一次触发就能把当天所有到点但未成功送达的推送补齐。

推送脚本只有在 Server酱 API 明确返回 code=0 后才写 .push_state.json，
所以这里读到的状态就是真实送达状态， Success 才记账。
"""
import os
import sys
import datetime
import subprocess

from push_state import is_pushed

TZ = datetime.timezone(datetime.timedelta(hours=8))
BASE = os.path.dirname(os.path.abspath(__file__))

# (状态键, 脚本文件名, 计划北京时间小时, 分钟)
JOBS = [
    ("health", "daily.py", 8, 30),
    ("hot", "daily_hot.py", 10, 0),
    ("policy", "daily_policy.py", 10, 30),
]


def run_script(script):
    """直接运行推送脚本，返回进程退出码。"""
    path = os.path.join(BASE, script)
    env = os.environ.copy()
    env.setdefault("TZ", "Asia/Shanghai")
    try:
        result = subprocess.run(
            [sys.executable, path],
            cwd=BASE,
            env=env,
            capture_output=True,
            text=True,
            timeout=600,
        )
        print((result.stdout or "").strip()[:1500])
        if result.stderr:
            print("STDERR:", (result.stderr or "").strip()[:600])
        return result.returncode
    except Exception as e:
        print("RUN FAILED:", repr(e))
        return -1


def main():
    now = datetime.datetime.now(TZ)
    today = now.date()
    force = os.environ.get("GUARD_FORCE", "").lower() in ("1", "true", "yes")

    print("GUARD CHECK at %s" % now.isoformat())

    for key, script, hour, minute in JOBS:
        if is_pushed(key, today):
            print("[%s] already pushed today, skip." % key)
            continue

        target = datetime.datetime.combine(today, datetime.time(hour, minute), TZ)
        if not force and now < target:
            print("[%s] not due yet (target %s), skip." % (key, target.strftime("%H:%M")))
            continue

        print("[%s] MISSING -> running %s directly" % (key, script))
        code = run_script(script)
        if is_pushed(key, today):
            print("[%s] REPAIRED OK (exit=%s)." % (key, code))
        else:
            print("[%s] STILL MISSING (exit=%s), will retry next hour." % (key, code))

    print("GUARD DONE")


if __name__ == "__main__":
    main()
