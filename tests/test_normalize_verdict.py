import importlib.util
import sys
import types

# Stub the genlayer module so the deterministic helper can be unit-tested
# outside GenVM.
stub = types.ModuleType("genlayer")
def _deco(fn):
    return fn


stub.gl = types.SimpleNamespace(
    Contract=object,
    public=types.SimpleNamespace(write=_deco, view=_deco),
)
stub.Address = str
sys.modules["genlayer"] = stub

spec = importlib.util.spec_from_file_location(
    "claim_check_id", "contracts/claim_check_id.py"
)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

cases = {
    "supported": "supported",
    "Supported": "supported",
    "contradicted": "contradicted",
    "unverifiable": "unverifiable",
    '{"verdict": "supported"}': "supported",
    "The source supports the claim.": "supported",
    "This is a hoax.": "contradicted",
    "insufficient source": "unverifiable",
    "": "unverifiable",
    "banana": "unverifiable",
}
for raw, expected in cases.items():
    got = mod.normalize_verdict(raw)
    assert got == expected, (raw, got, expected)
print(f"ok {len(cases)} cases")
