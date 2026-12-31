import { compile } from './wajeez.js';

const STRINGS = {
  ar: {
    install: 'ثبّتها',
    eyebrow: 'مجاني · بدون مفتاح · بدون سيرفر',
    h1a: 'قولها على راحتك،',
    h1b: 'وابعتها باختصار.',
    heroSub: 'بالعربي المصري، بالفصحى، أو بإنجليزي على قدك. تكتب أو تتكلم، وتاخد برومبت واحد نظيف، مع عدد التوكنز قبل وبعد، والموديل اللي ينفع للمهمة.',
    cta: 'جرّبها دلوقتي',
    heroNote: 'مفيش تسجيل ومفيش مفتاح. كل حاجة بتحصل على جهازك.',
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
    matters: 'التوفير الأكبر مش في عدد التوكنز: البرومبت الغامض بيجيب إجابة غلط وإعادة، والمنظم مبيجيبش. الرقم اللي فوق مقاس، ومش مخترع.',
    howTitle: 'بتشتغل إزاي',
    how1t: 'اكتب أو اتكلم',
    how1d: 'بالعربي أو الإنجليزي، وبالطريقة اللي بتحبها. مفيش قواعد.',
    how2t: 'بنشيل الحشو',
    how2d: 'التحيات والتكرار والكلام الزيادة بيتشالوا، والمصطلح الإنجليزي الصح بيتحط مكان المصري.',
    how3t: 'تاخد برومبت',
    how3d: 'برومبت واحد منظم، وعدد التوكنز قبل وبعد، والموديل المناسب مع سبب اختياره.',
    proofLabel: 'من تجربة حقيقية',
    proofNote: 'توكن، بعد ما اتشال ١٧ حشو و٥ مصطلحات اتظبطت',
    qaTitle: 'أسئلة سريعة',
    q1: 'مجاني؟', a1: 'أيوه، ومفيش نسخة مدفوعة ولا اشتراك.',
    q2: 'محتاج مفتاح أو حساب؟', a2: 'لأ. مفيش API ولا تسجيل ولا سيرفر.',
    q3: 'كلامي بيروح فين؟', a3: 'مكانش. كل الحساب بيحصل جوه المتصفح، ومفيش أي طلب بيتطلع بره.',
    footer: 'أوفلاين · بدون مفتاح · بدون سيرفر',
    noSpeech: 'المتصفح ده مش بيدعم الصوت، اكتب عادي.',
    perm: 'محتاج إذن الميكروفون',
    empty: 'اكتب حاجة الأول',
    failed: 'حصلت مشكلة، جرّب تاني',
    switchTo: 'English',
    fieldLabels: { Role: 'الدور', Task: 'المطلوب', Constraints: 'الشروط', Output: 'الناتج', Success: 'معايير النجاح', Example: 'مثال' },
  },
  en: {
    install: 'Install',
    eyebrow: 'Free · no key · no server',
    h1a: 'Say it messy,',
    h1b: 'send it lean.',
    heroSub: 'Egyptian Arabic, Modern Standard, or English you never cleaned up. Type or speak, and get one clean prompt with the token count before and after, and the model that fits the task.',
    cta: 'Try it now',
    heroNote: 'No sign-up, no key. Everything happens on your device.',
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
    matters: 'The bigger saving is not the token count: a vague prompt buys a wrong answer and a retry, a structured one does not. The number above is measured, not invented.',
    howTitle: 'How it works',
    how1t: 'Type or speak',
    how1d: 'Arabic or English, however you actually talk. No rules.',
    how2t: 'The noise goes',
    how2d: 'Greetings, repetition and filler come out, and the Egyptian tech word becomes the English term the industry uses.',
    how3t: 'One prompt',
    how3d: 'A structured prompt, the token count before and after, and the model that fits with the reason.',
    proofLabel: 'From a real run',
    proofNote: 'tokens, after 17 filler phrases and 5 glossary terms were fixed',
    qaTitle: 'Quick questions',
    q1: 'Is it free?', a1: 'Yes, and there is no paid tier or subscription.',
    q2: 'Do I need a key or an account?', a2: 'No. No API, no sign-up, no server.',
    q3: 'Where does my text go?', a3: 'Nowhere. All of it runs inside the browser, and no request leaves the page.',
    footer: 'offline · no key · no server',
    noSpeech: 'This browser has no speech support. Typing works fine.',
    perm: 'Microphone permission is needed',
    empty: 'Type something first',
    failed: 'Something went wrong, try again',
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
  install: $('install'), top: document.querySelector('.top'), inputCard: document.querySelector('.input'),
};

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
  el.why.textContent = result.recommendation.why;
  el.why.dir = 'auto';
  el.copy.textContent = t('copy');
  el.copy.classList.remove('done');

  el.result.hidden = false;
  el.result.classList.remove('pop');
  void el.result.offsetWidth;
  el.result.classList.add('pop');

  if (scroll && window.innerWidth < 900) {
    el.result.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }
}

function submit() {
  const value = el.text.value.trim();
  if (!value) {
    el.hint.textContent = t('empty');
    el.text.focus();
    return;
  }
  try {
    paint(compile(value));
  } catch (error) {
    el.hint.textContent = t('failed');
    console.error(error);
  }
}

// ---------------------------------------------------------------- input

function grow() {
  el.text.style.height = 'auto';
  el.text.style.height = Math.min(el.text.scrollHeight, 220) + 'px';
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
  ar: 'بص يا معلم انا عندي مشروع صغير كده عبارة عن سكربت بايثون بيقرا شيت اكسيل فيه بيانات العملاء وانا عايزه ينضف البيانات دي يعني يشيل المسافات الزيادة ويرتب الارقام ويشيل التكرار وبعدين يطلعلي تقرير بسيط بالعربي بس مش عايزه يطول اوي يعني صفحة واحدة كفاية وكمان لو فيه ايميل غلط يقولي عليه وبلاش تستخدم مكتبات كتير ولو سمحت متكتبش شرح زيادة انا عايز الكود بس وشكرا',
  en: 'hey so basically i was wondering if you could maybe help me write a python script that reads an excel file with customer data and cleans it up, like remove extra spaces, fix the numbers, remove duplicates, and then also give me a short report about it in english, one page max, and please do not use too many libraries, and honestly just give me the code, thanks so much',
};

const params = new URLSearchParams(location.search);
if (params.get('lang') === 'en') lang = 'en';

const draft = localStorage.getItem('wajeez.draft');
if (draft) el.text.value = draft;
grow();
applyLanguage();

if (params.has('demo')) {
  el.text.value = SAMPLE[lang];
  grow();
  try { paint(compile(el.text.value), { scroll: false }); } catch (error) { console.error(error); }
} else if (params.get('q')) {
  el.text.value = params.get('q');
  grow();
  try { paint(compile(el.text.value), { scroll: false }); } catch (error) { console.error(error); }
}
