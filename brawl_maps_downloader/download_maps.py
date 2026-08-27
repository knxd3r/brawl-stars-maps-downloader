import json
import re
import time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

API_URL = "https://api.brawlapi.com/v1/maps"
OUTPUT_DIR = Path(__file__).resolve().parent / "maps"

# Ровно те режимы, которые нужны для твоего генератора.
MODES = {
    "Gem Grab": "gem_grab",
    "Bounty": "bounty",
    "Brawl Ball": "brawl_ball",
    "Hot Zone": "hot_zone",
    "Knockout": "knockout",
    "Heist": "heist",
}

def safe_name(name: str) -> str:
    """Безопасное имя файла для Windows."""
    name = re.sub(r'[<>:"/\\|?*]', "_", name)
    name = re.sub(r"\s+", " ", name).strip()
    return name[:150] or "unknown_map"

def fetch_json(url: str):
    req = Request(
        url,
        headers={
            "User-Agent": "Brawl-Stats-Generator-Map-Downloader/1.0"
        },
    )
    with urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))

def download_file(url: str, path: Path):
    req = Request(
        url,
        headers={
            "User-Agent": "Brawl-Stats-Generator-Map-Downloader/1.0"
        },
    )
    with urlopen(req, timeout=60) as response:
        data = response.read()
    path.write_bytes(data)

def main():
    print("Brawl Stats — скачивание карт")
    print("=" * 50)
    print(f"Получаю список карт: {API_URL}")

    try:
        payload = fetch_json(API_URL)
    except Exception as e:
        print(f"\nОШИБКА: не удалось получить список карт:\n{e}")
        print("\nПроверь интернет и попробуй снова.")
        input("\nНажми Enter...")
        return

    maps = payload.get("list", [])
    if not maps:
        print("ОШИБКА: API вернул пустой список карт.")
        input("\nНажми Enter...")
        return

    print(f"Всего карт в API: {len(maps)}")

    selected = []
    for m in maps:
        mode = (m.get("gameMode") or {}).get("name", "")
        if mode in MODES:
            selected.append(m)

    print(f"Карт в нужных 6 режимах: {len(selected)}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    index = {
        "source": API_URL,
        "modes": MODES,
        "total": 0,
        "maps": []
    }

    counters = {folder: 0 for folder in MODES.values()}
    failed = []

    for i, m in enumerate(selected, 1):
        mode = (m.get("gameMode") or {}).get("name", "Unknown")
        folder = MODES[mode]
        map_id = m.get("id")
        map_name = m.get("name") or f"map_{map_id}"
        image_url = m.get("imageUrl")

        mode_dir = OUTPUT_DIR / folder
        mode_dir.mkdir(parents=True, exist_ok=True)

        filename = f"{safe_name(map_name)}__{map_id}.png"
        path = mode_dir / filename

        print(f"[{i}/{len(selected)}] {mode}: {map_name}")

        record = {
            "id": map_id,
            "name": map_name,
            "mode": mode,
            "mode_folder": folder,
            "disabled": bool(m.get("disabled", False)),
            "hash": m.get("hash"),
            "image_url": image_url,
            "file": f"maps/{folder}/{filename}",
        }

        if image_url:
            try:
                # Уже скачанное не качаем повторно.
                if not path.exists() or path.stat().st_size < 100:
                    download_file(image_url, path)
                counters[folder] += 1
            except (HTTPError, URLError, OSError, Exception) as e:
                record["download_error"] = str(e)
                failed.append(record)
                print(f"    !!! ОШИБКА: {e}")
        else:
            record["download_error"] = "Нет imageUrl в API"
            failed.append(record)
            print("    !!! Нет imageUrl")

        index["maps"].append(record)

    index["total"] = len(index["maps"])
    index["downloaded"] = sum(counters.values())
    index["failed"] = len(failed)
    index["counts"] = counters

    index_path = OUTPUT_DIR / "maps.json"
    index_path.write_text(
        json.dumps(index, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print("\n" + "=" * 50)
    print("ГОТОВО")
    print(f"Скачано: {index['downloaded']}")
    print(f"Ошибок:  {index['failed']}")
    print(f"Индекс:  {index_path}")
    print("\nПо папкам:")
    for mode, folder in MODES.items():
        print(f"  {mode:12} -> {counters[folder]} карт")

    if failed:
        failed_path = OUTPUT_DIR / "failed.json"
        failed_path.write_text(
            json.dumps(failed, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )
        print(f"\nСписок ошибок: {failed_path}")

    print("\nТеперь папку maps можно целиком положить рядом с server.py.")
    input("\nНажми Enter...")

if __name__ == "__main__":
    main()
