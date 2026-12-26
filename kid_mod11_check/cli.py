import os
import sys

CYCLE = (2, 3, 4, 5, 6, 7)


def judge(raw: bytes) -> tuple:
    if len(raw) >= 65:
        return 1, b"error too-large\n"
    if raw.endswith(b"\n"):
        raw = raw[:-1]
    if any(byte < 0x30 or byte > 0x39 for byte in raw):
        return 1, b"error bad-char\n"
    if not 4 <= len(raw) <= 25:
        return 1, b"error bad-length\n"
    total = sum((byte - 0x30) * CYCLE[index % len(CYCLE)]
                for index, byte in enumerate(reversed(raw[:-1])))
    remainder = total % 11
    if remainder == 1 or raw[-1] - 0x30 != (0 if remainder == 0 else 11 - remainder):
        return 1, b"error bad-check\n"
    return 0, b"kid-mod11-check " + raw + b"\n"


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    if len(argv) != 1 or (argv[0].startswith("-") and argv[0] not in ("-", "-h", "--help")):
        sys.stderr.buffer.write(b"usage: kid-mod11-check <file>\n")
        return 2
    path = argv[0]
    if path in ("-h", "--help"):
        sys.stdout.buffer.write(b"kid-mod11-check <file>\nCheck one saved Norwegian KID using modulus 11.\n")
        return 0
    try:
        if path == "-":
            raw = sys.stdin.buffer.read(65)
        else:
            if os.path.islink(path):
                sys.stdout.buffer.write(b"error symlink\n")
                return 1
            fd = os.open(path, os.O_RDONLY)
            try:
                raw = os.read(fd, 65)
            finally:
                os.close(fd)
    except OSError:
        sys.stdout.buffer.write(b"error unreadable\n")
        return 1
    code, output = judge(raw)
    sys.stdout.buffer.write(output)
    return code


if __name__ == "__main__":
    sys.exit(main())
