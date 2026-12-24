cd "/c/Users/phamv/AppData/Local/Temp/claude/s/722089918988/scratchpad"; export PYTHONIOENCODING=utf-8 PYTHONUTF8=1
python cad2-e50f/gen8/parts6.py && python cad2-e50f/gen8/parts8.py && python cad2-e50f/gen8/gen_asm.py && python cad2-e50f/gen8/dens.py
T=$(cygpath -m $PWD/cad2-e50f/tmpd); TEMP=$T TMP=$T TMPDIR=$T ~/.cache/cad.NsdoGA cad2-e50f/project --picture cad2-e50f/look.png "$@" > cad2-e50f/out.txt 2>&1;  grep -v '^"' cad2-e50f/out.txt | cut -c1-300 | head -${N:-40}
cp cad2-e50f/tmpd/bodies.txt cad2-e50f/bodies.txt
