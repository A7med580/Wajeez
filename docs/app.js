import { compile, estimateTokens } from './wajeez.js';

const STRINGS = {
  ar: {
    install: 'ثبّتها على جهازك',
    eyebrow: 'مجاني · بدون حساب · بدون سيرفر',
    h1a: 'قولها على راحتك،',
    h1b: 'وابعتها باختصار.',
    heroSub: 'بالعربي المصري، بالفصحى، أو بإنجليزي على قدك. تكتب أو تتكلم، وتاخد برومبت واحد نظيف، مع عدد التوكنز قبل وبعد، والموديل اللي ينفع للمهمة.',
    cta: 'جرّبها دلوقتي',
    heroNote: 'مفيش تسجيل. من غير مفتاح بيطلع عربي، وبمفتاح مجاني بيطلع إنجليزي.',
    label: 'اكتب طلبك',
    ph: 'مثال: عايز أعمل صفحة لعيادة، تكون بسيطة وتشتغل على الموبايل...',
    go: 'اختصر',
    goListening: 'خلصت، اختصر',
    listening: 'بسمعك…',
    hint: 'أو اكتب عادي',
    resultTitle: 'البرومبت الجاهز',
    before: 'قبل',
    after: 'بعد',
    tokens: 'توكن',
    savedLabel: 'وفّرت',
    modelLabel: 'الموديل المناسب',
    copy: 'انسخ',
    copied: 'اتنسخ ✓',
    reset: 'من الأول',
    matters: 'التوفير الحقيقي مش في عدد التوكنز: البرومبت الغامض بيرجع بإجابة غلط فتطلب تاني، والمنظم بيوصل من أول مرة. والرقم اللي فوق مقاس، مش مخترع.',
    howTitle: 'بتشتغل إزاي',
    how1t: 'اكتب أو اتكلم',
    how1d: 'بالعربي أو الإنجليزي، وبالطريقة اللي بتحبها. مفيش قواعد.',
    how2t: 'راجع قبل ما يتقفل',
    how2d: 'النص اللي اتسمع بيظهرلك، تعدله أو تسجله تاني، وما بيتقفلش غير لما توافق.',
    how3t: 'تاخد برومبت',
    how3d: 'برومبت واحد منظم، وعدد التوكنز قبل وبعد، والموديل المناسب مع سبب اختياره.',
    proofLabel: 'من تجربة حقيقية',
    proofNote: 'نفس الطلب: اتشال منه ١٧ حشوة، والقيود والمخرجات اتفصلوا في سطور لوحدهم.',
    qaTitle: 'أسئلة سريعة',
    q1: 'مجاني؟', a1: 'أيوه، ومفيش نسخة مدفوعة ولا اشتراك.',
    q2: 'محتاج مفتاح أو حساب؟', a2: 'مش لازم. التطبيق شغال من غير مفتاح. لو عايز البرومبت يطلع إنجليزي، بتحط مفتاح Groq المجاني مرة واحدة وبيتخزن على جهازك.',
    q3: 'كلامي بيروح فين؟', a3: 'من غير مفتاح، مفيش أي طلب بيطلع من جهازك. لو حطيت مفتاح، كلامك بيروح لـ Groq عشان يكتب البرومبت، وبس.',
    footer: 'أوفلاين · بدون حساب · بدون سيرفر',
    noSpeech: 'المتصفح ده مش بيدعم الصوت، اكتب عادي.',
    perm: 'محتاج إذن الميكروفون',
    empty: 'اكتب حاجة الأول',
    failed: 'حصلت مشكلة، جرّب تاني',
    reviewTitle: 'ده اللي سمعته.',
    reviewNote: 'عدّله فوق لو محتاج، أو سجّل تاني.',
    again: 'سجّل تاني',
    confirm: 'تمام، اختصر',
    working: 'بيكتبها بالإنجليزي…',
    writerLocal: 'دي النسخة من غير مفتاح، وبالتالي عربي. حط مفتاح تحت وهيطلع إنجليزي.',
    writerModel: 'مكتوب بالإنجليزي · ',
    keySave: 'احفظ',
    keyBad: 'المفتاح مش مقبول، اتأكد منه',
    switchTo: 'English',
    fieldLabels: { Role: 'الدور', Task: 'المطلوب', Constraints: 'الشروط', Output: 'الناتج', Success: 'معايير النجاح', Example: 'مثال' },
  },
  en: {
    install: 'Install on your device',
    eyebrow: 'Free · no account · no server',
    h1a: 'Say it messy,',
    h1b: 'send it lean.',
    heroSub: 'Egyptian Arabic, Modern Standard, or English you never cleaned up. Type or speak, and get one clean prompt with the token count before and after, and the model that fits the task.',
    cta: 'Try it now',
    heroNote: 'No sign-up. With no key the prompt comes out Arabic; a free key makes it English.',
    label: 'Write your request',
    ph: 'e.g. I need a page for a clinic, simple, and it has to work on mobile...',
    go: 'Condense',
    goListening: 'Done, condense',
    listening: 'Listening…',
    hint: 'or just type',
    resultTitle: 'Your prompt',
    before: 'Before',
    after: 'After',
    tokens: 'tokens',
    savedLabel: 'Saved',
    modelLabel: 'Model that fits',
    copy: 'Copy',
    copied: 'Copied ✓',
    reset: 'Start over',
    matters: 'The real saving is not the token count: a vague prompt comes back wrong and you ask again, while a structured one lands the first time. The number above is measured, not invented.',
    howTitle: 'How it works',
    how1t: 'Type or speak',
    how1d: 'Arabic or English, however you actually talk. No rules.',
    how2t: 'Review before it locks',
    how2d: 'What was heard shows up for you to edit or record again, and nothing is final until you confirm.',
    how3t: 'One prompt',
    how3d: 'A structured prompt, the token count before and after, and the model that fits with the reason.',
    proofLabel: 'From a real run',
    proofNote: 'The same request: 17 filler phrases removed, and the constraints and the deliverable pulled out into their own lines.',
    qaTitle: 'Quick questions',
    q1: 'Is it free?', a1: 'Yes, and there is no paid tier or subscription.',
    q2: 'Do I need a key or an account?', a2: 'Not to use it. The app runs with no key. If you want the prompt written in English, you add a free Groq key once and it stays on your device.',
    q3: 'Where does my text go?', a3: 'With no key, nothing leaves your device. With a key, your words go to Groq so it can write the prompt, and nowhere else.',
    footer: 'offline · no account · no server',
    noSpeech: 'This browser has no speech support. Typing works fine.',
    perm: 'Microphone permission is needed',
    empty: 'Type something first',
    failed: 'Something went wrong, try again',
    reviewTitle: 'This is what I heard.',
    reviewNote: 'Edit it above if you need to, or record again.',
    again: 'Record again',
    confirm: 'Good, condense',
    working: 'Writing it in English…',
    writerLocal: 'This is the no-key version, so it is in Arabic. Add a key below and it comes out in English.',
    writerModel: 'Written in English · ',
    keySave: 'Save',
    keyBad: 'That key was refused, check it',
    switchTo: 'ع',
    fieldLabels: {},
  },
};

