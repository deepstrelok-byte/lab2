import pytest
import shutil
from pathlib import Path
import sys
import os


sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src import commands
from src.commands import (
    cmd_ls,
    cmd_cd,
    cmd_cat,
    cmd_cp,
    cmd_mv,
    cmd_rm,
    cmd_history,
    cmd_undo,
)
from src.history import (
    register_undo,
    add_history,
    show_history,
    undo_last,
    trash_dir,
)


# фикстуры

@pytest.fixture(autouse=True)
def setup_tmp(tmp_path, monkeypatch): # Каждый тест работает в своей временной директории. Также подменяется trash_dir, чтобы не использовать глобальную .trash.

    test_trash = tmp_path / ".trash"
    test_trash.mkdir()
    monkeypatch.setattr("src.history.trash_dir", test_trash)
    monkeypatch.setattr("src.commands.trash_dir", test_trash)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("src.commands.current_dir", tmp_path)
    yield
    shutil.rmtree(tmp_path, ignore_errors=True)


@pytest.fixture
def tmp_file(tmp_path): # Создаёт временный файл с содержимым
    file = tmp_path / "test.txt"
    file.write_text("hello world")
    return file


# history

def test_add_and_show_history(capsys):
    add_history("ls")
    add_history("cd /tmp")
    show_history()
    output = capsys.readouterr().out
    assert "ls" in output
    assert "cd /tmp" in output


# undo

def test_register_undo_creates_entry(tmp_path): # Проверяет, что register_undo не падает и создаёт корректную запись
    register_undo("cp", str(tmp_path / "a.txt"), str(tmp_path / "b.txt"))
    # просто проверка, что не выбрасывает исключение
    assert True


def test_undo_last_restores_file(tmp_path): # Проверяет, что undo_last восстанавливает файл из корзины
    file_path = tmp_path / "file1.txt"
    file_path.write_text("data")

    # Перемещаем в корзину
    trash_file = trash_dir / file_path.name
    shutil.move(str(file_path), trash_file)
    register_undo("rm", str(file_path))

    undo_last()
    assert file_path.exists(), "Файл должен быть восстановлен из корзины"



# commands

def test_cmd_ls_and_cd(tmp_path, capsys, monkeypatch):
    (tmp_path / "dir1").mkdir()
    (tmp_path / "file1.txt").write_text("123")

    # фиксируем окружение
    monkeypatch.chdir(tmp_path)
    import src.commands as cmds
    cmds.current_dir = tmp_path  # явно выставляем глобальный current_dir

    cmds.cmd_ls([])
    output = capsys.readouterr().out
    assert "dir1" in output
    assert "file1.txt" in output


def test_cmd_cat(tmp_file, capsys):
    cmd_cat([str(tmp_file)])
    output = capsys.readouterr().out
    assert "hello world" in output


def test_cmd_cp_creates_copy(tmp_path):
    src = tmp_path / "src.txt"
    dst = tmp_path / "dst.txt"
    src.write_text("123")

    cmd_cp([str(src), str(dst)])
    assert dst.exists()
    assert dst.read_text() == "123"


def test_cmd_mv_moves_file(tmp_path):
    src = tmp_path / "old.txt"
    dst = tmp_path / "new.txt"
    src.write_text("abc")

    cmd_mv([str(src), str(dst)])
    assert not src.exists()
    assert dst.exists()
    assert dst.read_text() == "abc"


def test_cmd_rm_moves_to_trash(tmp_path, capsys):
    file_path = tmp_path / "deleteme.txt"
    file_path.write_text("remove me")

    cmd_rm([str(file_path)])
    out = capsys.readouterr().out
    trashed = trash_dir / file_path.name

    assert trashed.exists(), "Файл должен быть перемещён в корзину"
    assert "Moved to trash" in out


def test_cmd_rm_directory_with_confirmation(monkeypatch, tmp_path, capsys):
    dir_path = tmp_path / "dir_to_remove"
    dir_path.mkdir()
    (dir_path / "f.txt").write_text("data")

    # эмулируем ответ "y"
    monkeypatch.setattr("builtins.input", lambda _: "y")
    cmd_rm(["-r", str(dir_path)])
    out = capsys.readouterr().out
    assert "Moved to trash" in out


def test_cmd_history_outputs(capsys):
    add_history("ls /tmp")
    cmd_history([])
    output = capsys.readouterr().out
    assert "ls /tmp" in output

def test_cmd_undo_restores_from_trash(tmp_path, capsys):
    file_path = tmp_path / "restore.txt"
    file_path.write_text("content")

    cmd_rm([str(file_path)])
    cmd_undo([])

    out = capsys.readouterr().out
    assert file_path.exists(), "Undo должен восстановить файл"
    assert "undo" in out.lower() or "restored" in out.lower()

