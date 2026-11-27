#!/usr/bin/env python3
"""Called by gpu-screen-recorder after a save: argv[1]=file path, argv[2]=type.
Renames the clip to '<Game title> - YYYY-MM-DD HH-MM-SS.mp4' (Steam style, 24h) and plays the chime."""
import glob, os, re, subprocess, sys, time

path, kind = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "")
if kind != "replay":
    sys.exit(0)

HOME = os.path.expanduser("~")
HERE = os.path.dirname(os.path.abspath(__file__))


def running_appid():
    """Newest process that carries a non-zero SteamGameId/SteamAppId."""
    best = None
    for env in glob.glob("/proc/[0-9]*/environ"):
        try:
            data = open(env, "rb").read().split(b"\0")
        except OSError:
            continue
        for item in data:
            m = re.match(rb"Steam(?:GameId|AppId)=(\d+)$", item)
            if m and m.group(1) != b"0":
                pid = int(env.split("/")[2])
                if best is None or pid > best[0]:
                    best = (pid, m.group(1).decode())
    return best[1] if best else None


def library_dirs():
    # native Steam, the ~/.steam symlink, and the Flatpak install
    roots = [f"{HOME}/.local/share/Steam", f"{HOME}/.steam/steam",
             f"{HOME}/.var/app/com.valvesoftware.Steam/.local/share/Steam"]
    dirs = []
    for root in roots:
        apps = os.path.join(root, "steamapps")
        if not os.path.isdir(apps):
            continue
        dirs.append(apps)
        try:
            txt = open(os.path.join(apps, "libraryfolders.vdf")).read()
            dirs += [os.path.join(p, "steamapps") for p in re.findall(r'"path"\s+"([^"]+)"', txt)]
        except OSError:
            pass
    return list(dict.fromkeys(dirs))


def game_title(appid):
    for d in library_dirs():
        try:
            txt = open(os.path.join(d, f"appmanifest_{appid}.acf"), errors="replace").read()
        except OSError:
            continue
        m = re.search(r'"name"\s+"([^"]+)"', txt)
        if m:
            return m.group(1)
    return None


def clean(name):
    name = name.replace(":", "-")
    name = re.sub(r'[\\/*?"<>|]', "", name)
    return re.sub(r"\s+", " ", name).strip().rstrip(".")


title = None
try:
    appid = running_appid()
    title = game_title(appid) if appid else None
except Exception:
    pass

final = path
try:
    stamp = time.strftime("%Y-%m-%d %H-%M-%S")
    base = f"{clean(title) if title else 'Replay'} - {stamp}"
    ext = os.path.splitext(path)[1] or ".mp4"
    target = os.path.join(os.path.dirname(path), base + ext)
    n = 2
    while os.path.exists(target):
        target = os.path.join(os.path.dirname(path), f"{base} ({n}){ext}")
        n += 1
    os.rename(path, target)
    final = target
except Exception:
    pass

rt = os.environ.get("XDG_RUNTIME_DIR")
if rt:
    try:
        open(os.path.join(rt, "gsr-replay-last-clip"), "w").write(final + "\n")
    except OSError:
        pass
subprocess.Popen(["pw-play", os.path.join(HERE, "sounds", "save.wav")],
                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
