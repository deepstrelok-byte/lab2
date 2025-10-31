import logging
from datetime import datetime

LOG_FILE = "shell.log"

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="[%(asctime)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

def log_info(message: str): #Запись успешного действия.
    logging.info(message)

def log_error(message: str): #Запись ошибки и вывод на экран.
    logging.error(message)
    # Добавляем вывод в консоль, чтобы pytest его увидел
    print(f"ERROR: {message}")