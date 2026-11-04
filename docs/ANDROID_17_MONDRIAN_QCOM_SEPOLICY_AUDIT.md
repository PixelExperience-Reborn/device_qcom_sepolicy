# P2 — Qualcomm generic SELinux policy / Android17 / independent PE-Reborn mondrian

Date: 2026-11-04. **AUDIT ONLY.** No old Qualcomm sepolicy is activated, no `append.sh` is executed, no system/sepolicy source is modified, no `neverallow` is bypassed.

## Source provenance and architecture

- PixelExperience-Reborn `device_qcom_sepolicy` `seventeen` revision `18415c7c55e80489910c9befb0f5bb61828bff60`. Old generic Qualcomm policy includes `generic/private`, `generic/public`, `generic/product` and `generic/prebuilts/api/{30.0,31.0,32.0}`. Its history is vendor/OEM Qualcomm 2020–2023, **not an Android17 SELinux port**.
- Official AOSP17 r1 `platform/system/sepolicy` Git tree `f0e857a84958d5472dee9187c54f7b4f191a415a`: https://android.googlesource.com/platform/system/sepolicy/+/refs/tags/android-17.0.0_r1/ . It is selected in staged PE-Reborn manifest. The old PE Qualcomm supplement is *not* selected.
- Official AOSP17 `README.md` explicitly instructs devices to add vendor policy through `BOARD_VENDOR_SEPOLICY_DIRS`, and (only when needed) `BOARD_ODM_SEPOLICY_DIRS`, `SYSTEM_EXT_PUBLIC_SEPOLICY_DIRS`, `SYSTEM_EXT_PRIVATE_SEPOLICY_DIRS`, `PRODUCT_PUBLIC_SEPOLICY_DIRS` and `PRODUCT_PRIVATE_SEPOLICY_DIRS`. Correct partition ownership matters.

## Proven security / build hazards

**1. Mutating the Android platform's frozen SELinux API prebuilts at Make parse time**
- Legacy `SEPolicy.mk` executes `$(shell $(SEPOLICY_PATH)/append.sh)`.
- `append.sh` loops `api_versions=(30.0 31.0 32.0)` and concatenates three policy sources into `device/qcom/sepolicy/prebuilts/api/$i/plat_pub_versioned.cil`, with absolute references to `system/sepolicy/prebuilts/api/$i`, `generic/prebuilts` and `generic/product/prebuilts`.
- This has side effects during Make evaluation and smuggles older Qualcomm policy symbols into frozen interface snapshots. It is **NOT** a legitimate AOSP17 compatibility strategy. Do not run that script or transplant those prebuilt CILs into the PE platform, vendor image or modern versioned sepolicy. A new Android17 product must pass Treble public policy mapping and compatibility checks using the selected platform source.

**2. Broad untrusted-app HAL client declarations**
- Current archive `generic/private/untrusted_app_32.te` has `qesdk_app_access(untrusted_app_32)`, `hal_client_domain(untrusted_app_32, vendor_hal_qspmhal)`, `hal_client_domain(untrusted_app_32, vendor_hal_dspmanager)`. The latter two widen hardware HAL access to an untrusted app domain, originally added through Qualcomm commits `4698670d` and `cf14fad5`.
- These cannot be assumed necessary or safe for Xiaomi mondrian or Android17. **Reject broad reuse**. Review every specific actual service, binder/hwbinder access boundary, role/signed client, vendor manifest registration, neverallow and VTS. Avoid `permissive`, blanket `allow *`, global `dontaudit` masking denials, and developer-only exceptions in release.

**3. Old generic `system_ext` and `product` policy is not a device Vendor SELinux template**
- Archived `generic/product/private/property_contexts` labels Qualcomm-specific properties; `generic/private/vendor_init.te` grants property writes. Importing all types into modern `system_ext`, `product` or `vendor` without a real property ownership/HAL check creates Treble policy mismatches.
- The current LF52406 mondrian and sm8450-common LineageOS-derived trees are **hardware references only**, not PE-Reborn product tree inheritance. Review actual vendor binaries, `init*.rc`, VINTF interfaces, and file/property paths and author new scoped policy files in independent `device/xiaomi/mondrian` and `device/xiaomi/sm8450-common`.

## Required Android17 bring-up gates

1. Create native PE-Reborn device/common product configs with explicit `BOARD_VENDOR_SEPOLICY_DIRS`, vendor/odm/product/system_ext policy boundaries and tested partition ownership; **no** `SEPolicy.mk` import or parser-time script.
2. Extract actual vendor file labels, service contexts, property contexts, `hwservice_contexts`, `genfs_contexts`, `seapp_contexts`; compare real HAL/SELinux service IDs. No speculative Qualcomm macros based on general sm8450 family.
3. Compile current `system/sepolicy` with new device policy under Android17 Soong/Make: `checkpolicy`, `secilc`, sepolicy compatibility mapping, frozen API check, policy version, CIL public and `neverallow`; no forced enforcement disable.
4. Boot actual mondrian in enforcing mode, collect `dmesg`, `logcat`, `auditd` denials, lshal/VINTF and HAL tests, without blindly granting every denial. Validate FBE, KeyMint, media/audio/camera, RIL, IMS and netd.
5. Run Treble/VTS SELinux, CTS and OTA tests. No physical device or full Android17 build has been run.

## Current conclusion

- [x] Historical policy tree, Make integration, parser-time CIL mutation and broad untrusted HAL clients identified.
- [x] Official AOSP17 sepolicy root/version and documented vendor policy API identified.
- [x] Historical Qualcomm source-only audit [CI PASS #41801320203](https://github.com/PixelExperience-Reborn/device_qcom_sepolicy/actions/runs/41801320203), no old Make/append script executed.
- [x] Official AOSP17 SELinux exact root tree and supported vendor/product BoardConfig APIs [CI PASS #41801320540](https://github.com/PixelExperience-Reborn/device_qcom_sepolicy/actions/runs/41801320540). Source-only checks, not sepolicy compile or VTS.
- [ ] Independent PE-Reborn mondrian/comon SELinux policy implemented and compiled.
- [ ] Full neverallow/compatibility/VTS and enforcing device boot validated.

**Decision: keep official `platform/system/sepolicy`. Do not enable old generic Qualcomm `device/qcom/sepolicy` whole-repo policy; only port narrowly reviewed HAL-specific types/rules into native PE-Reborn device/vendor policy with proven consumers.**
