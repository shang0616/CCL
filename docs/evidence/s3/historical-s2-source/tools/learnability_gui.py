"""Small local study UI, pinned to S0; this is not the CCL editor or language product."""
from pathlib import Path
import hashlib
import json
import subprocess
import threading
import time
import tkinter as tk
from tkinter import messagebox, simpledialog
import learnability_session as study

WORK = study.WORK
base = study.prepare()
binary = WORK / "ccl-pinned.exe"
if hashlib.sha256(binary.read_bytes()).hexdigest() != base["binary_sha256"]:
    raise SystemExit("Pinned binary changed")
store = WORK / "session-gui.json"
state = json.loads(store.read_text(encoding="utf-8")) if store.exists() else dict(
    participant="U001", locale="zh-CN", experience=base["experience"], compiler_commit=base["compiler_commit"],
    binary_sha256=base["binary_sha256"], interface="local study UI; not CCL CLI-only usability",
    status="waiting for first participant action", tasks={}, completed=[], learnability_goal_validated=False,
    clock="wall time from first action in each task; idle unknown; no active-time inference")
index = len(state["completed"])
started = None
busy = False


def persist():
    store.write_text(json.dumps(state, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")


def record():
    global started
    task = study.TASKS[index][0]
    if started is None:
        started = time.monotonic()
    return state["tasks"].setdefault(task, dict(attempts=[], help_events=[], elapsed_wall_seconds=0))


def current_file():
    return WORK / ("错误练习.cclng" if index==5 else "数据复用.cclng" if index==6 else "练习.cclng")


def load():
    if index >= len(study.TASKS):
        instruction.set("本轮任务结束。请回到聊天，告诉我已完成或还有哪里困难。")
        run_button.config(state="disabled")
        next_button.config(state="disabled")
        return
    task, text, _ = study.TASKS[index]
    instruction.set(task + " / 7　" + text)
    editor.delete("1.0", "end")
    editor.insert("1.0", current_file().read_text(encoding="utf-8"))
    output.config(state="normal")
    output.delete("1.0", "end")
    output.insert("1.0", "第一步：点击下面的“运行程序”。" if index==0 else "修改上面的文字后，点击“运行程序”。")
    output.config(state="disabled")


def show(text):
    output.config(state="normal")
    output.delete("1.0", "end")
    output.insert("1.0", text)
    output.config(state="disabled")


def run_program():
    global busy
    if busy:
        return
    rec = record()
    source = editor.get("1.0", "end-1c")
    file = current_file()
    file.write_text(source, encoding="utf-8")
    source_bytes = file.read_bytes()
    task, _, expected = study.TASKS[index]
    n = len(rec["attempts"])+1
    (WORK / (task+"-gui-"+str(n)+".cclng")).write_bytes(source_bytes)
    busy = True
    run_button.config(state="disabled")
    show("正在运行……")
    def work():
        t = time.perf_counter()
        try:
            p = subprocess.run([str(binary), "run", str(file), "--locale", "zh-CN", "--json"],
                capture_output=True, encoding="utf-8", errors="replace", timeout=20,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            try:
                data = json.loads(p.stdout)
            except json.JSONDecodeError:
                data = {}
            result = dict(at_utc=study.stamp(), exit_code=p.returncode, output=data.get("output"),
                diagnostic=data.get("diagnostic") or data.get("fault"),
                expected_output_matches=p.returncode==0 and data.get("output")==expected,
                source_sha256=hashlib.sha256(source_bytes).hexdigest(), source_hash_representation="raw file bytes",
                cli_wall_seconds=time.perf_counter()-t,
                stdout=p.stdout, stderr=p.stderr)
            result["structure"] = study.extra_criteria(task, file, binary) if p.returncode==0 else {"met":False}
            result["task_requirements_match"] = result["expected_output_matches"] and result["structure"]["met"]
        except Exception as e:
            result = dict(at_utc=study.stamp(), launcher_error=str(e), expected_output_matches=False)
        root.after(0, lambda: finish_run(result, rec, source_bytes))
    threading.Thread(target=work, daemon=True).start()


def finish_run(result, rec, source_bytes):
    global busy
    rec["attempts"].append(result)
    state["status"] = "in progress"
    diagnostic = result.get("diagnostic")
    text = "\n".join(result.get("output") or [])
    if diagnostic:
        prefix = source_bytes[:diagnostic["span"]["start"]].decode("utf-8", errors="replace")
        line = prefix.count("\n")+1
        text += "\n提示："+diagnostic["message"]+"\n请查看第"+str(line)+"行。"
        text += "\n错误编号："+diagnostic["code"]
    if result.get("launcher_error"):
        text += result["launcher_error"]
    if result["expected_output_matches"] and not result.get("task_requirements_match",False):
        text += "\n输出数字相同，但本题还要求自己定义函数，并由主程序调用两次。"
    text += "\n\n"+("本题输出及自动检查符合预期。" if result.get("task_requirements_match",False) else "还没完成本题要求，可以继续修改，也可以求助。")
    show(text)
    busy = False
    run_button.config(state="normal")
    persist()


def help_me():
    rec = record()
    question = simpledialog.askstring("记录困难", "请写下看不懂的地方（然后可回聊天向我求助）：", parent=root)
    if question is not None:
        rec["help_events"].append(dict(at_utc=study.stamp(), question=question))
        persist()


def next_task():
    global index, started
    if busy or index >= len(study.TASKS):
        return
    rec = record()
    done = bool(rec["attempts"] and rec["attempts"][-1].get("task_requirements_match",False))
    if not done and not messagebox.askyesno("如实记录", "本题还没有成功运行的记录。要记为“暂时做不到”并继续吗？"):
        return
    note = simpledialog.askstring("本题感受", "哪里困难、是否休息或得到其他帮助？可留空。", parent=root)
    rec["elapsed_wall_seconds"] += time.monotonic()-started
    rec["participant_note"] = note
    rec["completed_with_expected_output"] = done
    state["completed"].append(study.TASKS[index][0])
    index += 1
    started = time.monotonic()
    if index == len(study.TASKS):
        state["status"] = "participant ended tasks; analysis pending"
    persist()
    load()


def close():
    if started is not None and index < len(study.TASKS):
        record()["elapsed_wall_seconds"] += time.monotonic()-started
    state["status"] = "paused by participant" if index<len(study.TASKS) else state["status"]
    persist()
    root.destroy()


root = tk.Tk()
root.title("CCL 中文编程体验 · 先点运行程序")
root.geometry("980x730")
root.minsize(780, 600)
instruction = tk.StringVar()
tk.Label(root, textvariable=instruction, font=("Microsoft YaHei UI", 13), wraplength=930, justify="left", padx=18, pady=16).pack(fill="x")
editor = tk.Text(root, font=("Microsoft YaHei UI", 13), height=15, undo=True, padx=12, pady=10)
editor.pack(fill="both", expand=True, padx=18)
buttons = tk.Frame(root)
buttons.pack(fill="x", padx=18, pady=12)
run_button = tk.Button(buttons, text="运行程序", command=run_program, font=("Microsoft YaHei UI", 13), width=14)
run_button.pack(side="left")
tk.Button(buttons, text="这里看不懂 / 求助", command=help_me, font=("Microsoft YaHei UI", 11)).pack(side="left", padx=10)
next_button = tk.Button(buttons, text="本题结束，继续", command=next_task, font=("Microsoft YaHei UI", 11))
next_button.pack(side="right")
output = tk.Text(root, font=("Microsoft YaHei UI", 12), height=10, padx=12, pady=10)
output.pack(fill="both", expand=True, padx=18, pady=(0, 18))
root.protocol("WM_DELETE_WINDOW", close)
load()
persist()
root.mainloop()
