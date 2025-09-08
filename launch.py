#!/usr/bin/env python3
"""
Screenshot Backup Tool Launcher
"""

import sys
import os
from pathlib import Path

# Add src directory to path
src_dir = Path(__file__).parent / "src"
sys.path.insert(0, str(src_dir))

# Change to project directory
os.chdir(Path(__file__).parent)

try:
    from screenshot_backup_tool import main
    print("🚀 Starting Screenshot Backup Tool...")
    main()
except ImportError as e:
    print(f"❌ Error: Could not import application: {e}")
    print("\n📝 Make sure to copy screenshot_backup_tool.py to the src/ directory")
    print("   You can find the code in the artifacts from Claude")
    sys.exit(1)
except Exception as e:
    print(f"❌ Error: {e}")
    sys.exit(1)
