import os


def validate_directories(working_directory: str, directory: str) -> str:
    if not os.path.isdir(working_directory):
        return f'Error: "{working_directory}" is not a directory'
    working_directory_real = os.path.realpath(working_directory)

    target_dir_real = os.path.realpath(os.path.join(working_directory_real, directory))
    if not os.path.isdir(target_dir_real):
        return f'Error: "{directory}" is not a directory'
    if not os.path.commonpath([working_directory_real, target_dir_real]) == working_directory_real:
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    else:
        return f'Success: "{directory}" is within the working directory'


def get_files_info_raw(working_directory: str, directory: str = ".") -> str:
    """
    Get information about files in a directory.

    Args:
        working_directory (str): The working directory to change to.
        directory (str): The directory to list files from. Defaults to the current directory.

    Returns:
        str: A string containing the file information.
    """
    output = [f"Result for {directory}:",]
    val_msg = validate_directories(working_directory, directory)
    if val_msg.startswith('Error'):
        output.append('    ' + val_msg)
        return "\n".join(output)

    # List all files in the specified directory
    working_directory_real = os.path.realpath(working_directory)
    target_dir_real = os.path.realpath(os.path.join(working_directory_real, directory))
    files = os.listdir(target_dir_real)

    # Prepare a string with file information
    for file in files:
        file_path = os.path.join(target_dir_real, file)
        size = os.path.getsize(file_path)
        is_dir = os.path.isdir(file_path)
        output.append(f"  - {file}: file_size={size} bytes, is_dir={is_dir}")
    return "\n".join(output)


def get_files_info(working_directory: str, directory: str = ".") -> str:
    try:
        return get_files_info_raw(working_directory, directory)
    except Exception as e:
        return f"Error: {e}"


schema_get_files_info = {
    "type": "function",
    "function": {
        "name": "get_files_info",
        "description": "Lists files in a specified directory relative to the working directory, providing file size and directory status",
        "parameters": {
            "type": "object",
            "properties": {
                "directory": {
                    "type": "string",
                    "description": "Directory path to list files from, relative to the working directory (default is the working directory itself)",
                },
            },
        },
    },
}
