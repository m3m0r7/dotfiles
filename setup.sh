#!/usr/bin/env zsh

# Definition of download versions
FONT_VERSION_0xProto="1.602"
DOWNLOAD_NAME_0xProto="0xProto_1_602"

FONT_VERSION_HackGen="v2.9.0"
DOWNLOAD_NAME_HackGen="HackGen_NF_v2.9.0"

FONT_VERSION_SourceHanCodeJP="2.012R"
DOWNLOAD_NAME_SourceHanCodeJP="SourceHanCodeJP.ttc"

export DOTFILES_DIR="$(<"${${(%):-%N}:A:h}/.dotfiles_dir")"

# Install oh-my-zsh
sh -c "$(curl -fsSL https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/master/tools/install.sh)"

# Install git
brew install git

# Clone this repository
git clone --recurse-submodules git@github.com:m3m0r7/dotfiles.git $DOTFILES_DIR

# Move to current directory
cd "$DOTFILES_DIR"

# Update brew
brew tap homebrew/cask
brew tap homebrew/cask-fonts
brew tap atlassian/homebrew-acli

curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh

# Install brew packages
brew bundle

# 利用先を先に照合し、衝突時は配布前に停止する。
python3 "$DOTFILES_DIR/scripts/install-agent-skills.py" \
  --catalog "$DOTFILES_DIR/.agents/.private" \
  --target "$HOME/.agents/skills" \
  --target "$HOME/.claude/skills" \
  --target "$HOME/.codex/skills" || exit 1

bash "$DOTFILES_DIR/scripts/validate-agent-skills.sh" --source-only || exit 1
bash "$DOTFILES_DIR/scripts/sync-agent-skills.sh" || exit 1
bash "$DOTFILES_DIR/scripts/validate-agent-skills.sh" || exit 1
python3 "$DOTFILES_DIR/scripts/install-agent-skills.py" --apply \
  --target "$HOME/.agents/skills" \
  --target "$HOME/.claude/skills" \
  --target "$HOME/.codex/skills" || exit 1
python3 "$DOTFILES_DIR/scripts/install-agent-skills.py" --check \
  --target "$HOME/.agents/skills" \
  --target "$HOME/.claude/skills" \
  --target "$HOME/.codex/skills" || exit 1

if command -v spark >/dev/null 2>&1; then
  bash "$DOTFILES_DIR/scripts/install-spark-cli-skills.sh" || exit 1
fi

curl -fLo ~/.local/share/nvim/site/autoload/plug.vim --create-dirs \
    https://raw.githubusercontent.com/junegunn/vim-plug/master/plug.vim

# Create symbolic links
ln -nsf $DOTFILES_DIR/.procs.toml $HOME/.procs.toml
ln -nsf $DOTFILES_DIR/.zshrc $HOME/.zshrc
ln -nsf $DOTFILES_DIR/.vimrc $HOME/.config/nvim/init.vim
mkdir -p $HOME/.config/git/ignore && ln -nsf $DOTFILES_DIR/.gitignore_global $HOME/.config/git/ignore/.gitignore_global
ln -nsf $DOTFILES_DIR/.fdignore $HOME/.fdignore
ln -nsf $DOTFILES_DIR/.original-scripts $HOME/.original-scripts
ln -nsf $DOTFILES_DIR/webpack.config.js $HOME/webpack.config.js
ln -nsf $DOTFILES_DIR/.tmux.conf $HOME/.tmux.conf
ln -nsf $DOTFILES_DIR/scripts $HOME/scripts
ln -nsf $DOTFILES_DIR/.alacritty.toml $HOME/.alacritty.toml
ln -nsf $DOTFILES_DIR/.zshenv $HOME/.zshenv

mkdir -p $HOME/.config
ln -nsf $DOTFILES_DIR/.config/herdr/config.toml $HOME/.config/herdr/config.toml

# Install claude settings
mkdir -p $HOME/.claude
ln -nsf "$DOTFILES_DIR/AGENTS.md" "$HOME/.claude/CLAUDE.md"

mkdir -p $HOME/.codex
ln -nsf "$DOTFILES_DIR/AGENTS.md" "$HOME/.codex/AGENTS.md"

curl -fsSL https://claude.ai/install.sh | bash

# Install codex
npm install -g @openai/codex@latest

# agent-browser 用の Chrome を導入する
agent-browser install

# Make sublime text settings
mkdir $HOME/Library/Application Support/Sublime Text 3/Packages/Default
ln -nsf "$DOTFILES_DIR/theme/sublimetext3/Default (OSX).sublime-keymap" "$HOME/Library/Application Support/Sublime Text 3/Packages/Default/"

git clone https://github.com/wfxr/forgit.git $HOME/.oh-my-zsh/plugins/forgit

git clone https://github.com/seebi/dircolors-solarized.git $HOME/.oh-my-zsh/plugins/dircolors-solarized
$(brew --prefix)/opt/fzf/install

git clone https://github.com/tmux-plugins/tpm $HOME/.tmux/plugins/tpm

git clone git@github.com:b4b4r07/enhancd.git $HOME/.oh-my-zsh/plugins/enhancd
git clone git@github.com:chitoku-k/fzf-zsh-completions.git $HOME/.oh-my-zsh/plugins/fzf-zsh-completions

git clone git@github.com:zsh-users/zsh-autosuggestions $HOME/.oh-my-zsh/plugins/zsh-autosuggestions
git clone git@github.com:zsh-users/zsh-completions $HOME/.oh-my-zsh/plugins/zsh-completions
git clone git@github.com:zsh-users/zsh-syntax-highlighting $HOME/.oh-my-zsh/plugins/zsh-syntax-highlighting

# Install rust packages (no brewed)
cargo install cpz

# Install fonts (0xProto)
wget https://github.com/0xType/0xProto/releases/download/$FONT_VERSION_0xProto/$DOWNLOAD_NAME_0xProto.zip && \
  unzip $DOWNLOAD_NAME_0xProto.zip && \
  cd $DOWNLOAD_NAME_0xProto && \
  cp ./* ~/Library/Fonts/


# Install fonts (HackGen)
wget https://github.com/yuru7/HackGen/releases/download/$FONT_VERSION_HackGen/$DOWNLOAD_NAME_HackGen.zip && \
  unzip $DOWNLOAD_NAME_HackGen.zip && \
  cd $DOWNLOAD_NAME_HackGen && \
  cp ./* ~/Library/Fonts/


# Install fonts (Source Han Code JP)
wget -O ~/Library/Fonts/$DOWNLOAD_NAME_SourceHanCodeJP https://github.com/adobe-fonts/source-han-code-jp/releases/download/$FONT_VERSION_SourceHanCodeJP/$DOWNLOAD_NAME_SourceHanCodeJP

# Source
source $HOME/.zshrc

defaults write -g InitialKeyRepeat -int 10
defaults write -g KeyRepeat -int 5
defaults write com.apple.desktopservices DSDontWriteNetworkStores True
killall Finder

# Private setup
private/setup.sh

# Install coderabbit
curl -fsSL https://cli.coderabbit.ai/install.sh | sh
