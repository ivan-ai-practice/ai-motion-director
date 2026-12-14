<p align="center">
  <img src="./assets/ru/hero-banner.png" alt="AI Motion Director · 2.5D-моушен и дизайн-системы для ИИ-агентов" width="100%" />
</p>

<h1 align="center">AI Motion Director</h1>

<p align="center">
  Полноценная открытая <strong>HyperFrames-нативная</strong> система AI-моушена для YouTube 16 на 9 и Shorts 9 на 16. Субкомпозиции <code>compositions/*.html</code>, нативный <code>data-motion-blur</code>, движок <code>CustomEase</code> и <code>DrawSVG</code>, процедурная SVG-изометрия, локальные кириллические OFL-шрифты, студийные микро-SFX, 4 готовые дизайн-системы, разбор референс-видео и двухслойный QA (<code>hyperframes check</code> и субагент-критик).
</p>

<p align="center">
  <a href="./README.md">English</a> ·
  <a href="./README.ru.md"><strong>Русский</strong></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Version-v4.0.0-FF4D15?style=flat-square&labelColor=141414" alt="Версия v4.0.0" />
  <a href="https://github.com/ivan-ai-practice/ai-motion-director/actions/workflows/ci.yml"><img src="https://github.com/ivan-ai-practice/ai-motion-director/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <img src="https://img.shields.io/badge/License-MIT-FF4D15?style=flat-square&labelColor=141414" alt="Лицензия MIT" />
</p>

---

## Почему я развиваю этот проект

До запуска своего YouTube-канала я несколько лет профессионально работал на видеостудии. **AI Motion Director** вырос из моих реальных рабочих задач, а не из учебных шаблонов.

Всё начиналось со скриптов для автоматизации готовых титров, затем выросло в полноценное моушен-сопровождение, на котором собираются мои выпуски, а сейчас проект развивается в открытую студийную систему полного цикла (подробный план в [ROADMAP.md](./ROADMAP.md)). Внутри сходятся настройка камеры, суфлёр, вещательная обработка звука, цветокоррекция и работа с DaVinci Resolve, а сверху ложится HyperFrames-моушен.

Я постоянно поддерживаю и проверяю этот репозиторий на живых съёмках и реальном монтаже, чтобы любой автор, монтажёр и ИИ-агент (**OpenAI Codex**, Antigravity, Claude Code, Cursor) мог собирать ролики студийного уровня локально и воспроизводимо.

---

## Живой пример прямо из HyperFrames-нативного 3-актного стартера

Этот GIF (20 fps) собран напрямую из реального `hyperframes render` шаблона `templates/shorts-9x16/` с темой `signal-orange`, нативным `data-motion-blur="on"`, тремя субкомпозициями `compositions/*.html`, кривыми `CustomEase`, одометром, `DrawSVG`, `clip-path` графиками, 24 fps зерном и нативной дорожкой `<audio>` SFX. Официальный `hyperframes check` проходит с `0` ошибок сразу из коробки.

<p align="center">
  <img src="./assets/demo-shorts.gif" alt="Живой пример HyperFrames-нативного шаблона Shorts из templates/shorts-9x16" width="320" />
  <br />
  <sub><em>Сдвиг влево сделан специально под правую колонку кнопок YouTube Shorts и Reels (справа оставлено 192px, снизу 440px под интерфейс площадки).</em></sub>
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

## Полный студийный стек продакшна (`v4.0` · `modules/`)

В версии `v4.0` проект вырос из чистой моушен-графики в полноценный открытый конвейер видеопроизводства, по которому снимаются, сводятся, красятся и анимируются реальные YouTube-выпуски.

| Модуль | Что умеет | Вход |
| --- | --- | --- |
| **USB Camera Bridge и LUT** | Веб-монитор и USB-управление камерой (Sony ZV-E10 / `pysonycam`), операторская калибровка по приборам (`55–70 IRE`, `Skin Hue 20–30°`, `WB G/M`) и параметрический генератор 33×33×33 `.cube` LUT | [`modules/camera-bridge/`](./modules/camera-bridge/README.md) |
| **Многокамерный суфлёр** | Генератор автономного HTML-суфлёра из любого `.md`/`.txt` сценария с метками `[CAM A]`/`[CAM B]`, зеркальным режимом под стекло (`M`) и живым редактированием на площадке (`E`) | [`modules/teleprompter/`](./modules/teleprompter/README.md) |
| **Вещательный звук и индекс медиа** | Честный 2-pass мастеринг голоса в `-14 LUFS` / `-1.0 dBTP` (`highpass 85 Hz` и мягкий breath expander), 3-точечный FFT-синхрон камеры с микрофоном, компактные контакт-листы `_index/` и SFX-миксер | [`modules/audio-editing/`](./modules/audio-editing/README.md) |
| **DaVinci Resolve и нейро-ротоскоп** | Физическая проверка липсинка прямо на активном таймлайне Resolve (`resolve_verify_sync.py`, допуск `< 0.5` кадра), справочник API/цветокора и нативный Apple Vision ротоскоп на Swift | [`modules/davinci-resolve/`](./modules/davinci-resolve/README.md) |
| **Движок моушена HyperFrames** | Субкомпозиции `compositions/*.html`, нативный `data-motion-blur`, ядро `CustomEase` и `DrawSVG`, 30-градусная SVG-изометрия, 4 темы и двухслойный QA | [`SKILL.md`](./SKILL.md) |

---

## Встроенный HyperFrames-нативный арсенал (`core/` и `assets/`)

- **Официальная архитектура HyperFrames (`references/hyperframes-contract.md`).** Тонкий корневой `index.html`, модульные субкомпозиции `<template>` (`compositions/*.html`), явный `data-fps="30"`, переменные `data-composition-variables` для живого ребрендинга в HyperFrames Studio, нативный `data-motion-blur="on"` и нативные `<audio>` SFX-треки со сдвигом `+1 кадр` после визуального удара.
- **Ядро крафта (`core/`).** `motion-kit.js` (кривые `CustomEase` `hfSnap`, `hfHit`, `hfWhip`, `hfSpring`, `hfCam`, seek-безопасные `odometer` и `countUp`, `drawAccent`, `impactRecoil`, `sheen`, детерминированное 24 fps зерно `initGrain`), `cinema-optics.css` (оптическая 1px-фаска софтбокса, дымчатое стекло, 3-слойные тени, `.fx-homogenize`, `.fx-focal-blur`) и `iso-primitives.js` (процедурная 30-градусная SVG-изометрия и дуги Безье).
- **Готовые локальные ассеты (`assets/`).** Бесплатные кириллические и латинские OFL-шрифты `.woff2` (`Manrope`, `Unbounded`) без внешних CDN и 5 сухих студийных микро-SFX (`whoosh`, `pop`, `click`, `tick`, `paper`).

---

## Семислойная проверка HyperFrames Check и независимый критик

<p align="center">
  <img src="./assets/ru/safe-zones.png" alt="Схема безопасных зон Shorts и автоматического QA-гейта" width="100%" />
</p>

Каждый проект сразу включает файл проверок `index.motion.json`, команду `npm run check` и обёртку `npm run qa`, которые гоняют официальный 7-слойный `hyperframes check --snapshots --at-transitions` до рендера видео.

- `0` ошибок контракта `lint` и `runtime` (`fromTo`, `immediateRender`, субкомпозиции, локальные ассеты)
- `0` наложений текста, коллизий вёрстки и вылетов за границы кадра
- `0` сбоев `index.motion.json` (`appearsBy`, `staysInFrame`, `keepsMoving` без мёртвых пауз)
- Проверка контраста WCAG AA (`>= 3` к `1` для крупного текста) и достаточной длительности показа финальной строки (`>= 2.0` сек)
- Проверка нативного аудио-микса и выгрузка контрольных PNG-кадров переходов в `qa_frames/` для оценки независимым субагентом `motion-critic`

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

# Установка полного студийного стека для Codex CLI, Antigravity, Claude Code и Cursor
./install.sh --target all --modules all

# Или установка только HyperFrames-моушена, либо выборочных модулей
./install.sh --target codex --modules motion
./install.sh --target all --modules teleprompter,camera,audio,resolve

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

### 5. Запуск студийных модулей (`v4.0`)

```bash
# Собрать интерактивный HTML-суфлёр из сценария Markdown
python3 modules/teleprompter/build_teleprompter.py \
  modules/teleprompter/examples/sample-script.md --out /tmp/teleprompter.html --open

# Запустить USB-мост камеры и сгенерировать параметрические 33x33x33 .cube LUT
./modules/camera-bridge/start.sh
python3 modules/camera-bridge/generate_luts.py

# Точно измерить сдвиг камеры относительно микрофона и отмастерить голос в -14 LUFS
python3 modules/audio-editing/sync_offset.py --camera cam.mp4 --mic mic.wav
python3 modules/audio-editing/master_voice.py raw_voice.wav --out Master_14LUFS.wav

# Физически проверить липсинк (< 0.5 кадра) на открытом таймлайне DaVinci Resolve
python3 modules/davinci-resolve/resolve_verify_sync.py
```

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
├── AGENTS.md                        # Инструкции и проверки репозитория для Codex и агентов
├── CHANGELOG.md                     # История версий (v2.0 -> v3.0+)
├── ROADMAP.md                       # Публичная дорожная карта развития студийного стека
├── install.sh                       # Установщик для Codex CLI, Antigravity, Claude Code и Cursor
├── .github/workflows/ci.yml         # Автопроверка Bash, JS, JSON, Python и установщика в CI
├── modules/                         # Полный студийный стек продакшна (v4.0)
│   ├── camera-bridge/               # USB-мост камеры Sony ZV-E10, API и генератор .cube LUT
│   ├── teleprompter/                # Интерактивный многокамерный HTML-суфлёр и зеркальный режим
│   ├── audio-editing/               # 2-pass мастеринг -14 LUFS, 3-точечный синхрон, media_index и SFX
│   └── davinci-resolve/             # Физическая проверка липсинка в Resolve, цветокор и Apple Vision ротоскоп
├── core/
│   ├── motion-kit.js                # Кривые CustomEase, odometer, countUp, DrawSVG, 24fps зерно
│   ├── cinema-optics.css            # Оптическая 1px-фаска, дымчатое стекло, 3-слойные тени
│   └── iso-primitives.js            # Процедурная 30-градусная SVG-изометрия и дуги Безье
├── assets/
│   ├── demo-shorts.gif              # Живой 20fps 3-актный рендер из templates/shorts-9x16
│   ├── fonts/                       # Локальные OFL-шрифты Manrope и Unbounded (.woff2)
│   ├── sfx/                         # 5 сухих студийных микро-SFX WAV (whoosh, pop, click, tick, paper)
│   ├── en/                          # Английские баннеры, витрина 4 тем и схемы
│   └── ru/                          # Русские баннеры, витрина 4 тем и схемы
├── references/
│   ├── hyperframes-contract.md      # Официальный контракт HyperFrames v3, блюра и check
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
│   ├── shorts-9x16/                 # 3-актный шаблон Shorts 1080x1920 с compositions/ и index.motion.json
│   └── youtube-16x9/                # 3-актный шаблон YouTube 1920x1080 с compositions/ и index.motion.json
└── scripts/
    ├── new-project.sh               # Создаёт изолированную папку с шаблоном, темой, core/ и assets/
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
