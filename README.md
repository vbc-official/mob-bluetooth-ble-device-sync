# Bluetooth Low Energy (BLE) Scanning, GATT Pairing, and Packet Sync (Quét Bluetooth Low Energy (BLE), Ghép nối GATT và Đồng bộ Gói tin)

> **Category / Danh mục:** Mobile, Desktop & Extensions | **Repository:** `vbc-official/mob-bluetooth-ble-device-sync` | **License:** MIT

- **EN:** Engineers reliable Bluetooth Low Energy (BLE) discovery, GATT connection state machines, MTU negotiation, and chunked packet synchronization on iOS and Android.
- **VI:** **Quét Bluetooth Low Energy (BLE), Ghép nối GATT và Đồng bộ Gói tin** - Xây dựng luồng tìm kiếm Bluetooth Low Energy (BLE) tin cậy, máy trạng thái kết nối GATT, thương lượng MTU và đồng bộ gói tin chia nhỏ trên iOS và Android.

---

## 1. Overview & Core Capabilities / Tổng quan & Chức năng

This bilingual SEO skill equips AI agents and practitioners with a complete, repeatable execution workflow for **Bluetooth Low Energy (BLE) Scanning, GATT Pairing, and Packet Sync** (**Quét Bluetooth Low Energy (BLE), Ghép nối GATT và Đồng bộ Gói tin**):
1. **Input Schema Enforcement / Kiểm tra đầu vào:** Validates 4 required input fields before execution begins.
2. **Structured 5-Step Workflow / Quy trình 5 bước chuẩn:** Guides execution from discovery and standards checks through final deliverable generation.
3. **Guardrails & Quality Gate / Kiểm soát chất lượng:** Enforces domain rules, highlights common failure modes, and provides a 4-item verification checklist.

## 2. When to Use & Sample Prompts / Khi nào sử dụng & Câu lệnh mẫu

- Connecting mobile apps to IoT sensors, wearables, medical devices, or smart hardware over BLE.
- Fixing flaky Android GATT connections (status 133), dropped notifications, or MTU truncation.
- Implementing reliable firmware/data transfer over BLE characteristics.

**Sample Prompts (EN / VI):**
- *"Use `mob-bluetooth-ble-device-sync` to execute Bluetooth Low Energy (BLE) Scanning, GATT Pairing, and Packet Sync for my current project."*
- *"Áp dụng skill `mob-bluetooth-ble-device-sync` (Quét Bluetooth Low Energy (BLE), Ghép nối GATT và Đồng bộ Gói tin) cho dự án hiện tại và xuất checklist nghiệm thu."*
- *"Generate the required input template and verification checklist for Bluetooth Low Energy (BLE) Scanning, GATT Pairing, and Packet Sync."*

## 3. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn

- Serialize all BLE GATT operations (read, write, descriptor write, MTU request) through a single sequential command queue.
- Filter scans by service UUID and stop scanning immediately once the target peripheral is found.
- Handle OS permission differences cleanly (Android 12+ BLUETOOTH_SCAN/CONNECT vs legacy location permission).

## 4. Required Inputs / Dữ liệu đầu vào

| Input Field | Requirement & Format |
| :--- | :--- |
| **GATT Profile Spec** | Service UUIDs, characteristic UUIDs, read/write/notify properties, and packet framing. |
| **Connection Lifecycle** | Foreground-only vs background state restoration, auto-reconnect, and bonding. |
| **Throughput & Payload** | Data volume per sync, MTU requirements, and ACK/checksum protocol. |
| **Platform Matrix** | Minimum iOS/Android versions and target hardware firmware quirks. |

**Sample JSON Payload (`input.json`):**
```json
{
  "GATT Profile Spec": "<Service UUIDs, characteristic UUIDs, read/write/>",
  "Connection Lifecycle": "<Foreground-only vs background state restoration,>",
  "Throughput & Payload": "<Data volume per sync, MTU requirements, and ACK/>",
  "Platform Matrix": "<Minimum iOS/Android versions and target hardware>"
}
```

