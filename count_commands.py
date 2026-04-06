import sys
from pathlib import Path

clawx_dir = Path('.openclaw/skills/clawx_assistant').resolve()
sys.path.insert(0, str(clawx_dir))

from clawx_integration import ClawXAssistant

try:
    assistant = ClawXAssistant(lazy=False)
    
    aggregator = getattr(assistant, 'command_system', None)
    if aggregator:
        # Based on available attributes: ['commands', 'get_all_commands', ...]
        commands = getattr(aggregator, 'commands', {})
    else:
        print("Could not find command_system")
        sys.exit(1)
        
    total_commands = len(commands)
    mcp_commands = len([name for name in commands.keys() if name.startswith('mcp_') or name.startswith('mcp-') or name.startswith('mcp:')])
    system_commands = total_commands - mcp_commands
    
    print("="*50)
    print(f"Total commands registered: {total_commands}")
    print(f"System commands: {system_commands}")
    print(f"MCP tools: {mcp_commands}")
    print("="*50)
    
    print("\n--- System Commands ---")
    for name in sorted([n for n in commands.keys() if not (n.startswith('mcp_') or n.startswith('mcp-') or n.startswith('mcp:'))]):
        print(name)
        
    print("\n--- MCP Commands ---")
    for name in sorted([n for n in commands.keys() if (n.startswith('mcp_') or n.startswith('mcp-') or n.startswith('mcp:'))]):
        print(name)
except Exception as e:
    import traceback
    print(f"Error: {e}")
    traceback.print_exc()
