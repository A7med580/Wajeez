// The wajeez engine, ported to JavaScript so the whole tool runs in the browser
// with no server, no key and no network. The Python package is the source of
// truth; web/data.js is generated from it and web/test/conformance.mjs checks
// that this file still agrees with it.

import { DATA } from './data.js';

const AR = '\\u0600-\\u06FF\\u0750-\\u077F\\u08A0-\\u08FF\\uFB50-\\uFDFF\\uFE70-\\uFEFF';
const BOUND_L = '(?<![\\w' + AR + '])';
const BOUND_R = '(?![\\w' + AR + '])';
const STRIP = ' \u060C,;:-\u2013.';

// ---------------------------------------------------------------- helpers

export function escapeRe(value) {
  return value.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

function alt(items) {
  return items
    .slice()
    .sort((a, b) => b.length - a.length)
    .map(escapeRe)
    .join('|');
}

function bounded(phrasePattern) {
  return '(?:^|(?<=[\\s\\u060C]))(?:\\u0648\\s*)?(?:' + phrasePattern + ')' + BOUND_R;
}

function stripChars(value, chars = STRIP) {
  let start = 0;
  let end = value.length;
  while (start < end && chars.includes(value[start])) start += 1;
  while (end > start && chars.includes(value[end - 1])) end -= 1;
  return value.slice(start, end);
}

// Python's re.sub replaces every occurrence; String.replace does not unless the
// regex is global, so this always builds a global copy.
function subn(re, replacement, text) {
  const flags = re.flags.includes('g') ? re.flags : re.flags + 'g';
  const global = new RegExp(re.source, flags);
  const matches = text.match(global);
  if (!matches) return [text, 0];
  return [text.replace(global, replacement), matches.length];
}

// ---------------------------------------------------------------- tokens

const CHARS_PER_TOKEN = { latin: 4.0, arabic: 2.0, digit: 3.0 };
const PUNCT_COST = 0.5;
const AR_CHAR = new RegExp('[' + AR + ']');
const LATIN_CHAR = /[A-Za-z]/;
const DIGIT = /\d/;
const CHUNK = new RegExp(
  "[A-Za-z]+(?:['\u2019][A-Za-z]+)*" + '|\\d+(?:[.,]\\d+)*' + '|[' + AR + ']+' + '|\\S',
  'g'
);

export function estimateTokens(text) {
  if (!text) return 0;
  let total = 0;
  const chunks = String(text).match(CHUNK) || [];
  for (const chunk of chunks) {
    if (AR_CHAR.test(chunk)) {
      total += Math.max(1, Math.ceil(chunk.length / CHARS_PER_TOKEN.arabic));
    } else if (LATIN_CHAR.test(chunk)) {
      total += Math.max(1, Math.ceil(chunk.length / CHARS_PER_TOKEN.latin));
    } else if (DIGIT.test(chunk)) {
      total += Math.max(1, Math.ceil(chunk.length / CHARS_PER_TOKEN.digit));
    } else {
      total += PUNCT_COST;
    }
  }
  return Math.ceil(total);
}

// ---------------------------------------------------------------- text

const TASHKEEL = /[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]/g;
const SENTENCE_END = /(?<=[.!?\u061F\u3002])\s+|\n+|\s*[\u061B]\s*/;
const CLAUSE_SPLIT = new RegExp(
  '\\s*[\\u060C,]\\s*' +
    '|\\s+(?=(?:\\u0648|\\u0623\\u0648|\\u062B\\u0645)\\s)' +
    '|\\s+(?=(?:\\u0639\\u0634\\u0627\\u0646|\\u0644\\u0623\\u0646|\\u0644\\u0627\\u0646|\\u0628\\u0633\\u0628\\u0628|because|so that)\\s)'
);

export function stripTashkeel(text) {
  return String(text || '').replace(TASHKEEL, '');
}

export function normalize(text) {
  let value = stripTashkeel(text || '');
  value = value.replace(/\u00a0/g, ' ').replace(/\r\n/g, '\n').replace(/\r/g, '\n');
  value = value.replace(/[ \t]+/g, ' ');
  value = value.replace(/ *\n */g, '\n');
  value = value.replace(/([\u061F!?.,:;])\1+/g, '$1');
  value = value.replace(/\.{3,}/g, '\u2026');
  value = value.replace(/ +([\u060C\u061B.,!?\u061F:;)])/g, '$1');
  value = value.replace(/([(\[]) +/g, '$1');
  return value.trim();
}

export function splitSentences(text) {
  const value = String(text || '').trim();
  if (!value) return [];
  return value.split(SENTENCE_END).map((part) => part.trim()).filter(Boolean);
}

export function splitClauses(sentence) {
  return String(sentence || '')
    .split(CLAUSE_SPLIT)
    .map((part) => stripChars(part.trim(), ' .'))
    .filter(Boolean);
}

export function words(text) {
  return String(text || '').match(/[^\s]+/g) || [];
}

export function detectLanguage(text) {
  const value = String(text || '');
  const arabic = (value.match(new RegExp('[' + AR + ']', 'g')) || []).length;
  const latin = (value.match(/[A-Za-z]/g) || []).length;
  const total = arabic + latin;
  if (total === 0) return 'unknown';
  const share = arabic / total;
  if (share >= 0.8) return 'ar';
  if (share <= 0.15) return 'en';
  return 'mixed';
}

export function detectDialect(text) {
  const value = String(text || '');
  let eg = 0;
  for (const marker of DATA.lists.egyptian) if (value.includes(marker)) eg += 1;
  let msa = 0;
  for (const marker of DATA.lists.msa) if (value.includes(marker)) msa += 1;
  if (eg === 0 && msa === 0) return 'unknown';
  return eg >= msa ? 'egyptian' : 'msa';
}

// ---------------------------------------------------------------- compress

const GREETING = new RegExp('^(?:' + alt(DATA.lists.greetings) + ')\\s*[\\u060C,:;\\-\\u2013]?\\s*', 'i');
const VOCATIVE = new RegExp('^\\u064A\\u0627\\s+[\\w' + AR + ']+\\s*[\\u060C,:;]?\\s*');
const OPENER = /^(?:so|well|ok|okay|hmm|now|alright)\s*[,\s]\s*/i;
const POLITE = new RegExp(bounded(alt(DATA.lists.polite)), 'i');
const THANKS = new RegExp('[\\s\\u060C,]*' + bounded(alt(DATA.lists.thanks)) + '\\s*[.!?\\u061F]?\\s*$', 'i');
// A connector between clauses carries no meaning, but deleting it glues the
// clauses together. A comma keeps the seam.
const CONNECTOR = /(?<=[\s\u060C])(?:\u064A\u0639\u0646\u064A|\u0648\u0628\u0639\u062F\u064A\u0646|\u0628\u0639\u062F\u064A\u0646|\u0648\u0643\u0645\u0627\u0646|\u0643\u0645\u0627\u0646|\u0628\u0639\u062F \u0643\u062F\u0647|\u0648\u0628\u0639\u062F \u0643\u062F\u0647|\u0628\u0639\u062F \u0630\u0644\u0643)\s+/g;

const WISH = new RegExp('(?<!\\u0645\\u0634 )' + bounded(alt(DATA.lists.wish)), 'i');
const WEAK = new RegExp(bounded(alt(DATA.lists.weak)) + '(?:\\s+\\u0648(?=[' + AR + ']))?', 'i');
const FILLER = new RegExp(bounded(alt(DATA.lists.filler)), 'i');
const TRAILING_VOCATIVE = new RegExp('[\\s\\u060C,]+\\u064A\\u0627\\s+[^\\s\\u060C.!?]+[\\s\\u060C.]*$');
const TRAILING_NOISE = /(?:\s+(?:\u0623\u0648\u064A|\u0627\u0648\u064A|\u062E\u0627\u0644\u0635|\u0643\u0641\u0627\u064A\u0629))+\s*$/;
const TRAILING_CONJ = /(?:\s+(?:\u0648|and|\u062B\u0645))+\s*[.\u060C,]?\s*$/;
const SPACES = /\s{2,}/g;

const CONTENT = /\p{L}{3,}/gu;
const STOPWORDS = new Set([
  'the', 'and', 'for', 'with', 'that', 'this', 'from', 'your', 'you', 'are',
  'من', 'على', 'في', 'عن', 'إلى', 'الى', 'هذا', 'هذه', 'التي', 'الذي',
]);

export function contentWords(sentence) {
  return (String(sentence || '').match(CONTENT) || []).filter(
    (word) => !STOPWORDS.has(word.toLowerCase())
  );
}

export function stripFiller(text) {
  text = String(text || '').replace(CONNECTOR, '\u060C ');
  let removed = 0;
  const out = [];
  for (let sentence of splitSentences(text)) {
    const original = sentence;
    for (let pass = 0; pass < 3; pass += 1) {
      let [next, n] = subn(GREETING, '', sentence);
      let [after, m] = subn(VOCATIVE, '', next);
      const [third, k] = subn(OPENER, '', after);
      m += k;
      sentence = third;
      if (n + m === 0) break;
    }
    for (let pass = 0; pass < 2; pass += 1) {
      sentence = sentence.replace(TRAILING_VOCATIVE, '');
      const [wished, w] = subn(WISH, '\u060C ', sentence);
      sentence = wished;
      removed += w;
      for (const pattern of [POLITE, THANKS, WEAK, FILLER]) {
        const [next, n] = subn(pattern, '', sentence);
        sentence = next;
        removed += n;
      }
      sentence = sentence.replace(/\u060C(?:\s*\u060C)+/g, '\u060C');
    }
    sentence = sentence.replace(SPACES, ' ');
    sentence = stripChars(sentence);
    sentence = sentence.replace(TRAILING_NOISE, '');
    sentence = stripChars(sentence.replace(TRAILING_CONJ, ''));
    if (sentence !== original && !sentence) removed += 1;
    if (sentence) out.push(sentence);
  }
  return [out.join(' ').trim(), removed];
}

export function collapseRepeats(text) {
  let count = 0;
  let value = text;
  const patterns = [
    new RegExp('(?<![\\w' + AR + '])(\\S+(?:\\s+\\S+){0,2})\\s+\\1(?![\\w' + AR + '])', 'i'),
    new RegExp('(?<![\\w' + AR + '])(\\w+)\\s+\\1(?![\\w' + AR + '])', 'i'),
  ];
  for (const pattern of patterns) {
    for (let pass = 0; pass < 5; pass += 1) {
      const [next, n] = subn(pattern, '$1', value);
      value = next;
      count += n;
      if (n === 0) break;
    }
  }
  return [value, count];
}

export function dropRepeatedSentences(sentences) {
  const kept = [];
  const keptSets = [];
  let dropped = 0;
  for (const sentence of sentences) {
    const set = new Set(contentWords(sentence).map((word) => word.toLowerCase()));
    if (set.size < 2) {
      if (kept.length === 0) kept.push(sentence);
      else dropped += 1;
      continue;
    }
    let duplicate = false;
    for (const existing of keptSets) {
      let overlap = 0;
      for (const word of set) if (existing.has(word)) overlap += 1;
      const union = set.size + existing.size - overlap;
      if (union && overlap / union >= 0.75) {
        duplicate = true;
        break;
      }
    }
    if (duplicate) {
      dropped += 1;
      continue;
    }
    kept.push(sentence);
    keptSets.push(set);
  }
  return [kept, dropped];
}

export function compress(text) {
  const cleaned = normalize(text);
  const [withoutFiller, fillerCount] = stripFiller(cleaned);
  const [withoutRepeats, repeatCount] = collapseRepeats(withoutFiller);
  const [sentences, dropped] = dropRepeatedSentences(splitSentences(withoutRepeats));
  const final = sentences.join(' ').trim() || withoutRepeats.trim() || cleaned.trim();
  return {
    text: final,
    sentences,
    removedFiller: fillerCount,
    removedSentences: dropped,
    collapsedRepeats: repeatCount,
    get removedTotal() {
      return this.removedFiller + this.removedSentences + this.collapsedRepeats;
    },
  };
}

// ---------------------------------------------------------------- glossary

const GLOSSARY_PREFIX = '(?:\\u0627\\u0644|\\u0628\\u0627\\u0644|\\u0644\\u0644|\\u0648\\u0627\\u0644|\\u0641\\u0627\\u0644|\\u0643\\u0627\\u0644)';
const PLURAL = ['\\u0627\\u062A', '\\u064A\\u0646'];
const OTHER = ['\\u0647\\u0627', '\\u0647\\u0645'];

function buildGlossary(terms) {
  const keys = Object.keys(terms).sort((a, b) => b.length - a.length);
  const pattern = new RegExp(
    BOUND_L +
      GLOSSARY_PREFIX +
      '?(' +
      keys.map(escapeRe).join('|') +
      ')(' +
      PLURAL.concat(OTHER).join('|') +
      ')?' +
      BOUND_R,
    'g'
  );
  return pattern;
}

export function applyGlossary(text, terms = DATA.glossary) {
  if (!text || !terms) return [text, []];
  const pattern = buildGlossary(terms);
  const applied = [];
  const out = String(text).replace(pattern, (match, arabic, ending) => {
    const english = terms[arabic] !== undefined ? terms[arabic] : arabic;
    let result = english;
    if (ending && PLURAL.includes(ending) && !/s$/i.test(english)) result = english + 's';
    applied.push([arabic, result]);
    return result;
  });
  return [out, applied];
}

// ---------------------------------------------------------------- analyze

const RESIDUE = new RegExp(
  '(?<![\\w' + AR + '])(?:\\u0628\\u0633|\\u0623\\u0648\\u064A|\\u0627\\u0648\\u064A|\\u0643\\u062F\\u0647|\\u0643\\u062F\\u0627|\\u064A\\u0639\\u0646\\u064A|\\u062E\\u0644\\u0627\\u0635|\\u0628\\u0635\\u0631\\u0627\\u062D\\u0629|\\u0643\\u0641\\u0627\\u064A\\u0629|\\u0639\\u0628\\u0627\\u0631\\u0629 \\u0639\\u0646)(?![\\w' + AR + '])'
);
const REASON_CLAUSE = /^(?:\u0639\u0634\u0627\u0646|\u0644\u0623\u0646|\u0644\u0627\u0646|\u0628\u0633\u0628\u0628|because|so that)\s/;
const CUT_CONNECTORS = [
  ' \u0639\u0634\u0627\u0646 ', ' \u0644\u0623\u0646 ', ' \u0644\u0627\u0646 ', ' \u0628\u0633\u0628\u0628 ',
  ' because ', ' so that ', ' so ', ' and ', ' \u0648 ', ' \u0648\u0644\u0627 ',
  ' \u0627\u0644\u0643\u0648\u062F ', ' code ',
];
const NUMBER_WORDS = { '\u0648\u0627\u062D\u062F\u0629': '1', '\u0648\u0627\u062D\u062F': '1', one: '1', two: '2', three: '3', four: '4', five: '5' };
const WORD_LIMIT = new RegExp(DATA.regex.wordLimit);
const PAGE_LIMIT = new RegExp(DATA.regex.pageLimit);
const PAGE_LIMIT_REV = new RegExp(DATA.regex.pageLimitRev);
const PROHIBITIONS = DATA.regex.prohibitions.map((source) => new RegExp(source, 'i'));
const LANG_OUT = DATA.regex.langOut.map(([source, lang]) => [new RegExp(source, 'i'), lang]);
const TONE = DATA.regex.tone.map(([source, value]) => [new RegExp(source, 'i'), value]);
const AUDIENCE = DATA.regex.audience.map(([source, value]) => [new RegExp(source, 'i'), value]);
const FORMATS = DATA.regex.formats.map(([source, label]) => [new RegExp(source, 'i'), label]);
const CONDITIONAL = /(?<![\w\u0600-\u06FF])(?:\u0644\u0648|\u0625\u0630\u0627|\u0627\u0630\u0627|\u0625\u0646|\u0627\u0646|\u0644\u0645\u0627|\u0628\u062d\u064a\u062b|\u0641\u064a \u062d\u0627\u0644|if|when|unless|in case)(?![\w\u0600-\u06FF])/gi;
const ENTITIES = DATA.regex.entities.map((source) => new RegExp(source, 'g'));

const wordPatterns = new Map();
function containsWord(text, phrase) {
  let pattern = wordPatterns.get(phrase);
  if (!pattern) {
    pattern = new RegExp(BOUND_L + '(?:' + escapeRe(phrase) + ')' + BOUND_R, 'i');
    wordPatterns.set(phrase, pattern);
  }
  return pattern.test(text);
}

function tidy(phrase) {
  let value = stripChars(phrase.trim());
  for (const connector of CUT_CONNECTORS) {
    if (value.includes(connector)) value = value.split(connector)[0].trim();
  }
  return stripChars(value.replace(RESIDUE, ''));
}

function dedupe(items) {
  const out = [];
  const seen = new Set();
  for (const item of items) {
    const key = item.trim();
    if (key && !seen.has(key)) {
      seen.add(key);
      out.push(key);
    }
  }
  return out;
}

function scoreTaskType(text) {
  const lowered = String(text).toLowerCase();
  let best = 'other';
  let bestScore = 0;
  for (const [type, keywords] of Object.entries(DATA.taskKeywords)) {
    let score = 0;
    for (const word of keywords) if (lowered.includes(word.toLowerCase())) score += 1;
    if (score > bestScore) {
      best = type;
      bestScore = score;
    }
  }
  return best;
}

export function analyze(text, compressedText = '') {
  const source = compressedText || text;
  const language = detectLanguage(text);
  const ar = language === 'ar' || language === 'mixed';
  const constraints = [];
  const prohibitions = [];
  const formats = [];
  const taskClauses = [];
  let langOut = '';

  for (const sentence of splitSentences(source)) {
    for (const clause of splitClauses(sentence)) {
      let remainder = clause;

      let match = remainder.match(WORD_LIMIT);
      if (match) {
        constraints.push(ar ? `\u062D\u062F \u0623\u0642\u0635\u0649 ${match[1]} \u0643\u0644\u0645\u0629` : `max ${match[1]} words`);
        remainder = remainder.replace(match[0], ' ');
      }

      match = remainder.match(PAGE_LIMIT) || remainder.match(PAGE_LIMIT_REV);
      if (match) {
        const count = NUMBER_WORDS[match[1]] || match[1];
        constraints.push(ar ? `${count} \u0635\u0641\u062D\u0629 \u0643\u062D\u062F \u0623\u0642\u0635\u0649` : `at most ${count} page(s)`);
        remainder = remainder.replace(match[0], ' ');
      }

      for (const marker of DATA.lists.short) {
        if (containsWord(remainder, marker)) {
          constraints.push(ar ? '\u0645\u062E\u062A\u0635\u0631' : 'short');
          remainder = remainder.replace(new RegExp(escapeRe(marker), 'gi'), ' ');
          break;
        }
      }
      for (const marker of DATA.lists.long) {
        if (containsWord(remainder, marker)) {
          constraints.push(ar ? '\u0645\u0641\u0635\u0644' : 'detailed');
          remainder = remainder.replace(new RegExp(escapeRe(marker), 'gi'), ' ');
          break;
        }
      }

      for (const [pattern, language2] of LANG_OUT) {
        if (pattern.test(remainder)) {
          langOut = language2;
          if (ar) constraints.push(language2 === 'ar' ? '\u0627\u0644\u0625\u062E\u0631\u0627\u062C \u0628\u0627\u0644\u0639\u0631\u0628\u064A\u0629' : '\u0627\u0644\u0625\u062E\u0631\u0627\u062C \u0628\u0627\u0644\u0625\u0646\u062C\u0644\u064A\u0632\u064A\u0629');
          else constraints.push(language2 === 'ar' ? 'output in Arabic' : 'output in English');
          remainder = remainder.replace(pattern, ' ');
        }
      }

      for (const [pattern, [, label]] of TONE) {
        if (pattern.test(remainder)) {
          constraints.push(ar ? '\u0627\u0644\u0646\u0628\u0631\u0629: ' + label : 'tone: ' + label);
          remainder = remainder.replace(pattern, ' ');
        }
      }

      for (const [pattern, [, label]] of AUDIENCE) {
        if (pattern.test(remainder)) {
          constraints.push(ar ? '\u0627\u0644\u062C\u0645\u0647\u0648\u0631: ' + label : 'audience: ' + label);
          remainder = remainder.replace(pattern, ' ');
        }
      }

      const foundStack = DATA.lists.stack.filter((item) => containsWord(remainder, item));
      if (foundStack.length) {
        const joined = ar ? foundStack.join('\u060C ') : foundStack.join(', ');
        constraints.push(ar ? '\u0627\u0644\u062A\u0642\u0646\u064A\u0627\u062A: ' + joined : 'stack: ' + joined);
      }

      const marks = [];
      CONDITIONAL.lastIndex = 0;
      for (let found = CONDITIONAL.exec(clause); found; found = CONDITIONAL.exec(clause)) {
        marks.push(found.index);
        if (found.index === CONDITIONAL.lastIndex) CONDITIONAL.lastIndex += 1;
      }
      for (const [pattern, label] of FORMATS) {
        const found = clause.match(pattern);
        if (!found) continue;
        const at = clause.indexOf(found[0]);
        if (marks.some((mark) => mark < at)) continue;
        formats.push(label);
      }

      for (let round = 0; round < 4; round += 1) {
        let foundOne = false;
        for (const pattern of PROHIBITIONS) {
          const found = pattern.exec(remainder);
          if (!found) continue;
          let phrase = tidy(found[1] || '');
          phrase = DATA.prohibitionFixes[phrase] || phrase;
          const cutEnd = found.index + found[0].indexOf(found[1]) + found[1].length;
          remainder = remainder.slice(0, found.index) + ' ' + remainder.slice(cutEnd);
          if (phrase) prohibitions.push(phrase);
          foundOne = true;
          break;
        }
        if (!foundOne) break;
      }

      remainder = stripChars(remainder.replace(new RegExp(RESIDUE.source, 'g'), '').replace(/\s{2,}/g, ' '));
      if (words(remainder).length >= 2 && !REASON_CLAUSE.test(clause)) taskClauses.push(remainder);
    }
  }

  let task;
  if (taskClauses.length > 1 && ar) {
    const rest = taskClauses.slice(1).map((item) => item.replace(/^\u0648\s+/, '').trim());
    task = [taskClauses[0], ...rest].join('\u060C \u0648');
  } else {
    task = taskClauses.join(ar ? '\u060C ' : ', ');
  }
  task = task.trim();
  task = task.replace(/\s+\u0648(?=[\u064A\u062A\u0646])/g, '\u060C \u0648');
  task = task.replace(/\u060C(?:\s*\u060C)+/g, '\u060C').replace(/\s+([\u060C.])/g, '$1').replace(/^[\s\u060C,;:.\-]+|[\s\u060C,;:.\-]+$/g, '');
  task = stripChars(task.replace(/(?:\s+(?:\u0648|and|\u062B\u0645))+\s*$/, ''));

  let kept = dedupe(constraints);
  if (kept.some((item) => /\d/.test(item))) {
    kept = kept.filter((item) => !['\u0645\u062E\u062A\u0635\u0631', 'short'].includes(item));
  }
  const taskWordSet = new Set(words(task).map((word) => word.toLowerCase()));
  kept = kept.filter((item) => {
    if (!item.startsWith('\u0627\u0644\u062A\u0642\u0646\u064A\u0627\u062A:') && !item.startsWith('stack:')) return true;
    const parts = item.split(':').slice(1).join(':').replace(/\u060C/g, ',').split(',');
    return !parts.every((part) => taskWordSet.has(part.trim().toLowerCase()));
  });

  const entities = [];
  for (const pattern of ENTITIES) {
    const found = String(text).match(pattern) || [];
    for (const item of found) if (!entities.includes(item)) entities.push(item);
  }

  const taskType = scoreTaskType(source);
  const success = [DATA.success[taskType] ? DATA.success[taskType][ar ? 'ar' : 'en'] : DATA.success.other[ar ? 'ar' : 'en']];

  return {
    language,
    dialect: detectDialect(text),
    taskType,
    task: task || source.trim(),
    constraints: kept,
    prohibitions: dedupe(prohibitions),
    outputFormat: dedupe(formats),
    success,
    entities,
    langOut,
    isArabic: ar,
  };
}

// ---------------------------------------------------------------- render

export const LEVELS = ['full', 'lean', 'minimal'];
export const SHAPES = ['mixed', 'ar', 'en'];

function labelsFor(shape) {
  return shape === 'ar' ? DATA.labels.ar : DATA.labels.en;
}

function avoid(phrase, arabicLabels) {
  if (arabicLabels || detectLanguage(phrase) === 'ar') return '\u0628\u062F\u0648\u0646 ' + phrase;
  return 'avoid ' + phrase;
}

export function roleFor(analysis, shape) {
  const entry = DATA.role[analysis.taskType];
  if (!entry) return '';
  return shape === 'ar' ? entry.ar : entry.en;
}

export function render(analysis, shape = 'mixed', level = 'full') {
  const safeShape = SHAPES.includes(shape) ? shape : 'mixed';
  const labels = labelsFor(safeShape);
  const arabicLabels = safeShape === 'ar';
  const sep = arabicLabels ? '\u061B ' : '; ';
  const joiner = arabicLabels ? '\u060C ' : ', ';
  const lines = [];

  const role = roleFor(analysis, safeShape);
  if (role && (level === 'full' || level === 'lean')) {
    const prefix = arabicLabels ? '\u0623\u0646\u062A ' : 'You are ';
    lines.push(`${labels.role}: ${prefix}${role}.`);
  }

  const task = (analysis.task || '').trim().replace(/\.+$/, '');
  if (task) lines.push(`${labels.task}: ${task}.`);

  const items = analysis.constraints.slice();
  if (analysis.prohibitions.length) {
    for (const phrase of analysis.prohibitions) items.push(avoid(phrase, arabicLabels));
  }
  if (items.length && level !== 'minimal') lines.push(`${labels.constraints}: ${items.join(sep)}.`);

  if (analysis.outputFormat.length && level === 'full') {
    const table = arabicLabels ? DATA.formatLabels.ar : DATA.formatLabels.en;
    lines.push(`${labels.output}: ${analysis.outputFormat.map((item) => table[item] || item).join(joiner)}.`);
  }

  if (analysis.success.length && level === 'full') {
    const criteria = analysis.success.map((item) => item.replace(/\.+$/, ''));
    lines.push(`${labels.success}: ${criteria.join(sep)}.`);
  }

  return lines.join('\n').trim();
}

export function renderAdaptive(analysis, sourceTokens, shape = 'mixed', minGain = 0.05) {
  const floor = sourceTokens * (1 - minGain);
  for (const level of LEVELS) {
    const candidate = render(analysis, shape, level);
    if (estimateTokens(candidate) <= floor) return [candidate, level];
  }
  return [render(analysis, shape, 'minimal'), 'minimal (the request was already tight)'];
}

// ---------------------------------------------------------------- routing

const PRIORITY = (DATA.models.priority || []).slice();

export function pickCategory({ taskType = '', language = '', hasImage = false, longDocument = false, bulk = false } = {}) {
  const flags = {
    vision: hasImage,
    cheap_bulk: bulk,
    long_document: longDocument,
    coding: taskType === 'coding' || taskType === 'data',
    arabic_heavy: language === 'ar' || language === 'mixed',
    quick_chat: true,
  };
  for (const category of PRIORITY) if (flags[category]) return category;
  return 'quick_chat';
}

export function recommend({ taskType = '', language = '', category = '', hasImage = false, longDocument = false, bulk = false } = {}) {
  const known = DATA.models.categories;
  const chosen = category || pickCategory({ taskType, language, hasImage, longDocument, bulk });
  const entry = known[chosen] || known.quick_chat;
  return {
    category: chosen,
    model: entry.pick.model,
    provider: entry.pick.provider,
    why: entry.pick.why,
    whyAr: entry.pick.why_ar || '',
    alternates: entry.alternates || [],
    tableVersion: DATA.models.table_version,
    checkedOn: DATA.models.checked_on,
  };
}

// ---------------------------------------------------------------- pipeline

export function compile(text, { shape = 'mixed', useGlossary = true } = {}) {
  const source = String(text || '').trim();
  if (!source) throw new Error('nothing to compile');

  const before = estimateTokens(source);
  let cleaned = normalize(source);
  const swaps = [];
  if (useGlossary && shape !== 'ar') {
    const [swapped, applied] = applyGlossary(cleaned);
    cleaned = swapped;
    swaps.push(...applied);
  }

  const compressed = compress(cleaned);
  const analysis = analyze(cleaned, compressed.text);
  const [prompt, level] = renderAdaptive(analysis, before, shape);
  const after = estimateTokens(prompt);
  const recommendation = recommend({ taskType: analysis.taskType, language: analysis.language });

  const saved = before - after;
  return {
    prompt,
    source,
    before,
    after,
    saved,
    savedPercent: before > 0 ? Math.round((saved * 1000) / before) / 10 : 0,
    level,
    shape,
    analysis,
    recommendation,
    glossarySwaps: swaps,
    removed: {
      filler: compressed.removedFiller,
      sentences: compressed.removedSentences,
      words: compressed.collapsedRepeats,
    },
  };
}
