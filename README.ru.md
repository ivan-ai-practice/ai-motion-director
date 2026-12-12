<p align="center">
  <img src="./assets/ru/hero-banner.png" alt="AI Motion Director · 2.5D-моушен и дизайн-системы для ИИ-агентов" width="100%" />
</p>

<h1 align="center">AI Motion Director</h1>

<p align="center">
  Полноценная открытая система AI-моушена для ИИ-агентов. Энергичный 2.5D-моушен поверх живого видео (вертикальный Shorts и горизонтальный YouTube) на HTML, GSAP и HyperFrames, 4 готовые дизайн-системы из коробки, генератор тем с Pinterest, разбор любых референс-видео (включая связку с rea-video), 12 принципов моушена и независимый субагент-критик.
</p>

<p align="center">
  <a href="./README.md">English</a> ·
  <a href="./README.ru.md"><strong>Русский</strong></a>
</p>

---

## Живой пример прямо из 3-актного стартового шаблона

Этот GIF (18 fps) отрендерен напрямую из файла `templates/shorts-9x16/index.html` с темой `signal-orange` на базе **12 принципов моушен-графики** (живая камера `#cam` с наездами, оранжевая шторка смены миров, нахлёст 2.5D-слоёв, счётчик и кульминация графиков). Шаблон работает сразу локально даже без `input.mp4`.

<p align="center">
  <img src="./assets/demo-shorts.gif" alt="Живой пример 2.5D-шаблона Shorts из templates/shorts-9x16/index.html" width="320" />
</p>

---

## 4 готовые дизайн-системы из коробки

Переключай весь визуальный язык ролика одним флагом `--theme`. Темы полностью изолированы и никогда не смешиваются.

<p align="center">
  <img src="./assets/ru/themes-showcase.png" alt="Четыре дизайн-системы из коробки signal-orange, obsidian-craft, olive-isometry, cobalt-archive" width="100%" />
</p>

| Тема | Стиль и под какие ролики подходит |
| --- | --- |
| **`signal-orange`** | Швейцарский редакционный стиль (`#141414`, тёплая бумага `#F4F3EF`, сигнальный оранжевый `#FF4D15`, LED-матрицы и бары) |
| **`obsidian-craft`** | Продуктовый крафт уровня Apple и Linear (4 цветовых мира, матовое стекло, 5 фирменных переходов) |
| **`olive-isometry`** | Тёплый оливковый графит `#1B1A15`, кремовая бумага `#E8E4D4`, матовый оранжевый и жирная обводка `3.5px` для спокойных разборов |
| **`cobalt-archive`** | Глубокий кобальт `#04289C` и архивная бумага `#F3F5FA` для технических эссе и разборов бенчмарков |

---

## Четыре режима полной системы

<p align="center">
  <img src="./assets/ru/workflow.png" alt="Схема работы от референсов до готового 2.5D-моушена в MP4" width="100%" />
</p>

1. **Режим 1 · Своя дизайн-система с Pinterest (`references/design-system-generator.md`).** Сохраняешь локально от 3 до 8 картинок, а агент собирает изолированную тему (`DESIGN_SYSTEM.md` и `theme.css`).
2. **Режим 2 · Разбор и копирование стиля чужого видео (`references/video-deconstructor.md`).** Скрипт `./scripts/deconstruct_ref.sh ref.mp4` (чистый `ffmpeg`, плюс опциональная связка с `rea-video`) достаёт сториборд, ключевые кадры склеек и аудиоволну. Агент разбирает переходы, камеру и темп и переносит этот визуальный язык в твой шаблон.
3. **Режим 3 · Свобода арт-дирекшена и 12 принципов моушена (`references/12-principles.md`).** Вместо тюрьмы из запретов у агента есть 3 жёстких технических барьера и полная свобода делать смелые наезды `#cam`, замах, нахлёст слоёв, шторки и живые графики.
4. **Режим 4 · Двухслойный QA (`npm run qa` и независимый критик `motion-critic`).** Сначала механическая проверка в Chromium, затем свежий независимый субагент-критик (`references/critic-agent.md`) проверяет кадры по 5 линзам и выдаёт JSON-вердикт `pass/fail` до рендера MP4.

---

## Автоматическая проверка 4 правил и независимый критик

<p align="center">
  <img src="./assets/ru/safe-zones.png" alt="Схема безопасных зон Shorts и автоматического QA-гейта" width="100%" />
</p>

Команда `npm run qa` запускает headless Chromium, проходит по ключевым точкам таймлайна и проверяет проект до рендера видео.

- `0` ошибок консоли, битых локальных файлов и внешних CDN-запросов
- `0` вылетов текста за границы `.safe-stage` (учтены мёртвые зоны Shorts сверху `220px`, снизу `420px`, справа `160px`, слева `64px`)
- `0` читаемых подписей мельче `36px`
- `0` эффектов `filter: blur(...)` внутри `preserve-3d`
- Выгрузка контрольных PNG-кадров в `qa_frames/` для оценки независимым субагентом `motion-critic`

---

## Что нужно установить заранее

- **Node.js 20+** и `npm`
- **Google Chrome**, **Edge** или **Chromium** на компьютере (нужны для `npm run qa` и HyperFrames)
- **ffmpeg** и **ffprobe** в `PATH` (для разбора референс-видео, замера длительности и рендера MP4 со звуком)
- **На Windows** запускай `.sh`-скрипты через Git Bash или WSL, либо просто скопируй папку навыка вручную

*Примечание по языку.* Инструкции внутри `SKILL.md` и `references/` написаны на английском для лучшей совместимости с международным GitHub и всеми моделями, при этом любой агент спокойно принимает запросы на русском языке.

