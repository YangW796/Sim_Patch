"""Isolated renderer entry point. Read flattened snapshots, never import Kit."""
import argparse
import json
import os
import sys
from pathlib import Path

import warp as wp

sys.path.insert(0, str(Path(__file__).resolve().parent))


def main():
    parser = argparse.ArgumentParser()
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--directory", type=Path)
    source.add_argument("--ack", type=int)
    parser.add_argument("--device", choices=["cuda:0", "cpu"], default="cuda:0")
    parser.add_argument("--backend", choices=["custom_warp", "newton_warp"],
                        default=os.getenv("DOJO_RENDERER", "custom_warp"))
    args = parser.parse_args()
    wp.init()
    if args.backend == "newton_warp":
        from newton_warp.render import Renderer
        render_snapshot = Renderer()
    elif args.backend == "custom_warp":
        from custom_warp.render import render_snapshot
    else:
        parser.error(f"Unknown renderer {args.backend}")
    with wp.ScopedDevice(args.device):
        if args.directory:
            render_snapshot(args.directory, args.device)
        else:
            for line in sys.stdin:
                render_snapshot(Path(json.loads(line)), args.device)
                os.write(args.ack, b"1")


if __name__ == "__main__":
    main()
