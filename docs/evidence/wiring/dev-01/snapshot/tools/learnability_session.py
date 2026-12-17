"""Local, opt-in human task recorder. Setup checks are never participant data."""
from pathlib import Path
import argparse
import datetime as dt
import hashlib
import json
import shutil
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "target/learnability/U001"
TASKS = [
    ("T1", "原样运行，找到程序输出的总和。预期输出6。", ["6"]),
    ("T2", "把数组改为[2, 4, 6]，运行并输出总和12。", ["12"]),
    ("T3", "对同一数组连续求和两次，再输出长度。预期依次12、12、3。", ["12", "12", "3"]),
    ("T4", "把求和拆进自己定义的函数，由主程序调用两次，最后输出长度。预期仍为12、12、3。", ["12", "12", "3"]),
    ("T5", "保留第一次求和输出；把首项改为10，再求和并输出长度。预期依次12、20、3。", ["12", "20", "3"]),
    ("T6", "修复错误练习中的修改操作。先运行看诊断，再修复；预期输出15。", ["15"]),
    ("T7", "数据复用练习把数组交给函数后还想读取它。先看诊断；请让两次读取都能执行且不深复制数组。可改函数参数及调用。预期输出6、3。", ["6", "3"]),
]
SOURCES = {
    "练习.cclng": "#!ccl locale=zh-CN\n函数 主程序():\n    令 数据 = [1, 2, 3]\n    输出(总和(数据))\n",
    "错误练习.cclng": "#!ccl locale=zh-CN\n函数 主程序():\n    变量 数据 = [1, 2, 3]\n    写入项(数据, 0, 10)\n    输出(总和(数据))\n",
    "数据复用.cclng": "#!ccl locale=zh-CN\n函数 计算总和(消费 数据: 数组<整数>) -> 整数:\n    返回 总和(数据)\n\n函数 主程序():\n    令 数据 = [1, 2, 3]\n    输出(计算总和(消费 数据))\n    输出(长度(数据))\n",
}


def stamp():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def save(state):
    (WORK / "session.json").write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def extra_criteria(task, file, binary):
    """Output equality alone cannot establish that a function was decomposed."""
    if task != "T4":
        return {"met": True, "scope": "no additional automatic structure check; manual review still applies"}
    result = subprocess.run([str(binary), "emit-ir", str(file), "--locale", "zh-CN"],
        capture_output=True, encoding="utf-8", timeout=20,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if result.returncode:
        return {"met": False, "reason": "could not inspect compiler-produced IR"}
    program = json.loads(result.stdout)
    entry = program["functions"][program["entry"]]
    calls = [i["op"]["Call"]["target"]["User"] for b in entry["blocks"] for i in b["instructions"]
             if "Call" in i["op"] and "User" in i["op"]["Call"]["target"]]
    return {"met": len(program["functions"]) >= 2 and len(calls) >= 2,
            "user_calls_in_entry": len(calls), "function_count": len(program["functions"]),
            "reason": "T4 requires a user function called twice; same printed numbers are insufficient"}


def prepare():
    WORK.mkdir(parents=True, exist_ok=True)
    state_path = WORK / "session.json"
    if state_path.exists():
        return json.loads(state_path.read_text(encoding="utf-8"))
    binary = ROOT / "target/debug/ccl.exe"
    if not binary.exists():
        raise SystemExit("先构建S0：tools/cargo.ps1 build --locked")
    shutil.copyfile(binary, WORK / "ccl-pinned.exe")
    for name, source in SOURCES.items():
        (WORK / name).write_text(source, encoding="utf-8")
    state = dict(participant="U001", locale="zh-CN", experience="self-reported almost no programming",
                 status="prepared; not started", compiler_commit="6f95d041a4186c511f05798c1caddba96f543018903ffab632c7c7b89e080861",
                 binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),
                 clock="elapsed wall time per task; idle time unknown; not active work time",
                 evidence_kind="actual human inputs and recorded CLI attempts; not agent simulation",
                 completed=[], tasks={}, events=[], learnability_goal_validated=False)
    save(state)
    return state


