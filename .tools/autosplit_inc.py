# .tools/autosplit_inc.py
# Авторазбиение большого .cpp на .inc-фрагменты по функциям.
# Требует: universal-ctags (winget install UniversalCtags)

# Запуск:
# python .tools/autosplit_inc.py Telegram\SourceFiles\history\view\history_view_message.cpp

# Команда которая возвращает все назад, стирая ВСЕ файлы принудительно, даже если они используются: 
# $F="Telegram\SourceFiles\history\view\history_view_message.cpp"; python .tools\unsplit_inc.py $F; $stem=[IO.Path]::GetFileNameWithoutExtension($F); $base=[IO.Path]::GetDirectoryName($F); $d=Join-Path $base ("parts\"+$stem); if (Test-Path -LiteralPath $d) { Remove-Item -LiteralPath $d -Recurse -Force -ErrorAction SilentlyContinue }; $p=Join-Path $base "parts"; if ((Test-Path -LiteralPath $p) -and ((Get-ChildItem -LiteralPath $p -Force | Measure-Object).Count -eq 0)) { Remove-Item -LiteralPath $p -Force -ErrorAction SilentlyContinue }


# Скрипт:
# создаст Telegram/SourceFiles/history/view/history_view_message/parts/…inc;
# заменит в исходнике тела функций на
# // === AUTOSPLIT BEGIN <имя>.inc ===
#include "history_view_message/parts/<имя>.inc"
# // === AUTOSPLIT END <имя>.inc ===
# положит бэкап history_view_message.cpp.bak.

# -*- coding: utf-8 -*-
import os, re, json, subprocess, sys, shutil
from pathlib import Path

CPP_HEADER_MARK = "AUTOSPLIT: fragments are in"
INC_HEADER_MARK = "INC-FRAGMENT:"  # первая строка в *.inc (удаляется при склейке)

def _find_ctags():
    # Ищем ctags: CTAGS_EXE > PATH(ctags|ctags.exe) > Chocolatey дефолт.
    env = os.environ.get("CTAGS_EXE")
    if env and Path(env).exists():
        return env
    which = shutil.which("ctags") or shutil.which("ctags.exe")
    if which:
        return which
    choco_guess = Path(r"C:\ProgramData\chocolatey\bin\ctags.exe")
    if choco_guess.exists():
        return str(choco_guess)
    return None

def run_ctags(file_path: Path):
    # Считывает функции через ctags: [{'name': str, 'line': int}], line — начало сигнатуры (1-based).
    ctags_bin = _find_ctags()
    if not ctags_bin:
        print("ctags не найден. Установи Universal Ctags или укажи CTAGS_EXE.")
        sys.exit(1)
    cmd = [
        ctags_bin, "--languages=C++",
        "--kinds-C++=f", "--fields=+n", "--output-format=json",
        "-f", "-", str(file_path)
    ]
    out = subprocess.check_output(cmd, text=True, encoding="utf-8", errors="ignore")
    items = []
    for line in out.splitlines():
        try:
            obj = json.loads(line)
        except Exception:
            continue
        if obj.get("kind") == "function":
            items.append({"name": obj.get("name", "func"), "line": int(obj.get("line", 0))})
    return sorted(items, key=lambda x: x["line"])

def sanitize(name: str) -> str:
    s = re.sub(r"[^A-Za-z0-9_]+", "_", name)
    return (s[:48] if len(s) > 48 else s) or "sym"

def find_brace_block(lines, start_line_0, open_pos=None, end_token=None):
    # Балансирует {…}. Возвращает end_line_0 (включительно).
    n = len(lines)
    if open_pos is None:
        found = None
        for j in range(start_line_0, n):
            p = lines[j].find("{")
            if p != -1:
                found = (j, p)
                break
        if not found:
            return None
        j, p = found
    else:
        j, p = start_line_0, open_pos

    state, depth = "code", 0
    for y in range(j, n):
        line = lines[y]
        x = 0 if y != j else p
        while x < len(line):
            ch = line[x]
            nxt = line[x+1] if x+1 < len(line) else ""
            if state == "code":
                if ch == '"':
                    state = "str_d"
                elif ch == "'":
                    state = "str_s"
                elif ch == '/' and nxt == '/':
                    break
                elif ch == '/' and nxt == '*':
                    state = "cmt"; x += 1
                elif ch == '{':
                    depth += 1
                elif ch == '}':
                    depth -= 1
                    if depth == 0:
                        end_line = y
                        if end_token:
                            z = y
                            while z < n and not lines[z].rstrip().endswith(end_token):
                                z += 1
                            end_line = min(z, n-1)
                        return end_line
            elif state == "str_d":
                if ch == '\\':
                    x += 1
                elif ch == '"':
                    state = "code"
            elif state == "str_s":
                if ch == '\\':
                    x += 1
                elif ch == "'":
                    state = "code"
            elif state == "cmt":
                if ch == '*' and nxt == '/':
                    state = "code"; x += 1
            x += 1
    return None

