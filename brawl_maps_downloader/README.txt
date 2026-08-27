Brawl Stats — загрузчик карт

1. Положи download_maps.py рядом с server.py.
2. Запусти:
   python download_maps.py

Или просто дважды кликни:
   DOWNLOAD_MAPS.bat

Скрипт скачивает все карты из API BrawlAPI, которые относятся к:
- Gem Grab
- Bounty
- Brawl Ball
- Hot Zone
- Knockout
- Heist

Карты сохраняются в:
maps/
  gem_grab/
  bounty/
  brawl_ball/
  hot_zone/
  knockout/
  heist/

В maps/maps.json сохраняется индекс всех скачанных карт.
В имя файла добавляется ID карты, чтобы одинаковые названия не перезаписывались.

Важно:
- скачиваются и активные, и отключённые/старые карты;
- повторный запуск не скачивает уже существующие PNG заново;
- для работы нужен только Python, дополнительные библиотеки не нужны.
