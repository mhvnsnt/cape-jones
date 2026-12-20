#!/bin/bash
cd ~/workspace/cape-jones-rig/sunset-punch-improved-20261220 || exit 1
for attempt in $(seq 1 30); do
  echo "=== attempt $attempt $(date) ===" >> build2.log
  python3 build_improved.py >> build2.log 2>&1
  if grep -q "^DONE " build2.log; then echo "RUNNER DONE" >> build2.log; exit 0; fi
  sleep 20
done
echo "RUNNER EXHAUSTED" >> build2.log
