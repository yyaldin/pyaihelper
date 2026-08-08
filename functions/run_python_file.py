import os
import subprocess


schema_run_python_file = {
    "type": "function",
    "function": {
        "name": "run_python_file",
        "description": "Executes a Python file relative to the working directory with optional command-line arguments",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to the Python file to execute, relative to the working directory",
                },
                "args": {
                    "type": "array",
                    "items": {
                        "type": "string",
                    },
                    "description": "Optional command-line arguments to pass to the Python file",
                },
            },
            "required": ["file_path"],
        },
    },
}


def run_python_file(
    working_directory: str,
    file_path: str,
    args: list[str] | None = None,
) -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)

        target_dir = os.path.normpath(
            os.path.join(working_dir_abs, file_path)
        )

        valid_target_dir = (
            os.path.commonpath([working_dir_abs, target_dir])
            == working_dir_abs
        )

        if not valid_target_dir:
            return (
                f'Error: Cannot execute "{file_path}" as it is outside '
                f"the permitted working directory"
            )

        if not os.path.isfile(target_dir):
            return (
                f'Error: "{file_path}" does not exist '
                f"or is not a regular file"
            )

        if not target_dir.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", target_dir]

        if args is not None:
            command.extend(args)

        comp_process = subprocess.run(
            command,
            cwd=working_dir_abs,
            capture_output=True,
            text=True,
            timeout=30,
        )

        output_string = ""

        if comp_process.returncode != 0:
            output_string += (
                f"Process exited with code {comp_process.returncode}\n"
            )

        if not comp_process.stdout and not comp_process.stderr:
            output_string += "No output produced"
        else:
            if comp_process.stdout:
                output_string += f"STDOUT:\n{comp_process.stdout}"

            if comp_process.stderr:
                output_string += f"STDERR:\n{comp_process.stderr}"

        return output_string

    except Exception as e:
        return f"Error: executing Python file: {e}"