const $ = (id) => document.getElementById(id);
const el = {
  form: $('form'), text: $('text'), go: $('go'), mic: $('mic'), hint: $('hint'),
  result: $('result'), fields: $('fields'), before: $('before'), after: $('after'),
  saved: $('saved'), model: $('model'), provider: $('provider'), why: $('why'),
  copy: $('copy'), reset: $('reset'), lang: $('lang'), recPill: $('rec-pill'),
  install: $('install'), top: document.querySelector('.top'), inputCard: document.querySelector('.tool'),
  review: $('review'), again: $('again'), confirm: $('confirm'), writer: $('writer'),
  keyrow: $('keyrow'), key: $('key'), savekey: $('savekey'),
};

// The one model call the app can make. Free tier, no card, and the key lives in
// this browser only: the site is public, so a key in the repo would be public too.
const LLM = {
  url: 'https://api.groq.com/openai/v1/chat/completions',
  model: 'openai/gpt-oss-20b',
  name: 'Groq · gpt-oss-20b',
  system: [
    'You rewrite a messy request as one clean, lean prompt in English, for an AI assistant to act on.',
    'Write every line as a complete sentence: "You are a senior Python developer." not "Role: Python Developer".',
    'Keep every requirement, constraint, name, number, file name and technical term the person stated, in their own sense.',
    'Never add a requirement, library, tool, file or number the person did not name. If they did not name a library, do not name one.',
    'Drop greetings, filler, hedging, repetition and thanks.',
    'Output only the prompt, as labelled lines: Role, Task, Constraints, Output, Done when.',
    'Leave out a label when the person said nothing for it.',
    'Under 120 words. No preamble, no explanation, no markdown fences.',
  ].join(' '),
};

const getKey = () => localStorage.getItem('wajeez.key') || '';

let lang = localStorage.getItem('wajeez.lang') === 'en' ? 'en' : 'ar';
let lastResult = null;
let recognition = null;
let listening = false;
let installPrompt = null;

