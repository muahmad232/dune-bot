import os
import re

files_to_update = [
    'frontend/src/app/Landing.tsx',
    'frontend/src/app/Oracle.tsx',
    'frontend/src/app/ChatInterface.tsx',
    'frontend/src/app/VoiceOracle.tsx'
]

replacements = [
    (r'#070707', r'#0C0B0A'),
    (r'#101010', r'#181512'),
    (r'#161616', r'#1E1A17'),
    (r'#2A2218', r'#382A1A'),
    (r'#F4E8CC', r'#FFF8E7'),
    (r'#C4B596', r'#D8C8A6'),
    (r'#8C8374', r'#A69B88'),
    (r'rgba\(214,162,74,0\.28\)', r'rgba(214,162,74,0.38)'),
]

for filepath in files_to_update:
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        for old, new in replacements:
            content = re.sub(old, new, content)
            
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Updated {filepath}")
