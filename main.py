import asyncio
import collections
import ctypes
import glob
import json
import os
import signal
import logging
import logging.handlers
import re
import shutil
import subprocess
import threading
import time

import decky

# A recorder built by scripts/build-gsr.sh wins (needed on old NVIDIA drivers),
# otherwise use the system package.
_BUNDLED_GSR = os.path.join(decky.DECKY_USER_HOME, ".local/gsr/bin/gpu-screen-recorder")
GSR = _BUNDLED_GSR if os.path.exists(_BUNDLED_GSR) else (
    shutil.which("gpu-screen-recorder") or "/usr/bin/gpu-screen-recorder")
PLUGIN_DIR = decky.DECKY_PLUGIN_DIR
SAVE_HOOK = os.path.join(PLUGIN_DIR, "gsr-on-save.py")
SOUNDS = os.path.join(PLUGIN_DIR, "sounds")
OUT_DIR = os.path.join(decky.DECKY_USER_HOME, "Videos", "Replays")
CONFIG = os.path.join(decky.DECKY_PLUGIN_SETTINGS_DIR, "config.json")
LOG = os.path.join(decky.DECKY_PLUGIN_LOG_DIR, "gsr.log")
LAST_CLIP = "gsr-replay-last-clip"  # written by gsr-on-save.py in the user's runtime dir

# gsr.log is size-capped (3 files x 1 MB). Stats are kept in memory only (a ring
# buffer covering the clip length) and written next to a clip when it is saved.
STATS_INTERVAL = 3.0
STATS_HEADER = "time,gpu_pct,enc_pct,mem_pct,sm_mhz,power_w,temp_c,enc_fps,enc_latency_us,rec_fps_min"


def _rotating(name: str, path: str, backups: int) -> logging.Logger:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    lg = logging.getLogger(name)
    lg.setLevel(logging.INFO)
    lg.propagate = False
    if not lg.handlers:
        h = logging.handlers.RotatingFileHandler(path, maxBytes=1_000_000, backupCount=backups)
        h.setFormatter(logging.Formatter("%(message)s"))
        lg.addHandler(h)
    return lg

# Target height per option. The width follows the screen's aspect ratio, and a
# target taller than the screen is never upscaled (a 720p screen records at 720p).
RESOLUTIONS = {"native": None, "1440p": 1440, "1080p": 1080, "720p": 720}
BITRATE_REF_PIXELS = 2560 * 1440  # the presets below are for this size
MIN_KBPS = 2000
FPS_OPTIONS = [30, 60, 90, 120, 144]
BITRATE_REF_FPS = 60   # the presets are for this frame rate
H264_MAX_DIM = 4096    # NVENC H.264 limit on width and height (from memory, untested here)
STORAGE_OPTIONS = ["ram", "disk"]       # where the replay buffer lives
CLIP_LIMITS_GB = [0, 5, 10, 20, 50, 100]  # 0 = never delete clips
# Steam-like presets, kbps at 1440p. 1080p is scaled down.
BITRATES = {"low": 8000, "medium": 12000, "high": 16000, "ultra": 22000}
MINUTES = [1, 3, 5, 10, 15, 30, 60]

DEFAULTS = {
    "auto_start": True,
    "minutes": 15,
    "resolution": "1440p",
    "fps": 60,
    "quality": "high",
    "stats_with_clips": False,
    "storage": "ram",
    "max_clips_gb": 0,
}


def _game_running() -> bool:
    """True while a Steam game process (non-zero SteamGameId/SteamAppId) exists."""
    pat = re.compile(rb"Steam(?:GameId|AppId)=([1-9]\d*)(?:\0|$)")
    for env in glob.glob("/proc/[0-9]*/environ"):
        try:
            with open(env, "rb") as f:
                if pat.search(f.read()):
                    return True
        except OSError:
            continue
    return False


def _uid() -> int:
    return os.stat(decky.DECKY_USER_HOME).st_uid


def _gamescope_running() -> bool:
    # the process may be called "gamescope" or "gamescope-wl"
    return subprocess.run(["pgrep", "-x", "gamescope|gamescope-wl"],
                          capture_output=True).returncode == 0


