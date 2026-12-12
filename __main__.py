"""Generate a local file manifest."""

import argparse
import json
from pathlib import Path

from . import fingerprint


def main():
    parser = argparse.ArgumentParser(description="Neptune · 只读文件指纹")
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(fingerprint(args.file), ensure_ascii=False, indent=2))
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
