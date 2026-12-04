# Records docs/demo/demo.gif: a paced replay of the real session in docs/demo/session.jsonl.
# Run through ./make_demo.sh from the repo root.
Output docs/demo/demo.gif

Set Shell "bash"
Set FontSize 17
Set Width 1300
Set Height 560
Set Theme "Catppuccin Mocha"
Set Padding 22
Set WindowBar Colorful

Hide
Type "clear && uv run --quiet python docs/demo/render_session.py docs/demo/session.jsonl" Enter
Sleep 300ms
Show
Sleep 13s
Sleep 8s
