#!/usr/bin/env bash
# Run from the original game directory. Wine sees a temporary copy in an offline namespace.
set -eu
project="$PWD/cscs"
wrapper="${BWRAP:-/root/.codex/packages/app-server-daemon/releases/0.172.0-x86_64-unknown-linux-musl/codex-resources/bwrap}"
wine_root="${REFERENCE_WINE:-/tmp/waw-fuckre-wine/wine-10.0-amd64-wow64}"
mesa_root="${REFERENCE_MESA:-/tmp/waw-godot/mesa/usr/lib64}"
archive_opt=()
if [[ -f "$PWD/../CSOLdzb_chs3_new.zip" ]]; then archive_opt=(--ro-bind "$PWD/../CSOLdzb_chs3_new.zip" /original.zip); fi
exec "$wrapper" "${archive_opt[@]}" --unshare-all --die-with-parent --ro-bind /usr /usr --ro-bind /etc /etc --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib64 /lib64 --dev /dev --proc /proc --tmpfs /tmp --tmpfs /root --tmpfs /var --ro-bind "$wine_root" /wine --ro-bind "$mesa_root" /mesa --ro-bind "$PWD" /original --ro-bind "$project/tools/reference" /driver --ro-bind "$project/tools/reference_probe.sma" /reference_probe.sma --bind "$project/tmp/phase2" /phase2 --bind "$project/tmp/phase3" /phase3 --bind "$project/tmp/phase4" /phase4 --bind "$project/tmp/phase5" /phase5 --clearenv --setenv PATH /wine/bin:/usr/bin --setenv HOME /root --setenv LANG C.UTF-8 --setenv WINEPREFIX /tmp/check --setenv WINEDEBUG -all --setenv WINEDLLOVERRIDES 'mscoree,mshtml=;winedbg.exe=d' --setenv LD_LIBRARY_PATH /mesa --setenv LIBGL_DRIVERS_PATH /mesa/dri --setenv LIBGL_ALWAYS_SOFTWARE 1 -- xvfb-run -a -s '-screen 0 1280x720x24' bash /driver/session.sh "$@"
