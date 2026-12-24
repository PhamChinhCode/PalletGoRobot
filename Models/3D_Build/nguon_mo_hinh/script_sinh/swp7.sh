cd "/c/Users/phamv/AppData/Local/Temp/claude/s/722089918988/scratchpad/cad2-e50f"; export PYTHONIOENCODING=utf-8
if [ "$1" != noexp ]; then for a in khung gam_xe vo_xe dan_dong_ngang tang_khoang xe_ngang tay_l tru_quay xe_nang hop_dien_phai hop_dien_trai; do ~/.cache/cad.NsdoGA project --only $a.asm --stl sw7/$a.stl > sw7/$a.txt 2>&1; done; fi
for p in cat lay ke xoay; do for a in "1 55" "1 -55" "2 55" "2 -55"; do set -- $a; [ $p = xoay ] && [ $2 = -55 ] && continue; python sweep7.py $1 $2 $p > s7_${p}_$1_$2.txt 2>&1 & done; done; wait; date
