#!/usr/bin/env python3
"""Python runner and input validator for mob-bluetooth-ble-device-sync."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "096",
  "slug": "mob-bluetooth-ble-device-sync",
  "title": "Bluetooth Low Energy (BLE) Scanning, GATT Pairing, and Packet Sync",
  "description": "Engineers reliable Bluetooth Low Energy (BLE) discovery, GATT connection state machines, MTU negotiation, and chunked packet synchronization on iOS and Android.",
  "category": "Mobile, Desktop & Extensions",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "GATT Profile Spec",
      "detail": "Service UUIDs, characteristic UUIDs, read/write/notify properties, and packet framing."
    },
    {
      "field": "Connection Lifecycle",
      "detail": "Foreground-only vs background state restoration, auto-reconnect, and bonding."
    },
    {
      "field": "Throughput & Payload",
      "detail": "Data volume per sync, MTU requirements, and ACK/checksum protocol."
    },
    {
      "field": "Platform Matrix",
      "detail": "Minimum iOS/Android versions and target hardware firmware quirks."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Configure Platform BLE Permissions and Modes",
      "actions": [
        "Declare NSBluetoothAlwaysUsageDescription on iOS and BLUETOOTH_SCAN (neverForLocation) + BLUETOOTH_CONNECT on Android 12+.",
        "Include ACCESS_FINE_LOCATION fallback only for Android <= 11 (maxSdkVersion=30)."
      ]
    },
    {
      "stepTitle": "Implement Bounded Scanning and State Machine",
      "actions": [
        "Scan with explicit Service UUID filters and a scan timeout (e.g., 10-15s) to conserve battery.",
        "Model connection lifecycle as an explicit state machine: Disconnected -> Scanning -> Connecting -> Discovering -> Ready."
      ]
    },
    {
      "stepTitle": "Serialize GATT Queue and Negotiate MTU",
      "actions": [
        "Enqueue every GATT read/write/notify-enable so only one operation is in flight until its callback fires.",
        "Request larger MTU (e.g., 247-512 bytes) on Android after connection and query maximumWriteValueLength on iOS."
      ]
    },
    {
      "stepTitle": "Build Framed Packet Chunking and Reassembly",
      "actions": [
        "Chunk outbound payloads to (negotiatedMTU - 3) bytes and include sequence numbers or CRC checksums.",
        "Enable CCCD notifications (0x2902 descriptor on Android) before starting data transfer."
      ]
    },
    {
      "stepTitle": "Handle Disconnects, Status 133, and Retries",
      "actions": [
        "Close BluetoothGatt (gatt.close()) on disconnect on Android to prevent GATT client slot exhaustion.",
        "Implement bounded retry with delay for transient Android status 133 errors and Bluetooth adapter off/on events."
      ]
    }
  ],
  "rules": [
    "Effective ATT payload per packet = negotiatedMTU - 3 bytes (ATT opcode + handle overhead).",
    "Never issue concurrent GATT operations on Android; Android drops or errors overlapping read/write calls.",
    "Always call gatt.close() on final disconnect on Android; failing to do so leaks system GATT slots (~30 max)."
  ],
  "pitfalls": [
    "Writing to a characteristic before onServicesDiscovered and CCCD descriptor write callbacks complete.",
    "Leaving BLE scan running continuously in the background, draining battery and triggering OS throttling.",
    "Hardcoding 20-byte or 512-byte packets without checking negotiated MTU."
  ],
  "checklist": [
    "OS-version-aware BLE permission configuration for iOS and Android.",
    "Sequential GATT command queue with explicit connection state machine.",
    "MTU-aware packet chunking, reassembly, and timeout/retry logic.",
    "Hardware integration test log covering pairing, disconnect recovery, and full sync."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def export_markdown_report(payload: Dict[str, Any], out_path: Path) -> None:
    """Write a complete Markdown audit and checklist report to disk."""
    validation = validate_payload(payload)
    sections = [
        render_runbook(payload),
        "",
        "## Readiness Assessment",
        f"- Ready: {validation['ready']}",
        f"- Readiness Score: {validation['readinessPercent']}%",
        f"- Missing Fields: {', '.join(validation['missingFields']) or 'None'}",
        "",
        "## Key Rules & Guardrails",
    ]
    for rule in SKILL_SPEC["rules"]:
        sections.append(f"- {rule}")
    sections.append("")
    sections.append("## Common Pitfalls")
    for pitfall in SKILL_SPEC["pitfalls"]:
        sections.append(f"- {pitfall}")
    out_path.write_text("\n".join(sections) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
