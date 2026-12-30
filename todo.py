import json
import os

# todo.py があるフォルダの tasks.json を安全に指すパス設定
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FILE_PATH = os.path.join(BASE_DIR, "tasks.json")


def load_data():
  """tasks.json からデータを読み込む（なければ空のデータを返す）"""
  if not os.path.exists(FILE_PATH):
    return {"tasks": [], "templates": {}}
  with open(FILE_PATH, "r", encoding="utf-8") as f:
    return json.load(f)


def save_data(data):
  """データを tasks.json に書き出して保存する"""
  with open(FILE_PATH, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)


def main():
  data = load_data()

  while True:
    print("\n=== タスク管理（テンプレート機能つき） ===")
    print("1: タスクを表示")
    print("2: タスクを追加")
    print("3: タスクを削除")
    print("4: セット（テンプレート）を作成")
    print("5: セットを呼び出して今のタスクに追加")
    print("6: 終了")

    choice = input("番号を選んでください: ")

    if choice == "1":
      print("\n【現在のタスク一覧】")
      if not data["tasks"]:
        print("タスクはありません。")
      else:
        for i, task in enumerate(data["tasks"], start=1):
          print(f"{i}. {task}")

    elif choice == "2":
      new_task = input("追加するタスク名: ").strip()
      if new_task:
        data["tasks"].append(new_task)
        save_data(data)
        print(f"「{new_task}」を追加して保存しました。")

    elif choice == "3":
      if not data["tasks"]:
        print("削除できるタスクがありません。")
        continue
      for i, task in enumerate(data["tasks"], start=1):
        print(f"{i}. {task}")
      num = input("削除するタスクの番号: ")
      if num.isdigit() and 1 <= int(num) <= len(data["tasks"]):
        removed = data["tasks"].pop(int(num) - 1)
        save_data(data)
        print(f"「{removed}」を削除しました。")
      else:
        print("正しい番号を入力してください。")

    elif choice == "4":
      name = input("作成するセット名（例：朝の準備）: ").strip()
      if not name:
        continue
      items = []
      print(
          "セットに入れるタスクを1つずつ入力してください（空のままEnterで完了）:"
      )
      while True:
        item = input("  - タスク: ").strip()
        if not item:
          break
        items.append(item)
      if items:
        data["templates"][name] = items
        save_data(data)
        print(f"セット「{name}」を {len(items)} 件で保存しました。")

    elif choice == "5":
      if not data["templates"]:
        print("保存されているセットがありません。先に4で作成してください。")
        continue
      names = list(data["templates"].keys())
      print("\n【保存されているセット一覧】")
      for i, name in enumerate(names, start=1):
        print(f"{i}. {name} ({len(data['templates'][name])}件)")
      num = input("呼び出すセットの番号: ")
      if num.isdigit() and 1 <= int(num) <= len(names):
        selected = names[int(num) - 1]
        added_tasks = data["templates"][selected]
        data["tasks"].extend(added_tasks)
        save_data(data)
        print(f"セット「{selected}」のタスクをすべて追加しました！")
      else:
        print("正しい番号を入力してください。")

    elif choice == "6":
      print("終了します。")
      break

    else:
      print("1〜6 の番号を入力してください。")


if __name__ == "__main__":
  main()