const t = (key) => STRINGS[lang][key];

// ---------------------------------------------------------------- language

function applyLanguage() {
  const strings = STRINGS[lang];
  document.documentElement.lang = lang;
  document.documentElement.dir = lang === 'ar' ? 'rtl' : 'ltr';
  document.title = lang === 'ar'
    ? 'wajeez — قولها على راحتك، وابعتها باختصار'
    : 'wajeez — say it messy, send it lean';
  for (const node of document.querySelectorAll('[data-i18n]')) {
    const value = strings[node.dataset.i18n];
    if (value) node.textContent = value;
  }
  for (const node of document.querySelectorAll('[data-i18n-ph]')) {
    node.placeholder = strings[node.dataset.i18nPh] || '';
  }
  el.lang.textContent = strings.switchTo;
  el.lang.setAttribute('aria-label', lang === 'ar' ? 'Switch to English' : 'التبديل للعربية');
  if (!recognition) {
    el.mic.hidden = true;
    el.hint.textContent = strings.noSpeech;
  } else if (!listening) {
    el.hint.textContent = strings.hint;
    el.go.textContent = strings.go;
  }
  if (lastResult) paintFields(lastResult);
}

// ---------------------------------------------------------------- result

function parseFields(prompt) {
  const fields = [];
  for (const raw of prompt.split('\n')) {
    const line = raw.trim();
    if (!line) continue;
    const match = line.match(/^([^:：]{2,40})[:：]\s*(.+)$/);
    if (match) {
      fields.push({ label: match[1].trim(), value: match[2].trim() });
    } else if (fields.length) {
      fields[fields.length - 1].value += ' ' + line;
    } else {
      fields.push({ label: '', value: line });
    }
  }
  return fields;
}

function paintFields(result) {
  const table = STRINGS[lang].fieldLabels || {};
  const arabic = Boolean(result.analysis && result.analysis.isArabic);
  el.fields.textContent = '';
  for (const field of parseFields(result.prompt)) {
    const box = document.createElement('div');
    box.className = 'field';
    if (field.label) {
      const label = document.createElement('span');
      label.className = 'micro';
      label.textContent = table[field.label] || field.label;
      box.appendChild(label);
    }
    const value = document.createElement('p');
    value.textContent = field.value;
    value.dir = 'auto';
    if (arabic) value.classList.add('rtl');
    box.appendChild(value);
    el.fields.appendChild(box);
  }
}

