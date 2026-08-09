import os
import subprocess
from langchain_core.tools import tool

# List of allowed applications mapped to safe launch logic
ALLOWED_APPS = {
    "notepad": ["notepad.exe"],
    "chrome": ["cmd.exe", "/c", "start chrome"],
    "file explorer": ["explorer.exe", r"E:\JARVIS"],
    "cursor": ["cmd.exe", "/c", "cursor"] # 'cursor' is normally in PATH when installed
}

def find_cursor_fallback():
    """Tries to find Cursor's executable in local appdata if it's not in the path."""
    appdata_local = os.getenv("LOCALAPPDATA")
    if appdata_local:
        possible_path = os.path.join(appdata_local, "Programs", "cursor", "Cursor.exe")
        if os.path.exists(possible_path):
            return [possible_path]
    return None

@tool
def system_launcher_tool(app_name: str) -> str:
    """Launches local system applications securely. Only specific pre-approved applications are allowed.
    
    Args:
        app_name: Name of the application to launch. Supported options: 
                  'cursor', 'notepad', 'chrome', 'file explorer'.
    """
    clean_app = app_name.lower().strip()
    
    if clean_app not in ALLOWED_APPS:
        return f"Access Denied: Application '{app_name}' is not in the pre-approved safe launcher registry. " \
               f"Approved applications are: {', '.join(ALLOWED_APPS.keys())}."
               
    try:
        cmd = ALLOWED_APPS[clean_app]
        
        # Specific fallback for Cursor if it's not in PATH
        if clean_app == "cursor":
            fallback = find_cursor_fallback()
            if fallback:
                cmd = fallback
                
        # Start the process without blocking (using Popen)
        # We set shell=False and pass arguments as a list to avoid command injection vulnerabilities
        subprocess.Popen(cmd, shell=False)
        return f"Successfully initiated launch for '{clean_app}'."
    except Exception as e:
        return f"Failed to launch '{app_name}': {str(e)}"
