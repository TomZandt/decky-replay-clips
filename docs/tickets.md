# Tickets

Remaining work after v1.2.0 (2026-11-27). Each ticket is a slice you can verify on its own.
**Blocked by** lists tickets that must be done first. **Status** is `ready-for-agent` when an agent can do
it alone, or `needs-user` when it needs the owner's hardware, accounts or decisions.

Background: [findings](findings.md) (see "Not tested" and "Open questions") and ADRs
[0007 to 0012](adr/README.md).

Not ticketed on purpose: the owner is testing v1.2.0 in Gaming Mode on a controller (autostart with a game,
the new panel, the confirmations, clip delete), and the installer, Steam Deck and AMD/Intel tests.

| # | Title | Blocked by | Status |
|---|---|---|---|
| 1 | Document the Gaming Mode prerequisite | none | ready-for-agent |
| 2 | Offer to install decky-loader from the AUR when it is missing | none | ready-for-agent |
| 3 | Publish the Arch package to the AUR | none | needs-user |
| 4 | Prepare the Decky store submission | none | ready-for-agent |
| 5 | Open the Decky store pull request | 4 | needs-user |
| 6 | Verify the sizing and bitrate choices by eye | none | ready-for-agent |
| 7 | Find where the disk replay buffer lives and check SSD wear | none | ready-for-agent |
| 8 | Check non-Steam shortcuts and Flatpak Steam | none | ready-for-agent |
| 9 | Match the screen's refresh rate | none | ready-for-agent |
| 10 | Handle HDR, multiple monitors and rotated panels | none | ready-for-agent |
| 11 | Prototype in-app clip playback | none | ready-for-agent |
| 12 | Add the package to omarchy-pkgs | 3 | needs-user |
| 13 | Find out why the first tag push did not trigger Release | none | ready-for-agent |

---

## 1: Document the Gaming Mode prerequisite

**What to build:** A reader who finds the plugin learns, before installing, that it only works inside a
gamescope Gaming Mode session, and what they need to get one. Deckshift (the project used for the author's
Gaming Mode on Omarchy) is not packaged, so say what it is, where to get it, and that the plugin does not
install it.

**Blocked by:** None (can start immediately).

**Status:** ready-for-agent

- [ ] The README states the Gaming Mode requirement near the top of Install, with a link to how to get one.
- [ ] It says clearly that nothing here installs or configures Gaming Mode.
- [ ] The Omarchy section lists the three prerequisites (Gaming Mode, Decky Loader, the recorder) in order.

## 2: Offer to install decky-loader from the AUR when it is missing

**What to build:** An Arch user who runs the installer without Decky Loader is offered to install it,
instead of the script stopping with "not found". It must ask first, explain that the AUR package builds from
source and why (the prebuilt binary crashes on CPUs without AVX2), and keep working non-interactively with a
flag.

**Blocked by:** None (can start immediately).

**Status:** ready-for-agent

- [ ] Without Decky, the installer asks before installing and does nothing if the answer is no.
- [ ] It uses whichever AUR helper is present and says so when none is.
- [ ] A `--yes` style flag allows an unattended run.
- [ ] After the install it waits for the Decky service to be up before copying the plugin.
- [ ] Syntax and the main branches are covered by the CI shell checks.

## 3: Publish the Arch package to the AUR

**What to build:** Arch and Omarchy users can install with `yay -S decky-replay-clips` or
`omarchy pkg aur add decky-replay-clips`, then run the setup command once.

**Blocked by:** None (can start immediately).