---

## Быстрый старт

### 1. Скачай и установи навык

На macOS, Linux или в Git Bash на Windows.

```bash
git clone https://github.com/ivan-ai-practice/ai-motion-director.git
cd ai-motion-director

# Установка сразу для Antigravity, Claude Code, Codex CLI и Cursor
./install.sh --target all

# Или установка в конкретный проект (для Cursor дополнительно создаётся .cursor/rules/ai-motion-director.mdc)
./install.sh --target cursor --project /path/to/repo
```

На Windows без Bash скопируй папку репозитория в `%USERPROFILE%\.agents\skills\ai-motion-director` (или в аналогичную папку навыков `.claude\skills\`, `.codex\skills\`, `.cursor\skills\`).

### 2. Разверни проект с любой из 4 тем

```bash
# Вертикальный Shorts / Reels (1080x1920)
./scripts/new-project.sh ../my-short --format shorts --theme signal-orange
# Другие встроенные темы: obsidian-craft, olive-isometry, cobalt-archive

# Или горизонтальный YouTube (1920x1080)
./scripts/new-project.sh ../my-clip --format youtube --theme obsidian-craft

cd ../my-short
npm install
npm run qa       # Проверка встроенной 3-актной 2.5D-демосцены (должно вернуть PASS)
npm run preview  # Живое превью в браузере
```

### 3. Скопируй стиль моушена с любого референс-видео (Режим 2)

```bash
./scripts/deconstruct_ref.sh path/to/ref.mp4 ./deconstruct-out
```

Дальше напиши агенту.

> Используй `ai-motion-director` в режиме разбора видео (`references/video-deconstructor.md`). Изучи `./deconstruct-out/storyboard.jpg` и `./deconstruct-out/cuts/`, разбери цвета, переходы и темп камеры и собери переиспользуемую тему в папке `./my-cloned-theme/`.

### 4. Смонтируй свой ролик (`input.mp4`) и проверь критиком

Положи исходник в `../my-short/input.mp4`, открой папку в агенте и отправь запрос.

> Используй `ai-motion-director` (Режим 3 и Режим 4). Изучи `input.mp4`, опирайся на `12_PRINCIPLES.md` и `theme/DESIGN_SYSTEM.md`, собери от 4 до 7 динамичных 2.5D-акцентов строго под речь, добейся PASS в `npm run qa`, прогони `qa_frames/` через независимого субагента `motion-critic` (`references/critic-agent.md`) и отрендери MP4 через `npm run render`.

---

## Совместимость с агентами

| Агент | Куда ставит `install.sh` | Нативное видео | Автопроверка `npm run qa` | Субагент-критик |
| --- | --- | --- | --- | --- |
| **Antigravity** | `~/.agents/skills/ai-motion-director` | Да | Да | Да (`flash`) |
| **Codex CLI** | `~/.codex/skills/ai-motion-director` | Да | Да | Да |
| **Claude Code** | `~/.claude/skills/ai-motion-director` | По кадрам | Да | Да |
| **Cursor** | `~/.cursor/skills/` и `.cursor/rules/*.mdc` | По кадрам | Да | Второе окно |

---

## Структура репозитория

```text
ai-motion-director/
├── SKILL.md                         # Главный навык (свобода арт-дирекшена и 4 режима)
├── install.sh                       # Установщик для Antigravity, Claude Code, Codex CLI и Cursor
├── assets/
│   ├── demo-shorts.gif              # Живой 18fps 3-актный рендер из templates/shorts-9x16/index.html
│   ├── en/                          # Английские баннеры, витрина 4 тем и схемы
│   └── ru/                          # Русские баннеры, витрина 4 тем и схемы
├── references/
│   ├── 12-principles.md             # 12 принципов моушен-графики и живая камера #cam
│   ├── best-practices.md            # 12 правил 2.5D-моушена и Chromium
│   ├── critic-agent.md              # Промпт и JSON-контракт независимого критика motion-critic
│   ├── design-system-generator.md   # Режим 1 · создание CSS-темы с Pinterest
│   └── video-deconstructor.md       # Режим 2 · разбор референс-видео и клонирование стиля
├── themes/
│   ├── signal-orange/               # Швейцарский редакционный стиль и 4 стильфрейма
│   ├── obsidian-craft/              # Продуктовый крафт 4 миров и матовое стекло
│   ├── olive-isometry/              # Тёплая матовая изометрия с жирной обводкой
│   └── cobalt-archive/              # Глубокий кобальт и архивная бумага
├── templates/
│   ├── shorts-9x16/                 # 3-актный шаблон Shorts 1080x1920 с подключённой theme/theme.css
│   └── youtube-16x9/                # Шаблон YouTube 1920x1080 с подключённой theme/theme.css
└── scripts/
    ├── new-project.sh               # Создаёт изолированную папку с шаблоном, темой и qa_frames.mjs
    ├── deconstruct_ref.sh           # Вытаскивает сториборд, кадры склеек и аудиоволну из ref.mp4
    └── qa_frames.mjs                # Автопроверка в Chromium (safe-зоны, >=36px, blur в 3D, CDN)
```

---

## Автор и площадки проекта

Открытые инструменты и материалы канала **Иван · ИИ на практике**.

- [YouTube · канал ИИ на практике](https://www.youtube.com/@ivan_ai_practice)
- [Telegram · канал @ivan_ai_practice](https://t.me/ivan_ai_practice)
- [Бот с разборами и закрытой группой](https://t.me/ivan_ai_practice_bot)
- [Сайт ivanaipractice.ru](https://ivanaipractice.ru/)
