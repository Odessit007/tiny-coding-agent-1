from collections.abc import Callable
import json

from openai.types.chat.chat_completion_message_function_tool_call import ChatCompletionMessageFunctionToolCall

from .get_file_content import get_file_content, schema_get_file_content
from .get_files_info import get_files_info, schema_get_files_info
from .run_python_file import run_python_file, schema_run_python_file
from .write_file import write_file, schema_write_file


available_functions = [
    schema_get_file_content,
    schema_get_files_info,
    schema_run_python_file,
    schema_write_file,
]

function_map: dict[str, Callable[..., str]] = {
    "get_file_content": get_file_content,
    "get_files_info": get_files_info,
    "run_python_file": run_python_file,
    "write_file": write_file,
}


def call_function(tool_call: ChatCompletionMessageFunctionToolCall, verbose: bool = False) -> dict:
    function_name = tool_call.function.name
    function_args = json.loads(tool_call.function.arguments or "{}")
    function_args["working_directory"] = "./calculator"
    call_id = tool_call.id
    if verbose:
        print(f" - Calling function: {function_name}({function_args})")
    else:
        print(f" - Calling function: {function_name}")
    try:
        function = function_map[function_name]
        try:
            result = function(**function_args)
        except Exception as e:
            result = f"Error: {e}"
    except KeyError:
        result = f"Error: Unknown function: {function_name}"
    return {
        "role": "tool",
        "tool_call_id": call_id,
        "content": result,
    }
