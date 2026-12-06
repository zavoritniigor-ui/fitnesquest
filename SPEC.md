# FitnesQuest — engine teardown and implementation brief

**For:** the agent that writes the game code.
**From:** the reverse-engineering agent.
**Date:** 2026-12-06.

**Goal.** The FitnesQuest engine must behave as close to the reference game as possible, so that the workouts are as effective for the body. There is no coach and no coached classes, and there are few music tracks; the engine itself is what has to match. Only mechanics are covered here — timing, geometry, feedback. No game files, assets, audio or footage are used or copied; everything comes from observing gameplay.

## 0. How to use this document

- Sections 1–9 are the mechanics. Each says what is **Measured** (numbers from footage), **Observed** (visible, no numbers) and **Unknown**.
- Section 10 is the reference session: 55 s of real gameplay, section by section. Use it as the test vector.
- Section 11 maps every rule to the FitnesQuest code.
- Section 12 lists what is still unknown and the recording that closes each item.
- Section 13 is the acceptance checklist.
- Values marked *assumed* depend on two unverified constants (§1.3). Every such value is also given in target diameters, so it can be rescaled when either constant is corrected.

## 1. What the game is

The player stands on a round platform holding two bats, one white and one dark. Targets come out of a portal ring far ahead and fly straight at the player. Each target belongs to one hand: white target → white bat, dark target → dark bat. The player hits them in time with the music. Between targets, glowing triangles fly at the player: squat under the low ones, lean under the tilted ones. Sometimes the world turns and the player turns with it. There is no HUD during play, no score popups and no timing-judgement text; the score appears on the results screen.

The feel to reproduce: **targets come to the player, all the way.** Nothing is aimed at or reached for. The hands work in a small zone in front of the chest.

### 1.1 Conventions

- Player origin: floor, platform centre. +X right, +Y up, +Z forward along the current heading.
- Eye point `E = (0, h_e, 0)`, `h_e = 0.93 × player height` (1.67 m for a 1.80 m player).
- `D` = diameter of the target's cap ≈ 0.25 m (range 0.2–0.3).
- Time unit: the beat. Timing rules are stated in beats; they were measured at one tempo, 95 BPM.

### 1.2 Beat grid of the analysed session

95.09 BPM; beat = 0.631 s; beat *k* at `t = 0.210 + 0.631·k` seconds. Kick and clap onsets sit on this grid for the whole song (`data/beat-grid.json`).

### 1.3 Assumptions

- **Focal length 840 px** for the 1024 px first-person capture (about 63° across). Not verified.
- **D ≈ 0.25 m**, from third-person tutorial frames (target against head and body height).

## 2. The approach — the core rule

Applies to targets and triangles alike.

**Measured**

1. Every object appears at the portal exactly **2 beats** before its beat and reaches the player on that beat. First target: first visible at the ring at 21.55 s, gone at 22.83 s — 1.28 s, 2.03 beats. For three more targets the fitted width 2 beats before the vanish is 13.5–14.5 px, the same as at emergence. This was measured on one song at 95 BPM, where 2 beats are 1.26 s. Whether the rule is a fixed number of beats or a fixed time is **not known**; nothing was measured at other tempos.
2. **Constant speed, no easing.** `1/width` is linear in time over the last 0.9 s before the vanish (R² = 0.99). Data: `data/target1-approach.csv`.
3. Speed = **44–50 D per second** (11–12.5 m/s at D = 0.25 m).
4. The portal is **about 60 D (15 m)** from the eyes. The target's apparent width in the 1024 px frame: 14 px at the portal, 110 px 0.15 s before the vanish, 300–450 px at the vanish.
5. The path is a **straight line** from the emergence point to the strike point.

**Observed**

- The portal is a ring about 6.7 D (1.7 m) across, centred at eye level. Targets come out of its lower edge, 0.7–0.9 m below eye level.
- In the two-portal section the rings are about 3 m apart, side by side.
- Triangles appear at the portal as well and travel with the targets.

**Do not** ease the approach. Keep the travel time (2 beats by default), the speed (44–50 D/s) and the spawn distance as config values: they were measured at one tempo only, and on a fast song they cannot all stay the same (§12).

## 3. Where targets are struck

**Measured.** Position of the target at, or just before, the vanish. In D, and in metres for D = 0.25 m. X is relative to the view centre at that moment.

| t (s) | hand | X/D | Y/D below eyes | Z/D | X (m) | Y (m) | Z (m) |
|---|---|---|---|---|---|---|---|
| 22.80 | right | +0.18 | 1.17 | 1.92 | +0.05 | −0.29 | 0.48 |
| 27.87 | right | +0.27 | 1.15 | 1.05 | +0.07 | −0.29 | 0.26 |
| 36.64 | right | +1.23 | 0.46 | 3.03 | +0.31 | −0.12 | 0.76 |
| 38.54 | right | +1.31 | 0.29 | 3.57 | +0.33 | −0.07 | 0.89 |
| 49.26 | left | +0.92 | 0.75 | 3.28 | +0.23 | −0.19 | 0.82 |
| 51.78 | right | +0.50 | 0.34 | 3.59 | +0.13 | −0.09 | 0.90 |
| 51.78 | left | +0.14 | 1.32 | 3.59 | +0.04 | −0.33 | 0.90 |

