# Universal hand/joint standard (all characters, owner Dec 20 2026 01:25 CST)

Owner: hands scaling/rotating wrong on all characters/models; gate and
standard for joints, rotations, limits, scaling on hands, never regress.

1. Canonical scale is proximal-to-distal LENGTH per hand type measured
   against the character native hand length, never one ink-width for
   differently oriented pieces (point/open/grab/fist differ). Deviation
   >3% FAIL (broadcast contract).
2. Each swap registers proximal (wrist) and distal (fingertip/knuckle)
   fractions; authored distal vector is rotated to the forearm axis
   (shoulder+elbow cumulative single-axis Euler) plus wrist bend.
3. Joint limits gated: shoulder |85|deg, elbow bend 130deg /
   hyperextension 15deg, wrist bend clamped and gated +-35deg
   (broadcast hard fail >90deg remains).
4. Proximal anchor placed at wrist pulled back under forearm cuff;
   hand under forearm/wrist tape; baked L/R, no runtime mirroring
   (mirror baked, authored vector mirrored in registry math).
5. Palm/back/side view pose-authored, thumb medial palm-to-viewer.
6. Proof: zoom hands sheet + full poses + gate JSON hand_standard
   table (canon len, rendered len, deviation, ink size, rotation).
