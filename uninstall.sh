#!/bin/bash
echo "🗑️  Uninstalling Screenshot Backup Tool..."
echo "This will remove the project directory but keep your backed up screenshots."
echo
read -p "Are you sure you want to uninstall? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    rm -rf "/Users/arcane/Documents/AutomatedBackupSystem"
    echo "✅ Uninstalled successfully"
    echo "📁 Your screenshots are still in: /Users/arcane/Documents/screenshots"
else
    echo "❌ Uninstall cancelled"
fi
