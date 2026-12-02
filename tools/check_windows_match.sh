#!/usr/bin/env bash
# Exercise the embedded Windows export with the same scene driver used on Linux.
set -euo pipefail

main() {
    if [[ ${1:-} == --sandbox ]]; then
        shift
        mkdir -p /root/.local/share/fonts
        if [[ -f /fonts/NotoSansSC.ttf ]]; then
            ln -s /fonts/NotoSansSC.ttf /root/.local/share/fonts/NotoSansSC.ttf
            fc-cache /root/.local/share/fonts
        fi
        wineboot -i
        wineserver -w
        if [[ -f /fonts/NotoSansSC.ttf ]]; then
            cp /fonts/NotoSansSC.ttf /tmp/prefix/drive_c/windows/Fonts/NotoSansSC.ttf
            wine reg add 'HKLM\Software\Microsoft\Windows NT\CurrentVersion\Fonts' \
                /v 'Noto Sans SC Medium (TrueType)' /t REG_SZ /d NotoSansSC.ttf /f
        fi
        mkdir -p '/tmp/prefix/drive_c/users/root/AppData/Roaming/Godot/app_userdata/CSCS 重建/logs'
        result=0
        for section in "$@"; do
            resolution=640x360
            capture=()
            display=(--headless)
            if [[ $section == gallery ]]; then
                resolution=1280x720
                capture=(--screenshots)
                display=()
            elif [[ $section == boot || $section == all ]]; then
                display=()
            fi
            engine_args=("${display[@]}" --audio-driver Dummy --rendering-method gl_compatibility --fixed-fps 60
                         --resolution "$resolution" --log-file "Z:/evidence/phase5/godot-$section.log")
            if [[ $section == boot ]]; then
                wine /game/CSCS.exe "${engine_args[@]}" --quit-after 6 || result=1
            else
                timeout 900 wine /game/CSCS.exe "${engine_args[@]}" --script Z:/driver.gd -- \
                    "--section=$section" --output=Z:/evidence "${capture[@]}" || result=1
            fi
        done
        exit "$result"
    fi

    project=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)
    exe=${CSCS_WINDOWS_EXE:-$project/build/windows-x64/CSCS.exe}
    sandbox=${CSCS_BWRAP:-$(command -v bwrap || true)}
    if [[ -z $sandbox ]]; then
        sandbox=$(find /root/.codex/packages/app-server-daemon/releases -path '*/codex-resources/bwrap' -type f | sort -V | tail -n 1)
    fi
    wine_dir=${CSCS_WINE_DIR:-/tmp/waw-fuckre-wine/wine-10.0-amd64-wow64}
    mesa=${CSCS_MESA_DIR:-/tmp/waw-godot/mesa/usr/lib64}
    font=${CSCS_SYSTEM_CJK_FONT:-/tmp/waw-fa2-test-quoted/drive_c/windows/Fonts/NotoSansSC-Medium.ttf}
    test -x "$sandbox"
    test -x "$wine_dir/bin/wine"
    test -r "$exe"
    test -d "$mesa/dri"
    python "$project/tools/check_windows_package.py" "$exe"
    if [[ $# -eq 0 ]]; then set -- gallery roles guns gear rules kit infection-ai bio-revive; fi
    for section in "$@"; do
        case "$section" in boot|gallery|roles|guns|gear|rules|kit|infection-ai|bio-revive|entry|all) ;; *) echo "Unknown section $section" >&2; exit 2;; esac
    done
    hash=$(sha256sum "$exe" | cut -d' ' -f1)
    run_id="windows-${hash:0:12}-$(date -u +%Y%m%dT%H%M%SZ)-$$"
    bindings=()
    for phase in phase3 phase4 phase5; do
        dir="$project/tmp/$phase/$run_id"
        mkdir -p "$dir"
        bindings+=(--bind "$dir" "/evidence/$phase")
    done
    log="$project/tmp/phase5/$run_id"
    cp "${CSCS_WINDOWS_DRIVER:-$project/tests/match_test.gd}" "$log/driver.gd"
    cp "${BASH_SOURCE[0]}" "$log/runner.sh"
    if [[ -r $font ]]; then bindings+=(--ro-bind "$font" /fonts/NotoSansSC.ttf); fi
    printf '%s\n' "$run_id"
    {
        sha256sum "$exe" "$log/driver.gd"
        printf 'test sections %s\n' "$*"
        if [[ -r $font ]]; then sha256sum "$font"; fi
    } > "$log/inputs.sha256"
    set +e
    "$sandbox" --unshare-all --die-with-parent --ro-bind /usr /usr --ro-bind /etc /etc \
        --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib64 /lib64 \
        --dev /dev --proc /proc --tmpfs /tmp --tmpfs /var --tmpfs /root \
        --dir /game --dir /fonts --dir /evidence --ro-bind "$exe" /game/CSCS.exe \
        --ro-bind "$wine_dir" /wine --ro-bind "$mesa" /mesa \
        --ro-bind "$log/driver.gd" /driver.gd --ro-bind "$log/runner.sh" /check.sh \
        "${bindings[@]}" --chdir /game --clearenv --setenv PATH /wine/bin:/usr/bin \
        --setenv HOME /root --setenv LANG C.UTF-8 --setenv WINEPREFIX /tmp/prefix \
        --setenv WINEDEBUG -all --setenv WINEDLLOVERRIDES 'mscoree,mshtml=;winedbg.exe=d' \
        --setenv LD_LIBRARY_PATH /mesa --setenv LIBGL_DRIVERS_PATH /mesa/dri \
        --setenv LIBGL_ALWAYS_SOFTWARE 1 -- xvfb-run -a -s '-screen 0 1600x900x24' bash /check.sh --sandbox "$@" \
        > "$log/runner.log" 2>&1
    rc=$?
    set -e
    cat "$log/runner.log"
    for section in "$@"; do
        if [[ $section != boot ]]; then
            report="$log/match-Windows-$section.json"
            if [[ -s $report ]]; then
                python -c 'import json,sys; r=json.load(open(sys.argv[1])); print(r["section"],r["platform"],"failures",r["failures"],"purchases",len(r["purchases"])); sys.exit(1 if r["failures"] else 0)' "$report" || rc=1
            else
                echo "Missing Windows result $report" >&2
                rc=1
            fi
        fi
    done
    printf 'exit %s\n' "$rc" > "$log/exit.txt"
    exit "$rc"
}

main "$@"
