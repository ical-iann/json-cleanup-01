"""JSON Cleanup Sprint entry: writes the judged Node.js program."""

import os

ENTRY = """// Keep the first record for each id, then sort by numeric id.
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (chunk) => { input += chunk; });
process.stdin.on("end", () => {
  const records = JSON.parse(input);
  const firstById = new Map();
  for (const record of records) {
    if (!firstById.has(record.id)) firstById.set(record.id, record);
  }
  // Compare ids as numbers (negatives included); the sign form stays
  // exact even for the largest safe integers, where a subtraction
  // could round. Every field rides along untouched on its record.
  const sorted = [...firstById.values()].sort(
    (a, b) => (a.id > b.id) - (a.id < b.id)
  );
  process.stdout.write(JSON.stringify(sorted));
});
"""


def main() -> None:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    if not ENTRY.strip():
        raise ValueError("ENTRY must not be empty")
    data = ENTRY.encode("utf-8")
    assert 1 <= len(ENTRY) <= 1000
    tmp = os.path.join(out_dir, "entry.tmp")
    with open(tmp, "wb") as fh:
        written = fh.write(data)
        if written != len(data):
            raise OSError(f"short write: {written} of {len(data)} bytes")
        fh.flush()
        os.fsync(fh.fileno())
    os.chmod(tmp, 0o644)
    # Verify the bytes on disk before publishing them atomically.
    with open(tmp, "rb") as fh:
        if fh.read() != data:
            raise OSError("entry.tmp verification failed: bytes differ")
    os.replace(tmp, os.path.join(out_dir, "entry.txt"))
    # fsync the directory so the rename itself is durable.
    dir_fd = os.open(out_dir, os.O_RDONLY)
    try:
        os.fsync(dir_fd)
    finally:
        os.close(dir_fd)


if __name__ == "__main__":
    main()
