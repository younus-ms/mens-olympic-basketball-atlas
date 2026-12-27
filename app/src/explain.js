/* explain.js -- the plain-language explanation behind every screen, chart, table
   and control. Four questions each, in Arabic and English, always collapsed. */
const EXPL = {
  overview_kpi: {
    what: { ar: "ستة أرقام تلخّص حجم الأرشيف: عدد النسخ، المباريات، المنتخبات، صفوف اللاعبين، مباريات مصر، وعدد التحليلات.", en: "Six figures that size up the archive: tournaments, games, national teams, player rows, Egypt's games and the number of analyses." },
    analogy: { ar: "مثل غلاف كتاب: قبل أن تقرأ الفصول تعرف كم صفحة وكم فصلًا.", en: "Like a book's cover: before the chapters, you learn how many pages and chapters there are." },
    source: { ar: "من ملفات JSON الخام المنزّلة من واجهة FIBA، والمجمّعة في data/app_data.json.", en: "From the raw JSON downloaded from the FIBA API and assembled into data/app_data.json." },
    why: { ar: "لأن أي رقم لاحق في التطبيق يجب أن يكون قابلًا للتفسير بحجم العيّنة التي جاء منها.", en: "Because every later figure should be judged against the size of the sample behind it." },
  },
  overview_ppg: {
    what: { ar: "خط يوضح متوسط نقاط الفريق الواحد في المباراة في كل نسخة أولمبية من 1952 إلى 2024.", en: "A line of the average points a team scored per game in each Olympic tournament from 1952 to 2024." },
    analogy: { ar: "مثل قياس متوسط سرعة السيارة في كل رحلة على طريق طويل: الرقم يتغير مع الطريق لا مع السائق وحده.", en: "Like the average speed of a car on each long trip: the number moves with the road, not only the driver." },
    source: { ar: "مجموع نقاط كل المباريات غير المنسحبة في النسخة مقسومًا على ضعف عدد المباريات.", en: "Total points of every non-forfeit game in the edition, divided by twice the number of games." },
    why: { ar: "لأن تغيّر قيمة الرمية الثلاثية وقواعد اللعب يظهر في هذا الخط قبل أن يظهر في أي جدول مراكز.", en: "Because rule changes and the three-point shot show up on this line before they show in any standings table." },
  },
  overview_titles: {
    what: { ar: "عدد الألقاب الأولمبية لكل منتخب داخل الأرشيف.", en: "Olympic titles per nation inside the archive." },
    analogy: { ar: "مثل لوحة كؤوس في خزانة نادٍ: كل كأس يقابلها صف في السجل.", en: "Like a trophy cabinet: each cup corresponds to a line in the record." },
    source: { ar: "الفريق صاحب المركز الأول في قائمة الترتيب النهائي لكل نسخة.", en: "The team with final placing 1 in each edition's standings." },
    why: { ar: "لأن الهيمنة على البطولة تفسّر جزءًا كبيرًا من بقية الأرقام، من الفارق إلى دقة التصويب.", en: "Because dominance explains a large part of the other figures, from margin to shooting accuracy." },
  },
  overview_table: {
    what: { ar: "جدول كل نسخة: عدد الفرق والمباريات، معدل النقاط، متوسط الفارق، البطل، والفرق الأفريقية.", en: "One row per tournament: teams, games, scoring rate, average margin, champion and the African teams present." },
    analogy: { ar: "مثل فهرس الرحلة: كل سطر بابٌ يمكن فتحه في بقية التطبيق.", en: "Like a trip index: each line is a door you can open in the rest of the app." },
    source: { ar: "حقول جدول المباريات وقائمة الفرق لكل نسخة.", en: "The schedule rows and each edition's team list." },
    why: { ar: "لأنه يسمح بمقارنة سريعة بين نسخة وأخرى قبل الانتقال إلى تحليل مرقّم.", en: "It allows a quick comparison between editions before moving to a numbered analysis." },
  },
  series_controls: {
    what: { ar: "اختيار المقياس المرسوم والنطاق (كل الفرق، أفريقيا، مصر، المربع الأول، البقية).", en: "Choose the plotted measure and the scope (all teams, Africa, Egypt, top four, everyone else)." },
    analogy: { ar: "مثل تغيير العدسة في الكاميرا: نفس المشهد بتكبير مختلف.", en: "Like changing a camera lens: same scene, different zoom." },
    source: { ar: "القيم محسوبة من صفوف الفرق في data/team_editions.csv داخل الصفحة نفسها.", en: "Values are computed from the team rows (data/team_editions.csv) inside the page itself." },
    why: { ar: "لأن مقارنة مصر بأفريقيا تختلف عن مقارنتها بالعالم، ويجب أن ترى الفرق بنفسك.", en: "Because comparing Egypt with Africa differs from comparing it with the world, and you should see the difference yourself." },
  },
  series_chart: {
    what: { ar: "خط زمني للمقياس المختار داخل النطاق المختار، نقطة لكل نسخة.", en: "A time line of the chosen measure inside the chosen scope, one point per tournament." },
    analogy: { ar: "مثل رسم حرارة المريض كل صباح: القيمة وحدها لا تقول شيئًا، الاتجاه يقول.", en: "Like charting a patient's temperature every morning: a single reading says little, the trend says a lot." },
    source: { ar: "متوسط بسيط لصفوف الفرق المطابقة للنطاق في كل نسخة، والفراغ يعني أن المصدر لا يسجل هذا المقياس في تلك النسخة.", en: "A simple mean over the team rows matching the scope in each edition; a gap means the source does not record that measure in that edition." },
    why: { ar: "لأن الفراغات نفسها معلومة: غياب المتابعات في 1952 ليس صفر متابعة.", en: "Because the gaps are information: no rebounds recorded in 1952 is not zero rebounds." },
  },
  series_table: {
    what: { ar: "نفس قيم الخط في جدول قابل للقراءة والنسخ.", en: "The same values as the line, in a table you can read and copy." },
    analogy: { ar: "مثل قائمة الأسعار بجانب الإعلان: الصورة تجذب والجدول يثبت.", en: "Like a price list next to an advert: the picture attracts, the table proves." },
    source: { ar: "نفس مصدر الخط تمامًا، بلا تقريب إضافي.", en: "Exactly the same source as the line, with no extra rounding." },
    why: { ar: "لأن الرقم الدقيق مطلوب عند الاقتباس، والخط وحده لا يعطيه.", en: "Because quoting needs the exact figure, and a line alone does not give it." },
  },
  compare_controls: {
    what: { ar: "اختيار طرفي المقارنة: منتخبان عبر كل تاريخهما، أو نسختان.", en: "Pick the two sides: two nations across their whole history, or two tournaments." },
    analogy: { ar: "مثل وضع ميزان بين كفتين واختيار ما تضعه في كل كفة.", en: "Like a balance scale: you choose what goes in each pan." },
    source: { ar: "صفوف الفرق المجمّعة، مع استبعاد المباريات المنسحبة من متوسطات التسجيل.", en: "Pooled team rows, with forfeits excluded from scoring averages." },
    why: { ar: "لأن المقارنة بلا تحديد الطرفين تصبح رأيًا لا حسابًا.", en: "Because a comparison without fixed sides becomes opinion, not arithmetic." },
  },
  compare_chart: {
    what: { ar: "أعمدة مزدوجة تقارن خمسة مقاييس بين الطرفين.", en: "Paired bars comparing five measures between the two sides." },
    analogy: { ar: "مثل مقارنة فاتورتي كهرباء شهرين: الأعمدة تُظهر الفرق فورًا.", en: "Like comparing two months of electricity bills: the bars show the difference at a glance." },
    source: { ar: "كل عمود محسوب من صفوف الفرق، وليس من إجمالي البطولة.", en: "Each bar is computed from team rows, not from tournament totals." },
    why: { ar: "لأن الفرق قد يكون في الدفاع لا في الهجوم، والأعمدة تفصل بينهما.", en: "Because the difference may sit in defence rather than attack, and the bars separate them." },
  },
  sim_controls: {
    what: { ar: "مقابض تُغيّر مدخلات المحاكاة: دقة التصويب، دقة المنافس، تقييم الفريق، والهدف.", en: "Sliders that change the simulation inputs: shooting accuracy, the opponent's accuracy, a team rating and a target." },
    analogy: { ar: "مثل مقود لعبة سباق: تغيّر الاتجاه وترى الأثر فورًا دون أن تلمس السيارة الحقيقية.", en: "Like a racing-game wheel: you turn and see the effect without touching a real car." },
    source: { ar: "القيم الابتدائية مأخوذة من بيانات حقيقية (مصر 1988، والبطولات الحديثة)، والتغيير افتراضي.", en: "Starting values come from real data (Egypt 1988 and recent tournaments); the changes are hypothetical." },
    why: { ar: "لأن السؤال «ماذا لو» يحتاج أرقامًا، لا انطباعًا.", en: "Because a what-if question needs numbers, not an impression." },
  },
  sim_formula: {
    what: { ar: "الصيغة المكتوبة أسفل كل محاكاة، مع الأرقام الحقيقية المستبدلة فيها.", en: "The formula printed under each simulation, with the real numbers substituted." },
    analogy: { ar: "مثل وصفة طبخ مكتوبة بالكميات: يمكن لأي شخص تكرارها.", en: "Like a recipe written with quantities: anyone can repeat it." },
    source: { ar: "الصيغة هي نفسها المستخدمة في كود الصفحة، ولا تُخفي خطوة.", en: "The formula is exactly the one the page uses; no step is hidden." },
    why: { ar: "لأن نتيجة بلا صيغة لا يمكن التحقق منها ولا تصحيحها.", en: "Because a result without a formula cannot be checked or corrected." },
  },
  analyses_controls: {
    what: { ar: "تصفية التحليلات بالباب أو بالبحث في النص العربي والإنجليزي.", en: "Filter the analyses by section or search their Arabic and English text." },
    analogy: { ar: "مثل فهرس كتاب: تقفز إلى الباب الذي يهمك بدل قراءة كل صفحة.", en: "Like a book's index: jump to the chapter you need instead of reading every page." },
    source: { ar: "التحليلات مولّدة من build_analyses.py من نفس البيانات، ومرقّمة 1 إلى 109.", en: "The analyses are generated by build_analyses.py from the same data and numbered 1 to 109." },
    why: { ar: "لأن الوصول السريع إلى الرقم الذي تريده هو الفرق بين أداة وأرشيف.", en: "Because fast access to the figure you need is the difference between a tool and an archive." },
  },
  analyses_card: {
    what: { ar: "كل تحليل يعرض المؤشر والمكان والسنة، ثم الأرقام، ثم الصيغة بالأرقام، ثم الافتراض، ثم الاستنتاج.", en: "Each analysis shows the indicator, place and year, then the figures, the formula with its numbers, the assumption and the conclusion." },
    analogy: { ar: "مثل تقرير طبي: القياس، طريقة القياس، ما افترضه الطبيب، ثم الخلاصة.", en: "Like a medical report: the measurement, how it was taken, what the doctor assumed, then the conclusion." },
    source: { ar: "كل رقم في البطاقة محسوب من ملفات المصدر، والاستنتاج مكتوب من الأرقام نفسها لا من معرفة سابقة.", en: "Every figure in the card is computed from the source files, and the conclusion is written from those figures, not from prior knowledge." },
    why: { ar: "لأن التحليل الذي لا يذكر افتراضه لا يمكن نقده ولا تصديقه.", en: "Because an analysis that hides its assumption can neither be challenged nor trusted." },
  },
  sources_urls: {
    what: { ar: "قائمة الروابط الدقيقة التي نُزّلت منها كل البيانات، مع عدد الملفات.", en: "The exact URLs every byte came from, with the file count." },
    analogy: { ar: "مثل رقم الفاتورة على إيصال: بدونه لا يمكن إثبات أن الشراء حدث.", en: "Like the invoice number on a receipt: without it, the purchase cannot be proved." },
    source: { ar: "من ملف raw/_manifest.tsv الذي يكتبه fetch.py مع بصمة sha256 لكل ملف.", en: "From raw/_manifest.tsv, written by fetch.py with a sha256 for every file." },
    why: { ar: "لأن أي شخص يريد التحقق يمكنه إعادة التنزيل ومقارنة البصمات.", en: "Because anyone who wants to verify can re-download and compare hashes." },
  },
  sources_problems: {
    what: { ar: "كل خطأ أو فجوة أو تعارض وجدناه في المصدر، وكيف تعاملنا معه.", en: "Every error, gap or conflict found in the source, and how it was handled." },
    analogy: { ar: "مثل قائمة العيوب في عقد شقة قبل التوقيع: معرفتها أفضل من اكتشافها لاحقًا.", en: "Like a list of defects before signing a lease: better known than discovered later." },
    source: { ar: "من فحص data/QA.md ومن مراجعة يدوية للمباريات الشاذة.", en: "From data/QA.md and a manual review of the odd games." },
    why: { ar: "لأن التصحيح الصامت يخفي المشكلة، والإفصاح عنها يجعل الأرقام قابلة للاستخدام.", en: "Because silent correction hides the problem, while disclosure makes the numbers usable." },
  },
  sources_method: {
    what: { ar: "طريقة الحساب: كيف يُحسب كل مقياس، وما استُبعد، وما لم يُستبعد.", en: "The method: how each measure is computed, what is excluded and what is not." },
    analogy: { ar: "مثل طريقة عمل مطعم مكتوبة على الحائط: تعرف ما يحدث في المطبخ.", en: "Like a kitchen's method posted on the wall: you know what happens behind the door." },
    source: { ar: "مطابقة للكود في build_data.py و build_analyses.py.", en: "Matched to the code in build_data.py and build_analyses.py." },
    why: { ar: "لأن الأرقام بلا طريقة تُقارن بأرقام أخرى بلا طريقة، والنتيجة ضجيج.", en: "Because numbers without a method get compared with other numbers without a method, and the result is noise." },
  },
  sources_licence: {
    what: { ar: "حالة الحقوق كما ينشرها المصدر نفسه، دون تفسير منّا.", en: "The rights position as the source publishes it, without our interpretation." },
    analogy: { ar: "مثل لافتة «ممنوع الدخول» على باب: قد لا تعجبك لكنها تحدد ما يمكن فعله.", en: "Like a no-entry sign on a door: you may dislike it, but it defines what you may do." },
    source: { ar: "من شروط بوابة FIBA للمطورين ومن شروط موقع fiba.basketball، كما توثّقها حزمة hoopR.", en: "From FIBA's GDAP developer-portal terms and the fiba.basketball site terms, as documented by the hoopR package." },
    why: { ar: "لأن إعادة نشر البيانات دون الإشارة إلى قيودها قد تعرّض مستخدمها لمشكلة قانونية.", en: "Because redistributing the data without its restrictions can create a legal problem for whoever uses it." },
  },
};
