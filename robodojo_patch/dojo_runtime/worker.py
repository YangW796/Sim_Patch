"""One isolated CUDA worker per native environment. Each request uses a new snapshot."""

import json
import os
import select
import subprocess
from pathlib import Path

PATCH_ROOT = Path(__file__).resolve().parents[1]


class RenderWorker:
    def __init__(self):
        env = os.environ.copy()
        for key in ("PYTHONPATH", "PYTHONHOME", "PXR_PLUGINPATH_NAME", "LD_PRELOAD", "WARP_CACHE_PATH"):
            env.pop(key, None)
        env["LD_LIBRARY_PATH"] = env.get("DOJO_WARP_LD", "")
        self.backend = env.get("DOJO_RENDERER", "custom_warp")
        if self.backend not in ("custom_warp", "newton_warp"):
            raise ValueError(f"Invalid DOJO_RENDERER {self.backend}")
        python = env.get("DOJO_WARP_PYTHON", str(PATCH_ROOT / ".venv/bin/python"))
        if self.backend == "newton_warp":
            python = env.get("DOJO_NEWTON_PYTHON", str(PATCH_ROOT / ".venv-newton/bin/python"))
        self.read_fd, write_fd = os.pipe()
        try:
            self.process = subprocess.Popen(
                [python, "-I", str(PATCH_ROOT / "render.py"), "--ack", str(write_fd)],
                env=env,
                pass_fds=(write_fd,),
                stdin=subprocess.PIPE,
                text=True,
            )
        except BaseException:
            os.close(self.read_fd)
            raise
        finally:
            os.close(write_fd)

    def render(self, root):
        self.process.stdin.write(json.dumps(str(root)) + "\n")
        self.process.stdin.flush()
        if not select.select([self.read_fd], [], [], 240)[0]:
            raise TimeoutError("Warp capture timed out")
        if os.read(self.read_fd, 1) != b"1":
            raise RuntimeError("Warp renderer exited before completing capture; see run.log")

    def close(self):
        self.process.stdin.close()
        os.close(self.read_fd)
        try:
            self.process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait()
