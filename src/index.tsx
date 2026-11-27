import {
  ButtonItem,
  ConfirmModal,
  DropdownItem,
  PanelSection,
  PanelSectionRow,
  ToggleField,
  showModal,
} from "@decky/ui";
import { callable, definePlugin, toaster } from "@decky/api";
import { useEffect, useState } from "react";
import { FaVideo } from "react-icons/fa";

type Clip = { name: string; size: number; mtime: number };

type State = {
  running: boolean;
  since: number;
  error: string;
  gamescope: boolean;
  stats: Record<string, string>;
  config: {
    auto_start: boolean;
    stats_with_clips: boolean;
    minutes: number;
    resolution: string;
    fps: number;
    quality: string;
    storage: string;
    max_clips_gb: number;
  };
  clips: { count: number; bytes: number };
  options: {
    minutes: number[];
    resolutions: string[];
    fps: number[];
    qualities: string[];
    storage: string[];
    clip_limits_gb: number[];
    bitrates_kbps: Record<string, number>;
  };
};

const getState = callable<[], State>("get_state");
const start = callable<[], boolean>("start");
const stop = callable<[], boolean>("stop");
const saveClip = callable<[], boolean>("save_clip");
const saveAndStop = callable<[], boolean>("save_and_stop");
const getClips = callable<[limit: number], Clip[]>("get_clips");
const deleteClip = callable<[name: string], boolean>("delete_clip");
const setConfig = callable<[key: string, value: unknown], unknown>("set_config");

const CLIPS_SHORT = 5;
const cap = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);
const opts = (vals: (string | number)[], fmt: (v: any) => string) =>
  vals.map((v) => ({ data: v, label: fmt(v) }));