def _env() -> dict:
    env = dict(os.environ)
    env["XDG_RUNTIME_DIR"] = f"/run/user/{_uid()}"
    env["HOME"] = decky.DECKY_USER_HOME
    env.setdefault("PULSE_SERVER", f"unix:/run/user/{_uid()}/pulse/native")
    # Decky runs as a system service with no session env: point the recorder at
    # gamescope's Wayland socket (gamescope-0, gamescope-1, ...) when it is up.
    rt = env["XDG_RUNTIME_DIR"]
    try:
        socks = sorted(n for n in os.listdir(rt)
                       if n.startswith("gamescope-") and n[10:].isdigit())
        if socks and _gamescope_running():
            env["WAYLAND_DISPLAY"] = socks[0]
            env.setdefault("DISPLAY", ":0")
    except Exception:
        pass
    return env


class _Nvml:
    """Reads GPU stats straight from the driver library: no processes are spawned,
    each reading takes microseconds. Opened once and reused."""

    class _Util(ctypes.Structure):
        _fields_ = [("gpu", ctypes.c_uint), ("memory", ctypes.c_uint)]

    class _Sess(ctypes.Structure):
        _fields_ = [(n, ctypes.c_uint) for n in (
            "sessionId", "pid", "vgpu", "codec", "h", "v", "avg_fps", "avg_latency")]

    def __init__(self):
        self.lib = ctypes.CDLL("libnvidia-ml.so.1")
        if self.lib.nvmlInit_v2() != 0:
            raise RuntimeError("nvmlInit failed")
        self.h = ctypes.c_void_p()
        if self.lib.nvmlDeviceGetHandleByIndex_v2(0, ctypes.byref(self.h)) != 0:
            raise RuntimeError("no GPU handle")

    def _uint(self, fn, *args):
        v = ctypes.c_uint()
        rc = getattr(self.lib, fn)(self.h, *args, ctypes.byref(v))
        return v.value if rc == 0 else None

    def read(self) -> dict:
        u = self._Util()
        ok = self.lib.nvmlDeviceGetUtilizationRates(self.h, ctypes.byref(u)) == 0
        enc = ctypes.c_uint(); per = ctypes.c_uint()
        enc_ok = self.lib.nvmlDeviceGetEncoderUtilization(
            self.h, ctypes.byref(enc), ctypes.byref(per)) == 0
        power = self._uint("nvmlDeviceGetPowerUsage")
        sm = self._uint("nvmlDeviceGetClockInfo", 1)       # NVML_CLOCK_SM
        temp = self._uint("nvmlDeviceGetTemperature", 0)   # NVML_TEMPERATURE_GPU
        n = ctypes.c_uint(8)
        arr = (self._Sess * 8)()
        sess = None
        if self.lib.nvmlDeviceGetEncoderSessions(self.h, ctypes.byref(n), arr) == 0:
            for i in range(min(n.value, 8)):
                if arr[i].avg_fps > 0:
                    sess = arr[i]
                    break
        f = lambda v: "" if v is None else str(v)
        return {
            "gpu": str(u.gpu) if ok else "", "mem": str(u.memory) if ok else "",
            "enc": str(enc.value) if enc_ok else "", "sm_mhz": f(sm),
            "power": "" if power is None else f"{power / 1000:.1f}", "temp": f(temp),
            "enc_fps": str(sess.avg_fps) if sess else "",
            "enc_lat_us": str(sess.avg_latency) if sess else "",
        }


def _clip_files() -> list:
    """(path, size, mtime) of the clips and stats files directly inside OUT_DIR."""
    out = []
    try:
        for e in os.scandir(OUT_DIR):
            if e.is_file(follow_symlinks=False) and e.name.endswith((".mp4", ".stats.csv")):
                st = e.stat()
                out.append((e.path, st.st_size, st.st_mtime))
    except OSError:
        pass
    return out


def _clip_usage() -> dict:
    files = _clip_files()
    return {"count": sum(1 for f in files if f[0].endswith(".mp4")),
            "bytes": sum(f[1] for f in files)}


