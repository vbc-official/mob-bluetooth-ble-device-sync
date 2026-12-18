#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="096"
SKILL_SLUG="mob-bluetooth-ble-device-sync"
REPO_URL="https://github.com/vbc-official/mob-bluetooth-ble-device-sync.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "GATT Profile Spec" "Service UUIDs, characteristic UUIDs, read/write/notify properties, and packet framing."
  printf '  - %s: %s\n' "Connection Lifecycle" "Foreground-only vs background state restoration, auto-reconnect, and bonding."
  printf '  - %s: %s\n' "Throughput & Payload" "Data volume per sync, MTU requirements, and ACK/checksum protocol."
  printf '  - %s: %s\n' "Platform Matrix" "Minimum iOS/Android versions and target hardware firmware quirks."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] OS-version-aware BLE permission configuration for iOS and Android."
  printf '%s\n' "2. [ ] Sequential GATT command queue with explicit connection state machine."
  printf '%s\n' "3. [ ] MTU-aware packet chunking, reassembly, and timeout/retry logic."
  printf '%s\n' "4. [ ] Hardware integration test log covering pairing, disconnect recovery, and full sync."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
