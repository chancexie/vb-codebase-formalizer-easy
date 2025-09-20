#!/usr/bin/env python3
"""
Quick fix for start_server.py indentation issue
Run this in the deploy directory to fix the indentation problem
"""

import os
from pathlib import Path

def fix_start_server():
    """Fix the indentation issue in start_server.py"""
    
    start_server_path = Path("start_server.py")
    
    if not start_server_path.exists():
        print("Error: start_server.py not found in current directory")
        return False
    
    print("Fixing indentation in start_server.py...")
    
    # Read the file
    with open(start_server_path, 'r') as f:
        lines = f.readlines()
    
    # Fix the indentation issue
    fixed_lines = []
    for i, line in enumerate(lines):
        if i == 11 and line.strip().startswith('uvicorn.run('):
            # Fix the indentation for uvicorn.run call
            fixed_lines.append('        uvicorn.run(\n')
        elif i == 12 and line.strip().startswith('app,'):
            # Fix the indentation for the parameters
            fixed_lines.append('            app,\n')
        elif i == 13 and line.strip().startswith('host='):
            # Fix the indentation for host parameter
            fixed_lines.append('            host="0.0.0.0",\n')
        elif i == 14 and line.strip().startswith('port='):
            # Fix the indentation for port parameter
            fixed_lines.append('            port=8000,\n')
        elif i == 15 and line.strip().startswith('log_level='):
            # Fix the indentation for log_level parameter
            fixed_lines.append('            log_level="info",\n')
        elif i == 16 and line.strip().startswith('reload='):
            # Fix the indentation for reload parameter
            fixed_lines.append('            reload=False\n')
        elif i == 17 and line.strip() == ')':
            # Fix the indentation for closing parenthesis
            fixed_lines.append('        )\n')
        else:
            fixed_lines.append(line)
    
    # Write the fixed file
    with open(start_server_path, 'w') as f:
        f.writelines(fixed_lines)
    
    print("✓ Fixed indentation in start_server.py")
    return True

if __name__ == "__main__":
    if fix_start_server():
        print("\n✅ Fix applied successfully!")
        print("You can now run: ./run.sh (Linux/macOS) or run.bat (Windows)")
    else:
        print("\n❌ Fix failed. Please check the file manually.")
