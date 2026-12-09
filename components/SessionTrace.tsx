"use client";

// "How this session was built": a read-only view of the agent handoff log the backend records for every
// session (planning → ASHA approval → retrieval → tutor → safety → summary). No model calls; it only
// re-reads the session record when opened.

import { useState } from "react";
import { getSession, type Handoff } from "@/lib/api-client";
import type { Lang } from "@/lib/prefs";

type T3 = [kn: string, en: string, hi: string];

const AGENT: Record<string, T3> = {
  planning_agent: ["ಯೋಜನಾ ಏಜೆಂಟ್", "Planning agent", "योजना एजेंट"],
  retrieval_agent: ["ಹುಡುಕಾಟ ಏಜೆಂಟ್", "Retrieval agent", "खोज एजेंट"],
  tutor_agent: ["ಶಿಕ್ಷಕ ಏಜೆಂಟ್", "Tutor agent", "ट्यूटर एजेंट"],
  summary_agent: ["ಸಾರಾಂಶ ಏಜೆಂಟ್", "Summary agent", "सारांश एजेंट"],
  safety_controller: ["ಸುರಕ್ಷತಾ ನಿಯಂತ್ರಕ", "Safety controller", "सुरक्षा नियंत्रक"],
  asha: ["ASHA ಕಾರ್ಯಕರ್ತೆ", "ASHA worker", "आशा कार्यकर्ता"],
  orchestrator: ["ಸಂಯೋಜಕ", "Orchestrator", "समन्वयक"],
  api: ["ಆ್ಯಪ್", "App", "ऐप"],
};

const ids = (v: unknown) => (Array.isArray(v) ? v.join(", ") : "");
const source = (d: Record<string, unknown>): T3 =>
  d.agentSource === "llm" || d.planSource === "llm"
    ? ["AI ಮಾದರಿ ನಿರ್ಧರಿಸಿತು", "decided by the AI model", "AI मॉडल ने तय किया"]
    : ["ನಿಗದಿತ ನಿಯಮಗಳಿಂದ", "by fixed rules", "तय नियमों से"];

// one plain-language line per handoff; unknown actions fall back to the raw action name
function describe(h: Handoff): { who: string; what: T3 } {
  const d = h.data ?? {};
  const s = source(d);
  switch (h.action) {
    case "start":
      return { who: "api", what: [`${d.duration} ನಿಮಿಷದ ಅಧಿವೇಶನ ಆರಂಭ`, `Session started (${d.duration} min, ${d.lang}); earlier gaps: ${ids(d.priorGaps) || "none"}`, `सत्र शुरू (${d.duration} मिनट)`] };
    case "plan_for_review":
      return { who: "planning_agent", what: [`ಪಾಠ ಯೋಜನೆ ಸೂಚಿಸಿತು (${s[0]}): ${ids(d.contentIds)}`, `Proposed a lesson plan ${s[1]}: blocks ${ids(d.contentIds)}`, `पाठ योजना सुझाई (${s[2]}): ${ids(d.contentIds)}`] };
    case "approve":
      return { who: "asha", what: [d.edited ? "ಯೋಜನೆಯನ್ನು ತಿದ್ದಿ ಅನುಮೋದಿಸಿದರು" : "ಯೋಜನೆಯನ್ನು ಅನುಮೋದಿಸಿದರು", d.edited ? "Edited and approved the plan" : "Approved the plan as proposed", d.edited ? "योजना बदलकर स्वीकृत की" : "योजना स्वीकृत की"] };
    case "lesson_content":
      return { who: "retrieval_agent", what: [`ಅನುಮೋದಿತ ಪಾಠಗಳನ್ನು ತಂದಿತು: ${ids(d.contentIds)}`, `Fetched approved lesson blocks ${ids(d.contentIds)} (sources: ${ids(d.sources)})`, `स्वीकृत पाठ लाए: ${ids(d.contentIds)}`] };
    case "checkpoint_quiz":
      return { who: "tutor_agent", what: [`ಪರಿಶೀಲಿತ ಪ್ರಶ್ನೆಗಳನ್ನು ಆರಿಸಿತು: ${ids(d.questionIds)}`, `Chose reviewed questions ${ids(d.questionIds)}, open gaps first`, `समीक्षित प्रश्न चुने: ${ids(d.questionIds)}`] };
    case "tutor_decision":
      return { who: "tutor_agent", what: [`ಮುಂದಿನ ಹೆಜ್ಜೆ ನಿರ್ಧರಿಸಿತು (${s[0]})`, `Decided how to adapt ${s[1]}`, `अगला कदम तय किया (${s[2]})`] };
    case "reinforcement_request":
      return { who: "tutor_agent", what: [`ತಪ್ಪಿದ ವಿಷಯಗಳಿಗೆ ಮರುಪಾಠ: ${ids(d.gaps)}`, `Asked for reinforcement on missed concepts: ${ids(d.gaps) || "none"}`, `छूटे विषयों पर दोहराव: ${ids(d.gaps)}`] };
    case "next_activity":
      return { who: "tutor_agent", what: [`ಅಂಕ ${d.score}% → ಮಟ್ಟ ${d.level}`, `Score ${d.score}% → set level "${d.level}", next activity: ${d.kind}`, `स्कोर ${d.score}% → स्तर ${d.level}`] };
    case "override":
      return { who: "safety_controller", what: [`ಪ್ರಶ್ನೆಯನ್ನು ತಡೆದು ವೈದ್ಯರಿಗೆ ಕಳುಹಿಸಿತು (${d.category})`, `Stopped a question and referred it to a health worker (${d.category}, rule ${d.ruleId}); no AI answer was given`, `प्रश्न रोका और रेफर किया (${d.category})`] };
    case "answer_from_library":
      return { who: "retrieval_agent", what: [`ಪ್ರಶ್ನೆಗೆ ಅನುಮೋದಿತ ಪಾಠಗಳು: ${ids(d.contentIds)}`, `Answered a question from approved blocks ${ids(d.contentIds)} ${s[1]}`, `स्वीकृत पाठों से उत्तर: ${ids(d.contentIds)}`] };
    case "resume":
      return { who: "api", what: ["ಅಧಿವೇಶನ ಮುಂದುವರಿಯಿತು", "Session resumed", "सत्र फिर शुरू"] };
    case "session_summary":
      return { who: "summary_agent", what: [`ಸಾರಾಂಶ ಬರೆಯಿತು: ${d.score}%, ಉಳಿದ ಅಂತರ ${ids(d.gaps) || "-"}`, `Wrote the summary ${s[1]}: score ${d.score}%, remaining gaps ${ids(d.gaps) || "none"}, ${d.referrals} referral(s)`, `सारांश लिखा: ${d.score}%`] };
    default:
      return { who: h.source, what: [h.action, h.action, h.action] };
  }
}

