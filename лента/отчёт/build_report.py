import base64, pathlib
base = pathlib.Path('/home/user/nika')
def b64(p):
    return "data:image/jpeg;base64," + base64.b64encode((base/p).read_bytes()).decode()

img = {k: b64(v) for k, v in {
 'hero':'r_hero.jpg','drop':'r_drop.jpg','film':'r_film.jpg','tex':'r_tex.jpg',
 'nika':'r_nika.jpg','pass':'r_pass.jpg','desk':'r_desk.jpg','faq':'r_faq.jpg'}.items()}

html = f"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>oh-nika.com — полный разбор сайта</title>
<style>
  :root{{
    --ink:#241933; --violet:#774bdd; --paper:#fcfaf7; --muted:#645a70;
    --line:#e3dcea; --card:#ffffff;
  }}
  *{{box-sizing:border-box}}
  body{{margin:0;background:var(--paper);color:var(--ink);
    font-family:"Segoe UI",system-ui,-apple-system,Roboto,sans-serif;
    line-height:1.6;-webkit-font-smoothing:antialiased}}
  .wrap{{width:min(92%,1000px);margin:0 auto}}
  header.top{{padding:56px 0 28px;border-bottom:1px solid var(--line)}}
  .kicker{{font-size:13px;letter-spacing:.16em;text-transform:uppercase;color:var(--violet);font-weight:700}}
  h1{{font-size:clamp(30px,4.4vw,46px);line-height:1.06;letter-spacing:-.045em;margin:14px 0 16px}}
  h1 em{{font-family:Georgia,"Times New Roman",serif;font-weight:400;color:var(--violet);letter-spacing:-.05em}}
  .lede{{font-size:clamp(16px,1.6vw,19px);color:var(--muted);max-width:44em;margin:0}}
  .meta{{display:flex;flex-wrap:wrap;gap:8px;margin:22px 0 0;padding:0;list-style:none;font-size:13px}}
  .meta li{{background:#efe9fc;color:#4a2f8f;border-radius:999px;padding:5px 13px;font-weight:600}}
  section{{padding:44px 0;border-bottom:1px solid var(--line)}}
  h2{{font-size:clamp(22px,2.6vw,29px);letter-spacing:-.035em;line-height:1.15;margin:0 0 6px}}
  h2 span{{color:var(--violet);font-weight:700;margin-right:10px;font-variant-numeric:tabular-nums}}
  h3{{font-size:17px;letter-spacing:-.02em;margin:26px 0 8px}}
  p{{margin:12px 0}}
  .sub{{color:var(--muted);font-size:15px;margin:0 0 18px}}
  figure{{margin:22px 0}}
  figure img{{width:100%;display:block;border-radius:14px;border:1px solid var(--line);background:#fff}}
  figcaption{{font-size:13px;color:var(--muted);margin-top:8px}}
  .grid{{display:grid;gap:14px}}
  @media(min-width:720px){{.g3{{grid-template-columns:repeat(3,1fr)}}.g2{{grid-template-columns:repeat(2,1fr)}}}}
  .card{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px}}
  .card b{{display:block;font-size:26px;letter-spacing:-.04em;color:var(--violet);line-height:1.2}}
  .card small{{color:var(--muted);font-size:13px;display:block;margin-top:4px}}
  table{{width:100%;border-collapse:collapse;font-size:14.5px;margin:14px 0;background:#fff;
    border:1px solid var(--line);border-radius:12px;overflow:hidden}}
  th,td{{text-align:left;padding:9px 12px;border-bottom:1px solid var(--line);vertical-align:top}}
  th{{background:#f2ecfb;font-size:12.5px;letter-spacing:.06em;text-transform:uppercase;color:#4a2f8f}}
  tr:last-child td{{border-bottom:0}}
  code,.mono{{font-family:"Cascadia Code",Consolas,ui-monospace,monospace;font-size:.9em;
    background:#f3eefc;padding:1px 5px;border-radius:5px;color:#3f2a6b}}
  pre{{background:#1b1630;color:#e8e2f7;padding:16px 18px;border-radius:12px;overflow:auto;font-size:13px;line-height:1.5}}
  pre code{{background:none;color:inherit;padding:0}}
  blockquote{{margin:16px 0;padding:14px 18px;background:#fff;border-left:3px solid var(--violet);
    border-radius:0 12px 12px 0;color:#3b3050;font-size:15.5px}}
  blockquote p{{margin:0 0 6px}} blockquote p:last-child{{margin:0}}
  .qa{{background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px 18px;margin:10px 0}}
  .qa q{{display:block;font-weight:700;font-size:15.5px;quotes:"«" "»";margin-bottom:6px}}
  .qa p{{margin:0;color:#4c4159;font-size:15px}}
  ul.clean{{padding-left:20px;margin:10px 0}}
  ul.clean li{{margin:6px 0}}
  .tag{{display:inline-block;font-size:12px;font-weight:700;padding:3px 9px;border-radius:999px;
    background:#efe9fc;color:#4a2f8f;margin-right:6px}}
  .warn{{background:#fff8ea;border:1px solid #f2dca9;border-radius:12px;padding:14px 18px;font-size:15px}}
  .two{{display:grid;gap:18px}}
  @media(min-width:720px){{.two{{grid-template-columns:1fr 1fr;align-items:start}}}}
  footer{{padding:36px 0 64px;color:var(--muted);font-size:13.5px}}
  .transcript{{columns:2;column-gap:32px;font-size:14px;color:#4c4159}}
  @media(max-width:700px){{.transcript{{columns:1}}}}
  .transcript p{{margin:0 0 9px;break-inside:avoid}}
  .transcript time{{color:var(--violet);font-weight:700;font-variant-numeric:tabular-nums;margin-right:6px}}
</style>
</head>
<body>
<div class="wrap">

<header class="top">
  <div class="kicker">Разбор сайта · 17 декабря 2026</div>
  <h1>oh-nika.com — <em>всё, что внутри</em></h1>
  <p class="lede">Одностраничный сайт-тизер ещё не выпущенного AI-компаньона для Windows — Ники. Ниже — что на странице, что говорит сама Ника, что в 42-секундном фильме,
  как устроена её 3D-модель и файл <code>companion.bin</code>, сколько всё это весит и чего на сайте демонстративно нет.</p>
  <ul class="meta">
    <li>1 страница</li><li>~1,5 МБ до фильма</li><li>фильм 8,9 МБ</li><li>26 024 вершины</li>
    <li>0 внешних скриптов и трекеров</li><li>Cloudflare + IONOS</li>
  </ul>
</header>

<section>
  <h2><span>01</span>Что это</h2>
  <p class="sub">Маркетинговая витрина продукта, которого пока нельзя получить.</p>
  <p>Сайт «Oh, Nika!» представляет Нику — «крошечного друга в вашем углу»: AI-компаньона, который
  живёт на рабочем столе Windows, помогает с мелкими задачами и «имеет твёрдое мнение о гравитации».
  Это не лендинг с кнопкой «Скачать», а <b>демо-страница прототипа</b>: единственные действия —
  посмотреть фильм (0:42) и пообщаться с Никой через FAQ.</p>
  <p>Статус заявлен честно и прямо: в шапке висит бейдж <span class="tag">In development</span>,
  а первый же ответ FAQ сообщает, что публичной даты релиза нет. Никаких форм, e-mail, соцсетей,
  политики конфиденциальности и юридических страниц на сайте нет вообще — ни одной исходящей ссылки,
  кроме внутренних якорей.</p>
  <div class="grid g3" style="margin-top:22px">
    <div class="card"><b>Windows</b><small>Единственная заявленная платформа</small></div>
    <div class="card"><b>0:42</b><small>Длина фильма; субтитры идут отдельной дорожкой</small></div>
    <div class="card"><b>2026</b><small>Свежий билд: three.js 2025, Lavf 63</small></div>
  </div>
</section>

<section>
  <h2><span>02</span>Структура страницы и что можно потрогать</h2>
  <p class="sub">Три блока: герой, интерактивная сцена и FAQ-«разговор» с Никой.</p>
  <figure>
    <img src="{img['hero']}" alt="Первый экран сайта oh-nika.com">
    <figcaption>Первый экран: заголовок «A tiny friend in your <em>corner</em>», кнопка «Watch the film 0:42»
    и интерактивная сцена — Ника стоит на заголовке окна «Lantern Pass».</figcaption>
  </figure>
  <h3>Главный трюк: закройте окно под ней</h3>
  <p>Ника сидит на окне приложения «Lantern Pass» (картинка светящегося моста). На окне есть настоящая
  кнопка <code>×</code> и подсказка «Try the ×». Если её нажать:</p>
  <ul class="clean">
    <li>окно схлопывается (масштаб 0.3, opacity 0), Ника переключается на «удивлённое» лицо
    (<code>curious.webp</code>) и падает вниз с ускорением — время падения считается физически:
    <code>t = √(2·h·0.44/3000)</code>, то есть имитируется g ≈ 3 000 «пикселей» на секунду²;</li>
    <li>при «приземлении» — короткий squash-«прыжок» на 180 мс, лицо меняется на довольное
    (<code>happy.webp</code>), окно исчезает, звёзды гаснут, появляется реплика
    <b>«I was standing there!»</b> и кнопка <b>«Put it back ↺»</b>;</li>
    <li>кнопка возвращает всё в исходное состояние и ставит фокус на <code>×</code> — сцена
    полностью проходима с клавиатуры.</li>
  </ul>
  <p>Подсказка «Try the ×» нарисована вручную изогнутой стрелкой, а «Put it back» —
    типичный приём «накажи и прости»: пользователь ломает сцену, ему тут же дают способ всё вернуть.</p>
  <figure>
    <img src="{img['drop']}" alt="Результат закрытия окна: Ника упала и стоит на доке">
    <figcaption>После падения: реплика «I was standing there!», кнопка возврата и Ника уже на доке.</figcaption>
  </figure>
  <h3>3D-персонаж, которого можно крутить</h3>
  <p>Сама Ника — не картинка и не спрайт, а живая 3D-модель на WebGL (three.js), отрендеренная в
  <code>&lt;canvas&gt;</code>. Когда она загрузилась, статичный <code>.webp</code> подменяется на рендер
  (<code>.actor.live</code>), а под сценой появляется подсказка «Drag to turn · Tap to wave»:</p>
  <ul class="clean">
    <li><b>перетаскивание</b> мышью/пальцем вращает её (полный оборот, ~2π на 1,35 ширины канваса);</li>
    <li><b>тап</b> — она машет рукой; стрелки ←/→ поворачивают, Enter/пробел — «помахать»;</li>
    <li>в FAQ-блоке вторая копия модели — ночная: её можно <b>поднять и перетащить</b> мышью
    (подсказка «Pick me up!»), она болтается под курсором и с пружинной анимацией возвращается на место;</li>
    <li>курсор отслеживается: голова и взгляд поворачиваются за указателем, есть моргание,
    покачивание, дыхание и шевеление концов волос.</li>
  </ul>
  <h3>FAQ, который на самом деле — диалог</h3>
  <p>Блок «Ask Nika» собран на нативных <code>&lt;details&gt;</code>, но JS превращает вопросы в кнопки,
  а ответы — в один «пузырь речи» с хвостиком, который меняется с микроанимацией; заголовки
  скрываются через <code>aria-hidden</code>, состояние кнопок — <code>aria-pressed</code>,
  а сам пузырь — <code>role="status" aria-live="polite"</code>. Без JavaScript всё остаётся рабочим
  аккордеоном. Клик по бейджу «In development» в шапке программно «задаёт» первый вопрос и скроллит к FAQ.</p>
  <figure>
    <img src="{img['faq']}" alt="Блок Ask Nika">
    <figcaption>FAQ-блок: слева «ночная» Ника, которую можно взять на руки, справа — вопросы.</figcaption>
  </figure>
</section>

<section>
  <h2><span>03</span>Что говорит сама Ника (дословно)</h2>
  <p class="sub">Пять вопросов — единственный «контентный» текст на сайте.</p>
  <div class="qa"><q>Меня уже можно скачать?</q>
    <p>«Ещё нет! Я всё ещё в разработке для Windows. Публичной даты релиза пока нет».</p></div>
  <div class="qa"><q>Что ты умеешь сегодня?</q>
    <p>«Я могу начать чат, поставить напоминания, разобрать копии выбранных тобой файлов и подвинуть окно
    за тебя. Закрой то, на котором я стою, и… ну, ты видел, что бывает».</p></div>
  <div class="qa"><q>На чём ты работаешь?</q>
    <p>«Это мой маленький секрет. Я всё ещё на раннем этапе, так что технические детали не раскрываю».</p></div>
  <div class="qa"><q>Ты видишь весь мой экран?</q>
    <p>«Демонстрация экрана выключена по умолчанию. Если включишь — выбранный контент может уйти с
    устройства на обработку. Остановить можно в любой момент. Края окон я в любом случае нахожу локально».</p></div>
  <div class="qa"><q>В фильме всё по-настоящему?</q>
    <p>«Мы тестировали мост в Roblox Studio, патчноуты на настоящих сайтах и письмо в Microsoft Word.
    Мои предложения помочь были постановочными, а в фильм добавлены визуальные эффекты».</p></div>
  <p style="margin-top:18px">Плюс приписка в самом фильме и в метаданных видео:
  <em>«Prototype demonstration. Scenes staged and sped up. English AI narration»</em> —
  то есть проект сам честно маркирует постановку и AI-озвучку.</p>
  <div class="warn"><b>Обратите внимание:</b> ответ про экран — единственное место, где хоть как-то
  описана приватность. Отдельной политики конфиденциальности на сайте нет, хотя речь идёт о приложении,
  которое видит рабочий стол и файлы пользователя.</div>
</section>

<section>
  <h2><span>04</span>Фильм «Oh, Nika! | In your corner»</h2>
  <p class="sub">42 секунды, вертикаль 9:16, реально лежит на сайте в двух форматах.</p>
  <div class="grid g3">
    <div class="card"><b>42,4 с</b><small>длительность; в кнопке указано 0:42</small></div>
    <div class="card"><b>720 × 1280</b><small>H.264 ≈ 1,53 Мбит/с + AAC 48 кГц стерео</small></div>
    <div class="card"><b>8,9 МБ</b><small>MP4 + HLS-плейлист из 10 сегментов (9,25 МБ)</small></div>
  </div>
  <p>Метаданные файла: title «Oh, Nika! | In your corner», artist «Oh, Nika!», encoder
  «Lavf63.1.102», комментарий «Prototype demonstration. Scenes staged and sped up. English AI narration».
  Субтитры вшиты прямо в HTML как <code>data:text/vtt;base64</code> — отдельного файла нет.</p>
  <figure>
    <img src="{img['film']}" alt="Кадры из фильма">
    <figcaption>Ключевые кадры (слева направо, сверху вниз): 1,5 с — окно с патчноутами и Ника на панели задач;
    5 с — письмо папе в Word; 8 с — титул «Oh, Nika!»; 11 с — «Dear Dad…» с автодополнением;
    14,5 с — патчноут PvP с «Holy Paladin +5% Healing»; 18 с — Roblox-мост и предложение
    «Want me to bridge the gap?»; 24 с — те же фонарики в редакторе; 28 с — Ника на подиуме;
    31 с — чат «How did Dad take the news?» / «He framed my letter»; 37 с — «More apps. You decide what connects»;
    40–42 с — финальный титул.</figcaption>
  </figure>
  <h3>Сценарий (по субтитрам)</h3>
  <p class="transcript">
  <p><time>0:00</time>Ну вот, мост и обвалился.</p>
  <p><time>0:02</time>Твой дуо тебя ждёт.</p>
  <p><time>0:03</time>А эта благодарственная записка папе?</p>
  <p><time>0:05</time>Требует доработки.</p>
  <p><time>0:05</time>Знакомься, Ника.</p>
  <p><time>0:07</time>Твой крошечный компаньон на рабочем столе.</p>
  <p><time>0:09</time>Она помогает найти нужные слова.</p>
  <p><time>0:13</time>Сразу переходит к тому, что изменилось для твоих мейнов.</p>
  <p><time>0:17</time>А тот мост?</p>
  <p><time>0:20</time>Она даже зажгла каждый фонарик.</p>
  <p><time>0:23</time>Почти.</p>
  <p><time>0:29</time>Она может начать разговор</p>
  <p><time>0:31</time>и запомнить то, чем ты сам решил поделиться.</p>
  <p><time>0:33</time>Что дальше?</p>
  <p><time>0:34</time>Мы работаем над подключением других твоих любимых приложений.</p>
  <p><time>0:37</time>С твоего разрешения, разумеется.</p>
  <p><time>0:39</time>Oh, Nika!</p>
  <p><time>0:40</time>В твоём углу.</p>
  </p>
  <h3>Как сделан плеер</h3>
  <p>В разметке у <code>&lt;video&gt;</code> вообще нет <code>src</code>: путь выбирается в JS.
  Safari получает <code>media/stream/film.m3u8</code> (VOD, 10 сегментов <code>.ts</code>),
  все остальные — <code>media/film.mp4</code>. Дальше — три уровня страховки: watchdog на 12 секунд
  (если <code>readyState &lt; 2</code> — фолбэк), фолбэк на скачивание целого MP4 в Blob
  (лечит хостинги, которые не отдают byte-range) с таймаутом 45 с и отменой при закрытии диалога,
  и человеческие сообщения «Loading film…» / «Couldn’t play the film.» с кнопкой «Try again».
  Закрытие — <code>&lt;dialog&gt;</code> с backdrop-blur, клик по фону и Esc тоже закрывают,
  при открытии блокируется скролл страницы.</p>
  <figure>
    <img src="{img['desk']}" alt="Постер фильма" style="max-width:330px">
    <figcaption>Постер <code>media/desk.webp</code> (720×1280) — кадр с письмом в Word, который видит
    пользователь до нажатия Play (<code>preload="none"</code>, фильм не грузится заранее).</figcaption>
  </figure>
</section>

<section>
  <h2><span>05</span>Персонаж и самодельный формат модели</h2>
  <p class="sub">Самая интересная часть сайта — модель Ники упакована в собственный бинарный формат <code>ONW1</code>.</p>
  <div class="two">
    <figure style="margin:0">
      <img src="{img['nika']}" alt="Ника: лавандовые волосы, розовое платье, накидка">
      <figcaption><code>smile.webp</code> (512×760): лавандовые волосы с двумя «пучками» и рожками-локонами,
      пепельная накидка с воротником, розовый воротничок и платье, белые помпоны.</figcaption>
    </figure>
    <figure style="margin:0">
      <img src="{img['tex']}" alt="Текстурный атлас модели">
      <figcaption>Текстура модели — 1536×1024 JPEG, вытащенная из хвоста <code>companion.bin</code>:
      атлас прядей волос и тканей. <b>Лица на текстуре нет</b> — оно рисуется шейдером.</figcaption>
    </figure>
  </div>

  <h3>Спецификация <code>ONW1</code> (реверс по <code>actor.js</code>)</h3>
  <table>
    <tr><th>Смещение</th><th>Что</th><th>Значение</th></tr>
    <tr><td class="mono">0x00</td><td>magic <code>ONW1</code> (0x4F4E5731)</td><td>—</td></tr>
    <tr><td class="mono">0x04</td><td>uint32 — вершин</td><td>26 024</td></tr>
    <tr><td class="mono">0x08</td><td>uint32 — индексов</td><td>51 000 (= 17 000 треугольников)</td></tr>
    <tr><td class="mono">0x0C</td><td>uint32 — длина хвоста</td><td>303 048 байт</td></tr>
    <tr><td class="mono">0x10</td><td>16 байт — имя ассета</td><td><code>Oh, Nika! Web 01</code></td></tr>
    <tr><td class="mono">0x20</td><td>вершины, 14 байт каждая</td><td>int16 x/y/z (÷14800) · int8 nx/ny/nz · uint8 zone · uint16 u · uint16 v</td></tr>
    <tr><td class="mono">…</td><td>индексы, 2 байта</td><td>дельта-кодирование: <code>i = (i + d) &amp; 0xFFFF</code></td></tr>
    <tr><td class="mono">…</td><td>хвост</td><td>сырой JPEG-атлас 1536×1024</td></tr>
  </table>
  <p>Заголовок 32 байта, 14 байт на вершину, «дельта»-индексы и JPEG в хвосте — формат сделан
  под минимум запросов: один файл 769 КБ вместо glTF + отдельной текстуры (+ ещё один round-trip).
  Валидатор в загрузчике проверяет магию, лимит 65 535 вершин, кратность индексов трём и точное
  совпадение всех длин с размером файла — то есть битый файл честно отбрасывается
  («Invalid web model»), а <code>.catch(() =&gt; …)</code> тихо оставляет статичный <code>.webp</code>.</p>

  <h3>Скелет: 9 костей, но веса не хранятся</h3>
  <p>Кости создаются кодом: корень (0, 0, 0) → голова (0, 1.09, 0.11) → два «пучка»
  (±0.33, 0.68, 0.11), две руки (±0.33, 0.67, 0.56) и четыре кости подола
  (0, 0.81, ±0.28) / (±0.28, 0.81, 0). В файле <b>нет ни skinIndex, ни skinWeight</b> — они
  вычисляются на лету из позиции вершины и байта <code>zone</code>:</p>
  <pre><code>zone 1/2  → шея: плавный переход голова↔корпус
            smoothstep(|x|·0.24 + y, 1.69, 1.98)
zone 6    → подол: смешивание 4 костей по углу atan2(x, z)
zone 9/5  → левая/правая рука целиком
zone 0/7/8 → монолитно (волосы, корпус)</code></pre>
  <p>Итог: 26 024 вершины и 9 костей, а данные весов занимают ноль байт — модель «раскрашена»
  зонами ещё на этапе экспорта.</p>

  <h3>Лицо рисует шейдер, а не текстура</h3>
  <p>Материал — <code>ShaderMaterial</code> с ручным скиннингом (подключены чанки three.js
  <code>skinning_pars_vertex</code> / <code>skinning_vertex</code>). В фрагментном шейдере:</p>
  <ul class="clean">
    <li>три «штриха» (глаза/брови) заданы как SDF-прямоугольники с изогнутыми концами;
    форма концов берётся из крошечной текстуры <code>contours</code> <b>96×9 RG8</b> —
    это те самые 1 728 байт, что лежат в <code>actor.js</code> в base64;</li>
    <li>36 чисел (<code>vc</code>) — координаты этих штрихов для трёх поз: покой, падение, улыбка;</li>
    <li><code>blink</code> превращает глаза в дуги, <code>glance</code> сдвигает взгляд,
    <code>pose</code> выбирает рот (улыбка/грусть), румянец — по расстоянию до точки на щеке;</li>
    <li>освещение — упрощённая «полу-ламбертова» модель тремя константными цветами,
    плюс <code>sin·sin</code>-«зерно» на 4,5 % для эффекта акварельной бумаги;</li>
    <li>ночью (<code>night</code>) ткань перекрашивается uniform-ами <code>dress</code> и <code>cape</code> —
    поэтому в FAQ Ника «в пижамных» цветах без второй модели.</li>
  </ul>

  <h3>Оживление — чистая математика</h3>
  <p>В <code>actor.js</code> нет ни одного загруженного клипа анимации: всё — синусы и экспоненциальные
  сглаживания. Моргание — по циклу 3,73 с: <code>blink = max(0, 1 − |t mod 3.73 − 2.36| / 0.095)</code>.
  Поза «машет» включается на ~1,4 с после тапа, «падение» — по событию <code>fall</code> со сцены,
  «приземление» — по <code>impact</code>. Поворот за курсором нормируется по размеру канваса,
  при <code>prefers-reduced-motion</code> все сглаживания становятся мгновенными (или отключаются).</p>
</section>

<section>
  <h2><span>06</span>Как сайт сделан: стек, вес, доступность</h2>
  <div class="grid g2">
    <div class="card"><b>0 внешних запросов</b><small>Ни аналитики, ни шрифтов, ни CDN. three.js вшит в
    <code>actor.js</code>. Единственный cookie — служебный <code>__cf_bm</code> Cloudflare.</small></div>
    <div class="card"><b>~1,5 МБ до фильма</b><small>HTML 7,8 КБ + CSS 10,5 КБ + JS 6,5 КБ +
    <code>actor.js</code> 504 КБ + модель 769 КБ + картинки ~410 КБ.</small></div>
    <div class="card"><b>Статика на Cloudflare</b><small>DNS и почта — IONOS (<code>mx00.ionos.de</code>,
    SPF <code>_spf-eu.ionos.com</code>), отдача — Cloudflare. HSTS не выставлен.</small></div>
    <div class="card"><b>Доступность</b><small>Хоткеи, <code>aria-live</code> для реплик, видимый
    <code>:focus-visible</code>, <code>noscript</code>-подсказка, рабочий аккордеон без JS,
    поддержка reduced-motion.</small></div>
  </div>
  <h3>Мелочи, которые выдают аккуратность</h3>
  <ul class="clean">
    <li>Типографика: <code>Segoe UI</code> (намёк на Windows) + акцентный курсив <code>Georgia</code>;
    палитра — <code>#241933</code> (чернила), <code>#774bdd</code> (фиолетовый), <code>#fcfaf7</code> (бумага).</li>
    <li>Логотип — не картинка-надпись, а SVG: «O» в «Oh» — это пончик с двумя пучками волос Ники
    (маска <code>#buns</code>), точки-«искорки» и серьги расставлены по буквам вручную.</li>
    <li>Сцена масштабируется контейнерными единицами (<code>cqw</code>), поэтому окно, док и подсказка
    сжимаются вместе, а не ломаются.</li>
    <li>Док внизу — четыре «иконки приложений» на чистом CSS (градиенты и <code>clip-path</code>),
    пятая — сама Ника, <code>icon.png</code>.</li>
    <li>В CSS есть <code>@media(max-width:365px)</code> — сайт доделан вплоть до очень узких экранов.</li>
    <li>Ответы на «дребезжание» хостинга: если <code>.m3u8</code> не проигрывается — Blob-фолбэк;
    если <code>companion.bin</code> не загрузился — статичная картинка. Сайт деградирует, а не ломается.</li>
  </ul>
</section>

<section>
  <h2><span>07</span>Инвентарь: что реально лежит на сервере</h2>
  <p class="sub">Всё содержимое сайта — 20 файлов, из которых 10 — сегменты HLS.</p>
  <table>
    <tr><th>Файл</th><th>Размер</th><th>Что это</th></tr>
    <tr><td class="mono">index.html</td><td>7 791 Б</td><td>Вся страница целиком (единственный HTML)</td></tr>
    <tr><td class="mono">style.css?v=4</td><td>10 468 Б</td><td>146 строк, включая мобильные брейкпоинты</td></tr>
    <tr><td class="mono">main.js?v=4</td><td>6 450 Б</td><td>Сцена падения, FAQ-диалог, плеер фильма</td></tr>
    <tr><td class="mono">actor.js</td><td>504 285 Б</td><td>three.js (MIT, © 2010–2025) + загрузчик ONW1 + шейдеры + анимация</td></tr>
    <tr><td class="mono">media/companion.bin</td><td>769 416 Б</td><td>3D-модель Ники в формате ONW1 (26 024 в. / 17 000 тр.)</td></tr>
    <tr><td class="mono">media/film.mp4</td><td>8 897 695 Б</td><td>Фильм 42,4 с, H.264 720×1280 + AAC</td></tr>
    <tr><td class="mono">media/stream/film.m3u8 + part00…part09.ts</td><td>421 Б + 9 252 608 Б</td><td>HLS-версия того же фильма для Safari</td></tr>
    <tr><td class="mono">media/smile.webp</td><td>92 896 Б</td><td>Ника «в покое» (512×760, с альфой)</td></tr>
    <tr><td class="mono">media/curious.webp</td><td>82 276 Б</td><td>Лицо в падении (512×723)</td></tr>
    <tr><td class="mono">media/happy.webp</td><td>76 780 Б</td><td>После приземления (512×703)</td></tr>
    <tr><td class="mono">media/look.webp</td><td>37 844 Б</td><td>«Ночная» Ника в FAQ (320×450)</td></tr>
    <tr><td class="mono">media/pass.webp</td><td>101 756 Б</td><td>Мост с фонарями в окне «Lantern Pass» (1160×632)</td></tr>
    <tr><td class="mono">media/desk.webp</td><td>70 778 Б</td><td>Постер фильма (720×1280)</td></tr>
    <tr><td class="mono">media/icon.png</td><td>21 800 Б</td><td>Фавикон и иконка Ники в доке (96×96)</td></tr>
    <tr><td class="mono">media/logo.svg</td><td>1 458 Б</td><td>Логотип-надпись с пучками вместо «O»</td></tr>
  </table>
  <p>Ни <code>robots.txt</code>, ни <code>sitemap.xml</code>, ни <code>humans.txt</code>,
  ни <code>security.txt</code> на сервере нет. Контрольные суммы (MD5) извлечённых файлов сохранены
  в папке <code>nika/</code> рядом с оригинальными копиями.</p>
</section>

<section>
  <h2><span>08</span>Чего на сайте нет</h2>
  <p class="sub">Проверил 20+ типовых путей — и это тоже часть картины.</p>
  <ul class="clean">
    <li><b>Нет никаких страниц, кроме главной.</b> Сервер настроен как SPA-fallback: любой путь
    (<code>/privacy</code>, <code>/press</code>, <code>/blog</code>, <code>/media/</code>,
    <code>/nonexistent-xyz</code>) отдаёт ту же страницу со статусом 200 и длиной 6 677 байт.
    Разница с «7 791» — это инжект скрипта Cloudflare Bot Management, а не другой контент.</li>
    <li><b>Нет 404 как таковой</b> — ошибиться адресом невозможно, но и узнать, что страницы нет, тоже.</li>
    <li><b>Без <code>www</code> сайт не открывается</b>: <code>https://oh-nika.com/</code> отдаёт 404,
    работает только <code>www.oh-nika.com</code> (при этом http→https редирект есть).</li>
    <li><b>Нет скачивания, форм подписки, e-mail, Discord/Telegram/X</b> — ни единой внешней ссылки,
    ни <code>mailto:</code>. Связаться с авторами через сайт нельзя.</li>
    <li><b>Нет юридического слоя</b>: ни политики конфиденциальности, ни условий, ни лицензий
    (при этом three.js — MIT, и его текст вшит комментарием в <code>actor.js</code>).</li>
    <li><b>Нет аналитики и пикселей</b> — ни GA, ни метатегов соцсетей (og:image отсутствует:
    шаринг в соцсети даст пустую карточку).</li>
    <li><b>Нет модели данных продукта</b>: ни roadmap, ни скриншотов интерфейса приложения,
    ни системных требований. Всё, что мы знаем о продукте, изложено в 42 секундах фильма и пяти ответах FAQ.</li>
  </ul>
  <div class="warn">Отсюда вывод: сайт — это <b>витрина концепта</b>, а не страница запуска.
  Он проверяет реакцию («а cute ли это?») и не собирает лидов: ни одного канала связи на нём нет.
  Домен и почта — на IONOS, отдача — Cloudflare; похоже на небольшой частный/инди-проект,
  а не на корпоративный маркетинг.</div>
</section>

<section>
  <h2><span>09</span>Что сохранено в рабочей папке</h2>
  <p class="sub">Все артефакты разбора — в <code>/home/user/nika/</code>.</p>
  <table>
    <tr><th>Файл / папка</th><th>Что внутри</th></tr>
    <tr><td class="mono">oh-nika.html</td><td>исходная разметка главной</td></tr>
    <tr><td class="mono">nika/style.css, main.js, actor.js</td><td>скачанные ассеты</td></tr>
    <tr><td class="mono">nika/film.mp4</td><td>фильм целиком (8,9 МБ)</td></tr>
    <tr><td class="mono">nika/media_*.webp, media_icon.png, media_logo.svg</td><td>все картинки сайта как есть</td></tr>
    <tr><td class="mono">nika/media_companion.bin</td><td>модель в формате ONW1</td></tr>
    <tr><td class="mono">nika/companion_texture.jpg</td><td>текстура 1536×1024, вырезанная из хвоста модели</td></tr>
    <tr><td class="mono">nika/companion_extra.bin</td><td>1 728 байт <code>contours</code>-текстуры из <code>actor.js</code></td></tr>
    <tr><td class="mono">nika/film_sheet.png</td><td>раскадровка фильма (14 кадров)</td></tr>
    <tr><td class="mono">nika/shot_*.png</td><td>живые скриншоты: первый экран, падение, FAQ, диалог фильма</td></tr>
    <tr><td class="mono">nika/view_*.png</td><td>все стоковые картинки в PNG для просмотра</td></tr>
  </table>
</section>

<footer>
  Разбор собран 17 декабря 2026 по публичной версии сайта: HTML, CSS, два JS-файла, модель,
  фильм и 20+ проверенных путей. Всё содержимое сайта — интеллектуальная собственность авторов
  «Oh, Nika!»; копии сохранены исключительно для анализа.
</footer>

</div>
</body>
</html>
"""
(base/'report/oh-nika-razbor.html').write_text(html, encoding='utf8')
print('written', len(html))
