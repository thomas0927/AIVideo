#!/usr/bin/env python3
"""抖音创作者中心登录状态管理 (2026-10-15 起)。

背景: 抖音会话曾多次被误判"隔夜失效", worker 的被动结论与用户实际状态不一致
(2026-10-15 用户指出登录并未过期)。本脚本把"登录是否有效"变成主动探测 +
本地状态机, 不再凭感觉下结论。

敏感信息永不进仓库:
- 状态文件默认 ~/.config/douyin-login/session.json (可用环境变量
  DOUYIN_SESSION_FILE 覆盖), 只记录 {account, last_check, state, note},
  不含任何 token / cookie / 二维码数据。
- .gitignore 已覆盖本地状态文件 pattern, 双保险。

用法 (由 agent 执行, 因为只有 agent 能驱动浏览器做探测):
  python3 scripts/douyin_login.py status
      查看上次探测时间与结论。
  python3 scripts/douyin_login.py check
      打印本次必须执行的浏览器探测步骤。agent 按步骤执行后,
      用 record 回写结论。
  python3 scripts/douyin_login.py record --state ok|expired [--note TEXT]
      回写探测结论。

过期后的重新获取流程 (代码层面能做到的上限):
  1. record --state expired 之后, 当天所有抖音发布必须暂停, 不得重试发布。
  2. agent 在聊天里明确请用户扫码重新登录 —— 二维码只能用户手机扫,
     任何代码都绕不过这一步, 本脚本不会假装能自动重登。
  3. 用户确认已扫码后, agent 重新执行 check 探测,
     record --state ok 后再继续发布。

探测判断标准 (目标页 https://creator.douyin.com/creator-micro/content/manage):
  ok      = 页面显示作品管理列表 / 数据面板等已登录 UI, 无登录墙。
  expired = 出现扫码 / 手机号登录页, 或被重定向到 passport.douyin.com 等登录域。
"""
import argparse
import datetime
import json
import os
import sys

MANAGE_URL = "https://creator.douyin.com/creator-micro/content/manage"


def state_path():
    return os.path.expanduser(
        os.environ.get("DOUYIN_SESSION_FILE", "~/.config/douyin-login/session.json"))


def load_state(path):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return {"account": None, "last_check": None, "state": "unknown", "note": ""}


def save_state(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


def cmd_status(_args):
    path = state_path()
    st = load_state(path)
    print(f"state file: {path}")
    print(json.dumps(st, ensure_ascii=False, indent=2))


def cmd_check(_args):
    print(f"""PROBE (agent 必须用浏览器执行, 不能跳过):
1. 打开 {MANAGE_URL}
2. 只报告实际看到的页面元素, 不要猜测:
   - ok: 作品管理列表 / 数据面板等已登录 UI, 无登录墙
   - expired: 扫码 / 手机号登录页, 或被重定向到 passport.douyin.com 等登录域
3. 回写结论:
   python3 scripts/douyin_login.py record --state ok|expired [--note TEXT]

EXPIRED 处理 (严格执行):
- 当天所有抖音发布暂停, 不得重试发布。
- 在聊天里请用户扫码重新登录 (二维码只能用户手机扫, 代码绕不过)。
- 用户确认已扫码后, 重新执行本探测, record --state ok 后再继续发布。
""")


def cmd_record(args):
    if args.state not in ("ok", "expired"):
        print("ERROR: --state must be ok|expired", file=sys.stderr)
        sys.exit(1)
    path = state_path()
    st = load_state(path)
    st.update({
        "account": "姜胡说二手商人 (32368603537)",
        "last_check": datetime.datetime.now(
            datetime.timezone(datetime.timedelta(hours=8))).strftime(
                "%Y-%m-%d %H:%M:%S CST"),
        "state": args.state,
        "note": args.note or "",
    })
    save_state(path, st)
    print(f"recorded: {args.state} -> {path}")
    if args.state == "expired":
        print("ACTION REQUIRED: 抖音发布已暂停, 请用户扫码重新登录后重新探测。")


def main():
    ap = argparse.ArgumentParser(description="抖音登录状态管理")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status", help="查看上次探测结论")
    sub.add_parser("check", help="打印浏览器探测步骤")
    rec = sub.add_parser("record", help="回写探测结论")
    rec.add_argument("--state", required=True, choices=["ok", "expired"])
    rec.add_argument("--note", default="")
    args = ap.parse_args()
    {"status": cmd_status, "check": cmd_check, "record": cmd_record}[args.cmd](args)


if __name__ == "__main__":
    main()