def _prune_clips(limit_gb: int, keep: str = "") -> int:
    if not limit_gb:
        return 0
    removed = _prune_to(limit_gb * 1024 ** 3, keep)
    if removed:
        decky.logger.info(f"clip limit {limit_gb} GB: removed {removed} old file(s)")
    return removed


def _prune_to(limit: int, keep: str = "") -> int:
    """Delete the oldest clips until the folder is under `limit` bytes. A clip and its
    .stats.csv go together. Only touches *.mp4 and *.stats.csv directly inside OUT_DIR,
    and never `keep`. Returns the number of files removed."""
    groups = {}  # base name -> [files, bytes, newest mtime]
    for path, size, mtime in _clip_files():
        base = path[:-len(".stats.csv")] if path.endswith(".stats.csv") else os.path.splitext(path)[0]
        g = groups.setdefault(base, [[], 0, 0.0])
        g[0].append(path)
        g[1] += size
        g[2] = max(g[2], mtime)
    total = sum(g[1] for g in groups.values())
    removed = 0
    for base, (paths, size, _) in sorted(groups.items(), key=lambda kv: kv[1][2]):
        if total <= limit:
            break
        if keep and base == os.path.splitext(keep)[0]:
            continue
        for p in paths:
            try:
                os.remove(p)
                removed += 1
            except OSError:
                pass
        total -= size
    return removed


