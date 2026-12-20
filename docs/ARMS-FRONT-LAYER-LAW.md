# ARMS-FRONT / ANATOMICAL LAYERING LAW (APPROVED owner Dec 20 17:49 CST)

Owner approved the dancers arms-front sweep and made it a standard/law for
ALL rigs and ALL arm movement, every character, every scene:

- Arms in front of the torso stay on the TOP layer. Upper arms/biceps,
  forearms and hands crossing in front of the body never phase beneath
  the torso (Cape Jones rule).
- Arms go behind ONLY for a stated anatomical reason, posed on purpose:
  folding/crossing arms behind the back, handcuffed, arm behind the back,
  arm behind the head relaxing/lounging, or an equivalent authored reason.
- Always anatomically correct and layered correctly; never wrong by
  accident, never a default z-order accident.
- Implementation (dancers, main 8782c1f3ce79): forearm z47 / upper_arm z48 /
  hand z50 via rig arm_zmap(pose), forearm behind bicep at elbow, whole
  chain in front of torso stack. Pose(arms_behind=True/L/R) is the only
  behind route (hand16/forearm17/upper18). Gate PASS crossed arms all
  three girls: front matches arm art, behind matches torso art.
- Every new rig/renderer must implement the same contract and gate it
  (crossed-front pose + intentional-behind pose) before showing.
