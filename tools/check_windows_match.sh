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
            if [[ $section == phase11-* || $section == phase10-routes || $section == phase10-guns || $section == phase10-gallery || $section == gallery || $section == series-gallery || $section == bio-gallery || $section == catalog-gallery || $section == profile6 || $section == profile7 ]]; then
                resolution=1280x720
                capture=(--screenshots)
                display=()
            elif [[ $section == boot || $section == all ]]; then
                display=()
            fi
            engine_args=("${display[@]}" --audio-driver Dummy --rendering-method gl_compatibility --fixed-fps 60
                         --resolution "$resolution" --log-file "Z:/evidence/phase9/godot-$section.log")
            driver=Z:/driver.gd
            output=Z:/evidence
            program=/game/CSCS.exe
            case $section in
                phase11-quality) driver=Z:/quality.gd; output=Z:/evidence/phase9 ;;
                phase11-hands|phase11-lciay) driver=Z:/hands.gd; output=Z:/evidence/phase9 ;;
                phase11-bench|phase11-lciay-bench|phase11-load-original|phase11-load-hd) driver=Z:/bench.gd; output=Z:/evidence/phase9 ;;
                phase10-*) driver=Z:/phase10.gd ;;
                catalog-gallery) driver=Z:/gallery.gd ;;
                series|series-gallery) driver=Z:/series.gd ;;
                roster6) driver=Z:/roster.gd; program=/game/CSCS-Phase6.exe; output=Z:/evidence/phase6/roster.json ;;
                bio-control|bio-normal|bio-gallery)
                    driver=Z:/infection.gd
                    output=Z:/evidence/phase8
                    if [[ $section == bio-normal ]]; then capture+=(--free); fi
                    ;;
                profile[6789]) driver=Z:/profile.gd; program="/game/CSCS-Phase${section#profile}.exe" ;;
            esac
            if [[ $section == phase11-bench || $section == phase11-lciay-bench ]]; then
                engine_args=(--audio-driver Dummy --rendering-method gl_compatibility --disable-vsync --resolution "$resolution" --log-file "Z:/evidence/phase9/godot-$section.log")
            fi
            if [[ $section == boot ]]; then
                wine /game/CSCS.exe "${engine_args[@]}" --quit-after 6 || result=1
            else
                timeout 1800 wine "$program" "${engine_args[@]}" --script "$driver" -- \
                    "--section=$section" "--output=$output" "${capture[@]}" || result=1
            fi
        done
        exit "$result"
    fi

    project=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)
    default_exe=$project/build/windows-x64/CSCS.exe
    if [[ ${1:-} == phase11-* ]]; then default_exe=$project/build/phase11/CSCS-Phase11.exe; fi
    exe=${CSCS_WINDOWS_EXE:-$default_exe}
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
    if [[ $# -eq 0 ]]; then set -- boot profile6 profile7 profile8 profile9 roster6 guns gear aux rules kit bio-control bio-normal series series-gallery; fi
    for section in "$@"; do
        case "$section" in phase11-quality|phase11-hands|phase11-lciay|phase11-bench|phase11-lciay-bench|phase11-load-original|phase11-load-hd|phase10-series|phase10-gallery|phase10-guns|phase10-routes|boot|gallery|roles|guns|gear|rules|aux|kit|infection-ai|bio-revive|entry|series|series-gallery|bio-control|bio-normal|bio-gallery|catalog-gallery|roster6|profile[6789]|all) ;; *) echo "Unknown section $section" >&2; exit 2;; esac
    done
    hash=$(sha256sum "$exe" | cut -d' ' -f1)
    run_id="windows-${hash:0:12}-$(date -u +%Y%m%dT%H%M%SZ)-$$"
    bindings=()
    if [[ $1 == phase11-* ]]; then
        log="$project/tmp/phase11/rework/$run_id"
        mkdir -p "$log"
        cp "$project/tests/phase11_quality.gd" "$log/quality.gd"
        bindings+=(--ro-bind "$log/quality.gd" /quality.gd)
        cp "$project/tests/phase11_hands.gd" "$log/hands.gd"
        cp "$project/tests/phase11_performance.gd" "$log/bench.gd"
        bindings+=(--bind "$log" /evidence/phase9 --ro-bind "$log/hands.gd" /hands.gd --ro-bind "$log/bench.gd" /bench.gd)
    elif [[ $1 == phase10-* ]]; then
        log="$project/tmp/phase10/$run_id"
        mkdir -p "$log"
        cp "$project/tests/phase10_test.gd" "$log/phase10.gd"
        bindings+=(--bind "$log" /evidence/phase9 --ro-bind "$log/phase10.gd" /phase10.gd --ro-bind "$log/series.gd" /series_test.gd)
    else
        for phase in phase3 phase4 phase5 phase6 phase7 phase8 phase9; do
            dir="$project/tmp/$phase/$run_id"
            mkdir -p "$dir"
            bindings+=(--bind "$dir" "/evidence/$phase")
        done
        log="$project/tmp/phase9/$run_id"
    fi
    cp "${CSCS_WINDOWS_DRIVER:-$project/tests/match_test.gd}" "$log/driver.gd"
    cp "${BASH_SOURCE[0]}" "$log/runner.sh"
    for stage in 6 7 8 9; do bindings+=(--ro-bind "$exe" "/game/CSCS-Phase$stage.exe"); done
    for pair in series_test:series phase_profile_test:profile infection_test:infection roster_test:roster catalog_gallery:gallery; do
        name=${pair%:*}
        alias=${pair#*:}
        cp "$project/tests/$name.gd" "$log/$alias.gd"
        bindings+=(--ro-bind "$log/$alias.gd" "/$alias.gd")
    done
    if [[ -r $font ]]; then bindings+=(--ro-bind "$font" /fonts/NotoSansSC.ttf); fi
    printf '%s\n' "$run_id"
    {
        sha256sum "$exe" "$log"/*.gd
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
            case $section in
                bio-normal) report="$project/tmp/phase8/$run_id/infection-Windows-normal.json" ;;
                bio-control|bio-gallery) report="$project/tmp/phase8/$run_id/infection-Windows-controlled.json" ;;
                roster6) report="$project/tmp/phase6/$run_id/roster.json" ;;
            esac
            if [[ -s $report ]]; then
                python -c 'import json,sys; r=json.load(open(sys.argv[1])); print(r.get("section",r.get("scenario","roster")),r["platform"],"failures",r["failures"],"purchases",len(r.get("purchases",[]))); sys.exit(1 if r["failures"] else 0)' "$report" || rc=1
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
