#!/bin/zsh
# Confere se o Mac tem tudo. Não instala nada, só diz o que falta.
ok=1
check() { if eval "$2" >/dev/null 2>&1; then echo "✅ $1"; else echo "❌ $1  ->  $3"; ok=0; fi; }
check "Homebrew"                     "command -v brew"          "instalar em https://brew.sh"
check "Ferramentas do Xcode (swift)" "xcrun --find swift"       "xcode-select --install"
check "ffmpeg"                       "command -v ffmpeg"        "brew install ffmpeg"
check "Node.js 22 ou mais novo"      "node -v | grep -qE '^v(2[2-9]|[3-9][0-9])'" "brew install node"
check "Python 3.9 ou mais novo"      "python3 -c 'import sys; sys.exit(sys.version_info < (3, 9))'" "brew install python"
check "Whisper (whisper-cli)"        "command -v whisper-cli"   "brew install whisper-cpp"
check "Modelo do Whisper (1,6 GB)"   "test -s \"${WHISPER_MODELO:-$HOME/whisper-models/ggml-large-v3-turbo.bin}\"" "zsh scripts/instalar.sh"
if [[ $ok == 1 ]]; then echo "\nTudo pronto."; else echo "\nFalta o que está com ❌."; exit 1; fi
