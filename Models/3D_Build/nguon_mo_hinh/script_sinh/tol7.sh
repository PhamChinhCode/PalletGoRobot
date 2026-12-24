export PYTHONIOENCODING=utf-8
for p in vao ra; do for a in "1 55" "1 -55" "2 55" "2 -55"; do set -- $a; python tol7.py $1 $2 $p > t7_${p}_$1_$2.txt 2>&1 & done; done
for p in san xoaye xoayz1 xoayz2 xoayz3 thap ngang z0 q0z q0zp san75; do python tol7.py 1 55 $p > t7_$p.txt 2>&1 & done; wait; date
