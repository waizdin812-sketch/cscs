set -eu
mkdir -p /tmp/game
cd /original
cp -r -- *.dll *.exe *.asi *.fne *.fnr *.ini *.inf *.OCX cstrike valve gldrv platform /tmp/game/
cd /tmp/game
wineboot -i
wineserver -w
cd cstrike/addons/amxmodx/scripting
cp /reference_probe.sma .
wine amxxpc.exe reference_probe.sma
cp reference_probe.amxx ../plugins/
printf '\r\nreference_probe.amxx\r\n' >> ../configs/plugins.ini
cd /tmp/game
wine hl.exe -game cstrike -gl -window -w 1280 -h 720 -console -condebug -noipx -nomaster -insecure -nojoy -nosound +sv_lan 1 +maxplayers 8 +map cf_dust > /tmp/wine.log 2>&1 &
client_pid=$!
trap 'kill "$client_pid" 2>/dev/null || true' EXIT
/usr/bin/python3 -u /driver/observe.py "$@"
