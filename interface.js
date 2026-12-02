(() => {
  const root = document.documentElement;
  const byId = id => document.getElementById(id);
  const picker = byId("language"), theme = byId("theme"), result = byId("result");
  const labels = [...document.querySelectorAll("[data-i]")];
  const messages = {
    en: {
      ...Object.fromEntries(labels.map(el => [el.dataset.i, el.textContent])),
      language:"Language", light:"Light mode", dark:"Dark mode", number:"No. %n",
      votes:"%m of %a available feeds carried similar headlines.",
      single:"Only one feed supplied eligible stories.",
      none:"No cross-feed match. The newest first-ranked headline won.",
      at:"Selected at %t.", absent:"No eligible items from %s."
    },
    es: {
      language:"Idioma", light:"Modo claro", dark:"Modo oscuro", number:"N.º %n",
      skip:"Ir al titular", world:"Edición mundial", rss:"Suscribirse por RSS",
      why:"¿Por qué este titular?", archive:"Ediciones anteriores", first:"Esta es la primera edición.",
      votes:"%m de las %a fuentes disponibles publicaron titulares similares.",
      single:"Solo una fuente aportó noticias que cumplían los requisitos.",
      none:"No hubo coincidencias. Ganó el titular más reciente entre los que ocupaban el primer puesto.",
      at:"Hora de selección: %t.", absent:"Sin noticias que cumplieran los requisitos en %s.",
      pool:"De los canales de noticias internacionales de BBC News, The Guardian y The New York Times tomamos las primeras 12 noticias válidas de las últimas 24 horas. Los números indican su posición en cada lista.",
      rule:"Cada titular recibe un voto de su propia fuente y uno de cada otra fuente con un titular similar. Solo cuenta la primera coincidencia de cada lista. Gana el que más votos recibe. En caso de empate, se prefiere la menor suma de posiciones, luego la mejor posición individual y, por último, la noticia más reciente.",
      limit:"El orden puede ser cronológico. La comparación de palabras puede pasar por alto noticias relacionadas o confundir sucesos distintos. El titular se mantiene durante toda la edición."
    },
    fr: {
      language:"Langue", light:"Mode clair", dark:"Mode sombre", number:"Nº %n",
      skip:"Aller au titre", world:"Édition mondiale", rss:"S’abonner par RSS",
      why:"Pourquoi ce titre ?", archive:"Éditions précédentes", first:"C’est la première édition.",
      votes:"%m des %a flux disponibles contenaient des titres similaires.",
      single:"Un seul flux proposait des articles admissibles.",
      none:"Aucune correspondance entre les flux. Le plus récent des titres en tête de liste a été retenu.",
      at:"Sélection à %t.", absent:"Aucun article admissible dans les flux de %s.",
      pool:"Dans chaque flux d’actualité internationale de BBC News, du Guardian et du New York Times, nous retenons les 12 premiers articles admissibles parus en 24 heures. Les numéros indiquent leur rang dans chaque liste.",
      rule:"Chaque titre reçoit la voix de son propre flux et celle de chaque autre flux présentant un titre similaire. Seule la première correspondance de chaque liste compte. Le titre qui réunit le plus de voix l’emporte. En cas d’égalité, on privilégie la plus petite somme des rangs, puis le meilleur rang individuel, puis l’article le plus récent.",
      limit:"L’ordre peut être chronologique. La comparaison des mots peut manquer un lien ou confondre deux événements. Le titre reste inchangé pour toute l’édition."
    },
    ar: {
      language:"اللغة", light:"الوضع الفاتح", dark:"الوضع الداكن", number:"العدد %n",
      skip:"انتقل إلى العنوان", world:"الطبعة العالمية", rss:"الاشتراك عبر RSS",
      why:"لماذا اختير هذا العنوان؟", archive:"الأعداد السابقة", first:"هذا هو العدد الأول.",
      votes:"عدد المصادر التي نشرت عناوين متشابهة: %m من أصل %a.",
      single:"قدّم مصدر واحد فقط أخبارًا تستوفي الشروط.",
      none:"لم تتشابه العناوين بين المصادر. اختير أحدث خبر من بين الأخبار التي تصدّرت القوائم.",
      at:"وقت الاختيار: %t.", absent:"لم تتوفر أخبار مستوفية للشروط من %s.",
      pool:"نأخذ أول ١٢ خبرًا يستوفي الشروط من كل قائمة للأخبار العالمية لدى بي بي سي نيوز والغارديان ونيويورك تايمز، على أن يكون قد نُشر خلال الساعات الأربع والعشرين الماضية. تشير الأرقام إلى ترتيب الأخبار المؤهلة في كل قائمة.",
      rule:"يحصل كل عنوان على صوت من مصدره وصوت من كل مصدر آخر نشر عنوانًا مشابهًا. نحتسب أول عنوان مشابه في كل قائمة. يفوز العنوان الحاصل على أكبر عدد من الأصوات. عند التعادل نختار أصغر مجموع لأرقام المراتب، ثم أفضل مرتبة فردية، ثم أحدث خبر.",
      limit:"قد يعكس الترتيب وقت النشر. قد تفوت المقارنة بين الكلمات صلةً بين خبرين أو تخلط بين حدثين مختلفين. يبقى العنوان ثابتًا طوال العدد."
    },
    "zh-Hans": {
      language:"语言", light:"浅色模式", dark:"深色模式", number:"第 %n 期",
      skip:"跳至头条", world:"国际版", rss:"订阅 RSS",
      why:"为什么选这条新闻？", archive:"往期头条", first:"这是第一期。",
      votes:"在 %a 个可用的新闻源中，有 %m 个发布了措辞相似的标题。",
      single:"只有一个新闻源提供了符合条件的报道。",
      none:"不同新闻源之间没有匹配的标题，因此从各新闻源排名第一的报道中选取最新的一条。",
      at:"选定时间为 %t。", absent:"以下新闻源没有符合条件的报道：%s。",
      pool:"我们从 BBC 新闻、《卫报》和《纽约时报》的国际新闻订阅源中，分别取过去 24 小时内发布且符合条件的前 12 条报道。上方数字表示报道在各自列表中的排名。",
      rule:"每个标题从自身来源获得一票。其他来源如有措辞相似的标题，各计一票，只取排名最靠前的匹配项。票数最多的标题胜出。票数相同时，依次优先选择排名数字之和最小、标题自身排名最靠前、发布时间最新的报道。",
      limit:"列表可能按发布时间排序。词语匹配可能遗漏相关报道，也可能混淆不同事件。每期头条选定后保持不变。"
    },
    ru: {
      language:"Язык", light:"Светлая тема", dark:"Тёмная тема", number:"№ %n",
      skip:"Перейти к заголовку", world:"Мировые новости", rss:"Подписаться по RSS",
      why:"Почему выбран этот заголовок?", archive:"Прошлые выпуски", first:"Это первый выпуск.",
      votes:"Число лент с похожими заголовками — %m из %a доступных.",
      single:"Подходящие новости нашлись только в одной ленте.",
      none:"Совпадений между лентами нет. Из новостей на первых местах выбрана самая свежая.",
      at:"Время выбора — %t.", absent:"Нет подходящих новостей в лентах %s.",
      pool:"Из каждой ленты мировых новостей BBC News, The Guardian и The New York Times мы берём первые 12 подходящих публикаций за последние 24 часа. Числа выше показывают их места в этих списках.",
      rule:"Каждый заголовок получает голос своей ленты и по одному голосу от других лент с похожими заголовками. В каждой учитывается первое совпадение. Побеждает заголовок с наибольшим числом голосов. При равенстве предпочтение отдаётся меньшей сумме мест, затем лучшему месту самого заголовка, затем более свежей публикации.",
      limit:"Порядок в ленте может зависеть от времени публикации. Сравнение слов может пропустить связь между новостями или объединить разные события. Заголовок выпуска остаётся неизменным."
    }
  };

  function save(key,value) {
    try { localStorage.setItem("headline."+key,value); } catch {}
  }
  function updateTheme() {
    const light = root.classList.contains("light");
    theme.textContent = messages[picker.value][light ? "dark" : "light"];
    document.querySelector('meta[name="theme-color"]').content = light ? "#f7f3e9" : "#151617";
  }
  const preferred = navigator.languages || [navigator.language];
  const key = tag => /^zh($|-)/i.test(tag) ? "zh-Hans" : tag.split("-")[0];
  const supported = tag => Object.hasOwn(messages, tag);
  function translate() {
    const lang = picker.value, m = messages[lang];
    const locale = preferred.find(tag => key(tag) === lang) || lang;
    const fmt = options => new Intl.DateTimeFormat(locale, {
      calendar:"gregory", timeZone:"America/Chicago", ...options
    });
    root.lang = lang;
    root.dir = lang === "ar" ? "rtl" : "ltr";
    picker.setAttribute("aria-label",m.language);
    for (const el of labels) el.textContent = m[el.dataset.i];
    const date = byId("date"), instant = new Date(date.dateTime);
    date.textContent = fmt({dateStyle:"full"}).format(instant);
    document.title = "The Top Headline — " + date.textContent;
    const archive = fmt({dateStyle:"medium",timeZone:"UTC"});
    for (const el of document.querySelectorAll("li time")) {
      el.textContent = archive.format(new Date(el.dateTime));
    }
    const number = byId("number");
    number.textContent = m.number.replace("%n",Number(number.dataset.number)
      .toLocaleString(locale,{minimumIntegerDigits:4,useGrouping:false}));
    const {matched,available,absent} = result.dataset;
    const tally = matched > 1 ? m.votes.replace("%m",Number(matched).toLocaleString(locale))
      .replace("%a",Number(available).toLocaleString(locale)) : available > 1 ? m.none : m.single;
    const time = fmt({hour:"numeric",minute:"2-digit",timeZoneName:"short"}).format(instant);
    result.textContent = [tally,m.at.replace("%t",time),
      absent ? m.absent.replace("%s","\u2066"+absent+"\u2069") : ""].join(" ");
    updateTheme();
  }
  picker.value = [saved("lang"),...preferred.map(key),"en"].find(supported);
  picker.onchange = () => { translate(); save("lang",picker.value); };
  theme.onclick = () => {
    save("theme",root.classList.toggle("light") ? "light" : "dark");
    updateTheme();
  };
  translate();
  document.querySelector(".tools").hidden = false;
})();
