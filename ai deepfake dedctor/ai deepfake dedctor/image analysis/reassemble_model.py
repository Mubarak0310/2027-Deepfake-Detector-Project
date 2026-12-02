import glob
import hashlib
import os
import sys

MODEL_FILENAME = "model.safetensors"
PARTS_DIR_NAME = "model_parts"
EXPECTED_SIZE = 780886280
EXPECTED_SHA256 = "3a4439d47a41dc62ef1b4ca5067f2954da0652e8c3ced36705820adc6c1abe31"
CHUNK_SIZE = 4 * 1024 * 1024


def sha256_file(path: str) -> str:
    """Compute the SHA-256 hex digest of a file."""
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            buf = f.read(CHUNK_SIZE)
            if not buf:
                break
            digest.update(buf)
    return digest.hexdigest()


def ensure_model_weights(base_dir: str | None = None, verify: bool = False) -> bool:
    """Ensure model.safetensors exists locally, reassembling from model_parts if needed."""
    if base_dir is None:
        base_dir = os.path.dirname(os.path.abspath(__file__))

    target_path = os.path.join(base_dir, MODEL_FILENAME)
    parts_dir = os.path.join(base_dir, PARTS_DIR_NAME)

    if os.path.isfile(target_path) and os.path.getsize(target_path) == EXPECTED_SIZE:
        if not verify:
            return True
        actual_hash = sha256_file(target_path)
        if actual_hash == EXPECTED_SHA256:
            return True
        print(f"[WARN] {MODEL_FILENAME} hash mismatch ({actual_hash}); rebuilding from parts...")

    parts = sorted(glob.glob(os.path.join(parts_dir, f"{MODEL_FILENAME}.part*")))
    if not parts:
        return os.path.isfile(target_path) and os.path.getsize(target_path) == EXPECTED_SIZE

    print(f"[INFO] Reassembling {MODEL_FILENAME} from {len(parts)} parts...")
    tmp_path = target_path + ".tmp"
    digest = hashlib.sha256()
    total_bytes = 0

    try:
        with open(tmp_path, "wb") as out_f:
            for idx, part_path in enumerate(parts, start=1):
                print(f"  -> Merging part {idx}/{len(parts)}: {os.path.basename(part_path)}")
                with open(part_path, "rb") as in_f:
                    while True:
                        buf = in_f.read(CHUNK_SIZE)
                        if not buf:
                            break
                        out_f.write(buf)
                        digest.update(buf)
                        total_bytes += len(buf)

        actual_hash = digest.hexdigest()
        if total_bytes != EXPECTED_SIZE or actual_hash != EXPECTED_SHA256:
            raise ValueError(
                f"Integrity check failed: size={total_bytes} (expected {EXPECTED_SIZE}), "
                f"sha256={actual_hash} (expected {EXPECTED_SHA256})"
            )

        os.replace(tmp_path, target_path)
        print(f"[SUCCESS] {MODEL_FILENAME} ready ({total_bytes} bytes, SHA256 verified).")
        return True
    except Exception:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        raise


if __name__ == "__main__":
    force_verify = "--verify" in sys.argv
    ok = ensure_model_weights(verify=force_verify or True)
    sys.exit(0 if ok else 1)
