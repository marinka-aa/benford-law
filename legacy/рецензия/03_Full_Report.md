# Полный отчёт аудита: «Why Benford's Law Emerges»

**Дата и режим:** 7 ноября 2026, первичный аудит; предыдущий отчёт и авторские исключения не предоставлены.  
**Язык:** русский (по запросу пользователя).  
**Версия:** авторитетной считается `/Users/liliyadavletova/Downloads/statia.pdf` (11 страниц); исходники, код, библиография и PNG использованы для перекрёстной проверки.  
**Материалы:** `main (3).tex`, `empirical_benford.py`, `references (1).bib`, `first_digit_comparison.png`.  
**Конференция/журнал:** не указаны; venue-specific требования не проверялись.  
**Уровень проверки кода:** static; сетевой запуск и полное воспроизведение не выполнялись.

## Итог

Статья содержит удачную математическую «ось» — связь значащих цифр с равномерным распределением логарифмов по кругу — и корректные локальные вычисления для `2^n`, `n!`, MAD/TV и GBM при стандартных дополнительных предпосылках. Однако в текущем виде это ещё не готовая submission-версия. Главные риски — отсутствие прямого ответа, чем работа нова относительно Berger–Hill и других ближайших обзоров; недоопределённая теорема для произведений; неполный и непинованный observational pipeline; а также видимые draft/placeholders и некомпилируемый из переданного набора source package.

### Сводка по доменам

| Домен | Открытые critical | Открытые noncritical | Ключевой вывод |
|---|---:|---:|---|
| Theory | 0 | 4 | Основные формулы верны; условия product/GBM/zero-case надо записать явно. |
| Algorithms | 0 | 6 | Точные последовательности согласуются; data-query и theorem semantics недоопределены. |
| Practice | 0 | 9 | Наблюдательные строки не доказывают полноту/независимость и не имеют uncertainty. |
| Reproducibility | 0 | 11 | Static review; архив, lockfile, manifest и deterministic build отсутствуют. |
| Literature | 2 | 1 | Новизна не позиционирована; product theorem описан с неверно слабым условием. |
| Narrative | 0 | 6 | Заголовок/abstract шире, чем фактически выполненная работа. |
| Notation | 0 | 4 | Есть локальные неоднозначности `D_1`, `n/N`, GBM и legend. |
| Editorial | 3 | 5 | В PDF остались инструкции автору и будущие обещания availability. |

**Подсчёт:** таблица показывает локальные карточки доменных агентов до слияния; ниже — 8 уникальных критических карточек и 9 уникальных некритических карточек после слияния дубликатов. Красные карточки — проблемы, которые надо устранить до подачи; жёлтые — локальные дефекты или существенные улучшения, не меняющие центральную математику сами по себе.

## Tough Reviewer

1. **«Что именно здесь новое?»** Скептический рецензент сопоставит текст с Berger–Hill (2011, 2015, 2021, 2025) и Diaconis (1977) и не найдёт в самой статье чёткого ответа: новая теорема, новая классификация механизмов, новый результат или только полезный tutorial-синтез. Это подтверждённый риск, а не требование «добавить ещё литературы» (ISSUE-0004).
2. **Product paragraph не является теоремой в заявленном виде.** Без независимости и конкретного Fourier/non-lattice условия переход от произведения к свёртке и затуханию коэффициентов не следует; ссылка Miller–Nigrini не исправляет отсутствующую гипотезу (ISSUE-0005).
3. **«Reproducible empirical study» не воспроизводится из переданного комплекта.** Набор живых API не заморожен, USGS ограничен 20 000 строками без pagination, а raw/cleaned outputs и lockfile отсутствуют (ISSUE-0002, ISSUE-0006, ISSUE-0007).
4. **Сильные эмпирические формулировки опережают дизайн.** “Comparatively close” не сопровождается uncertainty или baseline, а country rows и event catalogue зависимы/отобраны; поэтому численные сравнения остаются описательными (ISSUE-0008).
5. **PDF выглядит как черновик.** `Author name to be inserted before submission`, будущая availability-секция и несобираемый из переданных имён source package подрывают доверие к submission независимо от качества математики (ISSUE-0001, ISSUE-0003).

