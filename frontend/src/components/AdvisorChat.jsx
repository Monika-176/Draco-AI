import React, { useEffect, useState } from 'react';
import { askStartupAdvisor } from '../services/api';

const DEFAULT_PROMPTS = [
  'Which MVP features should we build first in v1?',
  'What is our biggest risk and how do we mitigate it early?',
  'Which GTM channel gives the fastest initial traction?',
];

export default function AdvisorChat({ analysisResult }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isSending, setIsSending] = useState(false);
  const [error, setError] = useState(null);
  const [followups, setFollowups] = useState(DEFAULT_PROMPTS);

  useEffect(() => {
    setMessages([]);
    setError(null);
    setFollowups(DEFAULT_PROMPTS);
  }, [analysisResult?.startup_name]);

  if (!analysisResult) return null;

  const sendQuestion = async (questionText) => {
    const trimmed = (questionText || '').trim();
    if (!trimmed || isSending) return;

    const nextHistory = [...messages, { role: 'user', content: trimmed }];
    setMessages(nextHistory);
    setInput('');
    setError(null);
    setIsSending(true);

    try {
      const res = await askStartupAdvisor({
        message: trimmed,
        context: analysisResult,
        history: messages,
      });

      if (res?.status === 'error') {
        setError(res.reply || 'Advisor encountered an error.');
      } else {
        setMessages([
          ...nextHistory,
          { role: 'assistant', content: res.reply },
        ]);
        if (Array.isArray(res.suggested_followups) && res.suggested_followups.length > 0) {
          setFollowups(res.suggested_followups);
        }
      }
    } catch (err) {
      setError(err.message || 'Failed to reach advisor service.');
    } finally {
      setIsSending(false);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    sendQuestion(input);
  };

  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
      <div className="flex items-center justify-between gap-2 border-b border-slate-100 pb-3">
        <div>
          <span className="inline-block rounded-full bg-indigo-50 px-2.5 py-0.5 text-[11px] font-semibold uppercase tracking-wider text-indigo-600">
            Conversational Advisor Agent
          </span>
          <h3 className="mt-1 text-lg font-bold text-slate-900">
            Ask About {analysisResult.startup_name}
          </h3>
        </div>
      </div>

      <div className="mt-4 flex flex-wrap gap-2">
        {followups.map((promptText, idx) => (
          <button
            key={`${idx}-${promptText}`}
            type="button"
            disabled={isSending}
            onClick={() => sendQuestion(promptText)}
            className="rounded-full border border-indigo-200 bg-indigo-50/70 px-3 py-1.5 text-left text-xs font-medium text-indigo-700 transition hover:bg-indigo-100 disabled:opacity-50"
          >
            {promptText}
          </button>
        ))}
      </div>

      <div className="mt-4 max-h-80 space-y-3 overflow-y-auto rounded-xl bg-slate-50 p-4">
        {messages.length === 0 ? (
          <p className="text-xs text-slate-500">
            Ask a follow-up question on MVP prioritization, competitors, GTM execution, or risk
            mitigation based on this analysis.
          </p>
        ) : (
          messages.map((m, i) => (
            <div
              key={i}
              className={`rounded-xl px-3.5 py-2.5 text-sm whitespace-pre-line ${
                m.role === 'user'
                  ? 'ml-8 bg-indigo-600 text-white'
                  : 'mr-4 border border-slate-200 bg-white text-slate-800'
              }`}
            >
              {m.content}
            </div>
          ))
        )}
        {isSending && (
          <div className="mr-4 rounded-xl border border-slate-200 bg-white px-3.5 py-2.5 text-xs text-slate-500">
            Advisor is analyzing your startup context...
          </div>
        )}
      </div>

      {error && (
        <p className="mt-2 text-xs font-medium text-rose-600">{error}</p>
      )}

      <form onSubmit={handleSubmit} className="mt-4 flex gap-2">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask a follow-up question about MVP, GTM, competitors, or risks..."
          disabled={isSending}
          className="flex-1 rounded-xl border border-slate-300 px-3.5 py-2 text-sm text-slate-900 placeholder:text-slate-400 focus:border-indigo-500 focus:outline-none"
        />
        <button
          type="submit"
          disabled={isSending || !input.trim()}
          className="rounded-xl bg-indigo-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-indigo-700 disabled:opacity-50"
        >
          Ask
        </button>
      </form>
    </div>
  );
}