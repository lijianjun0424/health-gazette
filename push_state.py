# -*- coding: utf-8 -*-
"""推送去重：同一任务同一天只推一次，防止多备份时间点重复推送。"""
import os
import json

BASE = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.path.join(BASE, ".push_state.json")


def should_push(key, today):
    """返回 True 表示今天还没推过（并立即标记），False 表示已推过。"""
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            state = json.load(f)
    except Exception:
        state = {}
    day = today.isoformat()
    if state.get(key) == day:
        return False
    state[key] = day
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False)
    return True
