import json
import os
import tkinter as tk
from tkinter import messagebox, simpledialog

# gui.py があるフォルダの tasks.json を安全に指すパス設定
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FILE_PATH = os.path.join(BASE_DIR, "tasks.json")


def load_data():
  if not os.path.exists(FILE_PATH):
    return {"tasks": [], "completed": [], "templates": {}}
  with open(FILE_PATH, "r", encoding="utf-8") as f:
    data = json.load(f)
  # 既存の tasks.json に completed がない場合の対策
  if "completed" not in data:
    data["completed"] = []
  return data


def save_data(data):
  with open(FILE_PATH, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)


class TaskApp:

  def __init__(self, root):
    self.root = root
    self.root.title("タスク管理（テンプレート機能つき）")
    self.root.geometry("460x560")

    self.data = load_data()

    # --- 1. タスク入力エリア ---
    input_frame = tk.Frame(root)
    input_frame.pack(pady=10, padx=10, fill=tk.X)

    self.task_entry = tk.Entry(input_frame, font=("Meiryo", 11))
    self.task_entry.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 5))
    self.task_entry.bind("<Return>", lambda event: self.add_task())

    add_btn = tk.Button(input_frame, text="タスク追加", command=self.add_task)
    add_btn.pack(side=tk.RIGHT)

    # --- 2. 現在のタスク一覧 ---
    tk.Label(root, text="【現在のタスク一覧】", font=("Meiryo", 10, "bold")).pack(
        anchor=tk.W, padx=10
    )

    self.task_listbox = tk.Listbox(root, font=("Meiryo", 11), height=10)
    self.task_listbox.pack(pady=5, padx=10, fill=tk.BOTH, expand=True)

    # 削除・終了・履歴ボタンを横に並べるフレーム
    task_btn_frame = tk.Frame(root)
    task_btn_frame.pack(pady=(0, 12))

    tk.Button(
        task_btn_frame, text="選択したタスクを終了", command=self.complete_task
    ).pack(side=tk.LEFT, padx=4)
    tk.Button(
        task_btn_frame, text="選択したタスクを削除", command=self.delete_task
    ).pack(side=tk.LEFT, padx=4)
    tk.Button(
        task_btn_frame, text="終了したタスク", command=self.show_completed_tasks
    ).pack(side=tk.LEFT, padx=4)

    # --- 3. セット（テンプレート）エリア ---
    tk.Label(
        root,
        text="【セット（テンプレート）呼び出し・作成】",
        font=("Meiryo", 10, "bold"),
    ).pack(anchor=tk.W, padx=10)

    self.template_listbox = tk.Listbox(root, font=("Meiryo", 10), height=5)
    self.template_listbox.pack(pady=5, padx=10, fill=tk.X)

    tpl_btn_frame = tk.Frame(root)
    tpl_btn_frame.pack(pady=(0, 10))

    tk.Button(
        tpl_btn_frame,
        text="選択したセットを呼び出す",
        command=self.apply_template,
    ).pack(side=tk.LEFT, padx=5)
    tk.Button(
        tpl_btn_frame, text="新しいセットを作成", command=self.create_template
    ).pack(side=tk.LEFT, padx=5)

    self.refresh_lists()

  def refresh_lists(self):
    """画面のリスト表示を最新データに更新する"""
    self.task_listbox.delete(0, tk.END)
    for task in self.data["tasks"]:
      self.task_listbox.insert(tk.END, task)

    self.template_listbox.delete(0, tk.END)
    for name, items in self.data["templates"].items():
      self.template_listbox.insert(tk.END, f"{name} ({len(items)}件)")

  def add_task(self):
    title = self.task_entry.get().strip()
    if not title:
      return
    self.data["tasks"].append(title)
    save_data(self.data)
    self.task_entry.delete(0, tk.END)
    self.refresh_lists()

  def complete_task(self):
    """選択したタスクを一覧から消し、終了したタスクに保存する"""
    selection = self.task_listbox.curselection()
    if not selection:
      messagebox.showinfo("お知らせ", "終了するタスクを選んでください。")
      return
    idx = selection[0]
    done_task = self.data["tasks"].pop(idx)
    self.data["completed"].append(done_task)
    save_data(self.data)
    self.refresh_lists()

  def delete_task(self):
    selection = self.task_listbox.curselection()
    if not selection:
      messagebox.showinfo("お知らせ", "削除するタスクを選んでください。")
      return
    idx = selection[0]
    self.data["tasks"].pop(idx)
    save_data(self.data)
    self.refresh_lists()

  def show_completed_tasks(self):
    """終了したタスクの一覧を別ウィンドウで表示し、復元できるようにする"""
    win = tk.Toplevel(self.root)
    win.title("終了したタスク一覧")
    win.geometry("380x340")

    tk.Label(win, text="【過去に終了したタスク】", font=("Meiryo", 10, "bold")).pack(
        anchor=tk.W, padx=10, pady=(10, 5)
    )

    completed_listbox = tk.Listbox(win, font=("Meiryo", 11))
    completed_listbox.pack(padx=10, pady=5, fill=tk.BOTH, expand=True)

    def refresh_completed():
      completed_listbox.delete(0, tk.END)
      if not self.data["completed"]:
        completed_listbox.insert(tk.END, "終了したタスクはまだありません。")
      else:
        for task in self.data["completed"]:
          completed_listbox.insert(tk.END, task)

    def restore_task():
      if not self.data["completed"]:
        return
      selection = completed_listbox.curselection()
      if not selection:
        messagebox.showinfo("お知らせ", "復元するタスクを選んでください。")
        return
      idx = selection[0]
      restored_task = self.data["completed"].pop(idx)
      self.data["tasks"].append(restored_task)
      save_data(self.data)
      self.refresh_lists()
      refresh_completed()

    refresh_completed()

    btn_frame = tk.Frame(win)
    btn_frame.pack(pady=(5, 10))

    tk.Button(btn_frame, text="選択したタスクを復元", command=restore_task).pack(
        side=tk.LEFT, padx=5
    )
    tk.Button(btn_frame, text="閉じる", command=win.destroy).pack(
        side=tk.LEFT, padx=5
    )

  def apply_template(self):
    selection = self.template_listbox.curselection()
    if not selection:
      messagebox.showinfo("お知らせ", "呼び出すセットを選んでください。")
      return
    idx = selection[0]
    names = list(self.data["templates"].keys())
    selected_name = names[idx]
    self.data["tasks"].extend(self.data["templates"][selected_name])
    save_data(self.data)
    self.refresh_lists()

  def create_template(self):
    name = simpledialog.askstring(
        "セット作成", "セット名を入力してください（例：朝の準備）"
    )
    if not name or not name.strip():
      return
    raw_items = simpledialog.askstring(
        "タスク登録",
        f"「{name}」に入れるタスクをカンマ（,）区切りで入力してください\n例：歯磨き, ゴミ出し, カギ確認",
    )
    if not raw_items:
      return
    items = [item.strip() for item in raw_items.split(",") if item.strip()]
    if items:
      self.data["templates"][name.strip()] = items
      save_data(self.data)
      self.refresh_lists()


if __name__ == "__main__":
  root = tk.Tk()
  app = TaskApp(root)
  root.mainloop()