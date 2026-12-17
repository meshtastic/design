## Decision

Clients that install firmware can write a factory profile into a stock release image before sending it to the radio, over every update path they support: ESP32 Bluetooth and Wi-Fi OTA, nRF52 Bluetooth DFU, and USB/UF2. A factory profile carries a mesh's or event's own defaults (region, preset, frequency slot, channels, admin keys, owner names, fixed position, canned messages, ringtone, module settings, boot logo and text), so nobody has to build firmware per board per release to ship them.

Clients encode and validate the profile with the same rules as the firmware, refuse to patch an image that has no empty profile slot, and tell the user that the profile applies on first boot and after a factory reset, not to a radio's current settings.

A profile is only written when the user selects one for that update. An OTA never carries a radio's existing profile forward on its own, and the app offers to apply a profile right after an OTA only when one was selected.

Event editions become a stock release plus a profile, instead of a firmware build per event. The profile turns on the firmware's event mode, which today needs `USERPREFS_EVENT_MODE` at build time.

cc @jamesarich @garthvh

## Context

The format and the first writer are in review:

- meshtastic/protobufs#1234 adds the `FactoryProfile` message (`meshtastic/factory_profile.proto`).
- meshtastic/firmware#12717 reserves a 6 KB slot in every stock image, reads it on first boot and factory reset, and merges it onto the firmware defaults. A profile that fails any check is ignored as a whole.
- meshtastic/web-flasher#557 is the first writer: a settings form, the encoder and validator, and patching for ESP32 app images, ESP32 `factory.bin` and UF2.

The slot is `magic[16] = "MeshFactoryProf\0"`, `u16 header_version = 1`, `u16 header_size = 32`, `u32 payload_length` (0 means empty), `u32 payload_crc32` (IEEE), `u32 reserved`, then the encoded `FactoryProfile`. All integers are little-endian. A stock image has exactly one empty slot.

The profile is merged field by field, so the encoder writes exactly the fields the user set, including explicit zero and false values that override a non-zero default. Generated proto3 code drops those zeros when it re-encodes a message, so clients can't build the payload by filling a generated `FactoryProfile` and serializing it. They need an encoder that keeps field presence, as web-flasher's `encode.ts` does.

The update paths differ in what has to be fixed after patching:

- ESP32 OTA (meshtastic/esp32-unified-ota) checks a SHA-256 that the client pins with the OTA admin request and repeats in the `OTA <size> <sha256>` handshake. Both apps already hash the bytes they send. The client patches the app image, recomputes the image checksum and the appended SHA-256, and only then hashes it. The loader and protocol don't change.
- nRF52 DFU sends a zip of an init packet and an application image. A patched image no longer matches its init packet, so the client rebuilds the packet. For the legacy DFU that the Meshtastic nRF52 bootloader uses, this is expected to be the image's CRC-16. That still needs to be confirmed against a release package. A target whose bootloader requires a signed package can't be patched.
- UF2 is patched block by block, after checking that the file is whole: every block numbered once, the block count agreed, and no overlapping writes, per family ID.

Android's update engines are in meshtastic-sdk's `firmware-update` module (`FirmwareImage.Esp32`, `FirmwareImage.NordicApplication`, `DfuZipParser`), which is Kotlin Multiplatform. Apple has its own Swift pipeline (`ESP32BLEOTAViewModel`, `ESP32WifiOTAViewModel`, NordicDFU `DFUFirmware`, `UF2DriveWrite`).

An OTA to a radio that's already set up doesn't change its settings until a factory reset. An OTA with a stock image also empties the slot, so the radio's next factory reset brings back stock defaults rather than its profile. Clients need to know whether a radio was provisioned with a profile, which needs the firmware additions below.

Both apps already have `DeviceProfile` (`clientonly.proto`) import and export, which holds nearly the same settings: owner names, `LocalConfig`, `LocalModuleConfig`, fixed position, ringtone and canned messages.