## Критические проблемы

### ISSUE-0001 — В PDF оставлены инструкции автору и незаполненные submission-поля

**Severity:** critical; **confidence:** confirmed; **local:** ED-F-0001, NAR-F-0006.  
**Где:** PDF p.1, строка автора; PDF p.8, `Acknowledgements`; `main (3).tex:24,300–301`.

**Доказательство и эффект.** В заголовке буквально напечатано `Author name to be inserted before submission`; в acknowledgements — `The author should insert ... before submission`. Это не содержание статьи, а рабочие инструкции. Для blind submission это также явно незавершённый draft; для named submission отсутствуют автор, аффилиация и обязательные декларации.

**Минимальное исправление/критерий закрытия.** Выбрать venue и режим blind/non-blind; убрать инструкции; заполнить либо корректно скрыть author/declaration blocks по правилам venue. Новый PDF не должен содержать `to be inserted`, `before submission`, `TODO` и эквиваленты.

### ISSUE-0002 — Заявленная воспроизводимость не обеспечена доступным архивом

**Severity:** critical; **confidence:** confirmed; **local:** ED-F-0002, REP-F01, REP-F02, REP-F08, ALG-F-0010, EXP-F09.  
**Где:** PDF p.8, `Data and code availability`; `main (3).tex:293–299`; весь комплект Downloads.

**Доказательство и эффект.** Текст обещает, что raw responses, cleaned CSV, retrieval information, checksums, lockfiles и deterministic build «should be archived», но ни archive URL/DOI/version, ни сами outputs не переданы. Скрипт обращается к live API и не фиксирует timestamp, response headers, metadata или checksums. Значения observational rows нельзя проверить по supplied files.

**Минимальное исправление/критерий закрытия.** Депонировать raw JSON/CSV, cleaned tables, summary, figure, exact URLs, retrieval timestamps, SHA-256 manifest, environment lockfile и команду сборки; заменить будущее время на immutable locator или явно описать blind embargo. Из чистой директории должен запускаться deterministic build.

### ISSUE-0003 — Переданный source package не является самодостаточным

**Severity:** critical; **confidence:** confirmed; **local:** ED-F-0006, REP-F05, ALG-F-0013.  
**Где:** имена файлов в Downloads; `main (3).tex:206,303`.

**Доказательство и эффект.** TeX ищет `empirical_outputs/first_digit_comparison.png` и `references.bib`, а переданы top-level `first_digit_comparison.png` и `references (1).bib`; main-файл называется `main (3).tex`. Из этого набора нельзя гарантировать чистую компиляцию без ручного переименования/перестройки, что мешает проверить identity PDF/source и может привести к stale figure/bibliography.

**Минимальное исправление/критерий закрытия.** Один canonical archive с согласованным деревом путей, build script и без suffix `(1)/(3)`; clean-directory build должен дать тот же PDF.

### ISSUE-0004 — Центральный вклад не сформулирован относительно ближайших работ

**Severity:** critical; **confidence:** confirmed; **local:** LIT-F-0001, NAR-F-0001, NAR-F-0002.  
**Где:** title/abstract, Introduction p.1, Conclusion p.8.

**Доказательство и эффект.** Текст заявляет «Why Benford's Law Emerges», «modern data» и unified explanation, но фактически даёт synthesis/tutorial, небольшой illustrative study и future research design. В самой статье нет таблицы или абзаца `known → gap → this paper → evidence → utility`, сопоставляющего вклад с Berger–Hill 2011/2015/2021/2025, Diaconis и современными прикладными работами. Это оставляет рецензенту реконструировать novelty и делает title/abstract шире фактически выполненной работы.

**Минимальное исправление/критерий закрытия.** Либо сузить title/abstract до `survey/synthesis with illustrative audit`, либо явно выделить новый результат (теорема, доказанная классификация, verified benchmark) и дать прямое сравнение с ближайшими источниками. “Modern Data/applications” нужно ограничить показанными доменами или расширить evidence.

