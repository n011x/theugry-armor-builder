# Рабочий статус

## Divine Ichor — Ascension · 22.12.2026

Собран клиентский мод `theugry_ichor` 1.0.3 (Minecraft 1.21.1 / NeoForge 21.1.268 / GeckoLib 4.9.6, 4 070 утверждений регрессионного набора, исходники и мастера в рабочем репозитории `studio/ichor/ascension/`). Два парных состояния — **Dormant** и **Awakened** — используют общую геометрию из **601 куба**, **37 костей** и атласов `1024×1024` с раздельными масками глаз, ядра и каналов, 21 костью 4-полосного плаща, артикулированными наплечниками (`pauldron_left` / `pauldron_right` под `armorBody`) и жёстким проходом 8-символьной Ichor Matrix (совместимо со `SmoothPlayerAnimations`). Игровые скриншоты-ориентиры для будущей отрисовки и посадки сохранены в [references/ichor/](../references/ichor/README.md). Открытое ограничение: отдельная проверка свечения в полной темноте `sky=0 block=0` внутри одного чанка.

## Reforged

Собраны и сохранены исходники полной серии **Reforged**: **31/31** мастеров с учётом четырёх состояний одного лука (**34** `.bbmodel`: 30 статических мечей и инструментов шести материалов + `bow_idle` и `bow_pulling_0..2`), **34** отдельных атласа `512×512` и **12** исходных листов референсов в `references/reforged/`. Все **34** модели повторно открыты через Blockbench MCP и проверены по трём ракурсам (`previews/views.png`). Скриптом [export_items.py](../projects/reforged/export_items.py) собран ресурспак `projects/reforged/pack/` на **34** игровых JSON-модели и текстуры; инструкция по установке, повторному экспорту и перечень ограничений приведены в [README Reforged](../projects/reforged/README.md). Игровые испытания в клиенте Minecraft 1.21.1 / NeoForge 21.1.268 ещё не проводились.

## Reforged · железный пилот · 21.12.2026

Проведена техническая приёмка пяти железных мастеров на совместимость с ванильным форматом предметов Minecraft 1.21.1 / NeoForge 21.1.268. Прогресс серии: **5/31** мастеров, **12/12** исходных референсов ([коллекция оружия](../references/reforged/collections/weapons_collection.jpg), [коллекция инструментов](../references/reforged/collections/tools_collection.jpg), [лист мечей](../references/reforged/weapons/swords/wood_stone_iron_swords_sheet.jpg), [лист железных инструментов](../references/reforged/tools/iron/iron_tools_sheet.jpg)), **0** игровых проверок и клиентских интеграций; ещё **26** предметов ждут проверки пилота.

Все пять мастеров состоят только из кубоидов в плоских группах без смещений и вращений, укладываются в ванильные пределы `[-16, 32]` (с запасом `1.45×–1.66×` от опоры `(8, 8, 8)`), не имеют компланарных перекрытий граней и полупрозрачных пикселей на `512×512` атласах; единственные вращения — 6 одноосевых `Z ±22.5°` на обмотке меча. Блокеров переноса нет. На этапе экспортёра и клиентской интеграции потребуется: 3D-профиль `display` (вертикальная ориентация `+Y`, без прямого наследования диагонального `minecraft:item/handheld`), отдельный поворот Y для `iron_shovel` (лоток смотрит в `+Z`, тогда как у меча/кирки/топора/мотыги рабочее направление по `+X`), учёт смещения оси рукояти `+0.15` по X у `iron_axe`, 2D-иконки `64×64` для `neoforge:separate_transforms` и игровые испытания в изолированном профиле.

