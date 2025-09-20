#!/bin/bash
export DEBIAN_FRONTEND=noninteractive

pip3 install zipfile
sudo apt-get update -y
# sudo apt-get upgrade -y
# Workaround for the grub-config-prompt issue :
DEBIAN_FRONTEND=noninteractive apt-get -y -o Dpkg::Options::="--force-confdef" -o Dpkg::Options::="--force-confold" upgrade
# As taken from here :
# https://askubuntu.com/questions/146921/how-do-i-apt-get-y-dist-upgrade-without-a-grub-config-prompt

sudo apt-get install qpdf -y
sudo apt-get install unrar -y
# Install Python 3.13 if available, else fallback to latest
sudo add-apt-repository ppa:deadsnakes/ppa -y
sudo apt-get update -y
sudo apt-get install python3.13 python3.13-venv python3.13-distutils -y || sudo apt-get install python3.10 python3.10-venv python3.10-distutils -y
sudo apt-get install python3-pip -y
python3.13 --version || python3.10 --version || python3 --version

# Use python3.13 or fallback to python3.10 for pip
PYTHON_BIN=$(command -v python3.13 || command -v python3.10 || command -v python3)
$PYTHON_BIN -m pip install --upgrade pip
$PYTHON_BIN -m pip install rarfile pyfiglet py-term termcolor
# zipfile is part of Python stdlib, no need to install

cd /vagrant/
