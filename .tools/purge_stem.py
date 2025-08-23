# r".tools/purge_stem.py"
# Удаляет parts/<stem>/ для переданного .cpp, если на неё больше нет #include в репозитории.

import argparse, re, shutil
from pathlib import Path

SKIP = {".git","out","build","cmake-build",".code_index","snap","Libraries","ThirdParty","node_modules"}
INC_RE = re.compile(r'#include\s+"([^"]+\.inc)"')

def gather_used(root: Path) -> set[str]:
    used=set()
    for p in root.rglob("*"):
        if not p.is_file(): continue
        if any(s in p.parts for s in SKIP): continue
        try: txt = p.read_text(encoding="utf-8", errors="ignore")
        except: continue
        for m in INC_RE.finditer(txt):
            used.add(m.group(1).replace("\\","/"))
    return used

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("cpp")
    ap.add_argument("--repo-root", default=".")
    ap.add_argument("--dry-run", action="store_true")
    args=ap.parse_args()

    cpp = Path(args.cpp).resolve()
    root = Path(args.repo_root).resolve()
    stem = cpp.stem
    parts_dir = cpp.parent / "parts" / stem
    if not parts_dir.exists():
        print("Нет папки:", parts_dir); return

    used = gather_used(root)
    prefix = f'parts/{stem}/'
    still_refs = [u for u in used if u.startswith(prefix)]
    print(f'Ссылок на "{prefix}": {len(still_refs)}')
    if still_refs:
        for u in still_refs[:5]:
            print("  uses:", u)
        print("Отмена: папка ещё используется.")
        return

    if args.dry_run:
        print("DRY-RUN: удалил бы", parts_dir)
    else:
        shutil.rmtree(parts_dir)
        print("Удалено:", parts_dir)

        # убрать пустой 'parts', если он опустел
        parent_parts = parts_dir.parent
        if parent_parts.exists() and not any(parent_parts.iterdir()):
            parent_parts.rmdir()
            print("Удалён пустой каталог:", parent_parts)

if __name__=="__main__":
    main()
