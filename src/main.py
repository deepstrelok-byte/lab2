import sys
from src import commands
from src.logger import log_info, log_error

def show_help():
    print("""
Мини-оболочка Python.
Доступные команды:
  cd <путь>         — сменить каталог
  ls [-l] [путь]    — вывести содержимое директории
  cat <файл>        — вывести содержимое файла
  cp <src> <dst>    — копировать файл
  mv <src> <dst>    — переместить файл
  rm [-r] <файл/папка> — удалить файл или папку
  help              — показать это сообщение
  exit              — выйти из оболочки
  history           — показать последние команды
  undo              — отменить последнюю команду (только для cp, rm, mv)
""")


def main():
    print("Мини-оболочка Python. Введите 'help' для справки, 'exit' для выхода.")
    while True:
        try:
            cmd_input = input(">>> ").strip()
            if not cmd_input:
                continue

            parts = cmd_input.split()
            cmd, args = parts[0], parts[1:]

            if cmd == "exit":
                log_info("Выход из оболочки")
                print("Выход...")
                break
            elif cmd == "help":
                show_help()
            elif cmd == "cd":
                commands.cmd_cd(args)
            elif cmd == "ls":
                commands.cmd_ls(args)
            elif cmd == "cat":
                commands.cmd_cat(args)
            elif cmd == "cp":
                commands.cmd_cp(args)
            elif cmd == "mv":
                commands.cmd_mv(args)
            elif cmd == "rm":
                commands.cmd_rm(args)
            elif cmd == "history":
                commands.cmd_history(args)
            elif cmd == "undo":
                commands.cmd_undo(args)
            else:
                log_error(f"Unknown command: {cmd}")
                print(f"ERROR: Unknown command '{cmd}'")

        except (KeyboardInterrupt, EOFError):
            print("\nВыход...")
            log_info("Принудительное завершение пользователем")
            break
        except Exception as e:
            log_error(str(e))
            print(f"ERROR: {e}")


if __name__ == "__main__":
    main()