export default function SessionTrace({ sessionId, lang }: { sessionId: string; lang: Lang }) {
  const [log, setLog] = useState<Handoff[] | null>(null);
  const [error, setError] = useState(false);
  const i = lang === "kn" ? 0 : lang === "hi" ? 2 : 1;
  const L = (t: T3) => t[i];

  async function load() {
    if (log || !sessionId) return;
    try { setLog((await getSession(sessionId)).log ?? []); }
    catch { setError(true); }
  }

  return (
    <details className="session-trace" data-testid="session-trace" onToggle={(e) => { if ((e.target as HTMLDetailsElement).open) load(); }}>
      <summary>{L(["ಈ ಅಧಿವೇಶನ ಹೇಗೆ ರೂಪುಗೊಂಡಿತು", "How this session was built", "यह सत्र कैसे बना"])}</summary>
      <p className="session-trace-note">
        {L(["ಪ್ರತಿ ಏಜೆಂಟ್ ಏನು ನಿರ್ಧರಿಸಿತು ಎಂಬ ದಾಖಲೆ. ಎಲ್ಲಾ ಪಾಠ ಮತ್ತು ಪ್ರಶ್ನೆಗಳು ಪರಿಶೀಲಿತ ಗ್ರಂಥಾಲಯದಿಂದ ಬಂದಿವೆ.",
            "A record of what each agent decided. Every lesson and question came from the reviewed library; the AI only chose and ordered them.",
            "हर एजेंट ने क्या तय किया इसका रिकॉर्ड। सभी पाठ और प्रश्न समीक्षित लाइब्रेरी से हैं।"])}
      </p>
      {error && <p className="session-trace-note">{L(["ದಾಖಲೆ ಲೋಡ್ ಆಗಲಿಲ್ಲ.", "Could not load the record.", "रिकॉर्ड लोड नहीं हुआ।"])}</p>}
      {log === null && !error && <p className="session-trace-note">…</p>}
      {log && (
        <ol className="session-trace-list">
          {log.map((h, n) => {
            const { who, what } = describe(h);
            return (
              <li key={`${h.at}-${n}`} className={h.action === "override" ? "is-safety" : undefined}>
                <span className="session-trace-who">{AGENT[who] ? L(AGENT[who]) : who}</span>
                <span>{L(what)}</span>
                <time dateTime={h.at}>{new Date(h.at).toLocaleTimeString()}</time>
              </li>
            );
          })}
        </ol>
      )}
      <style>{`
        .session-trace { margin-top:14px; border:1px solid var(--border); border-radius:10px; padding:10px 14px; background:var(--surface, #fff); }
        .session-trace summary { cursor:pointer; font-weight:700; color:var(--primary); }
        .session-trace-note { font-size:.8rem; color:var(--text-muted); margin-top:8px; line-height:1.5; }
        .session-trace-list { list-style:none; margin-top:10px; padding:0; display:grid; gap:8px; font-size:.84rem; }
        .session-trace-list li { display:grid; grid-template-columns: 9.5rem 1fr auto; gap:8px; border-left:3px solid var(--green-600, #2e7d32); padding:4px 8px; line-height:1.45; }
        .session-trace-list li.is-safety { border-left-color: var(--red-600, #c62828); }
        .session-trace-who { font-weight:600; }
        .session-trace-list time { color:var(--text-muted); font-size:.75rem; }
        @media (max-width: 560px) { .session-trace-list li { grid-template-columns: 1fr; } }
      `}</style>
    </details>
  );
}
