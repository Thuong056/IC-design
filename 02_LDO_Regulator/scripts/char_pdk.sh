#!/bin/bash
source /home/buet/.bashrc 2>/dev/null
mkdir -p /dev/shm/ldo_work/char
cd /dev/shm/ldo_work/char

echo "=== RESISTOR SHEET RESISTANCES IN GPDK090.SCS ===" > /dev/shm/ldo_work/char_out.txt
grep -iE "rnsnp|rnspp|rsnp|rspp|rnwsti|rnwox" /home/buet/cadence/gpdk090_v4.6/models/spectre/gpdk090.scs >> /dev/shm/ldo_work/char_out.txt
grep -iE "rnsnp|rnspp|rsnp|rspp|rnwsti|rnwox" /home/buet/cadence/gpdk090_v4.6/models/spectre/gpdk090_resistor.scs >> /dev/shm/ldo_work/char_out.txt

cat << 'EOF' > char_pmos.scs
simulator lang=spectre
global 0
include "/home/buet/cadence/gpdk090_v4.6/models/spectre/gpdk090.scs" section=NN

// Test PMOS pass transistor (W=400u, L=200n, fw=10u, m=40) at VSD=0.3V and VSD=0.15V
Vvin (vin 0) vsource dc=1.2
Vvg  (vg 0)  vsource dc=0.6
Vvout (vout 0) vsource dc=0.9
MP1 (vout vg vin vin) gpdk090_pmos1v w=10u l=200n m=40

// Test resnsppoly (W=1u, L=20u) and resnsnpoly (W=1u, L=20u)
Vr1 (vr 0) vsource dc=1.0
Rpp (vr 0 0) gpdk090_resnsppoly w=1u l=20u
Rnp (vr 0 0) gpdk090_resnsnpoly w=1u l=20u

dcOp dc
dcSweep dc dev=Vvg param=dc start=0.1 stop=1.0 step=0.1
saveOptions options save=allpub
EOF

spectre char_pmos.scs -format psfascii =log /dev/shm/ldo_work/char/spectre.log >/dev/null 2>&1
echo "=== SPECTRE EXIT=$? ===" >> /dev/shm/ldo_work/char_out.txt
echo "--- Rpp and Rnp currents at 1V (W=1u, L=20u) ---" >> /dev/shm/ldo_work/char_out.txt
grep -E '"Rpp|"Rnp|"Vvin|"MP1' /dev/shm/ldo_work/char/char_pmos.raw/dcOp.dc 2>/dev/null | head -n 40 >> /dev/shm/ldo_work/char_out.txt
echo "--- MP1 ID vs VG (VIN=1.2, VOUT=0.9, W=400u, L=200n) ---" >> /dev/shm/ldo_work/char_out.txt
grep -E '"dc"|"Vvin:p"' /dev/shm/ldo_work/char/char_pmos.raw/dcSweep.dc 2>/dev/null >> /dev/shm/ldo_work/char_out.txt
tail -n 15 /dev/shm/ldo_work/char/spectre.log >> /dev/shm/ldo_work/char_out.txt
