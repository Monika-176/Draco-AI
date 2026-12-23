import React, { useState } from 'react';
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

  if (!analysisResult) return null;

  const sendQuestion = async (questionText) => {
    const trimmed = (questionText || '').trim();
    if (!trimmed || isSending) return;

    const prevMessages = messages;
    const nextHistory = [...prevMessages, { role: 'user', content: trimmed }];
    setMessages(nextHistory);
    setInput('');
    setError(null);
    setIsSending(true);

    try {
      const res = await askStartupAdvisor({
        message: trimmed,
        context: analysisResult,
        history: prevMessages,
      });

      if (res?.status === 'error') {
        setMessages(prevMessages);
        setInput(trimmed);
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
      setMessages(prevMessages);
      setInput(trimmed);
      setError(err.message || 'Failed to reach advisor service.');
    } finally {
      setIsSending(false);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    sendQuestion(input);
  };

  return <section className="panel chat"><h2>Discuss {analysisResult.startup_name}</h2><div className="suggestions">{followups.map(q=><button key={q} disabled={isSending} onClick={()=>sendQuestion(q)}>{q}</button>)}</div>
    <div role="log">{messages.map((m,i)=><article key={i}><strong>{m.role==='user'?'You':'Draco AI'}</strong><p>{m.content}</p></article>)}</div>
    {isSending && <p role="status">Preparing a reply…</p>}{error && <p className="error" role="alert">{error}</p>}
    <form onSubmit={handleSubmit}><label>Your question<textarea maxLength={2000} value={input} onChange={e=>setInput(e.target.value)} placeholder="Ask about your analysis"/></label><button className="primary" disabled={isSending || !input.trim()}>Ask advisor</button></form></section>;
}