**Status:** needs-user (needs the owner's AUR account and SSH key)

- [ ] AUR account exists and the package is pushed with the checksums from the 1.2.0 release.
- [ ] The package page shows the right description, dependencies and licence.
- [ ] `yay -S decky-replay-clips` followed by the setup command installs the plugin on a machine that has
  Decky Loader.
- [ ] The release steps in CONTRIBUTING say how to update the AUR package after each release, and the README
  "once published" wording is replaced.

## 4: Prepare the Decky store submission

**What to build:** Everything the store review will ask for is ready before the pull request is opened, with
no surprises. That means reading the parts of the process that were not read yet and acting on them.

**Blocked by:** None (can start immediately).

**Status:** ready-for-agent

- [ ] The new-plugin checklist (the `plugin_addition` template) is read and each item answered in writing.
- [ ] The store's CI and wiki rules are read: does CI build the frontend itself (so `dist/` stays out of git),
  which files are required, and how is the plugin version detected.
- [ ] It is clear whether a plugin that needs an external, unbundled recorder is acceptable, and what it
  must document. If it is not acceptable, the options are written up (bundle it, install it from the plugin,
  or stay outside the store).
- [ ] A store image is chosen and set in `plugin.json`, with the description and tags checked.
- [ ] The result is a short checklist in the repo with each item marked done or open.

## 5: Open the Decky store pull request

**What to build:** The plugin is submitted to the Decky store and, once merged, appears in the store tab.

**Blocked by:** 4.

**Status:** needs-user (the owner's GitHub account, and a review conversation)

- [ ] Pull request adds the plugin as a submodule, using the correct addition template.
- [ ] Reviewer questions are answered, and requested changes are made in this repo.
- [ ] After merge, the README "Not listed yet" line is replaced with how to install from the store.
- [ ] CONTRIBUTING already says each update needs another pull request; confirm the steps match what the
  reviewers actually asked for.

## 6: Verify the sizing and bitrate choices by eye

**What to build:** The two assumptions that were only checked by arithmetic are checked on real clips:
the 4096 pixel cap on the longest side, and the square-root scaling of bitrate with frame rate.

**Blocked by:** None (can start immediately).

**Status:** ready-for-agent

- [ ] A very wide or very large capture is recorded (a virtual output or a test pattern is fine) and either
  works at the capped size or the limit is corrected.
- [ ] Clips at 30, 60, 120 and 144 fps with the same content are compared for quality and file size, and the
  scaling is kept, changed or removed with the reasoning written down.
- [ ] `findings.md` moves both items from "Not tested" to "Verified" or records the correction.

## 7: Find where the disk replay buffer lives and check SSD wear

**What to build:** Users who pick "Keep replay in Disk" know where the data is written and how much, so the
warning is accurate instead of generic.

**Blocked by:** None (can start immediately).

**Status:** ready-for-agent

- [ ] The location the recorder uses in disk mode is found from its documentation or by observation.
- [ ] Written volume per minute at each quality preset is measured.
- [ ] The panel description and the README state the location and a rough figure.
- [ ] If the location is a RAM-backed or unsuitable path on some systems, that is called out.

## 8: Check non-Steam shortcuts and Flatpak Steam

**What to build:** Games added to Steam as non-Steam shortcuts, and Steam installed as a Flatpak, both get
auto record and sensible clip names, or are documented as unsupported.

**Blocked by:** None (can start immediately).

**Status:** ready-for-agent

- [ ] It is established whether a non-Steam shortcut carries a Steam id that the autostart check can see.
- [ ] If not, a fallback is chosen (for example gamescope's focused window) and implemented, or the
  limitation is documented.
- [ ] Clip names for non-Steam games are readable, not just `Replay`.
- [ ] The Flatpak Steam library paths added in 1.2.0 are exercised or the gap is recorded.

## 9: Match the screen's refresh rate

**What to build:** A user can choose a frame rate that follows their display, and handheld refresh modes and
very high refresh screens are covered.

**Blocked by:** None (can start immediately).

**Status:** ready-for-agent

- [ ] A reliable way to read the real refresh rate inside gamescope is found, or ruled out with the reason.
- [ ] If found, a "match screen" option records at the display rate, capped to what the encoder handles.
- [ ] 40, 45 and 50 Hz, and 165 and 240 Hz, are offered or deliberately left out, with the decision recorded
  in an ADR.
- [ ] The README gap list is updated.

## 10: Handle HDR, multiple monitors and rotated panels

**What to build:** Each of the three cases either works or is detected and explained, so nobody gets a
washed-out or wrong-screen clip without knowing why.

**Blocked by:** None (can start immediately).

**Status:** ready-for-agent

- [ ] HDR: the capture is checked on an HDR-capable setup if available; otherwise a warning when HDR is on,
  or documented as unsupported.
- [ ] Multiple monitors: the plugin captures the screen gamescope is on, not just the first one listed, or
  offers a choice.
- [ ] Rotated panels: the size and aspect ratio come out the right way round, or the case is documented.
- [ ] Each case has a line in `findings.md` and the troubleshooting table.

## 11: Prototype in-app clip playback

**What to build:** A yes or no, with evidence, on playing a saved clip from inside the plugin using a
full-screen Decky page and a video element.

**Blocked by:** None (can start immediately).

**Status:** ready-for-agent

- [ ] A throwaway page tries to play a local H.264 clip and the result is recorded: plays, does not play, or
  plays without sound.
- [ ] If it does not play, the reason is found (file access, codec, or both) and whether a local file server
  in the backend would fix it.
- [ ] A recommendation is written: build it, build a simpler thumbnail view, or skip it.

## 12: Add the package to omarchy-pkgs

**What to build:** Omarchy users can install the plugin from Omarchy's own package repo, which then follows
each new release automatically.

**Blocked by:** 3.

**Status:** needs-user (Omarchy maintainers decide what is accepted)

- [ ] The AUR package has real users and no open install problems.
- [ ] A package entry is proposed in the Omarchy package repo, built from the release.
- [ ] The README Omarchy section is updated to the shorter install.

## 13: Find out why the first tag push did not trigger Release

**What to build:** The cause is known, so the next release does not need a manual tag re-push, or the
workaround is written down.

**Blocked by:** None (can start immediately).

**Status:** ready-for-agent

- [ ] The v1.2.0 tag push is compared with the later re-push (what differed: same push as the workflow file,
  tag and branch together, or something else).
- [ ] A cause is identified from the workflow run history, or a small test tag is used to reproduce it.
- [ ] CONTRIBUTING gets either the fix (for example push the branch first, then the tag) or the workaround.