Event editions (#73, `.github/features/firmware-edition-event-behavior.md`) currently need their own firmware build. That build sets `USERPREFS_FIRMWARE_EDITION`, which the radio reports as `MyNodeInfo.firmware_edition` and clients use for event branding, and `USERPREFS_EVENT_MODE` (with `USERPREFS_EVENT_MODE_HOP_LIMIT`), which changes hop limits, rebroadcast throttling, node database handling and routing in `Default`, `NextHopRouter`, `NodeDB`, `Router`, `Channels`, `AdminModule`, `PositionModule` and `RoutingModule`. Both are compile-time today, so a stock release plus a profile can't be an event edition until the firmware reads them from the profile too.

meshtastic-sdk's `firmware-update` module is the reference implementation for Android and desktop. Apple and the Web Flasher have their own implementations and don't use the SDK. The shared test vectors keep all of them in line.

## Required Client Behavior

1. When a profile is selected, the firmware update screen shows its name before the update starts, and the user can remove it to install stock firmware. Without a profile, every update path behaves as it does today.
2. Profiles can be created in the app, loaded from a file, or made from the connected radio's current settings. A profile made from a radio leaves out what the firmware refuses: the key pair, the config and module version stamps, frequency and duty-cycle overrides, and router roles.
3. Validate the profile with the firmware's rules before anything is downloaded or written, and show every error on the form. These include enum ranges; region, preset and frequency slot against the firmware's region table; licensed-only regions; PSKs of 1, 16 or 32 bytes and never the 1-byte index 0; admin keys of 32 bytes that aren't Curve25519 low-order points; managed mode only with an admin key, a region and TX on; Bluetooth PINs of six digits; nanopb byte limits on every string, nested ones included; and the logo size. A profile that fails validation can't be used.
4. Encode with field presence kept: write every field the user set, zero and false values included, and nothing else.
5. Patch only an image with exactly one empty slot. Fill it, then fix the image's integrity data: the checksum and appended SHA-256 for ESP32, the init packet for nRF52 DFU, and the payload of each block for UF2. If the slot is missing, isn't empty, or the image fails its own checks, stop before anything is written, and say that this release can't carry a profile.
6. For ESP32 OTA, compute the hash pinned in the OTA request from the patched image.
7. Read the selected profile once, when the update starts, and use that copy for the whole update. Changing or clearing the profile during a download must not change what gets written.
8. Write a profile only when the user selected one for this update. Don't carry the radio's existing profile into an OTA by default. Where the firmware allows reading the slot back, the radio's current profile can be offered as one of the choices, but the user still has to pick it.
9. Before an OTA with a selected profile to a radio that's already set up, say that the profile applies after a factory reset and that the radio keeps its current settings until then. After the update, offer to apply it now by sending a config-only factory reset, which keeps the radio's keys. Make this offer only when a profile was selected for the update.
10. Keep profiles on the device only. Don't send their contents to analytics, crash reports or session replay, and mask channel keys and admin keys on screen by default.
11. Profiles save to and load from a file that the web flasher and both apps can read, so one profile works on every client.
12. For an event edition, take the profile from the event's entry in the `eventFirmware` manifest, install it on the stock release the entry names, and check it against the sha256 carried in the manifest before patching. The manifest's trust rules for `firmware.zipUrl` apply to the profile payload too.

## Firmware-Owned Behavior

These go in meshtastic/firmware#12717 or a follow-up, and clients depend on them:

1. Report whether the slot holds an accepted profile, and its CRC-32 and name, in `DeviceMetadata`, so clients can show what a radio was provisioned with.
2. An admin request can read the slot back, so the user can choose to carry the radio's profile into a new image. This exposes the profile's channel PSKs to the admin session, so the firmware refuses the read while lockdown is active (`EncryptedStorage::isLockdownActive()` on `MESHTASTIC_LOCKDOWN` builds). The slot never holds private keys.
3. Event mode and the firmware edition come from the profile as well as from userPrefs. `FactoryProfile` gains an event-mode flag, an event-mode hop limit with the same 0 to 7 bounds as `USERPREFS_EVENT_MODE_HOP_LIMIT`, and a `FirmwareEdition`. The `#if USERPREFS_EVENT_MODE` checks become a runtime check that is true when event mode is compiled in or an accepted profile turns it on, and `MyNodeInfo.firmware_edition` reports the profile's edition, so clients keep the event behavior from #73. This needs fields added in meshtastic/protobufs#1234.

## Acceptance Criteria

- A stock release patched by a client boots with the profile's settings on first boot over each path the client supports: ESP32 Bluetooth OTA, ESP32 Wi-Fi OTA, nRF52 Bluetooth DFU and USB/UF2.
- The patched ESP32 image passes `esptool image-info`, with the checksum and hash valid, and the OTA loader accepts it.
- A release without a profile slot, or an image that fails its own checks, is refused with nothing written and a message saying why.
- Every client passes one shared set of test vectors: golden payloads, including the encoder fixture already shared between meshtastic/firmware#12717 and meshtastic/web-flasher#557, the reject cases, and before-and-after images for an ESP32 app image, `factory.bin`, UF2 and a DFU zip.
- With no profile selected, updates behave exactly as before, including an OTA to a radio that already has a profile.
- A stock release with an event profile reports the event's `firmware_edition` and runs with event mode on, the same as that event's dedicated build.
- Reading the slot back works with an admin session and is refused while lockdown is active.
- Each client PR links this issue and includes UI evidence of selecting a profile, the validation errors, and a finished update.

## Platform Tracking

- [ ] Protobufs: meshtastic/protobufs#1234
- [ ] Firmware: meshtastic/firmware#12717
- [ ] Web Flasher: meshtastic/web-flasher#557
- [ ] SDK: reference implementation in meshtastic-sdk
- [ ] api: event profile payload and sha256 in `eventFirmware`
- [ ] Android:
- [ ] Apple:
- [ ] Web: out of scope. The web client doesn't install firmware; its Firmware page sends people to the Web Flasher.
- [ ] Device UI: out of scope. Profiles are written by a flasher, not set from the device screen.