The first two rows are at the vanish. The others are 0.05 s before the spark burst, so the target is still 0.3–0.6 m further out; the view was turning in the last rows, so their X is approximate.

**The rule.** Targets fly at the upper body and are destroyed **0.25–0.5 m in front of the eyes**, between eye level and 0.35 m below it, within ±0.35 m sideways, on the side of the bat that hits them. Nothing is struck beside the body or at full arm's reach.

## 4. Targets: look and meaning

**Observed**

- Shape: a rounded cap with a glowing orange tail — a droplet. White cap for the white bat, dark grey cap for the dark bat.
- A dotted trail from the portal to the target (seen in the two-portal section).
- The portal ring: a bright arch in third-person footage, a dark ring in first person.

## 5. The hit

**Measured**

- At contact the target disappears in that frame, and shards of its colour appear in its place.
- Sparks (yellow or green) follow **0.02–0.09 s** later. On strong hits a blue grid flashes for about 0.3 s.
- In the reference session the vanish was **0.09–0.13 s before the beat** (22.83 against 22.93; 27.88 against 27.97; 49.30 against 49.43). This is where a good player hits; it is not the hit window.

**Unknown**

- The hit window: how early or late a hit still counts. There are no misses in the recording.
- What a miss looks like, and when it is registered.
- The speed threshold for a strong hit.

## 6. Triangles

**Observed (official tutorials, captions)**

- Types: **low** ("squat under the peak"), **offset**, **tall**, **tunnel** (three in a row), **tilted** and **rotated** ("brace core, drop hips", "flex torso", with a leg lift).
- Glowing white outlines with the base on the floor.
- Each triangle carries one or two targets inside it.

**Measured**

- Low triangle: apex at **0.75–0.86 × player height** (1.3–1.5 m for 1.75 m); base about 1.6–1.8 × height (about 3 m). Rough.
- Tunnel triangle: apex about 1.3 × height (2.2 m), base wider than 1.9 × height; the three triangles about 1.5 m apart (0.1–0.15 s).
- Travel: the first tunnel triangle is visible at the portal at 31.10 s and over the player at about 32.3 s — the same 2-beat approach as the targets.
- Cadence in the reference session: one triangle every 2 beats for 9 s (32.7–41.5 s), then again at 65.7–69 s and 72–74 s.

**Unknown**

- What happens when the player fails a triangle.
- Whether the size is fixed or scaled to the player.

## 7. Turns

**Observed**

- The world rotates around the player; portals and targets keep coming along the new heading.
- The blue grid is on during the turn. The official tutorial captions it "brace core".
- Two portals are often visible around a turn.

**Measured (rough)**

- Two turns in the same direction, at about 45–48 s and 50–52 s; each about 60° over about 3 s, peaking near 30°/s. The angle depends on the assumed focal length.

**Unknown**

- How a turn is announced, and how long before.

## 8. Bats and platform

**Observed.** Bats are about 0.7 m long (0.4–0.5 × body height), one white and one dark. The platform is a disc about 2 m across.

## 9. Intensity levels

**Observed.** Low (L), Medium (M), High (H) and Pros Only exist. The level of the reference session is not shown.

**Unknown.** How the levels differ. Public descriptions say Low has fewer targets, recognisable patterns, more time to squat and shorter turns, and High has many triangles, turns and targets; this is not measured.

## 10. Reference session — the test vector

Beat numbers follow the grid in §1.2.

| Time (s) | Beats | What happens |
|---|---|---|
| 3.5–9.5 | | Countdown 3-2-1, about 2 s per count; a grid flash at the start |
| 21.55–31.5 | 34–50 | **A.** One portal. One target every 2 beats, at beats 36, 38, 40, 42, 44, 46, 48, 50. Hands alternate: white, white, dark, dark, white, white, dark, dark |
| 31.5–32.4 | 50–51 | Tunnel of three triangles with a dark target inside |
| 32.7–41.5 | 51–65 | **B.** One squat triangle every 2 beats, each with 1–2 targets inside. Power hits at beats 50, 52, 54, 56, 58, 59, 61, 65 |
| 41.5–43.2 | 65–68 | **C.** Targets only |
| 43.2–48 | 68–76 | **D.** Turn 1, with targets; a second portal appears |
| 48–50 | 76–79 | **E.** Targets |
| 50–52.2 | 79–82 | **F.** Turn 2 |
| 52.2–62 | 82–98 | **G.** Two portals about 3 m apart; streams of white and dark targets with dotted trails, 1 beat and 0.5 beat apart, sometimes in pairs |
| 62–65.6 | 98–104 | **H.** Lean: the view tilts about 12° for 3.5 s with the grid on; targets. No triangle outline was seen in the sampled frames |
| 65.7–69 | 104–109 | **I.** Four triangles with pairs of targets |
| 69–72 | 109–114 | **J.** Targets |
| 72–74 | 114–117 | **K.** Three triangles with targets |
| 74–76 | 117–120 | **L.** Targets; end |

