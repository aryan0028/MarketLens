import os

templates = [f for f in os.listdir('templates') if f.endswith('.html')]
results = []

for t in templates:
    path = os.path.join('templates', t)
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    has_ticker = 'ticker-wrap' in content
    has_js = 'static/js/main.js' in content
    has_nav = 'nav-links' in content
    
    results.append({
        'file': t,
        'ticker': has_ticker,
        'js': has_js,
        'nav': has_nav
    })

print(f"{'File':<20} | {'Ticker':<8} | {'JS':<8} | {'Nav':<8}")
print("-" * 50)
for r in results:
    print(f"{r['file']:<20} | {str(r['ticker']):<8} | {str(r['js']):<8} | {str(r['nav']):<8}")
