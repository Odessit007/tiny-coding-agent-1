import os
import subprocess


def validate_file(working_directory: str, file_path: str) -> str:
    if not os.path.isdir(working_directory):
        return f'Error: "{working_directory}" is not a directory'
    working_directory_real = os.path.realpath(working_directory)

    directory = os.path.dirname(file_path)
    target_dir_real = os.path.realpath(os.path.join(working_directory_real, directory))
    if not os.path.commonpath([working_directory_real, target_dir_real]) == working_directory_real:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

    file_real = os.path.realpath(os.path.join(working_directory_real, file_path))
    if not os.path.isfile(file_real):
        return f'Error: "{file_path}" does not exist or is not a regular file'

    if not file_real.endswith('.py'):
        return f'Error: "{file_path}" is not a Python file'

    return f'Success: "{file_path}" is a proper file'


def run_python_file_raw(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:
    val_msg = validate_file(working_directory, file_path)
    if val_msg.startswith('Error'):
        return val_msg
    working_directory_real = os.path.realpath(working_directory)
    file_path_real = os.path.realpath(os.path.join(working_directory_real, file_path))
    command = ["python", file_path_real, *args] if args else ["python", file_path_real]
    process = subprocess.run(command, cwd=working_directory_real, capture_output=True, text=True, timeout=30)
    output = []
    if process.returncode != 0:
        output.append(f"Error: Process exited with code {process.returncode}")
    else:
        output.append("Success: Process completed successfully")
    if not process.stdout.strip() and not process.stderr.strip():
        output.append("No output produced")
    else:
        output.append(f"STDOUT: {process.stdout}")
        output.append(f"STDERR: {process.stderr}")
    return "\n".join(output)


def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:
    try:
        return run_python_file_raw(working_directory, file_path, args)
    except Exception as e:
        return f"Error: executing Python file: {e}"


schema_run_python_file = {
    "type": "function",
    "function": {
        "name": "run_python_file",
        "description": "Runs a specified Python file",
        "parameters": {
            "type": "object",
            "required": ["file_path"],
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "File path to a Python file to run, relative to the working directory",
                },
                "args": {
                    "type": "array",
                    "description": "Arguments to pass to the Python script (default is none)",
                    "items": {
                        "type": "string",
                        "description": "Argument to pass to the Python script"
                    }
                }
            },
        },
    },
}
