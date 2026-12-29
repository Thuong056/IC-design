#!/bin/bash
source /home/buet/.bashrc 2>/dev/null
export DISPLAY=:0.0
export XAUTHORITY=$(ls -t /var/run/gdm/auth-for-buet-*/database 2>/dev/null | head -n 1)
if [ -z "$XAUTHORITY" ]; then
  export XAUTHORITY=/home/buet/.Xauthority
fi
rm -f /dev/shm/ldo_work/shot_ready
cd /home/buet/Desktop/AT
nohup virtuoso -replay /dev/shm/ldo_work/capture_ldo_shots.il -log /dev/shm/ldo_work/capture_ldo_shots.log >/dev/null 2>&1 &
echo "VIRTUOSO_GUI_STARTED PID=$!"
