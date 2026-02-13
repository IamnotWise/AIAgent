import os
import subprocess
from google.genai import types

def get_file_content(working_directory, file_path):
    try:
        working_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_abs, file_path))

        valid = os.path.commonpath([working_abs, target_dir]) == working_abs

        if not valid:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_dir):
            return f'Error: File not found or is not a regular file: {file_path}'

        MAX_CHARS = 10000

        with open (target_dir, "r") as f:
            content = f.read(MAX_CHARS)
            # After reading the first MAX_CHARS...
            if f.read(1):
                content += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
            return content
    except Exception as e:
        return f"Error: {e}"
schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="read off the contents of a file",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="just the file path G",
            ),
        },
        required = ["file_path"]
    ),
)
    
def write_file(working_directory, file_path, content):
    try: 
        working_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_abs,file_path))

        valid = os.path.commonpath([working_abs, target_dir]) == working_abs

        if not valid:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        if os.path.isdir(target_dir):
            return f'Error: Cannot write to "{file_path}" as it is a directory'
        parent = os.path.dirname(target_dir)
        if parent:
            os.makedirs(parent,exist_ok=True)
        
        with open(target_dir,"w") as f:
            f.write(content)
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'

    except Exception as e:
        return f"Error: {e}"
schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="write contents to a file",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="path to the file",
            ),
            "content":types.Schema(
                type = types.Type.STRING,
                description="content to be written"
            )
           
        },
        required = ["file_path","content"]
    ),
)
    
def run_python_file(working_directory, file_path, args=None):
    try:
        working_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_abs,file_path))
        valid = os.path.commonpath([working_abs,target_dir]) == working_abs

        if not valid:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_dir):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not target_dir.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'
        
        command = ["python", target_dir]
        if args is not None:
            command.extend(args)
        result = subprocess.run(command,capture_output=True,text=True,timeout=30)
        result_string = ''
        if result.returncode != 0:
            result_string = f'Process exited with code {result.returncode}'
        if len(result.stdout) == 0 and len(result.stderr) == 0:
            result_string += 'No output produced'
        result_string += f'STDOUT: {result.stdout} \nSTDERR: {result.stderr}'
        return result_string
    except Exception as e:
        return f"Error: executing Python file: {e}"

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="running python files",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="just a file path to use"
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="optional args for pythony stuff",
            ),
        },
        required = ["file_path"]
    ),
)
