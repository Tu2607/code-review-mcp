import subprocess


def run_command_with_stdin(
    args: list[str],
    input_text: str,
    timeout_sec: int = 300,
    max_output_chars: int = 200000,
    cwd: str | None = None,
    include_stderr: bool = False,
) -> str:
    result = subprocess.run(
        args,
        cwd=cwd,
        input=input_text,
        text=True,
        capture_output=True,
        timeout=timeout_sec,
        check=False,
    )

    stdout = result.stdout.strip()
    stderr = result.stderr.strip()

    if result.returncode != 0:
        raise RuntimeError(
            f"Command {args} failed with return code {result.returncode}. "
            f"Stderr: {stderr}"
        )

    output = stdout

    if stderr and include_stderr:
        output += f"\n\n[Stderr]:\n{stderr}"

    if len(output) > max_output_chars:
        output = output[:max_output_chars] + "\n\n[Output truncated due to length]"

    return output


def run_command(
    args: list[str],
    timeout_sec: int = 300,
    max_output_chars: int = 200000,
    cwd: str | None = None,
    include_stderr: bool = False,
) -> str:
    result = subprocess.run(
        args,
        text=True,
        capture_output=True,
        timeout=timeout_sec,
        check=False,
        cwd=cwd,
    )
    stdout = result.stdout.strip()
    stderr = result.stderr.strip()

    if result.returncode != 0:
        raise RuntimeError(
            f"Command {args} failed with return code {result.returncode}. "
            f"Stderr: {stderr}"
        )

    output = stdout

    if stderr and include_stderr:
        output += f"\n\n[Stderr]:\n{stderr}"

    if len(output) > max_output_chars:
        output = output[:max_output_chars] + "\n\n[Output truncated due to length]"

    return output
