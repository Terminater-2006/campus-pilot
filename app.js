const INTENTS = [
  {
    id: "greeting",
    patterns: [
      { re: /\b(hi|hello|hey|helo|hy|yo)\b/, w: 3 },
      { re: /^(good (morning|afternoon|evening))$/, w: 3 }
    ],
    terms: ["hi", "hello", "hey", "greeting"],
    answer: () => "Hello! I'm Campus Pilot, the demo assistant for Greenwood Institute of Technology.\n\nI can help with admissions, fees, exams, the library, timetable, attendance, placements, hostel and campus contacts. What would you like to know?"
  },
  {
    id: "thanks",
    patterns: [{ re: /^(thank you|thanks|thx|ty)\b/, w: 3 }],
    terms: ["thanks", "thank"],
    answer: () => "You're welcome. Ask me anything about admissions, fees, exams, the library, placements or campus life."
  },
  {
    id: "closing",
    patterns: [{ re: /\b(bye|goodbye|good bye|logout|exit)\b/, w: 3 }],
    terms: ["bye", "goodbye"],
    answer: () => "Goodbye! Keep the portal open for updates. Best of luck with your exams."
  },
  {
    id: "admission",
    patterns: [
      { re: /\b(eligib\w*|admission|admit|cutoff|entrance|criteria)\b/, w: 3 },
      { re: /\b(b\.?tech|b\.?sc|bca|mba|mca|m\.?tech)\b/, w: 1 }
    ],
    terms: ["eligibility", "admission", "admit", "eligible", "entrance", "criteria", "apply"],
    answer: (ctx) => {
      const prog = ctx.program ? ` for ${ctx.program}` : "";
      let text = `Admission${prog} needs Class 12 with Physics, Chemistry and Mathematics, and at least 60% aggregate, or 50% for reserved categories.`;
      if (ctx.program === "MBA") text = "Admission for MBA needs a bachelor's degree with at least 50% aggregate. There is no mandatory work experience, but a strong portfolio or work record helps.";
      else if (ctx.program === "MCA") text = "Admission for MCA needs a bachelor's degree with Mathematics at the 10+2 level or later, and at least 50% aggregate.";
      else if (ctx.program === "M.Tech") text = "Admission for M.Tech needs a bachelor's degree in the relevant branch with at least 60% aggregate, plus a GATE score or the institute's own test.";
      text += "\n\nApply online from 1 Dec 2026 to 31 Jan 2027. The institute entrance test is on 10 Jan 2027, and results follow within a week.";
      return text;
    }
  },
  {
    id: "fees",
    patterns: [
      { re: /\bfee(s)?\b|\btuition\b|\bfee structure\b|\b(scholarship|scholarships|waiver|waivers|financial aid)\b/, w: 3 }
    ],
    terms: ["fees", "fee", "tuition", "scholarship", "waiver", "cost"],
    answer: (ctx) => {
      const rows = {
        "B.Tech": "₹1,85,000 per year (₹7,40,000 for the four-year course)",
        "MBA": "₹2,40,000 per year (₹4,80,000 for the two-year programme)",
        "MCA": "₹1,60,000 per year (₹3,20,000 for the two-year course)",
        "M.Tech": "₹1,95,000 per year (₹3,90,000 for the two-year course)"
      };
      const head = ctx.program
        ? `Tuition for ${ctx.program} is ${rows[ctx.program]}.`
        : "Tuition is ₹1,85,000 per year for B.Tech, ₹2,40,000 for MBA, ₹1,60,000 for MCA and ₹1,95,000 for M.Tech.";
      return `${head}\n\nOne-time charges are ₹10,000 admission and ₹8,000 exam fees.\n\nA merit scholarship covers 25% of tuition for 85%+ in Class 12; need-based waivers go through the finance office.`;
    }
  },
  {
    id: "exam",
    patterns: [
      { re: /\b(exams?|exam|date sheet|datesheet|results?|revaluation|supple\w*)\b/, w: 3 }
    ],
    terms: ["exam", "exams", "date sheet", "result", "results", "revaluation", "schedule"],
    answer: () => "Mid-semester examinations run from 14 to 18 December 2026 for all regular batches. The seat-wise timetable is on the portal under Academics > Exam Schedule.\n\nEnd-semester examinations start on 5 January 2027. Results are usually published within 10 working days, and a revaluation request can be filed within 7 days of results."
  },
  {
    id: "library",
    patterns: [
      { re: /\b(library|librar\w*|books?|issue|renew|return|circulation)\b/, w: 3 }
    ],
    terms: ["library", "books", "issue", "renew", "return", "timings"],
    answer: () => "The library is open from 8:00 to 20:00 on weekdays and 9:00 to 17:00 on Saturdays; it closes on Sundays and holidays.\n\nBring your student ID card to borrow. The standard loan is 3 days (7 days for reference textbooks), with two renewals. Overdue charges are ₹2 per day after a 3-day grace period, and the reference section does not circulate."
  },
  {
    id: "timetable",
    patterns: [
      { re: /\b(timetable|time table|schedule|periods?|period)\b/, w: 3 }
    ],
    terms: ["timetable", "time table", "schedule", "periods"],
    answer: () => "Your personal timetable is on the portal under Academics > Timetable. It refreshes each evening for the next two weeks, and lab or exam events override the regular grid.\n\nIf a schedule looks wrong, report it to the class representative so the department can correct it before the next session."
  },
  {
    id: "attendance",
    patterns: [
      { re: /\b(attendance|present|absent|percentage)\b/, w: 3 }
    ],
    terms: ["attendance", "present", "absent", "percentage"],
    answer: () => "Attendance is marked through the campus QR at the start of each period and is 75% mandatory per course.\n\nBelow 75% puts you on a warning list. Condonation requires a department application filed before the semester ends, along with attendance records for the missed sessions."
  },
  {
    id: "placement",
    patterns: [
      { re: /\b(placement|placements|placement cell|drive|drives|recruitment|job|jobs|interview|interviews)\b/, w: 3 }
    ],
    terms: ["placements", "placement", "drive", "drives", "recruitment", "job", "jobs", "interview"],
    answer: () => "The placement cell runs drives from August to April. Eligible students need 60% aggregate across all semesters and at least 6.5 CGPA, with no active backlogs.\n\nDRC training starts in July, and walk-in interviews are announced on the placement portal 48 hours ahead. Last year 84% of final-year students were placed."
  },
  {
    id: "hostel",
    patterns: [
      { re: /\b(hostel|hostels|accommodation|mess|rooms?)\b/, w: 3 }
    ],
    terms: ["hostel", "hostels", "accommodation", "mess", "room", "rooms"],
    answer: () => "University hostels are in blocks A to D, with single and shared rooms. Current availability is checked at the hostel office, not online.\n\nCharges range from ₹6,000 to ₹11,000 per month depending on room type, and the mess is ₹2,800 per month. Apply through the hostel office with your ID card; applications close 15 days before the semester starts."
  },
  {
    id: "contact",
    patterns: [
      { re: /\b(contact|contacts|office|email|phone|call|help|where is|which block|location)\b/, w: 3 }
    ],
    terms: ["contact", "office", "email", "phone", "help", "location"],
    answer: () => "The registrar's office is on the first floor of the Admin Block, open 9:00 to 17:00 Monday to Friday and closed on holidays.\n\nEmail: campus@greenwood-demo.edu.in · Phone: 020-2740-1234. For exam issues, contact the exam cell on the third floor."
  },
  {
    id: "events",
    patterns: [
      { re: /\b(event|events|festival|fest|workshop|summit|utsav)\b/, w: 3 }
    ],
    terms: ["event", "events", "festival", "fest", "workshop", "summit"],
    answer: () => "The next campus event is the Tech Summit on 22 January 2027, and registrations are open now.\n\nThe annual festival, Utsav, is scheduled for 28 to 30 February 2027. Event updates are posted on the notice board and the student portal."
  },
  {
    id: "transport",
    patterns: [
      { re: /\b(bus|buses|transport|transportation|van|route)\b/, w: 3 }
    ],
    terms: ["bus", "buses", "transport", "route"],
    answer: () => "Campus buses run from the main gate every 15 minutes between 7:00 and 22:00.\n\nThe route map and live bus positions are in the Transport section of the portal. E-buses serve the north campus after 18:00."
  },
  {
    id: "fallback",
    patterns: [],
    terms: [],
    answer: () => "I didn't catch that. I'm a demo assistant with a fixed set of answers, so I can help with admissions, fees, exams, the library, timetable, attendance, placements, hostel and campus contacts.\n\nTry one of the suggested questions, or rephrase your question."
  }
];

