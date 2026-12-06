#!/usr/bin/env bash
# Installer for Kali / Debian / Ubuntu. Installs no packages, only adds the 'promptlab' command.
set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIN="$HOME/.local/bin"

command -v python3 >/dev/null || { echo "python3 not found: sudo apt install python3"; exit 1; }
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)' \
  || { echo "Python 3.10+ is required."; exit 1; }

mkdir -p "$BIN"
cat > "$BIN/promptlab" <<WRAP
#!/usr/bin/env bash
exec python3 "$DIR/promptlab.py" "\$@"
WRAP
chmod +x "$BIN/promptlab" "$DIR/promptlab.py"

echo "Installed: $BIN/promptlab"
case ":$PATH:" in
  *":$BIN:"*) ;;
  *) echo "Note: $BIN is not in your PATH. Run:"
     echo "  echo 'export PATH=\"\$HOME/.local/bin:\$PATH\"' >> ~/.zshrc && source ~/.zshrc" ;;
esac
echo "Get started: promptlab setup"
