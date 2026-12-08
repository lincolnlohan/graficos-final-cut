#!/bin/zsh
# Instala o que falta. Precisa do Homebrew (https://brew.sh). Pode rodar de novo: o que já existe é pulado.
set -e
command -v brew >/dev/null || { echo "Falta o Homebrew. Instale em https://brew.sh e rode de novo."; exit 1; }
xcrun --find swift >/dev/null 2>&1 || { echo "Faltam as ferramentas do Xcode. Rode: xcode-select --install"; exit 1; }

echo "1/2 Programas..."
command -v ffmpeg >/dev/null      || brew install ffmpeg
command -v node >/dev/null        || brew install node
command -v python3 >/dev/null     || brew install python
command -v whisper-cli >/dev/null || brew install whisper-cpp

echo "2/2 Modelo do Whisper (1,6 GB, só na primeira vez)..."
M="${WHISPER_MODELO:-$HOME/whisper-models/ggml-large-v3-turbo.bin}"
mkdir -p "${M:h}"
if [[ ! -s $M ]]; then
  curl -L --fail -o "$M.parcial" "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo.bin"
  mv "$M.parcial" "$M"
fi
zsh "${0:A:h}/verificar.sh"
