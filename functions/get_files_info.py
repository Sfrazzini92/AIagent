import os
from google.genai import types

def get_files_info(working_directory, directory="."):
    #if directory == ".":
        #print(f"Result for current directory:")
    #else:
        #print(f"Result for '{directory}' directory:")
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))
        # Will be True or False
        valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        if not valid_target_dir:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'
        result = []
        for items in os.listdir(target_dir):
            file_path = os.path.join(target_dir, items)
            name = items
            file_size = os.path.getsize(file_path)
            is_directory = os.path.isdir(file_path)
            result.append(f'  - {name}: file_size={file_size} bytes, is_dir={is_directory}')
        return "\n".join(result)
    except Exception as e:
        return f"Error: {str(e)}"

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
        required=["directory"]
    ),
)