## 5. Step-by-Step Workflow / Quy trình thực hiện từng bước

### Step 1: Configure Platform BLE Permissions and Modes
  - Declare NSBluetoothAlwaysUsageDescription on iOS and BLUETOOTH_SCAN (neverForLocation) + BLUETOOTH_CONNECT on Android 12+.
  - Include ACCESS_FINE_LOCATION fallback only for Android <= 11 (maxSdkVersion=30).

### Step 2: Implement Bounded Scanning and State Machine
  - Scan with explicit Service UUID filters and a scan timeout (e.g., 10-15s) to conserve battery.
  - Model connection lifecycle as an explicit state machine: Disconnected -> Scanning -> Connecting -> Discovering -> Ready.

### Step 3: Serialize GATT Queue and Negotiate MTU
  - Enqueue every GATT read/write/notify-enable so only one operation is in flight until its callback fires.
  - Request larger MTU (e.g., 247-512 bytes) on Android after connection and query maximumWriteValueLength on iOS.

### Step 4: Build Framed Packet Chunking and Reassembly
  - Chunk outbound payloads to (negotiatedMTU - 3) bytes and include sequence numbers or CRC checksums.
  - Enable CCCD notifications (0x2902 descriptor on Android) before starting data transfer.

### Step 5: Handle Disconnects, Status 133, and Retries
  - Close BluetoothGatt (gatt.close()) on disconnect on Android to prevent GATT client slot exhaustion.
  - Implement bounded retry with delay for transient Android status 133 errors and Bluetooth adapter off/on events.

## 6. Rules, Formulas & Guardrails / Quy tắc & Định mức kiểm soát

- Effective ATT payload per packet = negotiatedMTU - 3 bytes (ATT opcode + handle overhead).
- Never issue concurrent GATT operations on Android; Android drops or errors overlapping read/write calls.
- Always call gatt.close() on final disconnect on Android; failing to do so leaks system GATT slots (~30 max).

## 7. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu

### Common Pitfalls to Avoid
- [!] Writing to a characteristic before onServicesDiscovered and CCCD descriptor write callbacks complete.
- [!] Leaving BLE scan running continuously in the background, draining battery and triggering OS throttling.
- [!] Hardcoding 20-byte or 512-byte packets without checking negotiated MTU.

### Verification Checklist
- [ ] OS-version-aware BLE permission configuration for iOS and Android.
- [ ] Sequential GATT command queue with explicit connection state machine.
- [ ] MTU-aware packet chunking, reassembly, and timeout/retry logic.
- [ ] Hardware integration test log covering pairing, disconnect recovery, and full sync.

## 8. Installation & Repository Layout / Hướng dẫn Cài đặt & Cấu trúc Kho

### Quick Install / Cài đặt nhanh
```bash
git clone https://github.com/vbc-official/mob-bluetooth-ble-device-sync.git
```

- **Antigravity Plugin:** Copy this repository into `%USERPROFILE%\.gemini\config\plugins\mob-bluetooth-ble-device-sync` (Windows) or `~/.gemini/config/plugins/mob-bluetooth-ble-device-sync` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** Copy `skills/mob-bluetooth-ble-device-sync/` into `.agents/skills/mob-bluetooth-ble-device-sync` or `.claude/skills/mob-bluetooth-ble-device-sync`.

### Repository Layout / Cấu trúc tệp
```text
mob-bluetooth-ble-device-sync/
├── SKILL.md                              # Bilingual EN/VI agent instruction specification
├── skills/mob-bluetooth-ble-device-sync/SKILL.md         # Plugin-compatible skill path
├── plugin.json                           # Antigravity plugin manifest
├── README.md                             # Bilingual EN/VI user & SEO guide
└── assets/icon.svg
```

## License / Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