| Предмет | Мастер и текстура | Виды (0°, 45°, 90°) | Примечание для переноса |
|---|---|---|---|
| `iron_sword` | [Мастер](../projects/reforged/iron/iron_sword/iron_sword.bbmodel) · [Текстура](../projects/reforged/iron/iron_sword/textures/iron_sword.png) | [Виды](../projects/reforged/iron/iron_sword/previews/views.png) | 49 кубов, 6× `Z ±22.5°`, готов к экспорту |
| `iron_pickaxe` | [Мастер](../projects/reforged/iron/iron_pickaxe/iron_pickaxe.bbmodel) · [Текстура](../projects/reforged/iron/iron_pickaxe/textures/iron_pickaxe.png) | [Виды](../projects/reforged/iron/iron_pickaxe/previews/views.png) | 38 кубов, без вращений, готов к экспорту |
| `iron_axe` | [Мастер](../projects/reforged/iron/iron_axe/iron_axe.bbmodel) · [Текстура](../projects/reforged/iron/iron_axe/textures/iron_axe.png) | [Виды](../projects/reforged/iron/iron_axe/previews/views.png) | 53 куба, без вращений; ось рукояти `+0.15` по X |
| `iron_shovel` | [Мастер](../projects/reforged/iron/iron_shovel/iron_shovel.bbmodel) · [Текстура](../projects/reforged/iron/iron_shovel/textures/iron_shovel.png) | [Виды](../projects/reforged/iron/iron_shovel/previews/views.png) | 44 куба, без вращений; совок к `+Z` (отдельный поворот Y в `display`) |
| `iron_hoe` | [Мастер](../projects/reforged/iron/iron_hoe/iron_hoe.bbmodel) · [Текстура](../projects/reforged/iron/iron_hoe/textures/iron_hoe.png) | [Виды](../projects/reforged/iron/iron_hoe/previews/views.png) | 27 кубов, без вращений, готов к экспорту |

## Witchery · трость-меч · 21.12.2026

Для `witchery:cane_sword` подготовлены [мастер и две игровые модели](../projects/vampire_cane/review.md). Проверены [оба состояния в трёх ракурсах](../projects/vampire_cane/previews/views.png) и [масштаб с Crimson Court](../projects/vampire_cane/previews/scale.png). Передано на клиентскую интеграцию и игровые испытания. Готовность к внедрению пока не подтверждена.

## Witchery · 21.12.2026

В Crimson Court Female [скруглён профиль нагрудной части](../projects/crimson_court/female/previews/rounded.png) с сохранением объёма около 1,75 от исходного. После повторного открытия в Blockbench проверены [четыре вида](../projects/crimson_court/comparison.png) и UV.

Владелец утвердил визуал **Crimson Court R2**. Исправлена совместимость с `Smooth Player Animations 2.1.0` (`initialPose` для всех узлов и вложенных деталей в `CrimsonCourtR2Model.build`), добавлена регрессия `resetPose` в `CrystalLightTest`. Клиентский JAR `projects/crimson_court/r2/build/crimsoncourt-2.0.0.jar` проверен в изолированном стенде Minecraft 1.21.1 / NeoForge 21.1.268 с полным набором из 71 мода: подтверждены посадка всех четырёх слотов, шаг, присед, одиночные слоты и свечение рубина при `sky=0 block=0`. В рабочую игру ничего не установлено.

| Вариант | Четыре вида | Ассеты и проверка |
|---|---|---|
| Ancient Sanguinary | [Лист](../projects/ancient_sanguinary/previews/lineup.png) | [Мастер](../projects/ancient_sanguinary/armor.bbmodel) · [Карточка](../projects/ancient_sanguinary/review.md) |
| Crimson Court Male / Female | [Сравнение](../projects/crimson_court/comparison.png) · [Женский референс](../references/vampire/crimson_court_female.jpg) | [Male](../projects/crimson_court/male/crimson_court_male.bbmodel) · [Female](../projects/crimson_court/female/crimson_court_female.bbmodel) · [Карточка](../projects/crimson_court/review.md) |
| Crimson Court R2 | [Лист](../projects/crimson_court/r2/previews/lineup.png) · [Рубин](../projects/crimson_court/r2/previews/ruby.png) · [Игра день](../projects/crimson_court/r2/previews/ingame/r2-day.png) · [Игра темнота](../projects/crimson_court/r2/previews/ingame/r2-dark.png) | [Мастер](../projects/crimson_court/r2/armor.bbmodel) · [Карточка и тесты](../projects/crimson_court/r2/review.md) |

В обеих версиях Crimson Court обновлены диадема и перчатки. Рубины диадемы и камзола используют одинаковую схему подсветки в Java. [Male](../projects/crimson_court/male/build/crimsoncourt-male.jar) и [Female](../projects/crimson_court/female/build/crimsoncourt-female.jar) — альтернативные клиентские сборки с общим идентификатором мода. В профиле используют одну из них. R2 сохранена отдельно.

