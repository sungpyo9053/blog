#!/bin/bash
# runs 2..3 for 0.25 (run 1 done separately), 1..3 for others
cd ~/nav2yaw
for n in 1 2 3; do for tol in 0.25 0.5 0.05 0.02 0.01 0.005 0.001; do
  [ "$tol" = 0.25 ] && [ $n = 1 ] && continue
  ./run_one.sh $tol $n > /dev/null 2>&1
  echo "$(TZ=Asia/Seoul date +%T) done $tol $n: $(grep RESULT run_${tol}_${n}.log)" >> run_all.progress
done; done
echo ALLDONE >> run_all.progress