### ISSUE-0005 — Теорема о произведениях использована без необходимых условий

**Severity:** critical; **confidence:** confirmed; **local:** TH-F-0001, ALG-F-0004, LIT-F-0003.  
**Где:** PDF p.3, §4.2; `main (3).tex:117–123`; citation Miller–Nigrini [24].

**Доказательство и эффект.** Для `X_n=∏ Z_j` сказано лишь `Z_j>0`, затем заявлено, что convolution multiplies Fourier coefficients и “moment and non-lattice conditions” дают decay. Свёртка требует независимости (или явной joint-law замены), а cited theorem использует независимые continuous factors и конкретное Fourier/product condition. Для зависимых факторов переход не следует.

**Минимальное исправление/критерий закрытия.** Записать точную версию: например, iid `Y_j=log10 Z_j`, `|E exp(2πikY_1)|<1` для каждого `k≠0`, затем показать decay; отдельно оговорить dependent/nonstationary cases. В citation добавить точный theorem/section и не называть vague “moment” достаточным.

### ISSUE-0006 — USGS sample обрезан лимитом 20 000 и не доказан как полный 2023 каталог

**Severity:** critical; **confidence:** confirmed; **local:** EXP-F06, REP-F03, ALG-F0010.  
**Где:** `empirical_benford.py:100–117`; Table 1/Figure 1, PDF pp.4–5.

**Доказательство и эффект.** Query содержит `limit=20000`, но не проверяет metadata total и не делает pagination. Строка `n=20000` поэтому может означать ровно API cap, а не весь 2023 catalogue; `endtime=2023-12-31` также не объясняет boundary semantics. Вывод о magnitude/depth не переносится на полный каталог.

**Минимальное исправление/критерий закрытия.** Использовать `endtime=2024-01-01` с явной семантикой, pagination/offset или выгрузку с контролем `total`, сохранить raw response и entity manifest; в статье указать полный охват и исключения.

### ISSUE-0007 — Фильтры агрегатов не подтверждают заявленный состав наблюдений

**Severity:** critical; **confidence:** supported-to-confirmed; **local:** EXP-F07, ALG-F0001/F0002.  
**Где:** `empirical_benford.py:61–86,118–153`.

**Доказательство и эффект.** В World Bank фильтр проверяет `row["region"]["id"] == "NA"`, хотя стандартные observation rows часто несут region metadata иначе; в OWID используется только `Code.notna()`, что не гарантирует исключение `OWID_*` aggregates. Числа 265/263/252 могут поэтому не соответствовать “actual economies only”.

**Минимальное исправление/критерий закрытия.** Явно фильтровать по официальному entity/type/ISO manifest, перечислить исключённые rows и сохранить cleaned manifest; сверить `n` с API metadata и таблицей.

### ISSUE-0008 — Эмпирические сравнения не имеют uncertainty и не определяют baseline

**Severity:** critical; **confidence:** confirmed; **local:** EXP-F11, NAR-F0003, ALG-F0012.  
**Где:** PDF pp.4–7, Table 1 и §8.3.

**Доказательство и эффект.** Скрипт выдаёт point MAD/TV/χ², но не intervals; country rows зависимы/не являются random sample, а USGS events подвергнуты threshold и cap. Формулировка “population and area are comparatively close” не задаёт baseline, tolerance или uncertainty. Предлагаемые в §8.3 bootstrap/cluster intervals не реализованы в actual study.

**Минимальное исправление/критерий закрытия.** Для каждой строки указать estimand, sampling/dependence unit и uncertainty (cluster/block/bootstrap или явно описательное сравнение); убрать inferential wording до реализации. Сопоставить magnitude/depth с заранее объявленным control, а не с универсальной Benford pass/fail.

## Некритические проблемы

### ISSUE-0009 — GBM и random-variable statements не объявляют области определения

**Severity:** noncritical; **local:** TH-F-0002, TH-F-0004, NOT-F-0002.  
Добавить `X_0>0`, определить `μ, σ, W_t, t`, указать conditional/unconditional law для random `X_0`, и повторить `P(X=0)=0` в random-variable equivalence.

