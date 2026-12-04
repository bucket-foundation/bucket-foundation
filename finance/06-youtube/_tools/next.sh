#!/bin/bash
R=$(cd "$(dirname "$0")/.." && pwd)
for id in $(grep '^OK' $R/_tools/pull-status.txt | awk '{print $3}'); do
  [ -s $R/videos/$id/DIGEST.md ] || { echo $id; exit; }
done