function tween(node, from, to) {
  node.textContent = to; // correct even if the animation never runs
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const start = performance.now();
  const span = Math.max(1, to - from);
  const duration = Math.min(520, 220 + span * 2);
  const step = (now) => {
    const progress = Math.min(1, (now - start) / duration);
    const eased = 1 - Math.pow(1 - progress, 3);
    node.textContent = Math.round(from + span * eased);
    if (progress < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
  setTimeout(() => { node.textContent = to; }, duration + 80);
}

function paint(result, { scroll = true } = {}) {
  const previous = lastResult;
  lastResult = result;
  paintFields(result);

  tween(el.before, previous ? previous.before : 0, result.before);
  tween(el.after, previous ? previous.after : 0, result.after);
  el.saved.textContent = `${Math.round(result.savedPercent)}%`;

  el.model.textContent = result.recommendation.model;
  el.provider.textContent = result.recommendation.provider;
  const rec = result.recommendation || {};
  el.why.textContent = lang === 'ar' && rec.whyAr ? rec.whyAr : (rec.why || '');
  el.why.dir = 'auto';
  el.copy.textContent = t('copy');
  el.copy.classList.remove('done');

  if (el.writer) {
    if (result.writer === 'model') el.writer.textContent = t('writerModel') + (result.writerName || LLM.name);
    else el.writer.textContent = t('writerLocal');
    el.writer.dir = 'auto';
  }

  el.result.hidden = false;
  el.result.classList.remove('pop');
  void el.result.offsetWidth;
  el.result.classList.add('pop');

  if (scroll && window.innerWidth < 900) {
    el.result.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }
}

function submit() {
  return run(false);
}

function withPrompt(result, prompt) {
  const after = estimateTokens(prompt);
  const saved = result.before - after;
  return {
    ...result,
    prompt,
    after,
    saved,
    savedPercent: result.before > 0 ? Math.round((saved * 1000) / result.before) / 10 : 0,
  };
}

async function llmCompile(text, key) {
  const response = await fetch(LLM.url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${key}` },
    body: JSON.stringify({
      model: LLM.model,
      temperature: 0.2,
      max_tokens: 600,
      messages: [
        { role: 'system', content: LLM.system },
        { role: 'user', content: text },
      ],
    }),
  });
  if (!response.ok) {
    const body = await response.text().catch(() => '');
    throw new Error(`groq ${response.status} ${body.slice(0, 120)}`);
  }
  const data = await response.json();
  const prompt = (data.choices && data.choices[0] && data.choices[0].message
    ? data.choices[0].message.content
    : '').trim();
  if (!prompt) throw new Error('groq returned nothing');
  return prompt;
}

async function run(fromConfirm) {
  const value = el.text.value.trim();
  if (!value) {
    el.hint.textContent = t('empty');
    el.text.focus();
    return;
  }
  showReview(false);

  let local;
  try {
    local = compile(value, { shape: 'ar' });
  } catch (error) {
    el.hint.textContent = t('failed');
    console.error(error);
    return;
  }

  const key = getKey();
  if (!key) {
    paint({ ...local, writer: 'local' });
    el.keyrow.hidden = false;
    return;
  }

  const label = el.go.textContent;
  el.go.disabled = true;
  el.go.textContent = t('working');
  try {
    const english = await llmCompile(value, key);
    paint({ ...withPrompt(local, english), writer: 'model', writerName: LLM.name });
    el.keyrow.hidden = true;
  } catch (error) {
    console.error(error);
    paint({ ...local, writer: 'local', writerFailed: true });
    el.keyrow.hidden = false;
    el.hint.textContent = t('keyBad');
  } finally {
    el.go.disabled = false;
    el.go.textContent = fromConfirm ? t('go') : (label || t('go'));
  }
}

// ---------------------------------------------------------------- input

function grow() {
  el.text.style.height = 'auto';
  el.text.style.height = Math.min(el.text.scrollHeight + 18, 520) + 'px';
}

el.form.addEventListener('submit', (event) => {
  event.preventDefault();
  submit();
});

el.text.addEventListener('keydown', (event) => {
  if ((event.metaKey || event.ctrlKey) && event.key === 'Enter') {
    event.preventDefault();
    submit();
  }
});

el.text.addEventListener('input', () => {
  localStorage.setItem('wajeez.draft', el.text.value);
  grow();
});

function showReview(on) {
  el.review.hidden = !on;
  const actions = el.form.querySelector('.input-actions');
  if (actions) actions.hidden = on;
}

el.again.addEventListener('click', () => {
  showReview(false);
  el.text.value = '';
  localStorage.setItem('wajeez.draft', '');
  grow();
  if (recognition) el.mic.click();
});

el.confirm.addEventListener('click', () => {
  run(true);
});

el.savekey.addEventListener('click', () => {
  const value = el.key.value.trim();
  if (!value) return;
  localStorage.setItem('wajeez.key', value);
  el.key.value = '';
  el.keyrow.hidden = true;
  el.hint.textContent = t('hint');
  if (el.text.value.trim()) run(true);
});

el.copy.addEventListener('click', async () => {
  const text = lastResult ? lastResult.prompt : '';
  try {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      await navigator.clipboard.writeText(text);
    } else {
      const scratch = document.createElement('textarea');
      scratch.value = text;
      scratch.setAttribute('readonly', '');
      scratch.style.position = 'fixed';
      scratch.style.opacity = '0';
      document.body.appendChild(scratch);
      scratch.select();
      document.execCommand('copy');
      document.body.removeChild(scratch);
    }
    el.copy.textContent = t('copied');
    el.copy.classList.add('done');
    setTimeout(() => {
      el.copy.textContent = t('copy');
      el.copy.classList.remove('done');
    }, 1600);
  } catch (error) {
    el.hint.textContent = t('failed');
  }
});

el.reset.addEventListener('click', () => {
  el.text.value = '';
  localStorage.removeItem('wajeez.draft');
  lastResult = null;
  el.result.hidden = true;
  grow();
  el.text.focus();
});

el.lang.addEventListener('click', () => {
  lang = lang === 'ar' ? 'en' : 'ar';
  localStorage.setItem('wajeez.lang', lang);
  applyLanguage();
  if (listening && recognition) recognition.lang = lang === 'ar' ? 'ar-EG' : 'en-US';
});

// ---------------------------------------------------------------- voice

const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

function setListening(on) {
  listening = on;
  el.mic.classList.toggle('listening', on);
  el.inputCard.classList.toggle('listening', on);
  el.recPill.hidden = !on;
  el.go.textContent = on ? t('goListening') : t('go');
  if (on) el.hint.textContent = '';
}

if (SpeechRecognition) {
  el.mic.hidden = false;
  recognition = new SpeechRecognition();
  recognition.continuous = false;
  recognition.interimResults = true;
  recognition.lang = lang === 'ar' ? 'ar-EG' : 'en-US';

  recognition.addEventListener('result', (event) => {
    let final = '';
    let interim = '';
    for (let i = event.resultIndex; i < event.results.length; i += 1) {
      const chunk = event.results[i][0].transcript;
      if (event.results[i].isFinal) final += chunk;
      else interim += chunk;
    }
    if (final) {
      el.text.value = (el.text.value ? el.text.value.trim() + ' ' : '') + final.trim();
      localStorage.setItem('wajeez.draft', el.text.value);
      grow();
    }
    if (interim) el.hint.textContent = interim;
  });

  recognition.addEventListener('end', () => {
    setListening(false);
    if (!el.hint.textContent) el.hint.textContent = t('hint');
    if (el.text.value.trim()) showReview(true);
  });

  recognition.addEventListener('error', (event) => {
    setListening(false);
    el.hint.textContent = event.error === 'not-allowed' ? t('perm') : t('noSpeech');
  });

  el.mic.addEventListener('click', () => {
    if (listening) {
      recognition.stop();
      return;
    }
    recognition.lang = lang === 'ar' ? 'ar-EG' : 'en-US';
    try {
      recognition.start();
      setListening(true);
    } catch (error) {
      el.hint.textContent = t('noSpeech');
    }
  });
} else {
  el.mic.hidden = true;
}

// ---------------------------------------------------------------- chrome

const revealTargets = document.querySelectorAll('.step, .proof, .qa details, .section-title');
for (const node of revealTargets) node.classList.add('reveal');

if ('IntersectionObserver' in window) {
  const observer = new IntersectionObserver((entries) => {
    for (const entry of entries) {
      if (entry.isIntersecting) {
        entry.target.classList.add('in');
        observer.unobserve(entry.target);
      }
    }
  }, { rootMargin: '0px 0px -8% 0px', threshold: 0.15 });
  for (const node of revealTargets) observer.observe(node);
} else {
  for (const node of revealTargets) node.classList.add('in');
}

window.addEventListener('scroll', () => {
  el.top.classList.toggle('scrolled', window.scrollY > 8);
}, { passive: true });

if ('serviceWorker' in navigator && location.protocol.startsWith('http')) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('sw.js').catch(() => {});
  });
}

window.addEventListener('beforeinstallprompt', (event) => {
  event.preventDefault();
  installPrompt = event;
  el.install.hidden = false;
});

el.install.addEventListener('click', async () => {
  if (!installPrompt) return;
  installPrompt.prompt();
  await installPrompt.userChoice;
  installPrompt = null;
  el.install.hidden = true;
});

// ---------------------------------------------------------------- boot

const SAMPLE = {
  ar: 'بص يا معلم انا عندي مشروع صغير كده عبارة عن سكربت بايثون بيقرا شيت إكسل فيه بيانات العملاء وانا عايزه ينضف البيانات دي يعني يشيل المسافات الزيادة ويرتب الأرقام ويشيل التكرار وبعدين يطلعلي تقرير بسيط بالعربي بس مش عايزه يطول اوي يعني صفحة واحدة كفاية وكمان لو فيه إيميل غلط يقولي عليه وبلاش تستخدم مكتبات كتير ولو سمحت متكتبش شرح زيادة انا عايز الكود بس وشكرا',
  en: 'hey so basically i was wondering if you could maybe help me write a python script that reads an excel file with customer data and cleans it up, like remove extra spaces, fix the numbers, remove duplicates, and then also give me a short report about it in english, one page max, and please do not use too many libraries, and honestly just give me the code, thanks so much',
};

const params = new URLSearchParams(location.search);
if (params.get('lang') === 'en') lang = 'en';

const draft = localStorage.getItem('wajeez.draft');
if (draft) el.text.value = draft;
grow();
// the field is measured before the Arabic font lands, so measure again after it does
if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => grow());
applyLanguage();

if (params.has('demo')) {
  el.text.value = SAMPLE[lang];
  grow();
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => grow());
  try { paint(compile(el.text.value, { shape: 'ar' }), { scroll: false }); } catch (error) { console.error(error); }
} else if (params.get('q')) {
  el.text.value = params.get('q');
  grow();
  try { paint(compile(el.text.value, { shape: 'ar' }), { scroll: false }); } catch (error) { console.error(error); }
}
