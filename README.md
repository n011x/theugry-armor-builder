# THEUGRY — Armor Builder

Переосмысление стандартной экипировки Minecraft в единой стилистике THEUGRY. Шесть **утверждённых авторских концептов**, 24 элемента. Это production handoff для Codex/Blockbench MCP, не готовый мод.

## Начать работу
1. Клонировать репозиторий и открыть его в Codex, работающем с уже подключённым Blockbench MCP.
2. Рекомендуемый агент для пилота: Astra 6.3 Persistent.
3. Передать текст из [START_HERE.md](START_HERE.md) или начать с [AGENTS.md](AGENTS.md). Проектный skill доступен в `.agents/skills/theugry-armor-builder/`; его можно вызвать явно, а если рантайм не обнаруживает проектные skills, открыть SKILL.md непосредственно.
4. Выполнить [железный пилот](tasks/001-iron-pilot.md) и предоставить результат для ревью.

[Методология](.agents/skills/theugry-armor-builder/references/methodology.md) · [Skill](.agents/skills/theugry-armor-builder/SKILL.md) · [Спецификация](.agents/skills/theugry-armor-builder/references/armor-spec.md) · [Статус](work/STATUS.md) · [Порядок производства](tasks/ROADMAP.md)

## Утверждённые референсы
| Материал | Оригинал | Статус |
|---|---|---|
| Железо | [iron.webp](references/armor/iron.webp) | Пилот |
| Кожа | [leather.webp](references/armor/leather.webp) | Очередь |
| Кольчуга | [chainmail.webp](references/armor/chainmail.webp) | Очередь |
| Золото | [golden.webp](references/armor/golden.webp) | Очередь |
| Алмаз | [diamond.webp](references/armor/diamond.webp) | Очередь |
| Незерит | [netherite.webp](references/armor/netherite.webp) | Очередь |

![Железная броня — утверждённый арт](references/armor/iron.webp)

Рабочие ассеты сохраняются в projects/<material>/. Исходники артов неизменны. Конкретная версия 1.21.x, загрузчик, рендерер и экспорт проверяются перед интеграцией. Нет лицензии на публичное распространение. Никакие модели ещё не изготовлены.
