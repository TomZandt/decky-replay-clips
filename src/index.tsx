import {
  ButtonItem,
  DropdownItem,
  PanelSection,
  PanelSectionRow,
  ToggleField,
} from "@decky/ui";
import { callable, definePlugin, toaster } from "@decky/api";
import { useEffect, useState } from "react";
import { FaVideo } from "react-icons/fa";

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
  };
  options: {
    minutes: number[];
    resolutions: string[];
    fps: number[];
    qualities: string[];
  };
};

const getState = callable<[], State>("get_state");
const start = callable<[], boolean>("start");
const stop = callable<[], boolean>("stop");
const saveClip = callable<[], boolean>("save_clip");
const saveAndStop = callable<[], boolean>("save_and_stop");
const setConfig = callable<[key: string, value: unknown], unknown>("set_config");

const cap = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);
const opts = (vals: (string | number)[], fmt: (v: any) => string) =>
  vals.map((v) => ({ data: v, label: fmt(v) }));

function Content() {
  const [s, setS] = useState<State | null>(null);
  const [busy, setBusy] = useState(false);

  const refresh = async () => setS(await getState());
  useEffect(() => {
    refresh();
    const t = setInterval(refresh, 2000);
    return () => clearInterval(t);
  }, []);

  if (!s) return <PanelSection title="Replay Clips">Loading…</PanelSection>;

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

  return (
    <>
      <PanelSection title="Replay Clips">
        <PanelSectionRow>
          <div>
            {s.running ? "● Recording" : "○ Stopped"}
            {!s.gamescope && " (not in Gaming Mode)"}
            {s.error && ` — ${s.error}`}
          </div>
        </PanelSectionRow>
        {s.running && s.stats && s.stats.gpu !== undefined && (
          <PanelSectionRow>
            <div style={{ fontSize: "12px", opacity: 0.8 }}>
              GPU {s.stats.gpu}% · Enc {s.stats.enc}%
              {s.stats.enc_fps ? ` · ${s.stats.enc_fps} fps` : ""}
              {s.stats.enc_lat_us ? ` · ${(Number(s.stats.enc_lat_us) / 1000).toFixed(1)} ms` : ""}
              {s.stats.rec_fps ? ` · rec ${s.stats.rec_fps}` : ""}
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
                  body: ok ? `Last ${s.config.minutes} min → ~/Videos/Replays` : "Start the buffer first",
                });
              })
            }
          >
            Save clip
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
                  title: ok ? "Clip saved, buffer stopped" : "Save failed",
                  body: ok ? "~/Videos/Replays" : "Buffer is still running",
                });
              })
            }
          >
            Save clip &amp; stop buffer
          </ButtonItem>
        </PanelSectionRow>
        <PanelSectionRow>
          <ButtonItem
            layout="below"
            disabled={busy}
            onClick={() => run(() => (s.running ? stop() : start()))}
          >
            {s.running ? "Stop buffer (discard)" : "Start buffer"}
          </ButtonItem>
        </PanelSectionRow>
        <PanelSectionRow>
          <ToggleField
            label="Auto record"
            description="Start when Gaming Mode starts"
            checked={s.config.auto_start}
            onChange={(v: boolean) => change("auto_start", v)}
          />
        </PanelSectionRow>
        <PanelSectionRow>
          <ToggleField
            label="Save stats with clips"
            description="Writes a .stats.csv beside each clip (GPU, encoder, fps)"
            checked={s.config.stats_with_clips}
            onChange={(v: boolean) => change("stats_with_clips", v)}
          />
        </PanelSectionRow>
      </PanelSection>

      <PanelSection title="Settings (restarts recorder, clears buffer)">
        <PanelSectionRow>
          <DropdownItem
            label="Clip length"
            rgOptions={opts(s.options.minutes, (m) => `${m} min`)}
            selectedOption={s.config.minutes}
            onChange={(o: any) => change("minutes", o.data)}
          />
        </PanelSectionRow>
        <PanelSectionRow>
          <DropdownItem
            label="Resolution"
            rgOptions={opts(s.options.resolutions, (r) => (r === "native" ? "Native" : r))}
            selectedOption={s.config.resolution}
            onChange={(o: any) => change("resolution", o.data)}
          />
        </PanelSectionRow>
        <PanelSectionRow>
          <DropdownItem
            label="Frame rate"
            rgOptions={opts(s.options.fps, (f) => `${f} fps`)}
            selectedOption={s.config.fps}
            onChange={(o: any) => change("fps", o.data)}
          />
        </PanelSectionRow>
        <PanelSectionRow>
          <DropdownItem
            label="Bitrate"
            rgOptions={opts(s.options.qualities, cap)}
            selectedOption={s.config.quality}
            onChange={(o: any) => change("quality", o.data)}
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
