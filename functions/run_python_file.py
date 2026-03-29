import os 
import subprocess
from google.genai import types

def run_python_file(working_directory, file_path, args=None):
    try:
        abs_working_dir = os.path.abspath(working_directory)
        abs_file_path = os.path.normpath(os.path.join(abs_working_dir, file_path))
            
        valid_target_dir = os.path.commonpath([abs_working_dir, abs_file_path]) == abs_working_dir
        if not valid_target_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(abs_file_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", abs_file_path]
        if args != None:
            command.extend(args)
        result = subprocess.run(args=command,
                                cwd=working_directory,
                                stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT,
                                text=True,
                                timeout=30,

        )
        return_string = ""
        if result.returncode != 0:
            return_string += f'Process exited with code {result.returncode}'
        if result.stdout == None:
            return_string += "No output produced"
        else:
            return_string += f'STDOUT: {result.stdout}'
            return_string += f'STDERR: {result.stderr}'
        
        return return_string


    except Exception as e:
        raise f"Error listing files: {e}"


schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a python file as a subprocess in a specified directory relative to the working directory, with optional extra arguments as input",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to execute the python file, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING
                ),
                description="Arguments that python file might need as input to execute (Default is 'None' as some file do not need input)",
            ),
        },
    ),
)