import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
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
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}
