const find = selector => document.querySelector(selector);
const stage = find('.stage');
const nika = find('.nika');
const portrait = nika.querySelector('img');
const closeWindow = find('.close');
const hint = find('.hint');
const again = find('.again');
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
const faces = [portrait.src, portrait.dataset.falling, portrait.dataset.landed].map(src => {
  const img = new Image();
  img.src = src;
  return img;
});

async function drop(event) {
  if (stage.classList.contains('dropped')) return;
  const keyboard = event.detail === 0;
  closeWindow.disabled = hint.disabled = true;
  stage.classList.add('dropped');
  stage.dispatchEvent(new Event('fall'));
  portrait.src = faces[1].src;
  if (!reducedMotion.matches && nika.animate) {
    const time = Math.sqrt(2 * stage.clientHeight * 0.44 / 3000) * 1000;
    await nika.animate([
      {bottom:'52.92%', easing:'cubic-bezier(.333,0,.667,.333)'},
      {bottom:'8.9%'}
    ], time).finished;
    stage.dispatchEvent(new Event('impact'));
    await nika.animate([
      {scale:'1 1'}, {scale:'1.045 .93', offset:.32}, {scale:'1 1'}
    ], {duration:180, easing:'ease-out'}).finished;
  }
  portrait.src = faces[2].src;
  portrait.alt = 'Nika smiling on the dock below the window';
  stage.classList.add('landed');
  find('.response p').textContent = 'I was standing there!';
  if (keyboard) again.focus({preventScroll:true});
}
closeWindow.addEventListener('click', drop);
hint.addEventListener('click', drop);
again.addEventListener('click', event => {
  stage.classList.remove('landed','dropped');
  portrait.src = faces[0].src;
  portrait.alt = 'Nika perched on a window';
  closeWindow.disabled = hint.disabled = false;
  if (!event.detail) closeWindow.focus({preventScroll:true});
});

// Keep native <details> available when scripts are disabled.
const prompts = find('.prompts');
const bubble = document.createElement('div');
bubble.className = 'speech';
bubble.id = 'reply';
bubble.setAttribute('role','status');
bubble.setAttribute('aria-live','polite');
find('.host').insertBefore(bubble,find('.perch'));
const questions = [...prompts.querySelectorAll('details')].map((item,i) => {
  const button = document.createElement('button');
  button.type = 'button';
  button.textContent = item.querySelector('summary').textContent;
  button.setAttribute('aria-controls','reply');
  button.setAttribute('aria-pressed',String(i===0));
  if(item.id)button.id=item.id;
  const answer=item.querySelector('p');
  answer.setAttribute('aria-hidden',String(i!==0));
  bubble.append(answer);
  button.addEventListener('click',()=>ask(i));
  item.replaceWith(button);
  return {button,answer};
});
function ask(index){
  questions.forEach(({button,answer},i)=>{
    button.setAttribute('aria-pressed',String(i===index));
    answer.setAttribute('aria-hidden',String(i!==index));
  });
  find('.perch').dispatchEvent(new Event('answer'));
  if(!reducedMotion.matches && bubble.animate){
    bubble.animate([{transform:'scale(.96)',opacity:.45},{transform:'scale(1)',opacity:1}],{duration:230,easing:'ease-out'});
  }
  if(bubble.getBoundingClientRect().top<8){
    find('.host').scrollIntoView({block:'start',behavior:reducedMotion.matches?'instant':'smooth'});
  }
}
find('a[href="#availability"]').addEventListener('click',event=>{
  event.preventDefault();
  ask(0);
  find('#faq').scrollIntoView();
});
const film = find('dialog');
const video = find('video');
const statusBox = find('.film-status');
const playerAction = find('.film-action');
const movie = 'media/film.mp4';
const stream = 'media/stream/film.m3u8';
let source = video.canPlayType('application/vnd.apple.mpegurl') ? stream : movie;
let localMovie, watchdog, download;
let attempt = 0;
function message(text = '', action = '') {
  statusBox.hidden = !text;
  statusBox.querySelector('span').textContent = text;
  playerAction.hidden = !action;
  playerAction.textContent = action;
}
function playFilm() {
  const id = ++attempt;
  clearTimeout(watchdog);
  if (video.getAttribute('src') !== source) video.src = source;
  message('Loading film…');
  watchdog = setTimeout(() => {
    if (film.open && id === attempt && video.readyState < 2) fallback();
  }, 12000);
  video.play().catch(error => {
    if (id !== attempt || !film.open || error.name === 'AbortError') return;
    if (error.name === 'NotAllowedError') {
      clearTimeout(watchdog);
      message('Ready to watch', 'Play film');
    } else fallback();
  });
}
// Some static hosts answer byte-range requests with the whole MP4. A blob
// lets the browser seek locally, even when the host cannot serve ranges.
async function fallback() {
  if (!film.open || download) return;
  clearTimeout(watchdog);
  ++attempt;
  video.pause();
  if (localMovie) {
    URL.revokeObjectURL(localMovie);
    localMovie = null;
    message('Couldn’t play the film.', 'Try again');
    return;
  }
  message('Loading the full film…');
  const controller = new AbortController();
  download = controller;
  const timer = setTimeout(() => controller.abort(), 45000);
  try {
    const response = await fetch(movie, { signal: controller.signal });
    if (!response.ok || !response.headers.get('content-type')?.startsWith('video/mp4')) throw Error();
    const blob = await response.blob();
    if (download !== controller || !film.open) return;
    source = localMovie = URL.createObjectURL(blob);
    download = null;
    playFilm();
  } catch {
    if (download === controller && film.open) message('Couldn’t load the film.', 'Try again');
  } finally {
    clearTimeout(timer);
    if (download === controller) download = null;
  }
}
video.addEventListener('playing', () => {
  if (!film.open || download) { video.pause(); return; }
  clearTimeout(watchdog);
  message();
});
video.addEventListener('error', fallback);
playerAction.addEventListener('click', () => {
  if (playerAction.textContent === 'Try again') fallback();
  else playFilm();
});
find('.watch').addEventListener('click', () => {
  film.showModal();
  if (download) return;
  if (video.error) fallback();
  else playFilm();
});
find('.dismiss').addEventListener('click', () => film.close());
film.addEventListener('click', event => {
  if (event.target === film) film.close();
});
film.addEventListener('close', () => {
  ++attempt;
  clearTimeout(watchdog);
  if (download) download.abort();
  download = null;
  video.pause();
  message();
});
