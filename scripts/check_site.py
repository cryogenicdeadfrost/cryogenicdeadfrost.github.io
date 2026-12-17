#!/usr/bin/env python3
import json,re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
page=(ROOT/"index.html").read_text(encoding="utf-8")
list_path=ROOT/"data/project-list.json"
generated_path=ROOT/"generated/projects.json"

assert 'data-projects="normal"' in page and 'data-projects="modern"' in page
assert "</html>" in page and not re.search(r'href=["\\']javascript:',page,re.I)

if generated_path.exists():
    generated=json.loads(generated_path.read_text(encoding="utf-8"))
    project_list=json.loads(list_path.read_text(encoding="utf-8")).get("projects",[])
    names=[item.get("name") for item in generated]
    assert len(names)==len(set(names)), "duplicate generated project names"
    assert all(item.get("url","").startswith("https://github.com/") for item in generated)
    assert all(isinstance(item.get("languages"),list) for item in generated)
    assert set(names).issubset(set(project_list)), "generated projects not present in the curated allowlist"
else:
    generated=[]
    project_list=json.loads(list_path.read_text(encoding="utf-8")).get("projects",[])

normal=page[page.index('<div data-projects="normal">'):page.index('</div><!-- projects-normal-end -->')]
modern_start=page.index('<div class="d-proj-grid" data-projects="modern">')
modern=page[modern_start:page.index('</div><!-- projects-modern-end -->',modern_start)]
normal_count=len(re.findall(r'<div class="proj">',normal))
modern_count=len(re.findall(r'<div class="d-proj-card',modern))
assert normal_count==modern_count, f"project views differ: normal={normal_count}, modern={modern_count}"
assert normal_count>=len([n for n in project_list if n in page]), "project card section unexpectedly empty"

print(f"site check: {normal_count} cards in each view; {len(generated)} generated records; {len(project_list)} curated repo names")
