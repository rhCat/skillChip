#!/usr/bin/env bash
# fleetmon_status — read-only health of the fleet-monitor dashboard: is the supervised service loaded, is the
# port serving, and is the background mirror loop FRESH (not silently wedged). Value-free; no mutation.
#
# Vars (optional): LABEL, PORT, HOST_BIND ("auto"->tailnet), MIRROR_DIR, HEARTBEAT_NODE, MIRROR_INTERVAL, RECORD_STORE
set -euo pipefail

PORT="${PORT:-8787}"
HOST_BIND="${HOST_BIND:-auto}"
MIRROR_DIR="${MIRROR_DIR:-$HOME/.cyberware/fleet-ledgers}"
MIRROR_INTERVAL="${MIRROR_INTERVAL:-15}"
LABEL="${LABEL:-com.cyberware.fleetdash}"
FLEET_CONFIG="${FLEET_CONFIG:-$HOME/.cyberware/fleet.json}"
REC="${RECORD_STORE:-.}"

if [ "$HOST_BIND" = "auto" ]; then
  ts=$(command -v tailscale || echo /Applications/Tailscale.app/Contents/MacOS/Tailscale)
  HOST_BIND="$("$ts" ip -4 2>/dev/null | head -1)"; : "${HOST_BIND:=127.0.0.1}"
fi
HEARTBEAT_NODE="${HEARTBEAT_NODE:-$(python3 -c "import json;print((json.load(open('$FLEET_CONFIG')).get('nodes') or [{}])[0].get('name',''))" 2>/dev/null || true)}"

# validate the operator-supplied vars that reach launchctl/systemctl + path lookups
case "${LABEL:-}" in ''|*[!A-Za-z0-9._-]*) echo "fleetmon_status: LABEL unsafe" >&2; exit 2;; esac
case "${PORT:-}" in ''|*[!0-9]*) echo "fleetmon_status: PORT must be an integer" >&2; exit 2;; esac
case "${HEARTBEAT_NODE:-x}" in *[!A-Za-z0-9._-]*) echo "fleetmon_status: HEARTBEAT_NODE unsafe" >&2; exit 2;; esac

# supervisor loaded?
loaded="unknown"
if command -v launchctl >/dev/null 2>&1; then
  launchctl print "gui/$(id -u)/${LABEL}" >/dev/null 2>&1 && loaded="yes" || loaded="no"
elif command -v systemctl >/dev/null 2>&1; then
  systemctl --user is-active "${LABEL}.service" >/dev/null 2>&1 && loaded="yes" || loaded="no"
fi

# serving?
serving="no"
curl -fsS -m5 "http://${HOST_BIND}:${PORT}/" >/dev/null 2>&1 && serving="yes"

# snapshot freshness = the heartbeat mirror's age
mark="${MIRROR_DIR}/${HEARTBEAT_NODE}/index.json"; age="-1"; fresh="unknown"
if [ -n "$HEARTBEAT_NODE" ] && [ -f "$mark" ]; then
  mt=$(stat -f %m "$mark" 2>/dev/null || stat -c %Y "$mark" 2>/dev/null)
  age=$(( $(date +%s) - ${mt:-0} ))
  [ "$age" -le $(( MIRROR_INTERVAL * 6 + 30 )) ] && fresh="yes" || fresh="STALE"
fi

mkdir -p "$REC"
python3 -c "import json,sys;
json.dump({'supervisor_loaded':sys.argv[1],'serving':sys.argv[2],'snapshot_fresh':sys.argv[3],
'mirror_age_s':int(sys.argv[4]),'label':sys.argv[5],'bind':sys.argv[6],'port':int(sys.argv[7]),
'heartbeat_node':sys.argv[8]}, open(sys.argv[9],'w'), indent=1)" \
  "$loaded" "$serving" "$fresh" "$age" "$LABEL" "$HOST_BIND" "$PORT" "${HEARTBEAT_NODE:-?}" "$REC/status.json"
echo "fleetmon_status: loaded=$loaded serving=$serving snapshot=$fresh (mirror age ${age}s) @ ${HOST_BIND}:${PORT}"
[ "$serving" = "yes" ] && [ "$fresh" != "STALE" ]
