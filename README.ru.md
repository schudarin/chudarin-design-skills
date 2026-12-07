<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <img alt="chudarin-design-skills: дизайн-скиллы для ИИ-агентов (Figma, прототипы и код)" src="assets/banner-light.svg" width="100%">
  </picture>
</p>

<p align="center">
  <a href="#claude-code"><img alt="Claude Code plugin" src="https://img.shields.io/badge/Claude_Code-plugin-D97757"></a>
  <a href="#codex"><img alt="Codex skills" src="https://img.shields.io/badge/Codex-skills-111111"></a>
  <a href="#antigravity-и-другие-агенты"><img alt="Antigravity skills" src="https://img.shields.io/badge/Antigravity-skills-3B82F6"></a>
  <a href="#настройка-figma-опционально"><img alt="Figma MCP опционально" src="https://img.shields.io/badge/Figma_MCP-optional-F24E1E?logo=figma&logoColor=white"></a>
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-2EA44F"></a>
</p>

**Дизайн-скиллы для ИИ-агентов. Figma, прототипы и код.** Семь скиллов для экранов, сценариев,
дизайн-систем, презентаций и текстов в твоей дизайн-системе. Работают в Claude Code, Codex,
Antigravity и других агентах.

Сами по себе агенты собирают шаблонные экраны и ломают вещи тихо. В Figma привязка `cornerRadius`
оставляет сводный ключ пустым, отсутствующий в песочнице шрифт роняет запись текста, а `children`
инстанса прячет скрытые слои. В HTML-прототипах и коде продукта сборщик мельком смотрит на свой
скриншот и пропускает состояния, захардкоженные значения или «улучшения», которые сносят фирменные
детали интерфейса. Эти скиллы закрывают такие поломки процессом, отдельным критиком только на чтение
и собранными сбоями Plugin API с реальных проектов.

