"""Trading Bot as its own app: one window, no browser and no black window. Closing the window stops the bot."""
import ctypes, json, os, shutil, subprocess, sys, threading, time, traceback, urllib.error, urllib.request, webbrowser

DATA = os.path.dirname(sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__))
URL = "http://127.0.0.1:8765"


def tell(text):
    if os.name == "nt":
        ctypes.windll.user32.MessageBoxW(0, text, "Trading Bot", 0x40)
    else:
        print(text)


def ask(path):
    """What answers at our address? None when nothing does."""
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(URL + path, timeout=2) as r:
            return json.load(r)
    except urllib.error.HTTPError:
        return "something else"
    except (OSError, ValueError):
        return None


def window():
    """An app window drawn by Edge, which is part of Windows, or by Chrome. Its files stay in this folder."""
    for root in (os.environ.get(n) for n in ("ProgramFiles(x86)", "ProgramFiles", "LocalAppData")):
        for exe in (r"Microsoft\Edge\Application\msedge.exe", r"Google\Chrome\Application\chrome.exe"):
            path = os.path.join(root, exe) if root else ""
            if path and os.path.exists(path):
                subprocess.Popen([path, "--app=" + URL, "--user-data-dir=" + os.path.join(DATA, "window"), "--window-size=1320,920", "--no-first-run",
                                         "--no-default-browser-check", "--disable-background-mode", "--disable-background-timer-throttling", "--disable-sync"])
                return
    webbrowser.open(URL)


def main():
    running = ask("/app")
    if running == "Trading Bot":
        window()  # already open: just show it again
        return
    if running:
        return tell("The older version of the bot is still running.\n\nClose its black window, then open Trading Bot again.")
    old, new = os.path.join(DATA, "practice", "settings.json"), os.path.join(DATA, "settings.json")
    if os.path.exists(old) and not os.path.exists(new):
        shutil.copy(old, new)  # keep the settings from the older version
    import bot as engine
    bot = engine.Bot()
    try:
        web = engine.server(bot)
    except OSError:
        return tell("Another program is using the bot's address on this computer. Restart the computer and try again.")
    threading.Thread(target=web.serve_forever, daemon=True).start()
    work = threading.Thread(target=bot.loop, daemon=True)
    work.start()
    window()
    start, told, quiet, last = time.time(), False, 0, 0
    while work.is_alive():
        time.sleep(1)
        quiet, last = (quiet + 1 if bot.seen_at == last else 0), bot.seen_at  # seconds since the window last asked for prices
        if last and (bot.bye_at >= last and quiet >= 4 or quiet >= 150):
            break  # the window was closed
        if not bot.seen_at and time.time() - start > 60 and not told:
            told = True
            tell("The window did not open by itself.\n\nOpen this address in your browser: " + URL)
    bot.running = False
    bot.quit = True
    work.join(15)  # let the current step finish, never stop halfway through an order
    engine.write_log("App closed, bot stopped. Open trades keep their stop loss and target in MetaTrader 5.")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        text = traceback.format_exc()
        with open(os.path.join(DATA, "problem.txt"), "w", encoding="utf-8") as f:
            f.write(text)
        tell("The bot could not start. Send Claude a picture of this:\n\n" + text[-900:])
    os._exit(0)