class Plugin:
    proc = None
    manual_stop = False
    started_at = 0.0
    last_error = ""
    config = dict(DEFAULTS)
    stats = {}
    rec_fps = None
    out_size = None
    rec_fps_min = None
    nvml = None
    nvml_failed = False
    gsr_log = None
    ring = None

    # ---------- helpers ----------
    def _pump_output(self, proc):
        """Read the recorder's output. The per-second 'update fps' lines are parsed
        for stats and only logged when fps is low; everything else is logged."""
        try:
            for line in proc.stdout:
                line = line.rstrip()
                m = re.search(r"update fps: (\d+)", line)
                if m:
                    self.rec_fps = int(m.group(1))
                    if self.rec_fps_min is None or self.rec_fps < self.rec_fps_min:
                        self.rec_fps_min = self.rec_fps
                    if self.rec_fps >= int(self.config["fps"]) - 5:
                        continue
                if line:
                    self.gsr_log.info(time.strftime("%H:%M:%S ") + line)
        except Exception as e:
            decky.logger.error(f"output pump: {e}")

    def _load(self):
        try:
            with open(CONFIG) as f:
                self.config = {**DEFAULTS, **json.load(f)}
        except Exception:
            self.config = dict(DEFAULTS)

    def _save_cfg(self):
        os.makedirs(os.path.dirname(CONFIG), exist_ok=True)
        with open(CONFIG, "w") as f:
            json.dump(self.config, f)

    def _sound(self, name: str):
        try:
            subprocess.Popen(
                ["pw-play", os.path.join(SOUNDS, f"{name}.wav")],
                env=_env(), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                start_new_session=True)
        except Exception as e:
            decky.logger.error(f"sound failed: {e}")

    def _running(self) -> bool:
        return self.proc is not None and self.proc.poll() is None

    def _monitor(self) -> tuple:
        """(capture name, (width, height) or None) of the first monitor the recorder lists."""
        try:
            out = subprocess.run([GSR, "--list-capture-options"], env=_env(),
                                 capture_output=True, text=True, timeout=10).stdout
            for line in out.splitlines():
                if "|" in line:
                    name, _, size = line.partition("|")
                    m = re.match(r"(\d+)x(\d+)", size.strip())
                    return name, ((int(m.group(1)), int(m.group(2))) if m else None)
        except Exception as e:
            decky.logger.error(f"monitor detect failed: {e}")
        return "screen", None

    @staticmethod
    def _output_size(option: str, src) -> tuple:
        """Recording size for a resolution option. None means record at the screen's own size."""
        if not src:
            return src
        width, height = src
        target = RESOLUTIONS.get(option)
        if target and target < height:
            width, height = round(width * target / height / 2) * 2, target
        longest = max(width, height)
        if longest > H264_MAX_DIM:  # keep within the H.264 limit, same aspect ratio
            width = round(width * H264_MAX_DIM / longest / 2) * 2
            height = round(height * H264_MAX_DIM / longest / 2) * 2
        return (width, height) if (width, height) != tuple(src) else src

    def _gamescope_up(self) -> bool:
        return _gamescope_running()

    def _cmd(self) -> list:
        c = self.config
        monitor, src = self._monitor()
        size = self._output_size(c["resolution"], src)
        kbps = BITRATES[c["quality"]]
        if size:  # scale the preset by pixel count, so smaller screens use less
            kbps = int(kbps * size[0] * size[1] / BITRATE_REF_PIXELS)
        # more frames need more bits, but less than proportionally (frames are similar to each other)
        kbps = max(MIN_KBPS, int(kbps * (int(c["fps"]) / BITRATE_REF_FPS) ** 0.5))
        self.out_size = size
        cmd = [GSR, "-w", monitor, "-f", str(c["fps"])]
        if size:
            cmd += ["-s", f"{size[0]}x{size[1]}"]
        return cmd + [
            "-k", "h264", "-c", "mp4",
            "-bm", "cbr", "-q", str(kbps), "-cursor", "no",
            "-r", str(int(c["minutes"]) * 60), "-replay-storage", c["storage"],
            "-a", "default_output",
            "-sc", SAVE_HOOK, "-o", OUT_DIR,
        ]

    def _start(self, sound=True) -> bool:
        if self._running():
            return True
        os.makedirs(OUT_DIR, exist_ok=True)
        cmd = self._cmd()
        decky.logger.info("starting: " + " ".join(cmd))
        self.gsr_log.info(time.strftime("%H:%M:%S ") + "starting: " + " ".join(cmd))
        self.rec_fps = None
        self.proc = subprocess.Popen(cmd, env=_env(), stdout=subprocess.PIPE,
                                     stderr=subprocess.STDOUT, text=True, bufsize=1,
                                     stdin=subprocess.DEVNULL, start_new_session=True)
        threading.Thread(target=self._pump_output, args=(self.proc,), daemon=True).start()
        time.sleep(2.5)  # give it a moment to fail fast
        if self.proc.poll() is not None:
            self.last_error = f"exited with code {self.proc.returncode} (see {LOG})"
            decky.logger.error(self.last_error)
            if sound:
                self._sound("error")
            return False
        self.last_error = ""
        self.started_at = time.time()
        if sound:
            self._sound("start")
        return True

    def _stop(self, sound=True):
        if self._running():
            self.proc.send_signal(signal.SIGINT)
            try:
                self.proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.proc.kill()
            if sound:
                self._sound("stop")
        self.proc = None

    # ---------- API for the frontend ----------
    async def get_state(self) -> dict:
        return {
            "running": self._running(),
            "since": self.started_at if self._running() else 0,
            "config": self.config,
            "error": self.last_error,
            "gamescope": self._gamescope_up(),
            "stats": self.stats if self._running() else {},
            "clips": await asyncio.to_thread(_clip_usage),
            "options": {
                "storage": STORAGE_OPTIONS,
                "clip_limits_gb": CLIP_LIMITS_GB,
                "minutes": MINUTES,
                "resolutions": list(RESOLUTIONS),
                "fps": FPS_OPTIONS,
                "qualities": list(BITRATES),
                "bitrates_kbps": BITRATES,
            },
        }

    async def get_clips(self, limit: int = 12) -> list:
        """Newest clips first: name, size in bytes, modified time."""
        def scan():
            rows = [(os.path.basename(p), sz, mt) for p, sz, mt in _clip_files() if p.endswith(".mp4")]
            rows.sort(key=lambda r: r[2], reverse=True)
            return [{"name": n, "size": sz, "mtime": mt} for n, sz, mt in rows[:max(1, min(int(limit), 50))]]
        return await asyncio.to_thread(scan)

    async def delete_clip(self, name: str) -> bool:
        """Delete one clip and its stats file. Only plain *.mp4 names inside the clips folder."""
        if not isinstance(name, str) or name != os.path.basename(name) or not name.endswith(".mp4"):
            return False
        path = os.path.join(OUT_DIR, name)
        if not os.path.isfile(path) or os.path.islink(path):
            return False
        try:
            os.remove(path)
            stats = os.path.splitext(path)[0] + ".stats.csv"
            if os.path.isfile(stats):
                os.remove(stats)
            return True
        except OSError as e:
            decky.logger.error(f"delete clip failed: {e}")
            return False

    async def start(self) -> bool:
        self.manual_stop = False
        return await asyncio.to_thread(self._start)

    async def stop(self) -> bool:
        self.manual_stop = True
        await asyncio.to_thread(self._stop)
        return True

    async def save_clip(self) -> bool:
        if not self._running():
            self._sound("error")
            return False
        marker = f"/run/user/{_uid()}/{LAST_CLIP}"
        try:
            before = os.stat(marker).st_mtime
        except OSError:
            before = 0.0
        saved_at = time.time()
        self.proc.send_signal(signal.SIGUSR1)  # the save hook renames + plays the chime
        self.loop.create_task(self._finish_save(before, saved_at))
        return True

    async def save_and_stop(self) -> bool:
        """Save the buffer, wait until the file exists, then stop. If the save
        fails the recorder keeps running so the buffer is not lost."""
        if not self._running():
            self._sound("error")
            return False
        marker = f"/run/user/{_uid()}/{LAST_CLIP}"
        try:
            before = os.stat(marker).st_mtime
        except OSError:
            before = 0.0
        saved_at = time.time()
        self.proc.send_signal(signal.SIGUSR1)
        clip = await self._finish_save(before, saved_at)
        if not clip:
            self._sound("error")
            return False
        await asyncio.sleep(0.7)  # let the save chime finish before the stop tones
        self.manual_stop = True
        await asyncio.to_thread(self._stop)
        return True

    async def set_config(self, key: str, value) -> dict:
        if key not in DEFAULTS:
            return self.config
        allowed = {"storage": STORAGE_OPTIONS, "max_clips_gb": CLIP_LIMITS_GB,
                   "resolution": list(RESOLUTIONS), "fps": FPS_OPTIONS,
                   "quality": list(BITRATES), "minutes": MINUTES}.get(key)
        if allowed is not None and value not in allowed:
            return self.config
        self.config[key] = value
        self._save_cfg()
        if key not in ("auto_start", "stats_with_clips", "max_clips_gb") and self._running():
            # settings apply on restart; the buffer is cleared
            await asyncio.to_thread(self._stop, False)
            await asyncio.to_thread(self._start, False)
        return self.config

    # ---------- lifecycle ----------
    async def _autostart_loop(self):
        """Record while a game is running: start when it launches, stop when it exits."""
        was_up = False
        while True:
            try:
                up = self._gamescope_up() and await asyncio.to_thread(_game_running)
                if was_up and not up:
                    self.manual_stop = False  # new game, allow auto start again
                    await asyncio.to_thread(self._stop, False)
                was_up = up
                if (up and self.config["auto_start"] and not self.manual_stop
                        and not self._running()
                        and os.path.exists(f"/run/user/{_uid()}/pipewire-0")):
                    await asyncio.to_thread(self._start)
                    if not self._running():
                        await asyncio.sleep(30)  # back off after a failure
            except Exception as e:
                decky.logger.error(f"autostart loop: {e}")
            await asyncio.sleep(3)

    def _sample(self) -> dict:
        """One reading: NVML in-process (cheap) + the lowest recorder fps seen since the last one."""
        if self.nvml is None:
            try:
                self.nvml = _Nvml()
            except Exception as e:
                self.nvml_failed = True
                decky.logger.error(f"NVML unavailable, stats disabled: {e}")
                return {}
        s = self.nvml.read()
        # the lowest fps in the interval, so a brief dip is not averaged away
        s["rec_fps"] = "" if self.rec_fps_min is None else str(self.rec_fps_min)
        self.rec_fps_min = None
        return s

    async def _stats_loop(self):
        while True:
            try:
                if self._running() and self.config.get("stats_with_clips") and not self.nvml_failed:
                    s = await asyncio.to_thread(self._sample)
                    if not s:
                        continue
                    s["t"] = time.time()
                    self.stats = s
                    size = int(int(self.config["minutes"]) * 60 / STATS_INTERVAL) + 30
                    if self.ring is None or self.ring.maxlen != size:
                        self.ring = collections.deque(self.ring or [], maxlen=size)
                    self.ring.append(s)
                else:
                    self.stats = {}
                    if not self._running():
                        self.ring = None
            except Exception as e:
                decky.logger.error(f"stats loop: {e}")
            await asyncio.sleep(STATS_INTERVAL)

    def _write_sidecar(self, clip: str, rows: list):
        def num(k):
            return [float(r[k]) for r in rows if r.get(k) not in (None, "")]
        def stat(k, fn, fmt="{:.1f}"):
            v = num(k)
            return fmt.format(fn(v)) if v else "n/a"
        c = self.config
        lines = [
            f"# clip: {os.path.basename(clip)}",
            f"# settings: {c['resolution']}{' (%dx%d)' % self.out_size if self.out_size else ''} {c['fps']}fps {c['quality']} buffer={c['minutes']}min",
            f"# samples: {len(rows)} (one per {STATS_INTERVAL:g}s)",
            f"# recorder fps: min {stat('rec_fps', min, '{:.0f}')} avg {stat('rec_fps', lambda v: sum(v)/len(v))}",
            f"# encoder fps: min {stat('enc_fps', min, '{:.0f}')} avg {stat('enc_fps', lambda v: sum(v)/len(v))}",
            f"# encoder latency ms: avg {stat('enc_lat_us', lambda v: sum(v)/len(v)/1000)} max {stat('enc_lat_us', lambda v: max(v)/1000)}",
            f"# GPU %: avg {stat('gpu', lambda v: sum(v)/len(v))} max {stat('gpu', max, '{:.0f}')}",
            f"# encoder %: avg {stat('enc', lambda v: sum(v)/len(v))} max {stat('enc', max, '{:.0f}')}",
            STATS_HEADER,
        ]
        for r in rows:
            lines.append(",".join([
                time.strftime("%H:%M:%S", time.localtime(r["t"])), r.get("gpu", ""),
                r.get("enc", ""), r.get("mem", ""), r.get("sm_mhz", ""),
                r.get("power", ""), r.get("temp", ""), r.get("enc_fps", ""),
                r.get("enc_lat_us", ""), r.get("rec_fps", "")]))
        base = os.path.splitext(clip)[0]
        with open(base + ".stats.csv", "w") as f:
            f.write("\n".join(lines) + "\n")

    async def _wait_for_clip(self, before: float):
        """Wait until the save hook has renamed the clip; return its final path (or None)."""
        marker = f"/run/user/{_uid()}/{LAST_CLIP}"
        for _ in range(60):  # up to ~15 s
            await asyncio.sleep(0.25)
            try:
                if os.stat(marker).st_mtime > before:
                    clip = open(marker).read().strip()
                    if clip and os.path.exists(clip):
                        await asyncio.to_thread(_prune_clips, int(self.config["max_clips_gb"]), clip)
                        return clip
            except OSError:
                pass
        return None

    async def _finish_save(self, before: float, saved_at: float):
        """After the clip is saved, write its stats file beside it."""
        clip = await self._wait_for_clip(before)
        if clip and self.config.get("stats_with_clips"):
            start = saved_at - int(self.config["minutes"]) * 60
            rows = [r for r in list(self.ring or []) if r["t"] >= start]
            if rows:
                self._write_sidecar(clip, rows)
        return clip

    async def _main(self):
        self._load()
        self.gsr_log = _rotating("replayclips.gsr", LOG, 2)
        decky.logger.info("Replay Clips loaded")
        self.loop = asyncio.get_event_loop()
        self.loop.create_task(self._autostart_loop())
        self.loop.create_task(self._stats_loop())

    async def _unload(self):
        await asyncio.to_thread(self._stop, False)

    async def _uninstall(self):
        await asyncio.to_thread(self._stop, False)
