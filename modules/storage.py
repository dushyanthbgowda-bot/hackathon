import json, os
from pathlib import Path
DATA_FILE=Path(os.environ.get("FOODCONNECT_DATA_FILE","data/foodconnect_data.json"))
DEFAULT={"users":[],"donors":[],"ngos":[],"donations":[],"requests":[],"distributions":[]}
def load_data():
    DATA_FILE.parent.mkdir(parents=True,exist_ok=True)
    if not DATA_FILE.exists(): return {k:list(v) for k,v in DEFAULT.items()}
    try:
        with DATA_FILE.open(encoding="utf-8") as f: data=json.load(f)
        if not isinstance(data,dict): raise ValueError("Expected JSON object")
        for k,v in DEFAULT.items():
            if not isinstance(data.get(k),list): data[k]=list(v)
        return data
    except (OSError,ValueError,json.JSONDecodeError):
        # A damaged file is never overwritten automatically.
        return {k:list(v) for k,v in DEFAULT.items()}
def save_data(data):
    DATA_FILE.parent.mkdir(parents=True,exist_ok=True); tmp=DATA_FILE.with_suffix(".tmp")
    with tmp.open("w",encoding="utf-8") as f: json.dump(data,f,indent=2,ensure_ascii=False)
    os.replace(tmp,DATA_FILE); return True
