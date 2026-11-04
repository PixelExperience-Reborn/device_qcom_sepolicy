#!/usr/bin/env python3
"""Historical Qualcomm SELinux policy source inventory — never executes append.sh."""
from pathlib import Path
import re
import sys

ROOT=Path(__file__).resolve().parents[1]

def check(ok,msg):
    if not ok: raise AssertionError(msg)
    print("PASS old Qualcomm SELinux source:",msg)

try:
    mk=(ROOT/"SEPolicy.mk").read_text()
    script=(ROOT/"append.sh").read_text()
    app=(ROOT/"generic/private/untrusted_app_32.te").read_text()
    attrs=(ROOT/"generic/public/attributes").read_text()
    props=(ROOT/"generic/product/private/property_contexts").read_text()
    check("$(shell $(SEPOLICY_PATH)/append.sh)" in mk,
          "legacy Make parser calls mutating CIL concatenation script — DO NOT RUN")
    for field in ("SYSTEM_EXT_PUBLIC_SEPOLICY_DIRS","SYSTEM_EXT_PRIVATE_SEPOLICY_DIRS",
                  "PRODUCT_PUBLIC_SEPOLICY_DIRS","PRODUCT_PRIVATE_SEPOLICY_DIRS",
                  "BOARD_PLAT_PUB_VERSIONED_POLICY"):
        check(field in mk,"archived generic policy injection "+field)
    check(re.search(r"api_versions=\(30\.0 31\.0 32\.0\)",script) is not None,
          "legacy policy compatibility snapshots only for API 30/31/32")
    check("plat_pub_versioned.cil" in script and "cat $dirpath/system/sepolicy/prebuilts/api/" in script,
          "old script merges frozen API CIL inputs")
    for s in ("qesdk_app_access(untrusted_app_32)",
              "hal_client_domain(untrusted_app_32, vendor_hal_qspmhal)",
              "hal_client_domain(untrusted_app_32, vendor_hal_dspmanager)"):
        check(s in app,"risky legacy untrusted app client declaration "+s)
    check("attribute vendor_hal_display_color;" in attrs,
          "historical Qualcomm vendor attribute declaration")
    check("vendor.qvirtmgr." in props,
          "historical Qualcomm property context sample")
    print("PASS: diagnostic only. No old policy script executed, no sepolicy APIs regenerated or CIL installed.")
except (AssertionError,OSError) as e:
    print("FAIL:",e,file=sys.stderr)
    sys.exit(1)