### ISSUE-0010 — Scale-invariance сформулирована неоднозначно

**Severity:** noncritical; **local:** TH-F-0003, ALG-F-0005.  
Уточнить, что invariant object — law of significand/log-mantissa under every `c>0`; не утверждать invariance вероятностного закона на всей `R_+`, где соответствующая мера была бы improper.

### ISSUE-0011 — `first_digit(float)` хрупок на границах степеней десяти

**Severity:** noncritical; **local:** ALG-F-0008, EXP-F10.  
Переход к binary float и `:.15g` может изменить digit для boundary values и обрезать >15 significant digits. Использовать Decimal/string policy и boundary tests; exact integer controls этой проблемы не имеют.

### ISSUE-0012 — Мagnitude — логарифмическая и пороговая величина, не обычный Benford-контроль

**Severity:** noncritical; **local:** ALG-F-0011, EXP-F13.  
Оставить её только как explicitly adversarial/log-scale control; отдельно анализировать physical amplitude/energy и не трактовать высокий TV magnitude как свидетельство не-мультипликативности обычного физического процесса.

### ISSUE-0013 — Неполная статистическая и объектная нотация

**Severity:** noncritical; **local:** NOT-F-0001, NOT-F-0003.  
Развести `D_1` как random digit и `D_1(x)` как function; использовать, например, `j` для sequence index и `N` для sample size; определить `X_1,…,X_N` перед Pearson statistic.

### ISSUE-0014 — Figure 1 перегружена и использует внутренние slug-имена

**Severity:** noncritical; **local:** ED-F-0003, NOT-F-0004, NAR-F-0004.  
Разнести exact/model и observational panels, использовать human-readable labels/year/filter, добавить grayscale-safe encodings и self-contained caption.

### ISSUE-0015 — Таблица 1 и Figure 1 не вызваны в тексте

**Severity:** noncritical; **local:** ED-F-0005.  
Добавить `Table 1 summarizes…` и `Figure 1 compares…` до float; явно связать observation с тем, что именно следует из визуального контраста.

### ISSUE-0016 — Ошибки metadata/авторства в библиографии

**Severity:** noncritical; **local:** LIT-F-0002, ED-F-0004.  
Исправить author lists/year/venue у `trisovic2025`, `cailocal2019`, `gollop2026`; защитить BibTeX capitalization `{Benford}`, `{Black--Scholes}`, `{OpenStreetMap}`, `{COVID-19}`, `{API}`, `{US}` и сверить 40 entries с первичными records.

### ISSUE-0017 — Нет явной механизма-карты и scope boundaries

**Severity:** noncritical; **local:** NAR-F-0005.  
Добавить таблицу `mechanism → assumptions → prediction → failure mode → evidence` и явно отделить exact sequences, stochastic mechanisms, mixture mechanisms и robustness agenda.

## Положительные результаты и пределы проверки

- Theorem 2.1: logarithmic-circle criterion и digit-block intervals корректны; proof converse — краткий sketch, не полный measure-theoretic proof.
- Proposition for irrational rotations и `2^n` корректна при `a>0,b>1`; независимая проверка exact counts дала TV `0.0002419253`.
- Factorial identity/Stirling normalization и cited Diaconis direction согласуются; actual finite value `0.0187657241` воспроизводится локальным вычислением.
- GBM Fourier modulus и MAD/TV/χ² formulas корректны после явного `X_0>0` и подходящих probabilistic conditions.
- Morrison density `1/(x ln 10)` и `∫_1^4 = log10 4` согласуются с описанным continuous game.
- Визуально проверены все 11 PDF pages: clipping/overlap/missing glyphs не обнаружены; Figure 1 и Table 2 читаемы, хотя Figure 1 перегружена.
- Автор не делает прямого вывода «Benford ⇒ honesty» или «nonconformity ⇒ fraud»; это сильная и важная оговорка.

