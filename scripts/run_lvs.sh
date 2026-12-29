#!/bin/bash
exec > /tmp/full_drc_lvs.txt 2>&1
source ~/.bashrc 2>/dev/null
echo "=== ALL DRC RULES VIOLATED ==="
grep -E "^Rule No\.|^Real Error Count" /tmp/assura_drc/opamp_drc.err
echo "=== ASSURA LVS ==="
rm -rf /tmp/assura_lvs
mkdir -p /tmp/assura_lvs
cd ~/Desktop/AT
cat << 'EOF' > /tmp/assura_lvs/lvs.rsf
avParameters(
  ?inputLayout ( "df2" "OpAmp_90nm" )
  ?cellName "opamp_2stage"
  ?viewName "layout"
  ?technology "gpdk090"
  ?techLib "/home/buet/cadence/gpdk090_v4.6/assura_tech.lib"
  ?rulesFile "/home/buet/cadence/gpdk090_v4.6/assura/extract.rul"
  ?runName "opamp_lvs"
  ?workingDirectory "/tmp/assura_lvs"
  ?overwrite t
  ?userUnits "micron"
  ?flagOffGrid .005
  ?avrpt t
)
avCompareRules(
  schematic(
    netlist( df2 "OpAmp_90nm" "opamp_2stage" "schematic" )
  )
  bindingFile( "/home/buet/cadence/gpdk090_v4.6/assura/bind.rul" )
)
EOF
cat /home/buet/cadence/gpdk090_v4.6/assura/compare.rul >> /tmp/assura_lvs/lvs.rsf
assura /tmp/assura_lvs/lvs.rsf > /tmp/assura_lvs/run.log 2>&1
echo "LVS_EXIT=$?"
if [ -f /tmp/assura_lvs/opamp_lvs.cls ]; then
  echo "--- LVS CLS ---"
  cat /tmp/assura_lvs/opamp_lvs.cls | head -n 120
else
  tail -n 50 /tmp/assura_lvs/run.log
fi
