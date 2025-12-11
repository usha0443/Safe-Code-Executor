# runner.py
import os
import shutil
import subprocess
import tempfile


MAX_CODE_LENGTH = 5000  # For step 4: don't accept very large code


class CodeTooLongError(Exception):
    pass


def run_python_in_docker(code: str) -> dict:
    """
    Runs the given Python code inside a Docker container and returns a dict:
    {
      "success": bool,
      "output": "string"
    }
    """
    if len(code) > MAX_CODE_LENGTH:
        raise CodeTooLongError(
            f"Code is too long ({len(code)} chars). Maximum allowed is {MAX_CODE_LENGTH}."
        )

    temp_dir = tempfile.mkdtemp()
    script_path = os.path.join(temp_dir, "script.py")

    try:
        # Write the user code to a temp file
        with open(script_path, "w", encoding="utf-8") as f:
            f.write(code)

        # Docker command:
        # - --rm          remove container after exit
        # - --network none  no internet
        # - --memory 128m  limit memory
        # - --read-only   container filesystem read-only
        # - -v temp_dir:/app  mount temp dir
        # - -w /app         working directory
        cmd = [
            "docker", "run",
            "--rm",
            "--network", "none",
            "--memory", "128m",
            "--read-only",
            "-v", f"{temp_dir}:/app",
            "-w", "/app",
            "python:3.11-slim",
            "python", "script.py",
        ]

        try:
            completed = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=10  # 10 seconds timeout
            )
        except subprocess.TimeoutExpired:
            # Our own timeout – “while True” should trigger this
            return {
                "success": False,
                "output": "Execution timed out after 10 seconds"
            }

        # Combine stdout and stderr
        stdout = completed.stdout or ""
        stderr = completed.stderr or ""

        if completed.returncode == 0:
            return {
                "success": True,
                "output": stdout.strip()
            }
        else:
            # Code error – show stderr
            return {
                "success": False,
                "output": stderr.strip() or "Unknown error occurred"
            }

    finally:
        # Clean up the temp directory
        shutil.rmtree(temp_dir, ignore_errors=True)
