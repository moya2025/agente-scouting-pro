from pathlib import Path
import json

def inventory(root):
    root=Path(root)
    result=[]
    for spec in sorted((root/"skills").glob("*/SKILL.md")):
        folder=spec.parent
        scripts=sorted(str(p.relative_to(root)) for p in folder.rglob("*.py") if p.is_file())
        html=sorted(str(p.relative_to(root)) for p in folder.rglob("*.html") if p.is_file())
        result.append({"id":folder.name,"spec":str(spec.relative_to(root)),"scripts":scripts,
                       "html":html,"mode":"manual_tools" if scripts or html else "human_or_model",
                       "validation":"NOT RUN"})
    return result

if __name__=="__main__":
    print(json.dumps(inventory(Path(__file__).parent),ensure_ascii=False,indent=2))
