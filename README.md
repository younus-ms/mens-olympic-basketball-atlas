# أطلس كرة السلة الأولمبية للرجال — Men's Olympic Basketball Atlas

**أسئلة يجيبها:** هل اتسعت الفجوة بين الفرق؟ وأي المنتخبات تسجل من الخارج أكثر؟
**Questions it answers:** Did the gap between teams widen, and which sides score more from outside?

> **البيانات غير مضمّنة في هذا المستودع** — ترخيص المصدر لا يسمح بإعادة توزيع البيانات. الكود وسكربتات البناء والتحليلات موجودة كاملة، وطريقة تنزيل البيانات من المصدر مشروحة في قسم تحديث البيانات أدناه.
> **The data is not included in this repository** — the source licence does not permit redistribution. The code, build scripts and analyses are complete; how to fetch the data yourself is described in the data-refresh section below.


## العربية

تطبيق تحليل واحد، يعمل بلا إنترنت، لبيانات كرة السلة الأولمبية للرجال من 1952 إلى 2024، مأخوذة من واجهة FIBA العامة عبر حزمة hoopR / SportsDataverse.

**ما بداخل الحزمة**

- `index.html` — التطبيق كاملًا في ملف واحد: البيانات والتحليلات مضمّنة داخله، والرسوم SVG مكتوبة يدويًا، ولا يوجد أي طلب شبكة عند التشغيل. عربي وإنجليزي مع لغة افتراضية محفوظة ودعم كامل للكتابة من اليمين.
- `screenshots/` — صور حقيقية من Chrome لكل شاشة في اللغتين (12 صورة + بطاقتا تحليل).
- `source.zip` — الملفات الخام المنزّلة (321 ملف JSON)، وسكربت التنزيل `fetch.py` بالروابط الدقيقة، وسكربتات البناء، وبيانات التحليل (CSV وJSON)، وسكربتات التحقق.
- `README.md` (هذا الملف)، `LOG.md`، `CODE-GUIDE.md`.

**الشاشات**: نظرة عامة، السلاسل الزمنية، المقارنة، المحاكاة، 109 تحليلات مرقّمة، المصادر والطريقة. كل شاشة وكل رسم وكل جدول وكل عنصر تحكم يحمل شرحًا مبسطًا مطويًا: ماذا يقيس، تشبيه من الحياة، من أين تأتي الأرقام، ولماذا يهم.

**المحاكاة**: أربع محاكاات، كل واحدة تطبع صيغتها بأرقامها، وتوسم كل ناتج كمقيس أو متوقع، وتعطي حسابًا عكسيًا من هدف.

**مشاكل البيانات**: بيانات المباريات تبدأ 1952 (لا 1936)؛ المباريات المنسحبة مسجلة 2-0 و20-0؛ أربع رميات ثلاثية في 1976 قبل وجود القوس؛ 1984 بلا بيانات ثلاثية؛ تغطية الإحصاءات متفاوتة بين العقود؛ مجموع نقاط اللاعبين لا يطابق جدول المباريات دائمًا؛ 1960 تنقصها مباراة؛ قائمة الترتيب النهائي مقطوعة في 1952 و2024. كل مشكلة مشروحة في شاشة «المصادر والطريقة» مع طريقة التعامل معها.

**الحقوق**: المصدر لا ينشر ترخيصًا مفتوحًا. توثيق hoopR يذكر أن شروط بوابة FIBA للمطورين تقصر الاستخدام على «المستخدمين المصرح لهم»، وأن شروط موقع fiba.basketball تمنع نسخ أي جزء من الموقع أو إعادة توزيعه. التطبيق أداة تحليل شخصية تُنسب فيها كل الأرقام إلى FIBA، ولا يعيد توزيع البيانات كمنتج مستقل. راجع الشروط بنفسك قبل أي استخدام خارج هذا السياق.

**التحقق**: 25 رقمًا أعيد حسابها بسكربت مستقل من الملفات الخام وطابقت ما تطبعه الصفحة فعلًا في Chrome بلا واجهة (25/25)، واختبار نقرات لكل شاشة وتحكم وتحليل في اللغتين بلا أي خطأ JavaScript، ولقطات مراجعة بالعين.

---

## English

One offline, self-contained analysis app for the men's Olympic basketball data from 1952 to 2024, taken from FIBA's public API through the hoopR / SportsDataverse wrappers.

**What is in the folder**

- `index.html` — the whole app in one file: data and analyses embedded, charts hand-written as SVG, zero network calls at run time. Arabic and English with a saved default language and full right-to-left support.
- `screenshots/` — real Chrome captures of every screen in both languages (12 screens plus two analysis cards).
- `source.zip` — the raw downloads (321 JSON files), `fetch.py` with the exact URLs, the build scripts, the analysis data (CSV and JSON) and the verification scripts.
- `README.md` (this file), `LOG.md`, `CODE-GUIDE.md`.

**Screens**: overview, series, comparison, simulation, 109 numbered analyses, sources and method. Every screen, chart, table and control carries a collapsed plain explanation: what it measures, an everyday analogy, where the numbers come from, and why it matters.

**Simulations**: four, each printing its formula with real numbers, tagging every output measured or projected, and giving a reverse calculation from a target.

**Data problems**: game data starts in 1952, not 1936; forfeits are recorded 2-0 and 20-0; four three-point attempts at 1976 before the arc existed; 1984 has no three-point data; stat coverage is uneven across decades; player totals do not always match the schedule; 1960 is missing a game; the standings list is truncated in 1952 and 2024. Each is explained on the Sources and method screen with how it was handled.

**Rights**: the source publishes no open licence. The hoopR documentation records that FIBA's GDAP developer terms limit API use to Authorized Users and that the fiba.basketball terms forbid duplicating or redistributing any part of the site. This app is a personal analysis tool that credits FIBA for every figure and does not redistribute the data as a standalone product. Check the terms yourself before any use outside that context.

**Verification**: 25 figures recomputed by an independent script from the raw files and matched against what the page actually prints in headless Chrome (25/25); a self-test clicking every screen, control and analysis in both languages with zero JavaScript errors; screenshots reviewed by eye.

Counts: 19 tournaments, 914 games, 258 team-editions, 3,068 player rows, 109 analyses, 4 simulations, 14 screenshots.

## لينكس / Linux

```bash
bash run.sh
```

البيانات غير مضمّنة هنا، فالسكربت يتأكد من بايثون ويترجم سكربتات البناء ويطبع أمر البناء `python3 build/fetch.py` بعد تنزيل البيانات من المصدر.

```bash
bash run.sh
```

The data is not included, so the script checks python3, compiles the build scripts and prints the build command `python3 build/fetch.py` to run after fetching the data from the source.
