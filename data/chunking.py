#                   Нарезка на чанки
import json
import re
from pathlib import Path
def smart_chunk(text: str, max_chars: int = 1000, overlap_chars: int = 200) -> list[str]:
    
    # Режем по абзацам
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    
    chunks = []
    current = ""
    
    for para in paragraphs:
        # Если абзац сам больше max_chars — режем его по предложениям
        if len(para) > max_chars:
            if current:
                chunks.append(current)
                current = ""
            # Деление по точкам
            sentences = re.split(r'(?<=[.!?])\s+', para)
            for sent in sentences:
                if len(current) + len(sent) > max_chars and current:
                    chunks.append(current)
                    current = sent
                else:
                    current += " " + sent if current else sent
        else:
            if len(current) + len(para) > max_chars and current:
                chunks.append(current)
                current = para
            else:
                current += "\n\n" + para if current else para
                
    if current:
        chunks.append(current)
        
    return chunks

#                   Сохранение чанков

all_chunks = []
CLEAN_DIR = Path(r"C:\Users\1\Desktop\Lessons\Dipl\Diploma\data\cleaned")

# Проверка, что папка существует
if not CLEAN_DIR.exists():
    print(f"ОШИБКА: Папка не найдена по пути {CLEAN_DIR}")
    print("Убедитесь, что вы запустили скрипт очистки и папка 'cleaned' создана.")
    exit()

for path in CLEAN_DIR.glob("*.txt"):
    text = path.read_text(encoding="utf-8")
    chunks = smart_chunk(text)
    
    for i, chunk in enumerate(chunks):
        all_chunks.append({
            "id": f"{path.stem}_chunk_{i}",
            "text": chunk,
            "metadata": {
                "source_file": path.name,
                "chunk_index": i
            }
        })

# Сохранение файла в ту же папку, где лежит сам chunking.py
output_file = Path(__file__).parent / "chunks.json"

output_file.write_text(json.dumps(all_chunks, ensure_ascii=False, indent=2), encoding="utf-8")

print(f"\n✅ Готово! Всего чанков: {len(all_chunks)}")
print(f"Файл сохранен по пути: {output_file.absolute()}")


