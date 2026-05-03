import os

def rename_in_files(directory, old_text, new_text):
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith('.html') or file.endswith('.js') or file.endswith('.css') or file.endswith('.py'):
                path = os.path.join(root, file)
                with open(path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                if old_text in content:
                    new_content = content.replace(old_text, new_text)
                    with open(path, 'w', encoding='utf-8') as f:
                        f.write(new_content)
                    print(f"Updated: {path}")

# Run for variations
rename_in_files('.', 'Market<span>Lens</span>', 'Market<span>Lens</span>')
rename_in_files('.', 'MarketLens', 'MarketLens')
rename_in_files('.', 'marketlens', 'marketlens')
rename_in_files('.', 'MarketLens', 'MarketLens')
rename_in_files('.', 'Market Lens', 'Market Lens')