def detect_type_blocks(lines):
    # Ищет class/struct {...};  → список (start0,end0,name).
    out, n, i = [], len(lines), 0
    while i < n:
        line = lines[i]
        m = re.search(r'\b(class|struct)\b', line)
        if not m:
            i += 1; continue
        # forward decl?
        if "{" not in line:
            j, has_open = i + 1, False
            while j < n and j < i + 8:
                if "{" in lines[j]:
                    has_open = True; break
                if ";" in lines[j]:
                    break
                j += 1
            if not has_open:
                i += 1; continue
            brace_line = j; open_pos = lines[j].find("{")
        else:
            brace_line = i; open_pos = lines[i].find("{")
        end_line = find_brace_block(lines, brace_line, open_pos=open_pos, end_token="};")
        if end_line is None:
            i += 1; continue
        seg = " ".join(lines[i:brace_line+1])
        nm = re.findall(r'\b(class|struct)\s+([A-Za-z_]\w*)', seg)
        name = nm[-1][1] if nm else "type"
        out.append((i, end_line, name))
        i = end_line + 1
    return out

def main():
    if len(sys.argv) < 2:
        print("Usage: python .tools/autosplit_inc.py <path/to/large.cpp>")
        sys.exit(1)

    target = Path(sys.argv[1]).resolve()
    if not target.exists():
        print("Файл не найден:", target); sys.exit(1)

    outdir = target.parent / "parts" / target.stem   # parts/<stem>/
    rel_base = os.path.relpath(outdir, start=target.parent).replace("\\", "/")
    outdir.mkdir(parents=True, exist_ok=True)

    src = target.read_text(encoding="utf-8", errors="ignore")
    lines = src.splitlines(keepends=False)

    # функции
    fn_blocks = []
    for f in run_ctags(target):
        start0 = f["line"] - 1
        open_line = None
        for j in range(start0, len(lines)):
            if "{" in lines[j]:
                open_line = j; break
            if ";" in lines[j]:
                open_line = None; break
        if open_line is None:
            continue
        end0 = find_brace_block(lines, open_line)
        if end0 is None:
            continue
        fn_blocks.append((start0, end0, sanitize(f["name"]), "fn"))

    # типы
    type_blocks = [(a, b, sanitize(nm), "type") for (a, b, nm) in detect_type_blocks(lines)]

    # объединить и склеить пересечения
    all_blocks = fn_blocks + type_blocks
    all_blocks.sort(key=lambda x: (x[0], x[1]))
    merged = []
    for blk in all_blocks:
        if not merged:
            merged.append(list(blk)); continue
        last = merged[-1]
        if blk[0] <= last[1]:
            last[1] = max(last[1], blk[1])
        else:
            merged.append(list(blk))
    blocks = merged

    # бэкап
    backup = target.with_suffix(target.suffix + ".bak")
    if not backup.exists():
        backup.write_text(src, encoding="utf-8")

    new_lines = lines[:]

    # замена на один include; в .inc — добавить однострочный хедер (и пустую строку после)
    for (a, b, name, kind) in reversed(blocks):
        fn = f"{target.stem}__{kind}_{name}_{a+1}-{b+1}.inc"
        inc_path = outdir / fn
        rel = f"{rel_base}/{fn}"
        header = f"// {INC_HEADER_MARK} {target.name} → {rel}"
        body = "\n".join(lines[a:b+1])
        inc_path.write_text(header + "\n\n" + body + "\n", encoding="utf-8")
        new_lines[a:b+1] = [f'#include "{rel}"']

    # одна строка вверху исходника
    top = f"// {CPP_HEADER_MARK} parts/{target.stem}/"
    if not new_lines or CPP_HEADER_MARK not in new_lines[0]:
        new_lines = [top, *new_lines]

    target.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
    print(f"OK: {target.name} → {len(blocks)} .inc в {outdir}")
    print(f"Бэкап: {backup}")

if __name__ == "__main__":
    main()
