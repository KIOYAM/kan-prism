import os

def analyze_file(path):
    print(f"Analyzing {path}...")
    if not os.path.exists(path):
        print(f"Error: {path} not found.")
        return
    
    try:
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        print(f"Error reading {path}: {e}")
        return
    
    sections = content.split('SECTION ')
    if len(sections) <= 1:
        print("No sections found.")
        return
    
    total_sections = len(sections) - 1
    print(f"Found {total_sections} sections.")
    
    # Get the body of the first section (SECTION 1)
    first_section = sections[1]
    ref_parts = first_section.split('\n', 1)
    ref_body = ref_parts[1] if len(ref_parts) > 1 else ''
    
    diffs = []
    for i, s in enumerate(sections[1:]):
        parts = s.split('\n', 1)
        section_num = parts[0].strip()
        body = parts[1] if len(parts) > 1 else ''
        
        if body != ref_body:
            diffs.append((i+1, section_num, body))
    
    if not diffs:
        print("All sections are IDENTICAL except for the section header.")
    else:
        print(f"Found {len(diffs)} sections that differ from SECTION 1.")
        for idx, sec_num, body in diffs[:3]:
            print(f"Diff in Section {idx} (Header: {sec_num}):")
            print(body[:200] + "...")
            print("-" * 20)
    print("=" * 40)

paths = [
    'D:/KAN-PRISM/Skills/control/resource_control_v2.md',
    'D:/KAN-PRISM/Skills/execution/agent_runtime_v3.md',
    'D:/KAN-PRISM/Skills/visualization/visual_engine.md'
]

for p in paths:
    analyze_file(p)