Коротко на одной странице: [skills.chudarin.com](https://skills.chudarin.com/ru) · [Статья «Агент, открой Figma»](https://chudarin.com/ru/posts/figma-agent-skills) · [English version](README.md)

## Как это работает

На старте ты выбираешь среду и режим, а агент сохраняет правила проекта в
`<project>/.design/design.md` (в незнакомом проекте сам ищет дизайн-систему и готовые экраны и
задаёт не больше двух вопросов).

| Среда | Как устроена работа |
|---|---|
| **Figma** | Собирает из твоих компонентов и переменных через Figma MCP и Plugin API, перечитывает каждую привязку после записи и обходит тихие сбои API. |
| **HTML-прототипы** | Отдельные страницы на `localhost` вне кода продукта (по папке на раунд: `<name>-v2`, `<name>-v3`) с общей панелью ревью без зависимостей (`skills/design-screens/assets/panel/` и сервер без кеша `serve.py`) для версий, размеров экрана, тем и проигрывания сценариев. После утверждения общие изменения уходят в дизайн-систему, а экран переносится в код шаг в шаг, с проверкой по парным скриншотам и вычисленным стилям. |
| **Код продукта** | Работает прямо в репозитории на твоих компонентах и токенах, потом проверяет живую страницу по DOM, вычисленным стилям и скриншотам на всех ширинах и темах. |

**Режимы Draft и Design.** `Draft` пропускает проверки ради быстрых набросков (с пометкой
`draft, not checked`); выбранный вариант переходит в `Design`. В `Design` перед показом запускается
**независимый критик только на чтение** (он не собирал экран и не может ничего менять) и прогоняет
четыре проверки: **Completeness** (бриф и состояния), **Accuracy** (свойства нод в Figma или DOM и
вычисленные стили, зоны нажатия, привязки), **Product style** (записанные signature traits,
сохранённые скриншоты, компоненты дизайн-системы и шаблонные признаки ИИ) и **Composition**
(полноразмерные скриншоты: пустые дыры, выравнивание, согласованность сценария). Утверждённые экраны
правятся по одному элементу без затирания твоих ручных правок.

## Скиллы

```mermaid
flowchart LR
  audit["audit-design-system"] --> build["design-screens<br/>Draft / Design + критик"]
  plan["plan-user-flows"] --> build
  text["writing-texts"] -.-> build
  text -.-> slides["design-slides"]
  build --> figma["Figma<br/>figma-plugin-api-rules<br/>figma-fix-variable-bindings"]
  build --> proto["HTML-прототип<br/>панель ревью → перенос"]
  build --> code["Код продукта"]
```

| Скилл | Среда | Что делает |
|---|---|---|
| `plan-user-flows` | Figma, прототип, код | Раскладывает экраны, состояния, входы/выходы и структуру (страницы Figma или пути панели прототипа) до сборки. |
| `audit-design-system` | Figma, код | Разбирает компоненты, токены, паттерны и долг. Только чтение, пока не попросишь страницы документации в Figma или каталог ревью в коде. |
| `design-screens` | Figma, прототип, код | Ведёт работу над экраном: источник стиля, брифы, режимы Draft/Design, независимый критик и точечные правки. |
| `design-slides` | Figma, pptx, HTML | Сначала сюжет и план слайдов, стиль из шаблона, сверка цифр с источниками и проверка финального экспорта. |
| `figma-plugin-api-rules` | Figma | Собранные сбои Plugin API и обходы; загружается сам перед записью в Figma. |
| `figma-fix-variable-bindings` | Figma | Находит отвязанные и захардкоженные значения в типографике, отступах, скруглениях и цветах; чинит после твоего согласия. |
| `writing-texts` | Любой текст | Живые тексты интерфейса, документация, статьи и слайды на любом языке с раздельными голосами автора и проекта. |

Почти всё это обычный Markdown (`SKILL.md` и тематические справочники) плюс небольшие локальные
скрипты (панель ревью с `serve.py`, дайджест сессии Claude Code, Python-скрипт голосовых профилей).
Без сборки, никуда ничего не отправляется.

## Установка

Выбери своего агента, поставь скиллы один раз и перезапусти его.

### Claude Code

Поставь плагин (нужен [Claude Code](https://docs.claude.com/en/docs/claude-code/setup)):

```bash
claude plugin marketplace add schudarin/chudarin-design-skills
claude plugin install chudarin@chudarin
claude plugin install superpowers@claude-plugins-official   # советую: проясняет задачу до начала сборки
```

Обе команды работают и в чате через `/plugin …`. Перезапусти Claude Code и проверь командой
`claude plugin details chudarin@chudarin` (в чате скиллы называются `chudarin:design-screens` и т.д.).
Обновление и удаление: `claude plugin update chudarin@chudarin`,
`claude plugin uninstall chudarin@chudarin`, `claude plugin list`.

Без системы плагинов ставь через `npx skills add schudarin/chudarin-design-skills -a claude-code -g -y`
или слинкуй `skills/*` в `~/.claude/skills/`.

### Codex

В каждом скилле есть `agents/openai.yaml` (явный вызов `$skill-name`, неявный включён у всех семи).
Установка через [skills.sh](https://skills.sh) (нужен Node.js):

```bash
npx skills add schudarin/chudarin-design-skills -a codex -g -y
```

Убери `-g`, чтобы поставить только в один проект. Обновление: `npx skills check` и
`npx skills update`. Без Node.js подойдёт установка симлинками ниже.

### Antigravity и другие агенты

```bash
git clone https://github.com/schudarin/chudarin-design-skills ~/chudarin-design-skills
mkdir -p ~/.agents/skills
for s in ~/chudarin-design-skills/skills/*; do ln -sfn "$s" ~/.agents/skills/; done
```

Перезапусти агента. Обновление: `cd ~/chudarin-design-skills && git pull` и повтори цикл. Если твой
агент читает скиллы из другой папки, слинкуй туда; без загрузчика скиллов просто передай нужный
`SKILL.md` в контекст.

## Настройка Figma (опционально)

**Пропусти этот раздел, если не работаешь в Figma.** HTML-прототипам, коду продукта, презентациям в
pptx/HTML и `writing-texts` подключение к Figma и платное место не нужны.

- **Claude Code:** поставь плагин Figma (`claude plugin install figma@claude-plugins-official`),
  перезапусти, набери `/mcp`, выбери `figma` и войди.
- **Codex, Antigravity и другие агенты:** подключи официальный
  [Figma MCP server](https://developers.figma.com/docs/figma-mcp-server/) и убедись, что перед
  первым `use_figma` подгружаются инструкции `figma-use` (из плагина Figma или MCP-ресурса
  `skill://figma/figma-use/SKILL.md`).

Figma ограничивает чтения по типу места (запись не считается, пока идёт бета; источник:
[Figma MCP rate limits](https://developers.figma.com/docs/figma-mcp-server/rate-limits-access/),
сентябрь 2026):

| Место | Starter | Professional | Organization | Enterprise |
|---|---|---|---|---|
| View, Collab | 20 чтений/мес | 6 чтений/мес | 6 чтений/мес | 6 чтений/мес |
| Dev, Full | 20 чтений/мес | 200/день, 10/мин | 200/день, 15/мин | 600/день, 20/мин |

View и Collab хватит только посмотреть один раз; для работы нужно место Dev или Full на платном плане.

## Папка проекта и первые задачи

Всегда запускай агента из папки продукта (репозитория или, например, `~/Design/my-product`).
`design-screens` хранит правила в `<project>/.design/design.md` (скриншоты в `.design/shots/`, при
нескольких продуктах в одном репо работает индекс), а `design-slides` в
`<project>/.design/slides/<deck>.md`. Старый путь `<project>/.claude/design.md` (с
`.claude/design-shots/` и `.claude/slides/`) продолжает читаться для совместимости.

Примеры первых запросов:

- **HTML-прототип:** «Собери интерактивный HTML-прототип настроек уведомлений с панелью ревью и шагами сценариев. Перед показом прогони проверки критика.»
- **Код продукта:** «Собери экран настроек профиля в коде продукта на наших компонентах и токенах. Если не хватает состояния или компонента, сначала спроси.»
- **Сценарии:** «Спланируй восстановление пароля с экрана входа. Опиши экраны, ошибки и загрузку как пути в панели прототипа до сборки.»
- **Аудит / привязки:** «Разбери дизайн-систему в этой папке компонентов (или на `https://figma.com/design/…`). Покажи токены, компоненты и долг. Пока ничего не меняй.» / «`https://figma.com/design/…` Проверь типографику, отступы, скругления и цвета; покажи отвалившиеся привязки до правок.»
- **Презентации / тексты:** «Сделай питч-дек в pptx или Figma по этому документу: сначала план слайдов и вопросы по цифрам.» / «Перепиши текст пустого состояния простыми словами в голосе проекта.»

При работе в Figma всегда делай правый клик по фрейму или странице → **Copy link to selection** и
вставляй ссылку в запрос, иначе агент будет угадывать файл.

## Голоса для текстов

`writing-texts` хранит личный голос в `~/.voice/user.md`, а голос продукта в
`<project>/.voice/project.md` (независимо от агента). Личные сообщения используют личный голос, а
интерфейс и документация используют проектный, без переноса личного тона. Агентские инструкции,
машинные промпты, код и обычные ответы не запускают настройку голосов. При первой подходящей задаче
скрипт (Python 3.9+) создаёт недостающие профили как ненастроенные, новые правила записываются
только с согласия, а старые `~/.agents/voice.md` и `<project>/.claude/voice.md` переносятся с
локальными бэкапами, симлинками совместимости и проверкой конфликтов (по каждому проекту отдельно,
без личных хуков).

## Дополнительно и если не работает

`design-screens` сам подхватывает один подходящий сторонний визуальный скилл или скилл критики, если
он есть в сессии (`mobile-app-ui-design`, `frontend-design`, `impeccable`,
`design-motion-principles`, `emil-design-eng`, `dataviz`, `design-critique`), и спокойно работает
без них.

<details>
<summary>Установка сторонних визуальных скиллов (по желанию)</summary>

`dataviz` уже встроен в Claude Code. `frontend-design` ставится как плагин для Claude Code:

```bash
claude plugin install frontend-design@claude-plugins-official
```

Остальные пять ставятся через [skills.sh](https://skills.sh) (нужен Node.js; для Codex замени
`-a claude-code` на `-a codex`, убери `-g` для одного проекта):

```bash
npx skills add pbakaus/impeccable@impeccable -a claude-code -g -y
npx skills add kylezantos/design-motion-principles@design-motion-principles -a claude-code -g -y
npx skills add emilkowalski/skills@emil-design-eng -a claude-code -g -y
npx skills add ceorkm/mobile-app-ui-design@mobile-app-ui-design -a claude-code -g -y
npx skills add anthropics/knowledge-work-plugins@design-critique -a claude-code -g -y
```

Перезапусти агента; проверка и обновление через `npx skills list`, `npx skills check` и
`npx skills update`. Поиск других скиллов: `npx skills find <слово>`.

</details>

<details>
<summary>Если не работает</summary>

| Проблема | Причина и решение |
|---|---|
| Скиллы не появились | Сессия открыта до установки. Перезапусти агента. |
| Агент снова спрашивает про среду или дизайн-систему | Запуск не из папки с `.design/design.md`. Запускай из папки продукта. |
| Figma: нет доступа к Figma | Не авторизован MCP. В Claude Code `/mcp` → `figma`, в других агентах переподключи Figma MCP. |
| Figma: останавливается после пары чтений | Лимит места (6/мес на View/Collab, 20 на Starter). Нужен Dev или Full на платном плане. |
| Figma: чтения падают к вечеру | Дневной лимит (200 на Professional/Organization, 600 на Enterprise). Продолжи завтра. |
| Figma: правки не в том файле или лишние правки | Всегда кидай ссылку на фрейм (и поставь `superpowers` в Claude Code). Откат через **File → Show version history**. |

</details>

## Обратная связь и лицензия

- **Расширение и фидбек:** протокол добавления правил описан в конце
  [`skills/figma-plugin-api-rules/SKILL.md`](skills/figma-plugin-api-rules/SKILL.md) (частные
  заметки по проектам держи в `<project>/.design/design.md`). По багам и отзывам пиши в
  [GitHub Issues](https://github.com/schudarin/chudarin-design-skills/issues) или
  [Telegram](https://t.me/chudarin).
- **Ещё у меня:** [chudarin-context-mod](https://github.com/schudarin/chudarin-context-mod), боковая
  панель для Claude Code с составом контекста и ценой каждого действия (отдельный плагин в том же
  каталоге `chudarin`).
- **Лицензия:** MIT, см. [`LICENSE`](LICENSE).
