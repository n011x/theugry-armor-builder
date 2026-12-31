# THEUGRY Model Builder · 3D-модели Minecraft для Blockbench

Единая мастерская, методология, шаблоны и инструменты для создания и проверки 3D-моделей Minecraft в Blockbench (NeoForge 1.21.1 / GeckoLib 4.9.6):
- **3D-броня игрока** (Classic 4px / Slim 3px, 4 съёмных слота, GeckoLib 4 и ванильный `ModelPart`),
- **3D-оружие и инструменты** (серия Reforged 31/31, трость-меч Witchery, Better Combat),
- **3D-блоки и декоративные объекты** (например, 4-стадийный Aegis Core с `glowmask` и проверкой мировых границ `16×16×16`),
- **3D-боссы и существа** (3-проходная схема, тангенциальный риг, многоканальные маски свечения, 20 TPS — в том числе для новой отрисовки Maleficent).

**[Classic · рука 4](.agents/skills/theugry-model-builder/assets/classic.bbmodel)** · **[Slim · рука 3](.agents/skills/theugry-model-builder/assets/slim.bbmodel)** · [Быстрый старт](START_HERE.md) · [Инструкция для агента](AGENTS.md) · [Навык (SKILL.md)](.agents/skills/theugry-model-builder/SKILL.md)

## Базовый цикл (любая 3D-модель)

1. Откройте исходный арт и выберите маршрут в [SKILL.md](.agents/skills/theugry-model-builder/SKILL.md) (для брони — начните с копии `classic.bbmodel` или `slim.bbmodel`).
2. В сером материале добейтесь нужного силуэта и пропорций (фронт, профиль, спина, **3/4**). Для блоков проверьте мировой габарит `16×16×16` после вращений; для боссов сразу держите бюджет 380–520 кубоидов и тангенциальный риг.
3. Проверьте стыки, снятие слотов / фризы / зазоры и разверните UV до покраски. [Автономная утилита](.agents/skills/theugry-model-builder/references/tools.md) разворачивает и проверяет кубоидный каркас брони без сторонних библиотек.
4. Сохраните мастер, внешнюю текстуру (и маски свечения при наличии) и реальные виды. Повторно откройте сохранённый файл с диска и заполните [карточку проверки](.agents/skills/theugry-model-builder/references/review.md).

## Как пользоваться вне репозитория

**Вручную** достаточно взять шаблон (для брони серая текстура встроена). **Для агента** переносится папка [theugry-model-builder](.agents/skills/theugry-model-builder) целиком, включая `assets`, `references` и `scripts`. При отсутствии поддержки навыков дайте агенту путь к [SKILL.md](.agents/skills/theugry-model-builder/SKILL.md). Для автоматической развёртки и проверки нужен Python 3.9+ (без сторонних зависимостей).

Сборка переносимого ZIP-архива навыка:

```sh
python3 -m zipfile -c dist/theugry-model-builder.zip .agents/skills/theugry-model-builder
```

## Примеры и статус THEUGRY

В репозитории и связанных рабочих проектах собраны: шесть утверждённых базовых комплектов брони, игровые эталоны **Crimson Court R2** и **Divine Ichor — Ascension**, полная серия оружия и инструментов **Reforged (31/31)**, трость-меч **Witchery**, 4-стадийный 3D-блок **Aegis Core** (`studio/aegis/`) и методология перерисовки босса **Maleficent**.
[Актуальный статус](work/STATUS.md) · [Карта материалов брони](.agents/skills/theugry-model-builder/references/armor-spec.md) · [Игровой эталон Divine Ichor](references/ichor/README.md) · [График обновлений (14 дней)](FRESHNESS.toml)

| [Железо](references/armor/iron.webp) | [Кожа](references/armor/leather.webp) | [Кольчуга](references/armor/chainmail.webp) |
|---|---|---|
| Центральное ребро и перфорация | Швы и асимметричные сумки | Плетение на UV |
| [Золото](references/armor/golden.webp) | [Алмаз](references/armor/diamond.webp) | [Незерит](references/armor/netherite.webp) |
| Ступени и орнамент | Скошенные грани | Тёмный металл и заклёпки |

Рабочие файлы могут отсутствовать в отдельной копии репозитория. Шаблоны и инструменты работают без них. Утверждение внешнего вида не подтверждает совместимость с игровым клиентом. Для исходных артов и ассетов THEUGRY разрешение на публичное распространение не предоставлено.
