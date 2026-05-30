import time
import sys
import json
import os
import winsound
from datetime import datetime, date

LOG_FILE = os.path.join(os.path.dirname(__file__), "sessions.json")

WORK_MINUTES = 25
SHORT_BREAK = 5
LONG_BREAK = 15
POMODOROS_BEFORE_LONG = 4

GREEN  = "\033[92m"
YELLOW = "\033[93m"
RED    = "\033[91m"
CYAN   = "\033[96m"
BOLD   = "\033[1m"
RESET  = "\033[0m"

def beep(kind="work"):
    try:
        if kind == "work":
            winsound.Beep(880, 400)
            time.sleep(0.1)
            winsound.Beep(880, 400)
        else:
            winsound.Beep(523, 600)
            time.sleep(0.1)
            winsound.Beep(659, 600)
    except Exception:
        pass

def clear():
    os.system("cls")

def load_log():
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE) as f:
            return json.load(f)
    return []

def save_log(log):
    with open(LOG_FILE, "w") as f:
        json.dump(log, f, indent=2)

def log_session(task, minutes, kind):
    log = load_log()
    log.append({
        "date": str(date.today()),
        "time": datetime.now().strftime("%H:%M"),
        "task": task,
        "minutes": minutes,
        "type": kind,
    })
    save_log(log)

def show_stats():
    log = load_log()
    today = str(date.today())
    today_sessions = [s for s in log if s["date"] == today and s["type"] == "work"]
    total_sessions = [s for s in log if s["type"] == "work"]

    clear()
    print(f"\n{BOLD}{CYAN}  Estadisticas Pomodoro{RESET}\n")
    print(f"  Hoy ({today}):  {GREEN}{len(today_sessions)} pomodoros{RESET}  ({len(today_sessions)*25} min de trabajo)")
    print(f"  Total:         {GREEN}{len(total_sessions)} pomodoros{RESET}  ({len(total_sessions)*25} min)\n")

    if today_sessions:
        print(f"  {BOLD}Sesiones de hoy:{RESET}")
        for s in today_sessions[-10:]:
            print(f"    {s['time']}  {s['task']}")
    print()

def countdown(seconds, label, color):
    start = time.time()
    total = seconds
    try:
        while True:
            elapsed = time.time() - start
            remaining = max(0, total - elapsed)
            mins, secs = divmod(int(remaining), 60)
            bar_filled = int((elapsed / total) * 28)
            bar = "#" * bar_filled + "-" * (28 - bar_filled)
            line = f"\r  {color}{BOLD}{label}{RESET}  {color}{mins:02d}:{secs:02d}{RESET}  [{bar}]  "
            sys.stdout.write(line)
            sys.stdout.flush()
            if remaining <= 0:
                break
            time.sleep(0.25)
    except KeyboardInterrupt:
        print(f"\n\n  {YELLOW}Pausado. Presiona Enter para continuar o Ctrl+C para salir.{RESET}")
        try:
            input()
            remaining_after_pause = max(0, total - (time.time() - start))
            countdown(int(remaining_after_pause), label, color)
        except KeyboardInterrupt:
            print(f"\n  {RED}Sesion cancelada.{RESET}\n")
            sys.exit(0)

def run():
    clear()
    print(f"\n{BOLD}{CYAN}  Pomodoro CLI{RESET}  🍅\n")
    print(f"  {YELLOW}Ctrl+C para pausar / salir{RESET}\n")

    task = input(f"  En que vas a trabajar? {BOLD}> {RESET}").strip()
    if not task:
        task = "Sesion de trabajo"

    pomodoro_num = 0

    while True:
        pomodoro_num += 1
        clear()
        print(f"\n{BOLD}{CYAN}  Pomodoro #{pomodoro_num}{RESET}  —  {task}\n")

        countdown(WORK_MINUTES * 60, f"Pomodoro #{pomodoro_num}", GREEN)
        log_session(task, WORK_MINUTES, "work")
        beep("work")

        print(f"\n\n  {GREEN}{BOLD}Tiempo completado!{RESET}  Toma un descanso.\n")

        if pomodoro_num % POMODOROS_BEFORE_LONG == 0:
            break_mins = LONG_BREAK
            break_label = "Descanso largo"
            break_color = CYAN
        else:
            break_mins = SHORT_BREAK
            break_label = "Descanso corto"
            break_color = YELLOW

        input(f"  Presiona {BOLD}Enter{RESET} para iniciar el {break_label} ({break_mins} min)...")
        clear()
        countdown(break_mins * 60, break_label, break_color)
        beep("break")
        log_session(task, break_mins, "break")

        print(f"\n\n  {CYAN}{BOLD}Descanso terminado!{RESET}\n")
        try:
            input(f"  Presiona {BOLD}Enter{RESET} para el siguiente pomodoro, o {BOLD}Ctrl+C{RESET} para salir...")
        except KeyboardInterrupt:
            print(f"\n  {YELLOW}Hasta luego!{RESET}\n")
            show_stats()
            break

def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("stats", "s", "--stats"):
        show_stats()
        return
    run()

if __name__ == "__main__":
    main()
