#!/bin/bash
exec > /tmp/check_drc_lvs.txt 2>&1
source ~/.bashrc 2>/dev/null
cd ~/Desktop/AT

# 1. Check markers from SKILL
virtuoso -nograph -replay /tmp/check_markers.il -log /tmp/check_markers.log >/dev/null 2>&1
grep -E "===|  MARKER " /tmp/check_markers.log | head -n 60

# 2. Run Assura DRC
rm -rf /tmp/assura_drc
mkdir -p /tmp/assura_drc
cat << 'EOF' > /tmp/assura_drc/drc.rsf
avParameters(
  ?inputLayout ( "df2" "OpAmp_90nm" )
  ?cellName "opamp_2stage"
  ?viewName "layout"
  ?rulesFile "/home/buet/cadence/gpdk090_v4.6/assura/drc.rul"
  ?runName "opamp_drc"
  ?workingDirectory "/tmp/assura_drc"
  ?flagNon45 t
  ?flagOffGrid .005
  ?userUnits "micron"
  ?overwrite t
  ?textPriOnly nil
  ?joinPins top
  ?modifyHierarchy nil
  ?avrpt t
)
EOF
echo "=== ASSURA DRC ==="
assura /tmp/assura_drc/drc.rsf > /tmp/assura_drc/run.log 2>&1
echo "DRC_EXIT=$?"
if [ -f /tmp/assura_drc/opamp_drc.err ]; then
  echo "--- DRC ERR ---"
  cat /tmp/assura_drc/opamp_drc.err | head -n 80
else
  tail -n 30 /tmp/assura_drc/run.log
fi
if [ -f /tmp/assura_drc/opamp_drc.sum ]; then
  echo "--- DRC SUM ---"
  grep -iE "total|error|rule" /tmp/assura_drc/opamp_drc.sum | head -n 40
fi
