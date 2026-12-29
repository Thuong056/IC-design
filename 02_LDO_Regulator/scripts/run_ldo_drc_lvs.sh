#!/bin/bash
exec > /dev/shm/ldo_work/ldo_drc_lvs.txt 2>&1
source /home/buet/.bashrc 2>/dev/null
cd /home/buet/Desktop/AT

echo "=== 1. BUILD LDO LAYOUT XL (V2) ==="
virtuoso -nograph -replay /dev/shm/ldo_work/route_ldo_layout.il -log /dev/shm/ldo_work/route_ldo_layout.log >/dev/null 2>&1
grep -E "RES_PINS|LDO_LAYOUT_V2_DONE|Error" /dev/shm/ldo_work/route_ldo_layout.log | tail -n 30

echo "=== 2. ASSURA DRC ==="
rm -rf /dev/shm/ldo_work/assura_drc
mkdir -p /dev/shm/ldo_work/assura_drc
cat << 'EOF' > /dev/shm/ldo_work/assura_drc/drc.rsf
avParameters(
  ?inputLayout ( "df2" "OpAmp_90nm" )
  ?cellName "ldo_90nm"
  ?viewName "layout"
  ?rulesFile "/home/buet/cadence/gpdk090_v4.6/assura/drc.rul"
  ?runName "ldo_drc"
  ?workingDirectory "/dev/shm/ldo_work/assura_drc"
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
assura /dev/shm/ldo_work/assura_drc/drc.rsf > /dev/shm/ldo_work/assura_drc/run.log 2>&1
echo "DRC_EXIT=$?"
if [ -f /dev/shm/ldo_work/assura_drc/ldo_drc.err ]; then
  echo "DRC_ERR_BYTES=$(wc -c < /dev/shm/ldo_work/assura_drc/ldo_drc.err)"
  grep -E "^Rule No\.|^Real Error Count" /dev/shm/ldo_work/assura_drc/ldo_drc.err | head -n 60
else
  echo "NO_ERR_FILE"
  tail -n 20 /dev/shm/ldo_work/assura_drc/run.log
fi

echo "=== 3. ASSURA LVS ==="
rm -rf /dev/shm/ldo_work/assura_lvs
mkdir -p /dev/shm/ldo_work/assura_lvs
cat << 'EOF' > /dev/shm/ldo_work/assura_lvs/ldo_90nm.vlr
avSimName = "auLvs"
avDisableWildcardPG = nil
avLibName  = "OpAmp_90nm"
avCellName = "ldo_90nm"
avViewName = "schematic"
avViewList = "auLvs schematic symbol"
avStopList = "auLvs"
avVldbFile = "/dev/shm/ldo_work/assura_lvs/ldo_90nm.sdb"
EOF

cat << 'EOF' > /dev/shm/ldo_work/assura_lvs/lvs.rsf
avCompareRules(
  bind( net("*[*]" "*<*>") )
  mergeSplitGate( sameOrder )
  autoPinSwap(t 3000)
  expandOnError((pins t) (swap t) (reduce t) (swapThres t))
)
avParameters(
  ?inputLayout ( "df2" "OpAmp_90nm" )
  ?cellName "ldo_90nm"
  ?viewName "layout"
  ?rulesFile "/home/buet/cadence/gpdk090_v4.6/assura/extract.rul"
  ?runName "ldo_90nm"
  ?workingDirectory "/dev/shm/ldo_work/assura_lvs"
  ?technology "gpdk090"
  ?techLib "/home/buet/cadence/gpdk090_v4.6/assura_tech.lib"
  ?avrpt t
  ?dbuPerUU 2000.0
  ?joinPins top
  ?overwrite t
  ?textLevel ( 0:0 )
  ?textPriOnly t
  ?userUnits "micron"
)
load( "/home/buet/cadence/gpdk090_v4.6/assura/compare.rul" )
avCompareRules(
  schematic(
    netlist( dfII "/dev/shm/ldo_work/assura_lvs/ldo_90nm.vlr" )
  )
  bindingFile( "/home/buet/cadence/gpdk090_v4.6/assura/bind.rul" )
)
avLVS()
EOF

assura /dev/shm/ldo_work/assura_lvs/lvs.rsf > /dev/shm/ldo_work/assura_lvs/run.log 2>&1
echo "LVS_EXIT=$?"
if [ -f /dev/shm/ldo_work/assura_lvs/ldo_90nm.cls ]; then
  cat /dev/shm/ldo_work/assura_lvs/ldo_90nm.cls | head -n 120
else
  tail -n 50 /dev/shm/ldo_work/assura_lvs/run.log
fi
