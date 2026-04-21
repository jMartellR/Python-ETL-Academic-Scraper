#!/bin/bash

echo "📦 Instalando dependencias..."
sudo apt update
sudo apt install -y python3 python3-pip

echo "🐍 Instalando paquetes Python..."
pip3 install -r requirements.txt

echo "🚀 Ejecutando script principal..."
python3 main.py
