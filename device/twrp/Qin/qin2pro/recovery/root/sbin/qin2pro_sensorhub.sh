#!/sbin/sh
# E-052: bring up Qin 2 Pro PM_SYS CM4 + sensorhub from TWRP recovery.
# In normal Android boot vendor.modem_control does this; TWRP does not run it.

# TWRP mounts /data asynchronously; wait for the sensorhub firmware files.
i=0
while [ ! -f /data/vendor/sensorhub/shub_fw_accelerometer_mc3416 ]; do
    i=$((i + 1))
    [ $i -gt 90 ] && exit 0
    sleep 1
done

# Firmware selection parameters must be written WITHOUT a trailing newline.
# A newline becomes part of the last array element and breaks filp_open().
printf '%s' 'accelerometer_mir3da,accelerometer_mc3416' > /sys/module/shub_core/parameters/acc_firms
printf '%s' 'light_stk3339' > /sys/module/shub_core/parameters/light_firms
printf '%s' 'proximity_stk3339' > /sys/module/shub_core/parameters/prox_firms

# Load the PM_SYS CM4 firmware (1024 KiB partition, 59 * 4096 = 241664 B used)
# and release the CM4 reset through the SPRD cproc control node.
dd if=/dev/block/by-name/pm_sys of=/proc/pmic/pm_sys bs=4096 count=59 2>/dev/null
echo 1 > /proc/pmic/start
sleep 3

# Trigger sensorhub opcode download; the show handler blocks until CM4 answers
# and then returns the CM4 version. Discard its output.
cat /sys/class/sprd_sensorhub/sensor_hub/op_download > /dev/null
