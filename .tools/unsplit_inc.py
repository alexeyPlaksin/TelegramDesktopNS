# .tools/unsplit_inc.py
# Склеивает обратно: разворачивает наши AUTOSPLIT include в исходный код.

# Запуск:

# склеить и убрать лишние .inc (только те, на которые больше нигде нет #include)
# python .tools\unsplit_inc.py Telegram\SourceFiles\history\view\history_view_message.cpp --cleanup --repo-root .

# посмотреть, что будет удалено, но ничего не трогать
# python .tools\unsplit_inc.py "Telegram\SourceFiles\history\view\history_view_message.cpp" --cleanup --repo-root . --dry-run

# дополнительно удалить пустые каталоги parts/<stem> и parts
# python .tools\unsplit_inc.py "Telegram\SourceFiles\history\view\history_view_message.cpp" --cleanup --repo-root . --remove-empty-dirs


# python .tools\unsplit_inc.py "Telegram\SourceFiles\history\view\history_view_message.cpp" --repo-root . --apply --remove-empty-dirs

# ".tools/unsplit_inc.py"
import re, sys
from pathlib import Path
import argparse

RE_INC = re.compile(r'^\s*#include\s+"([^"]+\.inc)"\s*$')
INC_HEADER_MARK = "INC-FRAGMENT:"

def strip_inc_header(lines):
    if lines and lines[0].lstrip().startswith("//") and INC_HEADER_MARK in lines[0]:
        lines = lines[1:]
        if lines and not lines[0].strip():
            lines = lines[1:]
    return lines

def read_text(p): return Path(p).read_text(encoding="utf-8", errors="ignore").splitlines(keepends=False)
def write_text(p, lines): Path(p).write_text("\n".join(lines) + "\n", encoding="utf-8")

def list_repo_files(root: Path):
    exts = {".c",".cc",".cpp",".cxx",".h",".hpp",".hh",".mm",".inc",".ipp",".ixx",".qml",".qrc",".txt",".cmake"}
    skip = {".git","out","build","cmake-build",".code_index","snap","Libraries","ThirdParty","node_modules"}
    for p in root.rglob("*"):
        if p.is_file() and p.suffix.lower() in exts and not any(s in p.parts for s in skip):
            yield p

def referenced_somewhere(include_rel: str, repo_root: Path, current_cpp: Path) -> bool:
    fwd = f'#include "{include_rel}"'
    bwd = f'#include "{include_rel.replace("/", "\\\\")}"'
    for f in list_repo_files(repo_root):
        if f.resolve() == current_cpp.resolve(): continue
        try: txt = f.read_text(encoding="utf-8", errors="ignore")
        except: continue
        if fwd in txt or bwd in txt: return True
    return False

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cpp")
    ap.add_argument("--cleanup", action="store_true")
    ap.add_argument("--repo-root", default=None)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--remove-empty-dirs", action="store_true")
    args = ap.parse_args()

    cpp = Path(args.cpp).resolve()
    if not cpp.exists(): sys.exit(f"Файл не найден: {cpp}")
    repo_root = Path(args.repo_root).resolve() if args.repo_root else cpp.parent

    lines = read_text(cpp)
    out, expanded = [], []
    for line in lines:
        m = RE_INC.match(line)
        if m:
            rel = m.group(1)
            inc_path = (cpp.parent / rel).resolve()
            if not inc_path.exists():
                print(f"Предупреждение: inc не найден: {rel}")
                continue
            code = strip_inc_header(read_text(inc_path))
            out.extend(code)
            expanded.append(rel.replace("\\","/"))
        else:
            out.append(line)

    write_text(cpp, out)
    print("Reassembled:", cpp)

    if not args.cleanup or not expanded: return

    to_delete, to_keep = [], []
    for rel in expanded:
        inc_path = (cpp.parent / rel).resolve()
        if not inc_path.exists(): continue
        (to_keep if referenced_somewhere(rel, repo_root, cpp) else to_delete).append(inc_path)

    print(f"\nCleanup summary (repo-root={repo_root}):")
    print(f"  candidates: {len(expanded)}")
    print(f"  keep:       {len(to_keep)} (ещё используются)")
    print(f"  delete:     {len(to_delete)}")

    for p in to_delete:
        if args.dry-run: print("  DRY-RUN delete:", p)
        else:
            try: p.unlink(); print("  deleted:", p)
            except Exception as e: print("  failed:", p, "->", e)

    if args.remove_empty_dirs:
        touched = {p.parent for p in to_delete}
        for d in sorted(touched, key=lambda x: len(str(x)), reverse=True):
            try:
                if d.exists() and not any(d.iterdir()):
                    if args.dry-run: print("  DRY-RUN rmdir:", d)
                    else: d.rmdir(); print("  rmdir:", d)
            except: pass
        for d in [cpp.parent/"parts"/cpp.stem, cpp.parent/"parts"]:
            try:
                if d.exists() and not any(d.iterdir()):
                    if args.dry-run: print("  DRY-RUN rmdir:", d)
                    else: d.rmdir(); print("  rmdir:", d)
            except: pass

if __name__ == "__main__":
    main()