Ограничения аудита: raw API outputs отсутствуют, поэтому observational TV/MAD не подтверждены повторным запуском; venue requirements неизвестны; литература проверена по доступным primary records, но не заявляется exhaustiveness.

## Детальные доменные анализы

### Theory
Инвентаризированы все формулы и два formal results в §§2–5, GBM, product/invariance mechanisms и statistical definitions. Корректны log-circle proof, irrational rotation, factorial identity, GBM Fourier decay и Morrison density. Открыты ISSUE-0005, ISSUE-0009, ISSUE-0010; zero-case зафиксирован отдельно. Дополнительный контроль: не найдено противоречия между Theorem 2.1 и block-digit definition.

### Algorithms
Exact model procedures и distance calculations соответствуют коду; observational retrieval semantics — нет. Проверены inputs, filters, URL construction, float conversion, output paths, empty-input behaviour и source/code mapping. Открыты ISSUE-0005–0008 и ISSUE-0011–0012; алгоритмический report находится в `02_Algorithms.md`.

### Practice
Independent recount of `2^n` и `n!` совпал с Table 1. Figure 1 correctly reflects the supplied PNG, включая extreme magnitude curve. Observational design cannot establish full 2023 population, aggregate exclusion or iid uncertainty; эти вопросы собраны в ISSUE-0006–0008 и ISSUE-0012.

### Reproducibility
Проверка static: no run, no network, no paid computation. Для каждого результата составлена matrix `result → required material → found → gap → attainable level`; отсутствуют raw/clean snapshots, lockfile, build command, test suite, hardware/resource envelope и artifact manifest. Основные следствия собраны в ISSUE-0002–0003, 0006–0007.

### Literature
Проверены все 40 BibTeX entries на уровне metadata/usage; 36 citation commands дали 46 occurrence-source pairs, часть external checks ограничена доступностью primary records. Критически: article itself does not state novelty/utility against nearest syntheses (ISSUE-0004); Miller–Nigrini conditions misdescribed/understated (ISSUE-0005). Bibliographic metadata errors — ISSUE-0016. Absolute priority is not claimed by this audit.

### Narrative
First-read story: a mechanism-sensitive explanatory synthesis of Benford’s law with small illustrative data audit and proposed robustness programme. Story is understandable, but title/abstract promise broader explanation and “modern data” than evidence delivers; figure mixes mechanisms and failure controls. Findings are ISSUE-0004, 0008, 0014, 0017.

### Notation
Glossary covered `D_1`, `S(x)`, `\fract{}`, `\T`, `X_t`, `Y_t`, `v_t`, `\hat p`, `N/n`, MAD/TV/χ², table/figure labels. No `(ours)` label is required because no author method/variant is proposed. Local ambiguities are ISSUE-0009, 0013, 0014.

### Editorial
All pages were visually inspected. No clipping/overlap or broken equation numbering. Venue-specific compliance is unverified. Critical production defects are ISSUE-0001–0003; noncritical presentation defects are ISSUE-0014–0016 plus page-flow widow. No confirmed identity leak was found in PDF metadata or supplied text, but blind-policy selection remains outstanding.

## Рекомендуемый порядок исправлений

1. Выбрать venue и blind/non-blind stage; убрать placeholders и declarations instructions (ISSUE-0001).
2. Сформулировать contribution/novelty against nearest work и сузить title/abstract при необходимости (ISSUE-0004).
3. Переписать product theorem с точными hypotheses; добавить GBM/scale-invariance domains (ISSUE-0005, 0009, 0010).
4. Полностью заморозить empirical artifacts: pagination, entity manifest, raw/clean files, timestamps, hashes, lockfile, deterministic build (ISSUE-0002, 0006, 0007).
5. Добавить uncertainty/dependence protocol и убрать “comparatively close” без baseline (ISSUE-0008).
6. Собрать canonical source archive и провести clean build (ISSUE-0003).
7. Затем исправить figure, notation, bibliography and float callouts (ISSUE-0011–0017).

Предыдущей версии не было; green/resolved карточек нет. Следующая итерация должна сохранить эти ISSUE IDs и проверить closure criteria, а не только текстовый diff.
