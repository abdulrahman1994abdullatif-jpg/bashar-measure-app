#!/usr/bin/env bash
# Builds a test copy of web/index.html (with a window.T() hook for reading state) and runs every test.
# Usage: tests/run.sh [test_name ...]   e.g. tests/run.sh test_simple_mode
set -u
cd "$(dirname "$0")"
mkdir -p .build
python3 - <<'PY'
s=open('../web/index.html',encoding='utf-8').read()
a="const main=$('#main');"
assert a in s, 'hook anchor missing'
open('.build/test.html','w',encoding='utf-8').write(s.replace(a,a+"window.T=()=>({P,VB});",1))
PY
tests=("$@"); [ ${#tests[@]} -eq 0 ] && tests=(test_simple_mode test_dxf_detect_columns test_sketch_walls test_phone_editor test_wall_elevation test_quick_entry test_sync)
fail=0
for t in "${tests[@]}"; do
  echo "=== $t"; out=$(timeout 300 python3 -I "$t.py" 2>&1); code=$?
  echo "$out" | tail -15
  # FAIL if the test crashed, or if any "errors" line lists an error that is not a 404 resource error.
  bad_errs=$(printf '%s\n' "$out" | python3 -I -c '
import sys,ast,re
bad=0
for ln in sys.stdin:
    if not ln.startswith("errors"): continue
    rest=ln[len("errors"):].strip()
    try: lists=ast.literal_eval("("+re.sub(r"\]\s+\[","],[",rest)+",)") if rest else ()
    except Exception: bad+=1; continue
    for L in lists:
        for e in (L if isinstance(L,(list,tuple)) else [L]):
            if "404" not in str(e): bad+=1
print(bad)')
  if [ $code -ne 0 ]; then
    echo "RESULT $t: FAIL (exit $code)"; fail=1
  elif [ "${bad_errs:-1}" != "0" ]; then
    echo "RESULT $t: FAIL ($bad_errs non-404 errors)"; fail=1
  else
    echo "RESULT $t: PASS"
  fi
done
exit $fail
