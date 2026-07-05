import os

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

def get_files_info(working_directory: str, directory: str = ".") -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))
        valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs

        if not valid_target_dir:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        
        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'

        target_dir_infostrings = []

        for filename in os.listdir(target_dir):
            filepath = os.path.join(target_dir,filename)
            filesize = os.path.getsize(filepath)
            isdir_flag = os.path.isdir(filepath)

            target_dir_infostrings.append(
                f'- {filename}: file_size={filesize} bytes, is_dir={isdir_flag}'
            )

        return "\n".join(target_dir_infostrings)

    except Exception as e:
        return f'Error: {e}'


    