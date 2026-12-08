from .audit import verify
import argparse

def main():
    p = argparse.ArgumentParser(prog="broker-audit")
    p.add_argument("command", choices=["verify"])
    p.add_argument("file")
    a = p.parse_args()
    ok, message = verify(a.file)
    print(message)
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
