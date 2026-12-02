set -eu
mkdir -p /tmp/game
if [[ -f /original.zip ]]; then
    cd /tmp
    unzip -qo /original.zip
    mv /tmp/CSOLdzb_chs3/* /tmp/game/
    for file in hl.exe cstrike/maps/cf_dust.bsp cstrike/config.cfg cstrike/dlls/mp.dll cstrike/addons/amxmodx/configs/plugins.ini; do
        cmp "/original/$file" "/tmp/game/$file"
    done
else
    cd /original
    cp -r -- *.dll *.exe *.asi *.fne *.fnr *.ini *.inf *.OCX cstrike valve gldrv platform /tmp/game/
fi
echo "Game copy ready"
cd /tmp/game
wineboot -i
wineserver -w
cd cstrike/addons/amxmodx/scripting
cp /reference_probe.sma .
wine amxxpc.exe reference_probe.sma
cp reference_probe.amxx ../plugins/
printf '\r\nreference_probe.amxx\r\n' >> ../configs/plugins.ini
cd /tmp/game
start_client() {
wine hl.exe -steam -appid 10 -num_edicts 3000 -game cstrike -gl -full -w 1280 -h 720 -console -condebug -noipx -nomaster -insecure -nojoy -nosound +sv_lan 1 +maxplayers 8 +map cf_dust > /tmp/wine.log 2>&1 &
client_pid=$!
}
start_client
trap 'kill "$client_pid" 2>/dev/null || true' EXIT
/usr/bin/python3 -u /driver/observe.py "$@"

if [[ ${1:-} == phase5-infection || ${1:-} == phase5-humanwin || ${1:-} == phase5-bioresults ]]; then
    wait "$client_pid" || true
    wineserver -w
    mv cstrike/qconsole.log "/phase5/reference-${1#phase5-}/menu-qconsole.log" 2>/dev/null || true
    mv cstrike/cscs-trace.csv /tmp/old-trace.csv
    start_client
    /usr/bin/python3 -u /driver/observe.py "$1" live
fi
