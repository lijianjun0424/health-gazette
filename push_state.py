# -*- coding: utf-8 -*-
"""推送去重：只有 Server酱 API 明确返回成功后才记账，避免失败被误判为已推送。"""
import os
import json

BASE = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.path.join(BASE, ".push_state.json")


def load_state():
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def is_pushed(key, today):
    """今天是否已经成功推送过。"""
    return load_state().get(key) == today.isoformat()


def mark_pushed(key, today):
    """记录今天成功推送。"""
    state = load_state()
    state[key] = today.isoformat()
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False)
    return True


# 兼容旧调用：只检查，不记账。调用方必须在推送成功后调用 mark_pushed。
def should_push(key, today):
    return not is_pushed(key, today)