const INTENT_BY_ID = Object.fromEntries(INTENTS.map((intent) => [intent.id, intent]));

const PROGRAMS = [
  { key: "B.Tech", re: /\bb\.?tech\b|\bb\.?sc\b|\bbsc\b/ },
  { key: "MBA", re: /\bmba\b/ },
  { key: "MCA", re: /\bmca\b/ },
  { key: "M.Tech", re: /\bm\.?tech\b|\bm tech\b/ }
];

const messagesEl = document.getElementById("messages");
const form = document.getElementById("chat-form");
const input = document.getElementById("user-input");
const sendBtn = document.getElementById("send-btn");
const quickRepliesEl = document.getElementById("quick-replies");
const newChatBtn = document.getElementById("new-chat");

const TOPICS = [
  { label: "Admissions", query: "What are the eligibility criteria for B.Tech?" },
  { label: "Fees", query: "How much are the fees for MBA?" },
  { label: "Exams", query: "When are the mid-sem exams?" },
  { label: "Library", query: "What are the library timings?" },
  { label: "Placements", query: "Tell me about campus placements" }
];

let lastIntent = null;
let busy = false;
const queue = [];

function normalize(text) {
  return text
    .toLowerCase()
    .replace(/&/g, " and ")
    .replace(/[^a-z0-9+. ]/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

function levenshtein(a, b) {
  const rows = a.length + 1;
  const cols = b.length + 1;
  const dp = Array.from({ length: rows }, (_, i) =>
    Array.from({ length: cols }, (_, j) => (i === 0 ? j : j === 0 ? i : 0))
  );
  for (let i = 1; i < rows; i += 1) {
    for (let j = 1; j < cols; j += 1) {
      dp[i][j] = Math.min(
        dp[i - 1][j] + 1,
        dp[i][j - 1] + 1,
        dp[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1)
      );
    }
  }
  return dp[rows - 1][cols - 1];
}

function detectProgram(text) {
  for (const program of PROGRAMS) {
    if (program.re.test(text)) return program.key;
  }
  return null;
}

function scoreIntent(text, intent) {
  let score = 0;
  for (const { re, w } of intent.patterns) {
    if (re.test(text)) score += w;
  }
  for (const token of text.split(" ")) {
    if (token.length < 3) continue;
    for (const term of intent.terms) {
      if (token === term) {
        score += 1;
        break;
      }
      const maxDistance = token.length >= 5 ? 2 : 1;
      if (token.length >= 4 && levenshtein(token, term) <= maxDistance) {
        score += 1.5;
        break;
      }
    }
  }
  return score;
}

function classify(text, previousIntent) {
  const normalized = normalize(text);
  let best = null;
  let bestScore = 0;
  for (const intent of INTENTS) {
    const score = scoreIntent(normalized, intent);
    if (score > bestScore) {
      best = intent;
      bestScore = score;
    }
  }
  const program = detectProgram(normalized);
  if (best && bestScore >= 2) return { id: best.id, program, score: bestScore };
  if (previousIntent === "fees" && program) return { id: "fees", program, score: 1, followUp: true };
  return { id: "fallback", program, score: 0 };
}

function addMessage(text, sender) {
  const row = document.createElement("div");
  row.className = `message ${sender}`;
  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = text;
  const meta = document.createElement("div");
  meta.className = "meta";
  meta.textContent = new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  row.append(bubble, meta);
  messagesEl.append(row);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

function showTyping() {
  const row = document.createElement("div");
  row.className = "message bot";
  row.setAttribute("aria-label", "Assistant is typing");
  const bubble = document.createElement("div");
  bubble.className = "bubble typing-bubble";
  bubble.setAttribute("role", "status");
  bubble.innerHTML = '<span class="typing-dots" aria-hidden="true"><span></span><span></span><span></span></span>';
  row.append(bubble);
  messagesEl.append(row);
  messagesEl.scrollTop = messagesEl.scrollHeight;
  return row;
}

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function drain() {
  if (busy) return;
  busy = true;
  while (queue.length > 0) {
    const text = queue.shift();
    addMessage(text, "user");
    await sleep(80);
    const typing = showTyping();
    await sleep(650);
    typing.remove();
    const result = classify(text, lastIntent);
    lastIntent = result.id;
    addMessage(INTENT_BY_ID[result.id].answer({ program: result.program }), "bot");
  }
  busy = false;
}

function autoGrow() {
  input.style.height = "auto";
  input.style.height = `${Math.min(input.scrollHeight, 120)}px`;
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const text = input.value.trim();
  if (!text) return;
  input.value = "";
  autoGrow();
  queue.push(text);
  drain();
});

input.addEventListener("input", autoGrow);
input.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    form.requestSubmit();
  }
});

for (const topic of TOPICS) {
  const chip = document.createElement("button");
  chip.type = "button";
  chip.className = "chip";
  chip.textContent = topic.label;
  chip.addEventListener("click", () => {
    input.value = topic.query;
    form.requestSubmit();
  });
  quickRepliesEl.append(chip);
}

document.getElementById("new-chat").addEventListener("click", () => {
  queue.length = 0;
  busy = false;
  messagesEl.replaceChildren();
  lastIntent = null;
  addMessage(INTENT_BY_ID.greeting.answer({ program: null }), "bot");
});

addMessage(INTENT_BY_ID.greeting.answer({ program: null }), "bot");

window.CampusPilot = { classify, INTENTS, INTENT_BY_ID, detectProgram };
