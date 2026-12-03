(() => {
  const root = document.documentElement;
  const byId = id => document.getElementById(id);
  const picker = byId("language"), theme = byId("theme");
  const labels = [...document.querySelectorAll("[data-i]")];
  const messages = {
    en: {
      ...Object.fromEntries(labels.map(el => [el.dataset.i, el.textContent])),
      language:"Language", light:"Light mode", dark:"Dark mode", number:"Vol. %n",
      at:"Selected %t", checked:"Last checked %t"
    },
    es: {
      language:"Idioma", light:"Modo claro", dark:"Modo oscuro", number:"Vol. %n",
      skip:"Ir al titular", world:"Edición mundial", rss:"Suscribirse por RSS",
      why:"¿Por qué este titular?", archive:"Titulares anteriores", first:"Aquí aparecerán los titulares anteriores cuando cambie el principal.",
      at:"Selección: %t", checked:"Última revisión: %t",
      method:"Mostramos el primer artículo del canal RSS de noticias internacionales de la BBC. La revisión está programada cada 30 minutos."
    },
    fr: {
      language:"Langue", light:"Mode clair", dark:"Mode sombre", number:"Vol. %n",
      skip:"Aller au titre", world:"Édition mondiale", rss:"S’abonner par RSS",
      why:"Pourquoi ce titre ?", archive:"Titres précédents", first:"Les titres précédents apparaîtront ici dès que la une changera.",
      at:"Sélection le %t", checked:"Dernière vérification à %t",
      method:"Nous affichons le premier article du flux RSS international de BBC News. Une vérification est prévue toutes les 30 minutes."
    },
    ar: {
      language:"اللغة", light:"الوضع الفاتح", dark:"الوضع الداكن", number:"المجلد %n",
      skip:"انتقل إلى العنوان", world:"الطبعة العالمية", rss:"الاشتراك عبر RSS",
      why:"لماذا اختير هذا العنوان؟", archive:"العناوين السابقة", first:"ستظهر العناوين السابقة هنا عندما يتغير العنوان الرئيسي.",
      at:"وقت الاختيار: %t", checked:"آخر فحص: %t",
      method:"نعرض أول خبر في موجز بي بي سي للأخبار العالمية. من المقرر فحص الموجز كل ٣٠ دقيقة."
    },
    "zh-Hans": {
      language:"语言", light:"浅色模式", dark:"深色模式", number:"第 %n 卷",
      skip:"跳至头条", world:"国际版", rss:"订阅 RSS",
      why:"为什么选这条新闻？", archive:"此前的头条", first:"头条更换后，之前的标题会显示在这里。",
      at:"选定于 %t", checked:"最近检查时间 %t",
      method:"显示 BBC 国际新闻 RSS 订阅源中的第一篇报道。计划每 30 分钟检查一次。"
    },
    ru: {
      language:"Язык", light:"Светлая тема", dark:"Тёмная тема", number:"Том %n",
      skip:"Перейти к заголовку", world:"Мировые новости", rss:"Подписаться по RSS",
      why:"Почему выбран этот заголовок?", archive:"Предыдущие заголовки", first:"Когда главный заголовок сменится, здесь появятся предыдущие.",
      at:"Выбран %t", checked:"Последняя проверка в %t",
      method:"Мы показываем первую статью из ленты мировых новостей Би-би-си. Проверка запланирована каждые 30 минут."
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
    for (const el of document.querySelectorAll("h3 time")) {
      el.textContent = archive.format(new Date(el.dateTime));
    }
    const number = byId("number");
    number.textContent = m.number.replace("%n",Number(number.dataset.number)
      .toLocaleString(locale,{minimumIntegerDigits:4,useGrouping:false}));
    const clock = fmt({hour:"numeric",minute:"2-digit",timeZoneName:"short"});
    for (const el of document.querySelectorAll("li time")) {
      el.textContent = clock.format(new Date(el.dateTime));
    }
    const selected = byId("selected"), since = new Date(selected.dataset.instant);
    selected.textContent = m.at.replace("%t",fmt({dateStyle:"medium"}).format(since)+" · "+clock.format(since));
    byId("checked").textContent = m.checked.replace("%t",clock.format(instant));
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
