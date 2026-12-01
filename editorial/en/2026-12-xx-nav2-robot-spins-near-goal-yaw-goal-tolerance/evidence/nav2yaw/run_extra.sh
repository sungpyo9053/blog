#!/bin/bash
# extra repetitions after first sweep showed oscillation only at small tolerances
cd ~/nav2yaw
for n in 4 5 6; do for tol in 0.01 0.005 0.002 0.001 0.0005 0.0001; do
  ./run_one.sh $tol $n > /dev/null 2>&1
  echo "$(TZ=Asia/Seoul date +%T) done $tol $n: $(grep RESULT run_${tol}_${n}.log)" >> run_all.progress
done; done
for n in 1 2 3; do for tol in 0.002 0.0005 0.0001; do
  ./run_one.sh $tol $n > /dev/null 2>&1
  echo "$(TZ=Asia/Seoul date +%T) done $tol $n: $(grep RESULT run_${tol}_${n}.log)" >> run_all.progress
done; done
echo EXTRADONE >> run_all.progress