В установленном Witchery 0.5.43 для NeoForge 1.21.1 класс `WitcheryItems` задаёт `witchery:top_hat`, `witchery:dress_coat`, `witchery:trousers` и `witchery:oxford_boots` для HEAD, CHEST, LEGS и FEET соответственно. `WitcheryClient` регистрирует `VampireArmorItem.ArmorRender` и слой `witchery:vampplayer#main`. Рендерер создаёт `VampireArmorModel` из запечённого Java-слоя. Текущая текстура — `witchery:textures/models/armor/vampire.png`. Замены PNG недостаточно для новой геометрии.

После выбора подключить **один** класс из `export/` в клиентском коде. Возвращать его `forSlot(slot, original)` из `getHumanoidArmorModel` до локальной фильтрации видимости Witchery. У исходного рендерера ноги явно включаются только для FEET, затем NeoForge копирует видимость исходной модели. В экспорте LEGS и FEET используют разные кубы при одинаковой позе. Перенести оба PNG выбранного комплекта в `assets/witchery/textures/models/armor/` и направить `getArmorTexture` на `TEXTURE` этого класса в пространстве имён `witchery`. Исходные ID, иконки, игровые правила и выбор варианта не изменены.

В установленном ETF включены эмиссия, обработка брони и стандартный суффикс. Проверить подхват маски `_e.png` на этом рендерере, glint, внешний слой скина, Slim, сочетания слотов, поворот головы, бег, присед, взмах и FPS в клиенте. Визуальное утверждение остаётся за владельцем.

## Базовые комплекты

20.12.2026 · Владелец одобрил внешний вид всех шести комплектов. По замечанию к алмазному шлему выровнен [стык кромок маски](../projects/diamond/previews/visor.png). [Общий лист](collection.png) показывает пять комплектов, созданных после железного пилота.

![Кожа, кольчуга, золото, алмаз и незерит](collection.png)

| Комплект | Состояние | Материалы для проверки |
|---|---|---|
| [Железный](../projects/iron/armor.bbmodel) | Утверждён визуально | [Виды](../projects/iron/previews/lineup.png) · [Проверки](../projects/iron/review.md) · [Текстура](../projects/iron/textures/iron.png) |
| [Кожаный](../projects/leather/armor.bbmodel) | Утверждён визуально | [Виды](../projects/leather/previews/lineup.png) · [Проверки](../projects/leather/review.md) · [Текстура](../projects/leather/textures/leather.png) |
| [Кольчужный](../projects/chainmail/armor.bbmodel) | Утверждён визуально | [Виды](../projects/chainmail/previews/lineup.png) · [Проверки](../projects/chainmail/review.md) · [Текстура](../projects/chainmail/textures/chainmail.png) |
| [Золотой](../projects/golden/armor.bbmodel) | Утверждён визуально | [Виды](../projects/golden/previews/lineup.png) · [Проверки](../projects/golden/review.md) · [Текстура](../projects/golden/textures/golden.png) |
| [Алмазный](../projects/diamond/armor.bbmodel) | Утверждён визуально | [Виды](../projects/diamond/previews/lineup.png) · [Проверки](../projects/diamond/review.md) · [Текстура](../projects/diamond/textures/diamond.png) |
| [Незеритовый](../projects/netherite/armor.bbmodel) | Утверждён визуально | [Виды](../projects/netherite/previews/lineup.png) · [Проверки](../projects/netherite/review.md) · [Текстура](../projects/netherite/textures/netherite.png) |

## Смешанные слоты

[Шесть статичных примерок](mixed.png) собраны в Blockbench из ветвей повторно открытых мастеров. Порядок слева направо указан в таблице. Каждый материал один раз встречается в каждом слоте. При такой стойке видимых сквозных зазоров на границах слотов не обнаружено. Возможны перекрытия, особенно в зоне воротника и пояса.

| Вид | head | chest | legs | feet |
|---|---|---|---|---|
| 1 | iron | leather | chainmail | golden |
| 2 | leather | chainmail | golden | diamond |
| 3 | chainmail | golden | diamond | netherite |
| 4 | golden | diamond | netherite | iron |
| 5 | diamond | netherite | iron | leather |
| 6 | netherite | iron | leather | chainmail |

## До интеграции

Мастера Free предназначены для редактирования. Для клиента требуется проверить версию 1.21.x, загрузчик, рендерер и экспорт. Согласовать синхронизацию ног и обуви, пересечения в крайних позах и видимость внешнего слоя скина под бронёй. Тесты на клиенте, FPS, окраска, отделка и зачарования остаются открытыми.
