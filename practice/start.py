"""Runs the bot. If it stops with a problem, saves the reason in problem.txt and shows it."""
import os, runpy, sys, traceback

here = os.path.dirname(os.path.abspath(__file__))
try:
    sys.path.insert(0, here)
    runpy.run_path(os.path.join(here, "bot.py"), run_name="__main__")
except KeyboardInterrupt:
    print("Bot stopped.")
except BaseException as e:
    text = str(e) if isinstance(e, SystemExit) else traceback.format_exc()
    with open(os.path.join(here, "problem.txt"), "w", encoding="utf-8") as f:
        f.write(text)
    print("\nThe bot stopped because of a problem:\n")
    print(text)
    print("\nThis is saved in problem.txt, next to this file.")
    sys.exit(1)
