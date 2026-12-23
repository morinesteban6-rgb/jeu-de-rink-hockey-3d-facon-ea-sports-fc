cd "$(dirname "$0")"; printf '%s\n' "13100 13660 f6" "11640 12170 f5" "0 420 f1" "9660 10080 f4" "13955 14285 f7" "2760 3040 f2" "7330 7520 f3" | D=2.4 xargs -P4 -L1 node gp.cjs film 44; echo fini
