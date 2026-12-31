# Актуальный статус (`theugry-model-builder`)

Обновлено: `2026-12-31` · Цикл инвентаризации: каждые 14 дней ([FRESHNESS.toml](../FRESHNESS.toml)).

Репозиторий и навык переименованы из `theugry-armor-builder` в **`theugry-model-builder`** и объединяют методологию, шаблоны и проверки для всех 3D-ассетов Minecraft в Blockbench (NeoForge 1.21.1 / GeckoLib 4.9.6).

## 3D-броня игрока

- **Базовая серия (6 комплектов):** железо, кожа, кольчуга, золото, алмаз, незерит — внешний вид утверждён владельцем ([сводный лист](collection.png), [примерка смешанных слотов](mixed.png), [карта материалов](../.agents/skills/theugry-model-builder/references/armor-spec.md)).
- **Crimson Court R2 (Witchery):** визуал утверждён, клиентская сборка `crimsoncourt-2.0.0.jar` проверена в изолированном стенде NeoForge 1.21.1 (71 мод, включая `Smooth Player Animations 2.1.0`, все 4 слота, шаг/присед и свечение рубина при `sky=0 block=0`).
- **Divine Ichor — Ascension:** клиентский мод `theugry_ichor` 1.0.3 (NeoForge 21.1.268 / GeckoLib 4.9.6, Dormant & Awakened, 601 куб, 37 костей, `1024×1024`, раздельные маски и артикулированные наплечники). Игровые эталоны сохранены в [references/ichor/](../references/ichor/README.md).

## 3D-оружие и инструменты

- **Reforged (31/31 предметов):** готовы все **34** мастера `.bbmodel` (30 мечей и инструментов шести материалов + `bow_idle` и `bow_pulling_0..2`), **34** атласа `512×512`, **12** утверждённых референс-листов в `references/reforged/`, экспортёр [export_items.py](../projects/reforged/export_items.py) и ресурс-пак `projects/reforged/pack/` ([README Reforged](../projects/reforged/README.md)). Открытый этап: игровые испытания пака в клиенте.
- **Witchery · трость-меч (`witchery:cane_sword`):** мастер и оба состояния проверены в трёх ракурсах и в масштабе с Crimson Court; ожидает клиентской интеграции.

## 3D-блоки и декоративные объекты

- **Aegis Core (стадии I–IV · 31.12.2026):** собраны 4 стадии (`aegis_core_stage1..4.bbmodel`, `.geo.json`, текстуры и `_glowmask.png` в рабочем моде `studio/aegis/models/`). Все стадии приведены к строгому мировому габариту `16×16×16` (`X/Z ±8`, `Y 0..16`) после вращений; проверены читаемость рунного фриза в 3/4 и `glowmask` с `1 px` UV bleed. Правила закреплены в [методологии §8](../.agents/skills/theugry-model-builder/references/methodology.md#8-3d-блоки-и-декоративные-объекты).

## 3D-боссы и существа

- **Maleficent (в планах новая отрисовка):** в навык и [методологию §9](../.agents/skills/theugry-model-builder/references/methodology.md#9-3d-боссы-и-существа-geckolib-496) заложена 3-проходная схема GeckoLib 4.9.6 (старт 380–520 кубоидов, тангенциальный риг без «гармошки», in-place правки с сохранением UUID, непересекающиеся маски, `snapping: 20`, `geckolib_validate_model` = 0/0).
