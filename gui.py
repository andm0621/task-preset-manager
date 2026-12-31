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
  if "completed" not in data:
    data["completed"] = []
  return data


def save_data(data):
  with open(FILE_PATH, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)


class ScrollableFrame(tk.Frame):
  """中身が増えてもスクロールできるフレーム"""

  def __init__(self, parent, height=180, *args, **kwargs):
    super().__init__(parent, *args, **kwargs)
    self.canvas = tk.Canvas(
        self, height=height, highlightthickness=1, highlightbackground="#ccc"
    )
    self.scrollbar = tk.Scrollbar(
        self, orient="vertical", command=self.canvas.yview
    )
    self.inner = tk.Frame(self.canvas)

    self.inner.bind(
        "<Configure>",
        lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
    )
    self.canvas_window = self.canvas.create_window(
        (0, 0), window=self.inner, anchor="nw"
    )
    self.canvas.bind(
        "<Configure>",
        lambda e: self.canvas.itemconfig(self.canvas_window, width=e.width),
    )

    self.canvas.configure(yscrollcommand=self.scrollbar.set)
    self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)


class TaskApp:

  def __init__(self, root):
    self.root = root
    self.root.title("タスク管理（テンプレート機能つき）")
    self.root.geometry("500x600")

    self.data = load_data()

    # --- 1. タスク入力エリア ---
    input_frame = tk.Frame(root)
    input_frame.pack(pady=10, padx=10, fill=tk.X)

    self.task_entry = tk.Entry(input_frame, font=("Meiryo", 11))
    self.task_entry.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 5))
    self.task_entry.bind("<Return>", lambda event: self.add_task())

    tk.Button(input_frame, text="タスク追加", command=self.add_task).pack(
        side=tk.RIGHT
    )

    # --- 2. 現在のタスク一覧（各行に終了・削除ボタン） ---
    task_header = tk.Frame(root)
    task_header.pack(fill=tk.X, padx=10)
    tk.Label(
        task_header, text="【現在のタスク一覧】", font=("Meiryo", 10, "bold")
    ).pack(side=tk.LEFT)
    tk.Button(
        task_header, text="終了したタスク", command=self.show_completed_tasks
    ).pack(side=tk.RIGHT)

    self.task_list_frame = ScrollableFrame(root, height=220)
    self.task_list_frame.pack(pady=5, padx=10, fill=tk.BOTH, expand=True)

    # --- 3. セット（テンプレート）エリア（各行に呼び出すボタン） ---
    tpl_header = tk.Frame(root)
    tpl_header.pack(fill=tk.X, padx=10, pady=(10, 0))
    tk.Label(
        tpl_header,
        text="【セット（テンプレート）一覧】",
        font=("Meiryo", 10, "bold"),
    ).pack(side=tk.LEFT)
    tk.Button(
        tpl_header, text="新しいセットを作成", command=self.create_template
    ).pack(side=tk.RIGHT)

    self.template_list_frame = ScrollableFrame(root, height=160)
    self.template_list_frame.pack(pady=5, padx=10, fill=tk.X)

    self.refresh_lists()

  def refresh_lists(self):
    """現在のタスク一覧とテンプレート一覧を再描画する"""
    # 現在のタスク一覧をクリア
    for widget in self.task_list_frame.inner.winfo_children():
      widget.destroy()

    if not self.data["tasks"]:
      tk.Label(
          self.task_list_frame.inner,
          text="タスクはありません。",
          font=("Meiryo", 10),
          fg="gray",
      ).pack(anchor=tk.W, padx=8, pady=6)
    else:
      for idx, task in enumerate(self.data["tasks"]):
        row = tk.Frame(self.task_list_frame.inner, pady=2)
        row.pack(fill=tk.X, padx=5)

        tk.Label(row, text=task, font=("Meiryo", 11), anchor="w").pack(
            side=tk.LEFT, fill=tk.X, expand=True
        )
        # lambda i=idx: でその行の番号を正しくボタンに覚えさせる
        tk.Button(
            row, text="削除", command=lambda i=idx: self.delete_task(i), width=5
        ).pack(side=tk.RIGHT, padx=(2, 0))
        tk.Button(
            row,
            text="終了",
            command=lambda i=idx: self.complete_task(i),
            width=5,
        ).pack(side=tk.RIGHT, padx=2)

    # テンプレート一覧をクリア
    for widget in self.template_list_frame.inner.winfo_children():
      widget.destroy()

    if not self.data["templates"]:
      tk.Label(
          self.template_list_frame.inner,
          text="セットはありません。",
          font=("Meiryo", 10),
          fg="gray",
      ).pack(anchor=tk.W, padx=8, pady=6)
    else:
      for name, items in self.data["templates"].items():
        row = tk.Frame(self.template_list_frame.inner, pady=2)
        row.pack(fill=tk.X, padx=5)

        tk.Label(
            row,
            text=f"{name} ({len(items)}件)",
            font=("Meiryo", 10),
            anchor="w",
        ).pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Button(
            row,
            text="呼び出す",
            command=lambda n=name: self.apply_template(n),
            width=8,
        ).pack(side=tk.RIGHT)

  def add_task(self):
    title = self.task_entry.get().strip()
    if not title:
      return
    self.data["tasks"].append(title)
    save_data(self.data)
    self.task_entry.delete(0, tk.END)
    self.refresh_lists()

  def complete_task(self, idx):
    """指定した行のタスクを一覧から消し、終了したタスクに保存する"""
    done_task = self.data["tasks"].pop(idx)
    self.data["completed"].append(done_task)
    save_data(self.data)
    self.refresh_lists()

  def delete_task(self, idx):
    """指定した行のタスクを削除する"""
    self.data["tasks"].pop(idx)
    save_data(self.data)
    self.refresh_lists()

  def show_completed_tasks(self):
    """終了したタスクの一覧を別ウィンドウで表示し、各行の右端から復元できるようにする"""
    win = tk.Toplevel(self.root)
    win.title("終了したタスク一覧")
    win.geometry("420x340")

    tk.Label(win, text="【過去に終了したタスク】", font=("Meiryo", 10, "bold")).pack(
        anchor=tk.W, padx=10, pady=(10, 5)
    )

    completed_frame = ScrollableFrame(win, height=220)
    completed_frame.pack(padx=10, pady=5, fill=tk.BOTH, expand=True)

    def refresh_completed():
      for widget in completed_frame.inner.winfo_children():
        widget.destroy()
      if not self.data["completed"]:
        tk.Label(
            completed_frame.inner,
            text="終了したタスクはまだありません。",
            font=("Meiryo", 10),
            fg="gray",
        ).pack(anchor=tk.W, padx=8, pady=6)
      else:
        for idx, task in enumerate(self.data["completed"]):
          row = tk.Frame(completed_frame.inner, pady=2)
          row.pack(fill=tk.X, padx=5)

          tk.Label(row, text=task, font=("Meiryo", 11), anchor="w").pack(
              side=tk.LEFT, fill=tk.X, expand=True
          )
          tk.Button(
              row, text="復元", command=lambda i=idx: restore_task(i), width=6
          ).pack(side=tk.RIGHT)

    def restore_task(idx):
      restored_task = self.data["completed"].pop(idx)
      self.data["tasks"].append(restored_task)
      save_data(self.data)
      self.refresh_lists()
      refresh_completed()

    refresh_completed()

    tk.Button(win, text="閉じる", command=win.destroy).pack(pady=(5, 10))

  def apply_template(self, name):
    self.data["tasks"].extend(self.data["templates"][name])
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