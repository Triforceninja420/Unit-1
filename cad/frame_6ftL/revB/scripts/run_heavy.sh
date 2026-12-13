#!/bin/bash
# wait until the box has fewer than 2 heavy processes (openscad / sims / pytest / cadquery at >40 % CPU), then run "$@" niced
cd /workspace/unit1_cad_revB
while true; do
  n=$(ps -eo pcpu,args --no-headers | awk '$1>40 && ($0 ~ /openscad|python|pytest|mujoco/) && ($0 !~ /sand-|websockify/)' | wc -l)
  if [ "$n" -lt 2 ]; then break; fi
  echo "$(date +%T) waiting, heavy=$n" >> logs/wait.log; sleep 15
done
echo "$(date +%T) start: $*" >> logs/wait.log
nice -n 10 "$@"
echo "$(date +%T) done rc=$?" >> logs/wait.log
