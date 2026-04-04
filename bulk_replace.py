import os
import re

dir_path = "/run/media/heisenberg/Piu Piu1/Project/Guidewire"
excludes = {".git", "node_modules", "venv", "__pycache__", "dist"}

def replace_cases(text):
    text = re.sub(r'ClaimPulse', 'ClaimPulse', text)
    text = re.sub(r'ClaimPulse', 'ClaimPulse', text)
    text = re.sub(r'claimpulse', 'claimpulse', text)
    text = re.sub(r'CLAIMPULSE', 'CLAIMPULSE', text)
    return text

count = 0
for root, dirs, files in os.walk(dir_path):
    dirs[:] = [d for d in dirs if d not in excludes]
    for file in files:
        if file.endswith(('.py', '.js', '.jsx', '.css', '.html', '.md', '.json', '.env.example', '.txt')):
            file_path = os.path.join(root, file)
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
            except UnicodeDecodeError:
                continue
                
            new_content = replace_cases(content)
            if new_content != content:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                count += 1
                print(f"Updated: {os.path.relpath(file_path, dir_path)}")

print(f"\\nTotal files updated: {count}")
