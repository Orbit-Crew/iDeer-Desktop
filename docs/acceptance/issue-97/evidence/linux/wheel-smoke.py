"""Verify an installed wheel without importing Runtime or Server source trees."""
import argparse
import json
from pathlib import Path
import select
import subprocess
import sys
import tempfile


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    target = args.target.resolve()
    bootstrap = (
        "import sys,runpy; sys.path.insert(0,sys.argv.pop(1)); "
        "runpy.run_module('core.desktop',run_name='__main__')"
    )
    results = []
    with tempfile.TemporaryDirectory(prefix="T97 Linux profile with spaces ") as folder:
        config = Path(folder) / "settings.json"
        command = [sys.executable, "-I", "-u", "-c", bootstrap, str(target), "--config", str(config)]

        def start():
            return subprocess.Popen(command, cwd=folder, stdin=subprocess.PIPE,
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

        def status(child):
            assert select.select([child.stdout], [], [], 5)[0], "status timeout"
            return json.loads(child.stdout.readline())

        # Independent process, spaced installation/profile, fixed status constants.
        for iteration in range(2):
            child = start()
            try:
                expected = {"v": 1, "connection": "not-configured", "tasks": []}
                assert status(child) == expected
                marker = Path(folder) / "must-not-exist"
                child.stdin.write(json.dumps({"type": "execute", "command": "touch", "args": [str(marker)]}) + "\n")
                child.stdin.flush()
                assert status(child) == expected
                assert not marker.exists()
                output, errors = child.communicate('{"type":"shutdown"}\n', timeout=5)
                assert child.returncode == 0
                assert not errors
                results.append({"iteration": iteration, "status": expected,
                                "unknown_control_executed": False, "exit_code": child.returncode})
            finally:
                if child.poll() is None:
                    child.kill()
                    child.wait(timeout=5)

        # EOF closes the independent process, with no replacement execution path.
        child = start()
        try:
            assert status(child) == expected
            child.communicate(timeout=5)
            assert child.returncode == 0
        finally:
            if child.poll() is None:
                child.kill()
                child.wait(timeout=5)

        # A configured identity cannot silently substitute plaintext credentials
        # or an in-memory store when Linux has no production OS secret backend.
        config.write_text(json.dumps({"server_url": "ws://127.0.0.1:1", "device_id": "test-97-linux",
                                     "session_token_ref": "test-session", "device_key_ref": "test-key",
                                     "server_public_key": "test-pinned-key"}))
        child = start()
        try:
            output, errors = child.communicate(timeout=5)
            assert child.returncode == 1
            assert json.loads(output) == {"v": 1, "connection": "error", "tasks": []}
            assert not errors
        finally:
            if child.poll() is None:
                child.kill()
                child.wait(timeout=5)

        probe = subprocess.check_output(
            [sys.executable, "-I", "-c",
             "import sys,json,importlib.metadata; sys.path.insert(0,sys.argv[1]); import core,cryptography,websockets,_cffi_backend; "
             "print(json.dumps({'core_file':core.__file__,'sys_path':sys.path,"
             "'dependencies':{m.__name__:m.__file__ for m in [cryptography,websockets,_cffi_backend]},"
             "'version':importlib.metadata.version('ideer-local-runtime')}))", str(target)],
            cwd=folder, text=True)
        imports = json.loads(probe)
        assert Path(imports["core_file"]).is_relative_to(target)
        assert all(Path(path).is_relative_to(target) for path in imports["dependencies"].values())
        assert not any("backend" in path or path.endswith("local-runtime") for path in imports["sys_path"])
        assert imports["version"] == "0.1.0"
        print(json.dumps({"result": "passed", "interpreter": sys.executable, "target": str(target),
                          "imports": imports, "lifecycle": results, "eof_exit": 0,
                          "configured_without_os_backend": {"connection": "error", "exit_code": 1},
                          "timeout_seconds": 5}, indent=2))


if __name__ == "__main__":
    main()
