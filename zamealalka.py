#!/usr/bin/env python3
"""
Zamealalka - точка входа в приложение
"""
import sys
import os

# Добавляем путь к модулям
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.main import main

if __name__ == '__main__':
    sys.exit(main())
