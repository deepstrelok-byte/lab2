import shutil
import datetime
from pathlib import Path
from .logger import log_info, log_error
from src.history import register_undo, add_history, show_history, undo_last, trash_dir

current_dir = Path.cwd()


def resolve_path(arg: str) -> Path: #Преобразует относительный путь в абсолютный
    path = Path(arg)
    return path if path.is_absolute() else (current_dir / path).resolve() # объединяет текущую рабочую директорию с относительным путем и преобразует в абсолютный


def cmd_ls(args): #Отображает список файлов и каталогов
    global current_dir
    try:
        path = resolve_path(args[0]) if args and args[0] != "-l" else current_dir

        if not path.exists():
            msg = "No such file or directory"
            log_error(msg)
            return
        for item in sorted(path.iterdir()):
            if "-l" in args:
                stat = item.stat()
                mtime = datetime.datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
                perms = oct(stat.st_mode)[-3:]
                print(f"{perms} {stat.st_size:>8} {mtime} {item.name}")
            else:
                print(item.name)
        log_info(f"ls {' '.join(args)}")
        add_history("ls " + " ".join(args))
    except Exception as e:
        log_error(str(e))


def cmd_cd(args): #Перемещаемся по директориям и каталогам
    global current_dir
    try:
        if not args:
            print("Usage: cd <path>")
            return
        target = args[0]
        if target == "~":
            new_path = Path.home()
        elif target == "..":
            new_path = current_dir.parent
        else:
            new_path = resolve_path(target)
        if new_path.exists() and new_path.is_dir():
            current_dir = new_path
            print(current_dir)
            log_info(f"cd {target}")
            add_history("cd " + " ".join(args))
        else:
            msg = "Directory not found"
            log_error(msg)
    except Exception as e:
        log_error(str(e))


def cmd_cat(args): #Выводим внутренности файла
    try:
        if not args:
            print("Usage: cat <filename>")
            return
        file_path = resolve_path(args[0])
        if not file_path.exists():
            msg = "File not found"
            log_error(msg)
            return
        if file_path.is_dir():
            msg = "Cannot read directory"
            log_error(msg)
            return
        print(file_path.read_text())
        log_info(f"cat {args[0]}")
        add_history("cat " + " ".join(args))
    except Exception as e:
        log_error(str(e))


def cmd_cp(args): #Копируем
    try:
        if len(args) < 2:
            print("Usage: cp <src> <dst>")
            return
        recursive = "-r" in args
        clean_args = [a for a in args if a != "-r"]
        src, dst = map(resolve_path, clean_args)
        if not src.exists():
            msg = "Source file not found"
            log_error(msg)
            return
        if src.is_dir() and not recursive:
            msg = "Use -r to copy directories"
            log_error(msg)
            return
        if src.is_dir():
            shutil.copytree(src, dst, dirs_exist_ok=True) # рекурсивно копирует всю структуру дира
        else:
            shutil.copy2(src, dst) #для файлов
        print("Copied!!!")
        register_undo("cp", src, dst)
        log_info(f"cp {' '.join(args)}")
        add_history("cp " + " ".join(args))
    except Exception as e:
        log_error(str(e))


def cmd_mv(args): #Перемещаем\переименовываем
    try:
        if len(args) != 2:
            print("Usage: mv <src> <dst>")
            return
        src, dst = map(resolve_path, args)
        if not src.exists():
            msg = "Source file not found"
            log_error(msg)
            return
        shutil.move(str(src), str(dst))

        print("Moved!!!")
        register_undo("mv", src, dst)
        log_info(f"mv {' '.join(args)}")
        add_history("mv " + " ".join(args))

    except Exception as e:
        log_error(str(e))


def cmd_rm(args):  # удаляем
    if not args:
        print("Usage: rm [-r] <path>")
        return

    recursive = "-r" in args
    paths = [a for a in args if a != "-r"]

    # Добавляем проверку на пустые пути после фильтрации флагов
    if not paths:
        print("Usage: rm [-r] <path>")
        return

    trash_dir = Path(".trash")
    trash_dir.mkdir(exist_ok=True)

    for path_str in paths:
        #path = Path(path_str).expanduser().resolve()
        path = resolve_path(path_str)
        if not path.exists():
            msg = f"No such file or directory: {path}"
            print(f"ERROR: {msg}")
            log_error(msg)
            continue

        if path in [Path("/"), Path("..").resolve()]:
            print("Operation not permitted")
            log_error(f"Attempt to remove protected path: {path}")
            continue

        try:
            target = trash_dir / path.name

            # Запрос подтверждения только для каталогов
            if path.is_dir():
                if not recursive:
                    print("Use -r to remove directories")
                    continue

                response = input(f"Remove directory '{path.name}'? [y/N]: ").strip().lower()
                if response not in ['y', 'yes']:
                    print("Operation cancelled.")
                    continue

            if path.is_dir():
                shutil.move(str(path), str(target))
            else:
                shutil.move(str(path), str(target))

            print(f"Moved to trash: {path.name}")
            log_info(f"rm {path} -> {target}")
            register_undo("rm", str(path))

        except Exception as e:
            log_error(str(e))

def cmd_history(args):
    show_history()
    add_history("history " + " ".join(args))

def cmd_undo(args):
    undo_last()
    add_history("undo " + " ".join(args))