def participate():
    state = prepare()
    binary = WORK / "ccl-pinned.exe"
    if hashlib.sha256(binary.read_bytes()).hexdigest() != state["binary_sha256"]:
        raise SystemExit("固定的体验程序哈希已变，停止记录。")
    state["status"] = "in progress"
    state.setdefault("started_at_utc", stamp())
    print("本地匿名任务U001。中断/休息可选q；恢复时不计暂停间隔。")
    print("说明：", ROOT / "docs/learnability/zh-CN-tasks-v1.md")
    for task, instruction, expected in TASKS:
        if task in state["completed"]:
            continue
        filename = "错误练习.cclng" if task == "T6" else "数据复用.cclng" if task == "T7" else "练习.cclng"
        file = WORK / filename
        record = state["tasks"].setdefault(task, dict(instruction=instruction, expected=expected,
            attempts=[], help_requests=[], elapsed_wall_seconds=0, self_reported_complete=False))
        started = time.monotonic()
        print("\n" + task + "：" + instruction + "\n编辑并保存：" + str(file))
        while True:
            save(state)
            choice = input("回车=运行；d=完成本题；h=记录求助；q=暂停退出：").strip().lower()
            if choice == "q":
                record["elapsed_wall_seconds"] += time.monotonic() - started
                state["status"] = "paused by participant"
                save(state)
                return
            if choice == "h":
                record["help_requests"].append(dict(at_utc=stamp(), question=input("记录问题（然后可在聊天中求助）：")))
                continue
            if choice == "d":
                record["elapsed_wall_seconds"] += time.monotonic() - started
                record["difficulty"] = input("哪里困难、是否休息过、是否得到其他帮助（可留空）：")
                record["self_reported_complete"] = True
                last = record["attempts"][-1] if record["attempts"] else {}
                record["last_recorded_output_matches"] = last.get("expected_output_matches", False)
                record["last_recorded_task_requirements_match"] = last.get("task_requirements_match",False)
                state["completed"].append(task)
                state["events"].append(dict(event="participant marked complete", task=task, at_utc=stamp()))
                save(state)
                break
            if choice:
                print("请输入回车、d、h或q。")
                continue
            n = len(record["attempts"]) + 1
            prefix = WORK / (task + "-" + str(n))
            data = file.read_bytes()
            prefix.with_suffix(".cclng").write_bytes(data)
            t = time.perf_counter()
            result = subprocess.run([str(binary), "run", str(file), "--locale", "zh-CN", "--json"],
                                    capture_output=True, encoding="utf-8", errors="replace", timeout=20)
            duration = time.perf_counter() - t
            prefix.with_suffix(".stdout.log").write_text(result.stdout, encoding="utf-8")
            prefix.with_suffix(".stderr.log").write_text(result.stderr, encoding="utf-8")
            try:
                outcome = json.loads(result.stdout)
            except json.JSONDecodeError:
                outcome = {}
            diagnostic = outcome.get("diagnostic") or outcome.get("fault")
            print("\n".join(outcome.get("output", [])))
            if diagnostic:
                print(diagnostic["code"] + ": " + diagnostic["message"])
                offset = diagnostic.get("span", {}).get("start", 0)
                prefix_text = data[:offset].decode("utf-8", errors="replace")
                line = prefix_text.count("\n") + 1
                col = len(prefix_text.rsplit("\n", 1)[-1]) + 1
                print(str(file) + ":" + str(line) + ":" + str(col))
                lines = data.decode("utf-8", errors="replace").splitlines()
                if line <= len(lines):
                    print(lines[line - 1])
                    print(" " * (col - 1) + "^")
            if result.stderr:
                print(result.stderr)
            structure = extra_criteria(task, file, binary) if result.returncode == 0 else {"met": False}
            good = result.returncode == 0 and outcome.get("output") == expected and structure["met"]
            print("输出及本题自动检查符合预期：", "是" if good else "否（可继续修改）")
            record["attempts"].append(dict(at_utc=stamp(), exit_code=result.returncode,
                diagnostic=diagnostic, output=outcome.get("output"), source_sha256=hashlib.sha256(data).hexdigest(),
                cli_wall_seconds=duration, expected_output_matches=outcome.get("output")==expected,
                task_requirements_match=good, structure=structure, snapshot=prefix.name))
    state["status"] = "participant completed task session; analysis pending"
    state["finished_at_utc"] = stamp()
    save(state)
    print("任务记录已保存在", WORK / "session.json", "。请在聊天中告诉我已完成。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "participate"], default="participate", nargs="?")
    args = parser.parse_args()
    if args.action == "prepare":
        prepare()
        print("仅准备任务，尚未开始用户计时：", WORK)
    else:
        participate()
