# Mocap clean/smooth standard (Mars, 2026-12-20 16:50-16:53 CST)
V2 saved untouched. Cleaner/smoother fixed version is V3. Make all mocap dances cleaner and accurate this way, every time:
1. Visibility-aware landmark repair: low-visibility (<0.5) points interpolated between good frames, never snap.
2. One Euro filter on landmark xy (speed-adaptive: kills rest jitter, preserves fast beats).
3. Joint angles smoothed as unit vectors (sin/cos, short-arc wrap) + Savitzky-Golay win9/poly3 (peak-preserving). No box blur, no raw mocap.
4. Animation on top of approved rig only: placements/pegs/joint limits unchanged, elbow/knee gap 0, arm-front-snap above torso AND face/neck, clean mouth, two eyes, no burn-in, no window crop, layered approved background.
5. Report shake metrics (mean acceleration, p95/max step) vs previous build before showing.
V3 result vs V2: arm_upper meanacc 3.98/2.76 -> 0.27/0.27; arm_lower 9.56/7.80 -> 1.70/1.69; p95 step roughly halved or better. Honest: source waist-up, legs timed to hip sway.

## V4 mix update (Mars, 2026-12-20 17:03-17:06 CST)
V3 saved own version. V2 fun, arms glitchy in SOME parts not all; V3 too slow/clean/boring, fun taken out. Standard is now V4 mix: lighter One Euro (landmarks mincut 2.2/beta 0.025, angles 1.8/0.02) + Savitzky-Golay win5 + targeted Hampel despike ONLY points >28deg from neighbour median. Keep V2 energy/speed, clean only glitchy parts, never slow whole dance. V4 metrics vs V2: arm_upper meanacc 3.98/2.76 -> 1.01/0.67; arm_lower 9.56/7.80 -> 2.94/3.06 (V3 was 0.27/0.27 and 1.70/1.69, too clean).
