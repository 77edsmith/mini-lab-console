#!/bin/sh
# Run on the Linux computer inside the console, from this folder:  sh install.sh
set -e
sudo apt update
sudo apt install -y python3 python3-tk evince
sudo usermod -aG dialout "$USER"
mkdir -p "$HOME/mini-lab" "$HOME/.local/share/applications"
cp mini_lab_scope.py "$HOME/mini-lab/"
for f in *.pdf; do if [ -e "$f" ]; then cp "$f" "$HOME/mini-lab/"; fi; done
printf '[Desktop Entry]\nType=Application\nName=Mini Lab Scope\nExec=python3 %s/mini-lab/mini_lab_scope.py\nCategories=Education;\n' "$HOME" > "$HOME/.local/share/applications/mini-lab-scope.desktop"
echo "Done. Log out and back in, then open Mini Lab Scope from the menu."
