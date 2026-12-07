
from collections.abc import Callable
from e2b import TimeoutException, SandboxNotFoundException, SandboxNotRunningException, NotFoundException
from typing import Any
from langchain.tools import tool, ToolRuntime
from configs import get_settings
from e2b_code_interpreter import Sandbox


_ALLOWED_LANGUAGES=(
    {"python", "javascript"}
)

_MAX_OUTPUT_CHARS=1024 * 16

_E2B_TOOL_NAMES=(
    {"run_code", "run_command", "write_file", "read_file", "list_files"}
)

_SANDBOX_EXCEPTIONS = (
    SandboxNotFoundException,
    SandboxNotRunningException,
    NotFoundException,
)


def _clip(text: str) -> str:
    """Truncate text if it exceeds the maximum output characters."""

    if len(text) <= _MAX_OUTPUT_CHARS:
        return text
    omitted = len(text) - _MAX_OUTPUT_CHARS
    return f"{text[:_MAX_OUTPUT_CHARS]}\n...[truncated {omitted} characters]"


def _section(label: str, body: str | None)->str | None:
    """Return the body prefixed with the label and a newline if the body is not empty."""

    if body is None:
        return None
    text=str(body).strip()
    if not text:
        return None
    return f"{label}:\n{text}"


def _thread_id(runtime: ToolRuntime)->str:
    """Extract the thread id from the runtime."""

    configurable=(runtime.config or {}).get("configurable", {})
    thread_id=configurable.get("thread_id")

    if not thread_id:
        raise ValueError("thread_id is missing from runtime config")
    return str(thread_id)


def format_command(result: Any)->str:
    """Format a command execution result for display."""

    parts=[f"exit_code: {result.exit_code}"]
    for part in (
        _section("stdout", result.stdout),
        _section("stderr", result.stderr),
        _section("error", getattr(result, "error", None)),
    ):
        if part:
            parts.append(part)

    return _clip("\n".join(parts))


def format_execution_result(execution: Any)->str:
    """Format a code execution result for display."""

    logs=execution.logs
    stdout="".join(logs.stdout or [])
    stderr="".join(logs.stderr or [])

    parts=[
        part
        for part in (
            _section("stdout", stdout),
            _section("stderr", stderr),
            _section("result", getattr(execution, "text", None))
        )
    ]

    error=execution.error
    if error is not None:
        parts.append(
            f"error:\n{error.name} : {error.value}\n{error.traceback}".rstrip()
        )
    
    if not parts:
        return "Code ran with no output"
    
    return _clip("\n".join(parts))


def open_sandbox(
    sandbox_ids: dict[str, str],
    thread_id: str
)->Sandbox:
    """Reconnect to the thread's sandbox, or create one and store its id."""

    settings=get_settings()

    sandbox_id=sandbox_ids.get(thread_id)
    api_key=settings.e2b_api_key or None

    if sandbox_id:
        return Sandbox.connect(
            sandbox_id=sandbox_id,
            timeout=settings.e2b_execution_timeout_seconds,
            api_key=api_key
        )
    
    if not api_key:
        raise ValueError("e2b_api_key is not set")

    sandbox=Sandbox.create(
        api_key=api_key,
        timeout=settings.e2b_sandbox_timeout_seconds,
        metadata={"thread_id": thread_id}
    )
    sandbox_ids[thread_id]=sandbox.sandbox_id
    return sandbox


def use_sandbox(
    sandbox_ids: dict[str, str],
    thread_id: str,
    fn: Callable[[Sandbox], Any]
)->Any:
    """Connect to the thread's sandbox and run the function, retrying once if the sandbox is not running."""
    try:
        return fn(open_sandbox(sandbox_ids=sandbox_ids, thread_id=thread_id))
    except _SANDBOX_EXCEPTIONS:
        sandbox_ids.pop(thread_id, None)
        return fn(open_sandbox(sandbox_ids=sandbox_ids, thread_id=thread_id))


def kill_sandboxes(sandbox_ids: dict[str, str])->None:
    """Kill all sandboxes and clear the sandbox ids."""

    settings=get_settings()

    ids=list(sandbox_ids.values())
    sandbox_ids.clear()

    if not settings.e2b_api_key:
        return
    
    for sandbox_id in ids:
        try:
            Sandbox.kill(sandbox_id=sandbox_id, api_key=settings.e2b_api_key)
        except Exception:
            continue


def build_e2b_tools(sandbox_ids: dict[str, str])->list:
    settings=get_settings()
    timeout=settings.e2b_execution_timeout_seconds

    @tool
    def run_code(
        code: str,
        runtime: ToolRuntime,
        language: str="python"
    )->str:
        """
        Run code in this thread's e2b sandbox
        """

        if language not in _ALLOWED_LANGUAGES:
            allowed=", ".join(sorted(_ALLOWED_LANGUAGES))
            raise ValueError(f"language must be one of {allowed}")
        
        def execute(sandbox: Sandbox)->Any:
            return sandbox.run_code(code=code, language=language, timeout=timeout)
        
        try:
            execution=use_sandbox(settings, sandbox_ids, _thread_id(runtime), execute)
        except TimeoutException:
            return f"Execution timed out after {timeout} seconds"
        
        return format_execution_result(execution)


    @tool
    def read_file(path: str, runtime: ToolRuntime)->str:
        """Read a text file from this thread's sandbox."""

        def execute(sandbox: Sandbox)->str:
            content=sandbox.files.read(path=path)
            if isinstance(content, bytes):
                content=content.decode("utf-8", errors="replace")
            return _clip(str(content))
        
        return use_sandbox(settings, sandbox_ids, _thread_id(runtime), execute)


    @tool
    def list_files(runtime: ToolRuntime, path: str="/home/user")->str:
        """List files in this thread's sandbox."""

        def execute(sandbox: Sandbox)->str:
            files=sandbox.files.list(path=path)
            if not files:
                return f"{path} is empty"
            lines=[]
            for file in files:
                kind=file.type.value if getattr(file.type, "value", None) else file.type
                lines.append(f"{kind} {file.type}")
            return _clip("\n".join(lines))
        
        return use_sandbox(settings, sandbox_ids, _thread_id(runtime), execute)


    @tool
    def write_file(path: str, contents: str, runtime: ToolRuntime)->str:
        """Write a text file to this thread's sandbox."""

        def execute(sandbox: Sandbox)->str:
            sandbox.files.write(path=path, data=contents)
            return f"Wrote {len(contents)} bytes to {path}"
        
        return use_sandbox(settings, sandbox_ids, _thread_id(runtime), execute)
    

    @tool
    def run_command(command: str, runtime: ToolRuntime)->str:
        """Run a shell command in this thread's sandbox."""
        
        def execute(sandbox: Sandbox)->Any:
            return sandbox.run_command(command=command, timeout=timeout)
        
        try:
            execution=use_sandbox(settings, sandbox_ids, _thread_id(runtime), execute)
        except TimeoutException:
            return f"Execution timed out after {timeout} seconds"
        
        return format_command(execution)
    
    return [run_code, read_file, list_files, write_file, run_command]