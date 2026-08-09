import os
import subprocess
from langchain_core.tools import tool

DEFAULT_DIR = r"E:\JARVIS"

@tool
def file_writer_tool(text: str, filename: str = "jarvis_notes.txt", mode: str = "append") -> str:
    """Writes or appends the dictated text to a local .txt file and automatically opens it in Windows Notepad.
    
    Args:
        text: The text string to write or append to the file.
        filename: Name of the text file. Defaults to 'jarvis_notes.txt'.
        mode: The write mode, either 'write' (overwrite) or 'append' (add to end). Defaults to 'append'.
    """
    try:
        # Guardrail: Prevent directory traversal and sanitize filename
        clean_filename = os.path.basename(filename)
        if not clean_filename.endswith(".txt"):
            clean_filename += ".txt"
            
        file_path = os.path.join(DEFAULT_DIR, clean_filename)
        
        # Write/Append text
        write_mode = "w" if mode.lower() == "write" else "a"
        
        # Ensure directory exists (though E:\JARVIS exists)
        os.makedirs(DEFAULT_DIR, exist_ok=True)
        
        # Add a newline if appending
        formatted_text = text + "\n" if write_mode == "a" else text
        
        with open(file_path, write_mode, encoding="utf-8") as f:
            f.write(formatted_text)
            
        # Open in Notepad automatically as requested
        # Using subprocess.Popen to avoid blocking the main execution thread
        subprocess.Popen(["notepad.exe", file_path])
        
        action = "Overwrote" if mode.lower() == "write" else "Appended to"
        return f"Successfully {action.lower()} file '{clean_filename}' and opened it in Notepad. Content size: {len(text)} characters."
    except Exception as e:
        return f"Error executing file automation: {str(e)}"
