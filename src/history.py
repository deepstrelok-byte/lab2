import json
import shutil
from pathlib import Path
from src.logger import log_info, log_error

history_file = Path(".history")
trash_dir = Path(".trash")

def _load_history():
    if history_file.exists():
        try:
            with open(history_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return []
    return []

def _save_history(history):
    with open(history_file, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2)

def add_history(command):
    """Добавление команды в историю"""
    history = _load_history()
    history.append(command)
    _save_history(history)

def show_history():
    """Вывод последних команд"""
    history = _load_history()
    if not history:
        print("История пуста")
        return
    for i, cmd in enumerate(history[-20:], start=1):
        print(f"{i}: {cmd}")

def register_undo(action, src=None, dst=None):
    """Регистрирует действие для возможности undo"""
    record = {"action": action}
    if src:
        record["src"] = str(src)
    if dst:
        record["dst"] = str(dst)

    history = []
    if history_file.exists():
        try:
            with open(history_file, "r", encoding="utf-8") as f:
                history = json.load(f)
                if isinstance(history, list):
                    history = []
        except Exception:
            history = []

    history.append(record)

    with open(history_file, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2)

    log_info(f"registered undo: {record}")

def undo_last():
    """Отмена последней операции (cp, mv, rm)"""
    if not history_file.exists():
        print("Нечего отменять")
        return

    try:
        with open(history_file, "r", encoding="utf-8") as f:
            history = json.load(f)
    except Exception:
        history = []

    # оставляем только корректные dict-записи
    history = [h for h in history if isinstance(h, dict)]

    if not history:
        print("Нечего отменять")
        return

    last = history.pop()

    # сохраняем очищенную историю обратно
    with open(history_file, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)

    try:
        action = last.get("action")
        src = Path(last.get("src", ""))
        dst = Path(last.get("dst", "")) if "dst" in last else None

        if action == "rm":
            if trash_dir.exists():
                restored = False
                for item in trash_dir.iterdir():
                    target = Path.cwd() / item.name
                    shutil.move(str(item), str(target))
                    restored = True
                if restored:
                    print("Undo rm: файлы восстановлены из .trash")
                else:
                    print("Trash folder is empty")
            else:
                print("Trash folder not found")

        elif action == "cp":
            if src.exists():
                if src.is_dir():
                    shutil.rmtree(src)
                else:
                    src.unlink()
                print(f"Undo cp: удалён {src}")
            else:
                print(f"Undo cp: {src} не найден")

        elif action == "mv":
            if dst and dst.exists():
                shutil.move(str(dst), str(src))
                print(f"Undo mv: перемещён обратно {dst} → {src}")
            else:
                print("Undo mv: не найден целевой файл")

        else:
            print(f"Неизвестное действие: {action}")

        log_info(f"undo {action}")

    except Exception as e:
        print(f"ERROR during undo: {e}")
        log_error(str(e))