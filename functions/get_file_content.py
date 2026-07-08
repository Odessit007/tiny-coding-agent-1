import os

MAX_CHARS = 10**4


def validate_file(working_directory: str, file_path: str) -> str:
    if not os.path.isdir(working_directory):
        return f'Error: "{working_directory}" is not a directory'
    working_directory_real = os.path.realpath(working_directory)

    directory = os.path.dirname(file_path)
    target_dir_real = os.path.realpath(os.path.join(working_directory_real, directory))
    if not os.path.commonpath([working_directory_real, target_dir_real]) == working_directory_real:
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

    file_real = os.path.realpath(os.path.join(working_directory_real, file_path))
    if not os.path.isfile(file_real):
        return f'Error: File not found or is not a regular file: "{file_path}"'
    return f'Success: "{file_path}" is a proper file'


def get_file_content_raw(working_directory: str, file_path: str) -> str:
    val_msg = validate_file(working_directory, file_path)
    if val_msg.startswith('Error'):
        return val_msg
    working_directory_real = os.path.realpath(working_directory)
    file_path_real = os.path.realpath(os.path.join(working_directory_real, file_path))
    with open(file_path_real) as fin:
        content = fin.read(MAX_CHARS)
        # After reading the first MAX_CHARS...
        if fin.read(1):
            content += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
        return content


def get_file_content(working_directory: str, file_path: str) -> str:
    try:
        return get_file_content_raw(working_directory, file_path)
    except Exception as e:
        return f"Error: {e}"


schema_get_file_content = {
    "type": "function",
    "function": {
        "name": "get_file_content",
        "description": "Reads contents of a specified file",
        "parameters": {
            "type": "object",
            "required": ["file_path"],
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "File path to read content from, relative to the working directory",
                }
            },
        },
    },
}
