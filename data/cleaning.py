import re
import unicodedata
from pathlib import Path
from docx import Document
from docx.oxml.ns import qn

RAW_DIR = Path(r"C:\Users\1\Desktop\Lessons\Dipl\Diploma\data\raw")
CLEAN_DIR = RAW_DIR.parent / "cleaned"

# --- 1. Чтение с поддержкой Text Boxes (в 290 Решении были синие рамки, текст в которых "съедался" при простой очистке)---
def read_docx_advanced(path):
    doc = Document(path)
    parts = []
    for p in doc.paragraphs:
        if p.text.strip(): parts.append(p.text)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip(): parts.append(cell.text)
    # Текст из "синих рамок"
    for txbx in doc.element.body.iter(qn('w:txbxContent')):
        text = ''.join(node.text for node in txbx.iter(qn('w:t')) if node.text)
        if text.strip(): parts.append(text)
    return "\n".join(parts)

# --- 2. Базовая очистка ---
def clean_text(text: str) -> str:
    if not text: return ""
    text = re.sub(r'<(script|style)[^>]*>.*?</\1>', '', text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r'<[^>]+>', '', text)
    text = re.sub(r'https?://[^\s<>"]+', '', text)
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]', '', text)
    text = unicodedata.normalize('NFKC', text)
    text = text.replace('\u00a0', ' ').replace('\u200b', '')
    text = text.replace('«', '"').replace('»', '"')
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return '\n'.join(l.strip() for l in text.splitlines()).strip()

# --- 3. Специфичные паттерны ---
CUSTOM_PATTERNS = [
    r'Список изменяющих документов.*?(?=\n\n|$)',
    r'\(в ред\..*?\)',
    r'©\s*\d{4}.*?(?=\n|$)',
]

def apply_custom(text: str) -> str:
    for pat in CUSTOM_PATTERNS:
        text = re.sub(pat, '', text, flags=re.IGNORECASE | re.DOTALL) # DOTALL чтобы убрать переносы
    return text.strip()

# --- 4. Склейка заголовков ---
def merge_headers(text: str) -> str:
    lines = text.split('\n')
    merged = []
    buffer = ""
    for line in lines:
        line = line.strip()
        if not line:
            if buffer:
                merged.append(buffer)
                buffer = ""
            merged.append("")
            continue
        if len(line) < 70 and not line.endswith(('.', '!', '?', ':', ';')):
            buffer = f"{buffer} {line}".strip() if buffer else line
        else:
            if buffer:
                merged.append(buffer)
                buffer = ""
            merged.append(line)
    if buffer: merged.append(buffer)
    return '\n'.join(merged)

# --- Запуск ---
if __name__ == "__main__":
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    
    for path in sorted(RAW_DIR.glob("*.docx")):
        if path.name.startswith("~$"): continue
        
        raw = read_docx_advanced(path)
        cleaned = clean_text(raw)
        cleaned = apply_custom(cleaned)
        cleaned = merge_headers(cleaned) 
        
        out_path = CLEAN_DIR / (path.stem + ".txt")
        out_path.write_text(cleaned, encoding="utf-8")
        
        pct = 100 * (1 - len(cleaned) / max(len(raw), 1))
        print(f"Готово: {path.name} | Удалено: {pct:.1f}% | Символов: {len(cleaned)}")

        '''
        Плашка «Список изменяющих документов» и скобки (в ред. Приказа...) удалены, 
        так как они мешают смыслу и модель будет путаться в датах.
        Функция merge_headers склеит разорванный заголовок «ОБ УТВЕРЖДЕНИИ ИНСТРУКЦИИ ОБ ОРГАНИЗАЦИИ...» в одну длинную строку
        '''

  # Проверка очистки
    CLEAN_DIR = Path(r"C:\Users\1\Desktop\Lessons\Dipl\Diploma\data\cleaned")

    for p in sorted(CLEAN_DIR.glob("*.txt")):
        text = p.read_text(encoding="utf-8")
        print(f"\n{'='*60}")
        print(f"Файл: {p.name} | Символов: {len(text)}")
        print(f"{'='*60}")
        print(text[:800])  # первые 800 символов
        print("...")