import json
from pathlib import Path
from sentence_transformers import SentenceTransformer

# --- 1. ПУТИ ---
# Файл chunks.json лежит рядом со скриптом
CHUNKS_FILE = Path(__file__).parent / "chunks.json"
# Эмбеддинги сохраним туда же
EMBEDDINGS_FILE = Path(__file__).parent / "embeddings.json"

if not CHUNKS_FILE.exists():
    print(f"ОШИБКА: Файл {CHUNKS_FILE} не найден. Запустите сначала chunking.py!")
    exit()
# --- 2. ЗАГРУЗКА ЧАНКОВ ---
print("Загрузка чанков...")
all_chunks = json.loads(CHUNKS_FILE.read_text(encoding="utf-8"))
texts = [chunk["text"] for chunk in all_chunks]
print(f"Загружено {len(texts)} чанков.")

# --- 3. ВЕКТОРИЗАЦИЯ ---
print("Загрузка модели (при первом запуске скачается ~500 МБ)...")
# Модель отлично работает с русским языком
model = SentenceTransformer("intfloat/multilingual-e5-base")

print("Создание эмбеддингов...")
embeddings = model.encode(texts, normalize_embeddings=True, show_progress_bar=True)

# --- 4. СОХРАНЕНИЕ ---
# Сохраняем эмбеддинги в отдельный файл, чтобы не считать их заново
data_to_save = {
    "chunks": all_chunks,
    "embeddings": embeddings.tolist()  # превращаем numpy array в список для JSON
}

EMBEDDINGS_FILE.write_text(json.dumps(data_to_save, ensure_ascii=False), encoding="utf-8")
print(f"\n✅ Готово! Эмбеддинги сохранены в {EMBEDDINGS_FILE}")
print(f"Размерность вектора: {embeddings.shape[1]} чисел на каждый чанк.")