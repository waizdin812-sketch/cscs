#!/usr/bin/env bash
# Test a released Windows executable inside a disposable Wine prefix and record its actual mixer output.
set -euo pipefail

if [[ ${1:-} == --inside ]]; then
    cat > /root/.asoundrc <<'ALSA'
pcm.!default {
 type asym
 playback.pcm "captureplug"
 capture.pcm "null"
 hint.description "Offline playback capture"
}
pcm.captureplug {
 type plug
 slave { pcm "capturefile" format S16_LE rate 48000 channels 2 }
}
pcm.capturefile {
 type file
 slave.pcm "null"
 file "/tmp/mix.raw"
 format "raw"
}
ALSA
    wineboot -i
    wineserver -w
    wine reg add 'HKCU\Software\Wine\Drivers' /v Audio /d alsa /f
    wine reg add 'HKCU\Software\Wine\Drivers\winealsa.drv' /v ALSAOutputDevices /t REG_MULTI_SZ /d default /f
    cd /game
    opts=(--rendering-method gl_compatibility --resolution 640x360 --audio-driver WASAPI)
    for run in play restart; do
        profile=()
        if [[ $run == restart ]]; then profile+=(--restart); fi
        timeout 360 wine CSCS.exe "${opts[@]}" --log-file "Z:/audio/$run.log" --script Z:/tests/music_test.gd -- --stage=9 --pcm=Z:/tmp/mix.raw --output=Z:/audio "${profile[@]}"
    done
    timeout 900 wine CSCS.exe --headless --audio-driver Dummy --fixed-fps 60 --log-file Z:/roster/windows.log --script Z:/tests/roster_test.gd -- --stage=9 --output=Z:/roster/windows.json
    exit
fi

project=$(cd "$(dirname "$0")/.." && pwd -P)
exe=${1:?Pass the final Windows executable}
wine_dir=${CSCS_WINE_DIR:-/tmp/waw-fuckre-wine/wine-10.0-amd64-wow64}
mesa=${CSCS_MESA_DIR:-/tmp/waw-godot/mesa/usr/lib64}
wrapper=${CSCS_BWRAP:-$(command -v bwrap || find /root/.codex/packages/app-server-daemon/releases -path '*/codex-resources/bwrap' -type f | sort -V | tail -1)}
mkdir -p "$project/tmp/phase6/roster" "$project/tmp/phase9/audio"
sha256sum "$exe" > "$project/tmp/phase9/audio/executable.sha256"
exec "$wrapper" --unshare-all --die-with-parent --ro-bind /usr /usr --ro-bind /etc /etc \
    --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib64 /lib64 \
    --dev /dev --proc /proc --tmpfs /tmp --tmpfs /root --tmpfs /var \
    --ro-bind "$wine_dir" /wine --ro-bind "$mesa" /mesa --ro-bind "$exe" /game/CSCS.exe \
    --ro-bind "$project/tests" /tests --ro-bind "$project/tools/check_roster_audio.sh" /check.sh \
    --bind "$project/tmp/phase9/audio" /audio --bind "$project/tmp/phase6/roster" /roster \
    --clearenv --setenv HOME /root --setenv PATH /wine/bin:/usr/bin --setenv LANG C.UTF-8 \
    --setenv LD_LIBRARY_PATH /mesa --setenv LIBGL_DRIVERS_PATH /mesa/dri --setenv LIBGL_ALWAYS_SOFTWARE 1 \
    --setenv WINEPREFIX /tmp/prefix --setenv WINEDEBUG -all --setenv WINEDLLOVERRIDES 'mscoree,mshtml=;winedbg.exe=d' \
    -- xvfb-run -a -s '-screen 0 1280x720x24' bash /check.sh --inside