Power hits (sparks) in this session: 55 in 53 s. Full list with beat positions: `data/power-hits.csv`.

## 11. Implementation map for FitnesQuest

State of the code in the main checkout on 2026-12-06, and what the rules above require.

| File | Now | Required |
|---|---|---|
| `Assets/_Project/Scripts/Gameplay/ApproachCurve.cs` | eased: `Ease` 0.5 — slow at the portal, fastest at the end | linear (`Ease` = 1) |
| `Assets/_Project/Scripts/Core/GameplayConfig.cs` | `reactionBeats` 3 / 2.5 / 2.5; travel time clamped to 1.1–1.35 s; `approachSpeed` 12 / 14 / 15 m/s; `approachEase` 0.5; `hitTimeWindow` 0.12 s | `reactionBeats` = 2 on all levels, as a config value (§2); clamp widened (about 0.6–2.0 s) so that 2 beats hold at any tempo; `approachEase` = 1; speed = 44–50 × D (about 12 m/s at D = 0.25 m), also a config value; `hitTimeWindow` stays a tunable until measured |
| `Assets/_Project/Scripts/Core/BeatmapRulesConfig.cs` | `sideSwingSeries` = true (V6: targets only beside the body) | false — that rule is dropped |
| `Assets/_Project/Scripts/Rhythm/SideSwingRemap.cs` | remaps targets to the side of the body | not used |
| `Assets/_Project/Scripts/Gameplay/TargetPlacement.cs` | strike plane from the calibrated reach | strike zone in front of the upper body (§3): Z 0.25–0.5 m from the eyes, Y from eye level to −0.35 m, X ±0.35 m by hand |
| `Assets/_Project/Scripts/Gameplay/BeatObjectSpawner.cs` | portal placement from the curve | portal ring at eye level, 60 D ahead, 6.7 D across; targets emerge at its lower edge and fly straight to the strike point; triangles use the same approach |
| `Assets/_Project/Scripts/Gameplay/TriangleShape.cs`, `Obstacle.cs` | squat apex about 1.65 m | low triangle: apex 0.75–0.86 × height, base about 1.7 × height; tunnel = three triangles about 1.5 m apart |
| `Assets/_Project/Scripts/Gameplay/HitFeedback.cs` | shards at once; the hit sound is moved to the beat (up to 0.12 s early) | shards at contact; sparks or firework 0.02–0.09 s later; blue grid flash about 0.3 s on strong hits |
| `Assets/_Project/Scripts/Core/VisualConfig.cs` | `targetScale` 1.3 | cap diameter D ≈ 0.25 m |
| choreography / beatmap generator | | cadence: 2 beats between targets in sparse parts, 1 and 0.5 in dense parts; one triangle every 2 beats with 1–2 targets; turns of about 60° in about 3 s |

Keep what already matches: no HUD in play, pooled objects, the DSP clock, swept hit detection, colour-matched bats.

## 12. Unknowns, and the recording that closes each

| Unknown | Recording that answers it |
|---|---|
| Approach on fast songs | a 60 s recording of a song at 120 BPM or more: is a target visible for 2 beats (a shorter time) or for about 1.3 s? |
| Hit window; miss behaviour | 60 s of play with about 10 targets deliberately left alone, and some hit as early and as late as possible |
| Score formula | the results screen after a session (score, accuracy, power) |
| Strong-hit threshold | the same session: which hits get the firework and the grid |
| Intensity differences | 60 s each on Low, Medium and High |
| Triangle failure | a squat section with three triangles failed on purpose |
| Turn announcement | a turn recorded from 5 s before it starts |
| Focal length (replaces the 840 px assumption) | a 1 m ruler held 1.0 m from the headset, distance measured with a tape, recorded for a few seconds |
| Target diameter D; bat length | with the focal length known: a frame at the moment of a hit where the bat and the target overlap; the ratio of their apparent sizes gives D from the bat length, and the bat length needs a tape measure from grip to tip |

## 13. Acceptance checklist

1. A target is visible for 2 beats (a config value, §2), and its distance to the strike point decreases linearly.
2. At the strike point the target is 0.25–0.5 m from the eyes, between eye level and 0.35 m below it, within ±0.35 m sideways.
3. The player never needs to reach: with the bats held in front of the chest, every target can be hit.
4. On contact the target disappears and shards appear in the same frame; sparks follow within 0.1 s.
5. A low triangle's apex is at 0.75–0.86 × the calibrated height, and it arrives on the same 2-beat approach.
6. A turn rotates the world about 60° in about 3 s with the grid on.
7. There is no HUD and no judgement text during play.

## 14. Method and sources

- **First-person recording:** 79 s, 1024×1024, 72 Hz capture with dropped frames. Frame times were taken from the container, not from frame index ÷ fps. The recording is private and is not in this repository.
- **Public tutorial videos of the reference game (YouTube):** five short videos on targets, triangles, turns, intensity levels and leg lifts.
- **Scripts:** `tools/`. **Data:** `data/`.
