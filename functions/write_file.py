import os


def validate_file(working_directory: str, file_path: str) -> str:
    if not os.path.isdir(working_directory):
        return f'Error: "{working_directory}" is not a directory'
    working_directory_real = os.path.realpath(working_directory)

    directory = os.path.dirname(file_path)
    target_dir_real = os.path.realpath(os.path.join(working_directory_real, directory))
    if not os.path.commonpath([working_directory_real, target_dir_real]) == working_directory_real:
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

    file_real = os.path.realpath(os.path.join(working_directory_real, file_path))
    if os.path.isdir(file_real):
        return f'Error: Cannot write to "{file_path}" as it is a directory'

    return f'Success: "{file_path}" is a proper file'


def write_file_raw(working_directory: str, file_path: str, content: str) -> str:
    val_msg = validate_file(working_directory, file_path)
    if val_msg.startswith('Error'):
        return val_msg

    working_directory_real = os.path.realpath(working_directory)
    file_path_real = os.path.realpath(os.path.join(working_directory_real, file_path))
    os.makedirs(os.path.dirname(file_path_real), exist_ok=True)
    with open(file_path_real, "w") as fout:
        fout.write(content)

    return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'


def write_file(working_directory: str, file_path: str, content: str) -> str:
    try:
        return write_file_raw(working_directory, file_path, content)
    except Exception as e:
        return f"Error: {e}"


schema_write_file = {
    "type": "function",
    "function": {
        "name": "write_file",
        "description": "Writes a given string to a specified file relative to the working directory",
        "parameters": {
            "type": "object",
            "required": ["file_path", "content"],
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "File path to write content into, relative to the working directory",
                },
                "content": {
                    "type": "string",
                    "description": "Content to write to the file",
                }
            },
        },
    },
}
