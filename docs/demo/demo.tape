# Records docs/demo/demo.gif from a real Claude Code session using lorascope.
# Run through ./make_demo.sh (it checks the prerequisites), from the repo root.
Output docs/demo/demo.gif

Set Shell "bash"
Set FontSize 18
Set Width 1400
Set Height 820
Set Theme "Catppuccin Mocha"
Set TypingSpeed 35ms
Set Padding 24

Hide
Type "clear" Enter
Show

Type "claude --mcp-config docs/demo/mcp.json --allowedTools 'mcp__lorascope__*'" Enter
Sleep 6s
Type "I have a Meshtastic node (Chile, ANZ, LONG_FAST) at -33.4261,-70.6106 with the antenna at 2 m. Does it reach -33.3497,-70.5178? If not, where should I put a repeater?"
Sleep 500ms
Enter
Sleep 45s
Sleep 4s