function Content() {
  const [s, setS] = useState<State | null>(null);
  const [busy, setBusy] = useState(false);
  const [clips, setClips] = useState<Clip[]>([]);
  const [showAll, setShowAll] = useState(false);

  const refresh = async () => {
    setS(await getState());
    setClips(await getClips(showAll ? 50 : CLIPS_SHORT));
  };
  useEffect(() => {
    refresh();
    const t = setInterval(refresh, 2000);
    return () => clearInterval(t);
  }, [showAll]);

  if (!s) return <PanelSection title="Replay Clips">Loading…</PanelSection>;

  const mins = s.config.minutes;
  const elapsedMin = s.running ? Math.floor((Date.now() / 1000 - s.since) / 60) : 0;
  const ready = Math.min(mins, elapsedMin);
  const gb = (s.clips.bytes / 1024 ** 3).toFixed(1);

  const run = async (fn: () => Promise<unknown>) => {
    setBusy(true);
    try {
      await fn();
    } finally {
      await refresh();
      setBusy(false);
    }
  };
  const change = (key: string, value: unknown) => run(() => setConfig(key, value));

  const confirm = (
    title: string,
    description: React.ReactNode,
    okText: string,
    onOK: () => void,
    middle?: { text: string; onClick: () => void }
  ) =>
    showModal(
      <ConfirmModal
        strTitle={title}
        strDescription={description}
        strOKButtonText={okText}
        strCancelButtonText="Cancel"
        bDestructiveWarning={true}
        strMiddleButtonText={middle?.text}
        onMiddleButton={middle?.onClick}
        onOK={onOK}
      />
    );

  // Settings that restart the recorder throw away the replay, so ask first and
  // offer to save it before it goes.
  const changeRestarting = (key: string, value: unknown) => {
    if (!s.running) {
      change(key, value);
      return;
    }
    confirm(
      "Restart recording?",
      `Changing this restarts recording and clears the last ${ready < 1 ? "few seconds" : `${ready} min`} of replay that has not been saved.`,
      "Change anyway",
      () => change(key, value),
      {
        text: "Save clip first",
        onClick: () =>
          run(async () => {
            await saveAndStop();
            await setConfig(key, value);
            await start();
          }),
      }
    );
  };

  const changeClipLimit = (gbLimit: number) => {
    if (gbLimit === 0) {
      change("max_clips_gb", 0);
      return;
    }
    const over = Math.max(0, s.clips.bytes - gbLimit * 1024 ** 3);
    confirm(
      `Delete oldest clips over ${gbLimit} GB?`,
      over > 0
        ? `Your clips use ${gb} GB. After your next save, about ${(over / 1024 ** 3).toFixed(1)} GB of the oldest clips will be deleted for good.`
        : `Your clips use ${gb} GB. Once they go over ${gbLimit} GB, the oldest clips are deleted for good after each save.`,
      "Turn on",
      () => change("max_clips_gb", gbLimit)
    );
  };

  const mbps = (q: string) => `${(s.options.bitrates_kbps[q] / 1000).toFixed(0)} Mbps`;
  const fmtDate = (t: number) =>
    new Date(t * 1000).toLocaleString([], {
      day: "numeric", month: "short", hour: "2-digit", minute: "2-digit",
    });

  return (
    <>
      <PanelSection title="Replay Clips">
        <PanelSectionRow>
          <div>
            {s.running
              ? `● Recording, ${ready < 1 ? "less than 1 min" : `last ${ready} min`} ready`
              : "○ Not recording"}
            {!s.gamescope && " (not in Gaming Mode)"}
            {s.error && ` — ${s.error}`}
          </div>
        </PanelSectionRow>
        {s.running && s.stats && s.stats.gpu !== undefined && (
          <PanelSectionRow>
            <div style={{ fontSize: "12px", opacity: 0.8 }}>
              GPU {s.stats.gpu}% · Encoder {s.stats.enc}%
              {s.stats.rec_fps ? ` · ${s.stats.rec_fps} fps recorded` : ""}
            </div>
          </PanelSectionRow>
        )}
        <PanelSectionRow>
          <ButtonItem
            layout="below"
            disabled={!s.running || busy}
            onClick={() =>
              run(async () => {
                const ok = await saveClip();
                toaster.toast({
                  title: ok ? "Clip saved" : "Not recording",
                  body: ok ? `Last ${mins} min saved to ~/Videos/Replays` : "Start recording first",
                });
              })
            }
          >
            Save last {mins} min
          </ButtonItem>
        </PanelSectionRow>
        <PanelSectionRow>
          <ButtonItem
            layout="below"
            disabled={!s.running || busy}
            onClick={() =>
              run(async () => {
                const ok = await saveAndStop();
                toaster.toast({
                  title: ok ? "Clip saved, recording stopped" : "Save failed",
                  body: ok ? "~/Videos/Replays" : "Still recording",
                });
              })
            }
          >
            Save and stop recording
          </ButtonItem>
        </PanelSectionRow>
        <PanelSectionRow>
          <ButtonItem
            layout="below"
            disabled={busy}
            onClick={() =>
              s.running
                ? confirm(
                    "Stop recording?",
                    `This throws away the ${ready < 1 ? "replay" : `last ${ready} min of replay`} that has not been saved. Use "Save and stop recording" to keep it.`,
                    "Stop and discard",
                    () => run(() => stop()),
                    { text: "Save and stop", onClick: () => run(() => saveAndStop()) }
                  )
                : run(() => start())
            }
          >
            {s.running ? "Stop recording (discard)" : "Start recording"}
          </ButtonItem>
        </PanelSectionRow>
      </PanelSection>

      <PanelSection
        title={`Clips · ${s.clips.count} clip${s.clips.count === 1 ? "" : "s"}, ${gb} GB`}
      >
        {clips.length === 0 && (
          <PanelSectionRow>
            <div style={{ fontSize: 12, opacity: 0.7 }}>No clips yet</div>
          </PanelSectionRow>
        )}
        {clips.map((c) => (
          <PanelSectionRow key={c.name}>
            <ButtonItem
              layout="below"
              disabled={busy}
              description={`${(c.size / 1024 ** 2).toFixed(0)} MB · ${fmtDate(c.mtime)} · tap to delete`}
              onClick={() =>
                confirm(
                  "Delete this clip?",
                  `${c.name} will be deleted for good.`,
                  "Delete",
                  () => run(() => deleteClip(c.name))
                )
              }
            >
              {c.name.replace(/\.mp4$/, "")}
            </ButtonItem>
          </PanelSectionRow>
        ))}
        {s.clips.count > CLIPS_SHORT && (
          <PanelSectionRow>
            <ButtonItem layout="below" onClick={() => setShowAll(!showAll)}>
              {showAll ? "Show fewer" : `Show all ${s.clips.count} clips`}
            </ButtonItem>
          </PanelSectionRow>
        )}
      </PanelSection>

      <PanelSection title="Options (apply immediately)">
        <PanelSectionRow>
          <ToggleField
            label="Record automatically with games"
            description="Starts when a game launches, stops when it exits"
            checked={s.config.auto_start}
            onChange={(v: boolean) => change("auto_start", v)}
          />
        </PanelSectionRow>
        <PanelSectionRow>
          <DropdownItem
            label="Delete oldest clips over"
            description="Checked after each save. Off keeps everything."
            rgOptions={opts(s.options.clip_limits_gb, (g) => (g === 0 ? "Off" : `${g} GB`))}
            selectedOption={s.config.max_clips_gb}
            onChange={(o: any) => changeClipLimit(o.data)}
          />
        </PanelSectionRow>
        <PanelSectionRow>
          <ToggleField
            label="Save performance log with clips"
            description="A .csv beside each clip with GPU, encoder and fps readings"
            checked={s.config.stats_with_clips}
            onChange={(v: boolean) => change("stats_with_clips", v)}
          />
        </PanelSectionRow>
      </PanelSection>

      <PanelSection title="Recording quality (changing these restarts recording)">
        <PanelSectionRow>
          <DropdownItem
            label="Replay length"
            description="How far back a saved clip goes"
            rgOptions={opts(s.options.minutes, (m) => `${m} min`)}
            selectedOption={s.config.minutes}
            onChange={(o: any) => changeRestarting("minutes", o.data)}
          />
        </PanelSectionRow>
        <PanelSectionRow>
          <DropdownItem
            label="Resolution"
            description="Maximum size. Never scaled up beyond your screen."
            rgOptions={opts(s.options.resolutions, (r) => (r === "native" ? "Same as screen" : r))}
            selectedOption={s.config.resolution}
            onChange={(o: any) => changeRestarting("resolution", o.data)}
          />
        </PanelSectionRow>
        <PanelSectionRow>
          <DropdownItem
            label="Frame rate"
            rgOptions={opts(s.options.fps, (f) => `${f} fps`)}
            selectedOption={s.config.fps}
            onChange={(o: any) => changeRestarting("fps", o.data)}
          />
        </PanelSectionRow>
        <PanelSectionRow>
          <DropdownItem
            label="Video quality"
            description="Higher is sharper and makes bigger files (Mbps shown for 1440p at 60 fps)"
            rgOptions={opts(s.options.qualities, (q) => `${cap(q)}, ${mbps(q)}`)}
            selectedOption={s.config.quality}
            onChange={(o: any) => changeRestarting("quality", o.data)}
          />
        </PanelSectionRow>
      </PanelSection>

      <PanelSection title="Advanced">
        <PanelSectionRow>
          <DropdownItem
            label="Keep replay in"
            description="RAM uses memory (about 1.8 GB per 15 min at High). Disk avoids that but writes constantly and may wear an SSD."
            rgOptions={opts(s.options.storage, (v) => (v === "ram" ? "RAM" : "Disk"))}
            selectedOption={s.config.storage}
            onChange={(o: any) => changeRestarting("storage", o.data)}
          />
        </PanelSectionRow>
      </PanelSection>
    </>
  );
}

export default definePlugin(() => ({
  name: "Replay Clips",
  titleView: <div>Replay Clips</div>,
  content: <Content />,
  icon: <FaVideo />,
  onDismount() {},
}));
