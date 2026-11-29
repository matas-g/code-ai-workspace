#!/bin/sh
# Terminal opens .command files. Work beside this launcher, independent of Finder's initial cwd.
launch_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P) || exit 1
cd "$launch_dir" || exit 1
status=2
found=no
for candidate in python3 python3.15 python3.14 python3.13 python3.12; do
    interpreter=$(command -v "$candidate") || continue
    # Do not invoke the system shim, which can prompt to install developer tools.
    [ "$interpreter" != /usr/bin/python3 ] || continue
    if "$interpreter" -I -S -B -c 'import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)' >/dev/null 2>&1; then
        found=yes
        "$interpreter" -I -S -B "$launch_dir/WORKSPACE_SETUP/scripts/start.py" "$@"
        status=$?
        break
    fi
done
if [ "$status" -eq 4 ]; then
    exit 0
fi
if [ "$found" = no ]; then
    printf '\nNo installed Python 3.12+ interpreter was found. Use an approved interpreter; nothing was installed.\n'
fi
printf '\n------------------------------------------------------------\n'
printf '  Setup finished (exit code: %s)\n' "$status"
printf '  Review the output above before closing.\n'
printf '  Type q or quit to finish setup.\n'
printf '  Terminal may retain a finished window under its current profile.\n'
printf '%s\n\n' '------------------------------------------------------------'
while :; do
    printf '  Close setup [q/quit]: '
    if ! read -r reply; then
        printf '\nInput closed. You may close this window manually.\n'
        exit "$status"
    fi
    case "$reply" in
        [qQ]|[qQ][uU][iI][tT])
            printf '\nSetup closed.\n'
            # A clean exit allows Terminal profiles with close-on-exit to close the window.
            exit 0
            ;;
        *) printf '  Type q or quit when you are ready; the output stays here.\n\n' ;;
    esac
done
