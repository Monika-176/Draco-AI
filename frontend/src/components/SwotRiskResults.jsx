import React from 'react';
import { AlertTriangle, ShieldCheck } from 'lucide-react';

const statusStyles = {
  success: 'border-emerald-200 bg-emerald-50 text-emerald-700',
  partial: 'border-amber-200 bg-amber-50 text-amber-800',
  error: 'border-rose-200 bg-rose-50 text-rose-700',
};

export default function SwotRiskResults({ data }) {
  if (!data) return null;
  const findings = new Map((data.findings || []).map(item => [item.insight, item]));
  const quadrants = Object.entries(data.swot).filter(([, items]) => items.length > 0);

  return (
    <section className="space-y-5 rounded-2xl border border-slate-200/90 bg-white p-6 shadow-sm">
      <header className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-4">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-violet-50 text-violet-600">
            <ShieldCheck className="h-5 w-5" aria-hidden="true" />
          </div>
          <h2 className="text-lg font-bold text-slate-900">SWOT and Risk Analysis</h2>
        </div>
        <span className={`rounded-full border px-3 py-1 text-xs font-semibold capitalize ${statusStyles[data.status]}`}>
          {data.status}
        </span>
      </header>

      {data.errors.map(({ stage, message }) => (
        <p key={stage} role="alert" className="flex items-start gap-2 rounded-xl border border-amber-200 bg-amber-50/80 p-3.5 text-sm text-amber-800">
          <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
          {message}
        </p>
      ))}

      {quadrants.length > 0 && (
        <div className="grid gap-3 md:grid-cols-2">
          {quadrants.map(([label, items]) => (
            <div key={label} className="min-w-0 rounded-xl border border-slate-200/80 bg-slate-50/50 p-4">
              <h3 className="text-sm font-bold capitalize text-slate-900">{label}</h3>
              <ul className="mt-2 divide-y divide-slate-200/70">
                {items.map((item, i) => {
                  const finding = findings.get(item);
                  return (
                    <li key={i} className="space-y-2 break-words py-3 text-sm leading-relaxed text-slate-800 first:pt-0 last:pb-0">
                      <p>{item}</p>
                      {finding && (
                        <>
                          <p className="text-xs leading-relaxed text-slate-600">
                            <span className="font-semibold text-slate-800">Recommended action</span>{' · '}{finding.action}
                          </p>
                          <details className="text-xs leading-relaxed">
                            <summary className="cursor-pointer rounded font-semibold text-violet-700 hover:underline focus-visible:outline-violet-600">
                              Evidence · {finding.topic}
                            </summary>
                            <blockquote className="my-2 border-l-2 border-violet-200 pl-3 text-slate-600">{finding.quote}</blockquote>
                            <a className="break-all text-indigo-700 underline" href={finding.source_url} target="_blank" rel="noreferrer">{finding.source_url}</a>
                          </details>
                        </>
                      )}
                    </li>
                  );
                })}
              </ul>
            </div>
          ))}
        </div>
      )}

      {data.risks.length > 0 && (
        <div>
          <h3 className="text-sm font-bold text-slate-900">Risks and mitigations</h3>
          <ul className="mt-3 divide-y divide-slate-200/80 rounded-xl border border-slate-200/80 px-4">
            {data.risks.map(({ risk, mitigation }) => (
              <li key={risk} className="space-y-1 break-words py-3">
                <p className="text-sm font-semibold text-slate-900">{risk}</p>
                <p className="text-xs leading-relaxed text-slate-600">{mitigation}</p>
              </li>
            ))}
          </ul>
        </div>
      )}

      {data.limitations.length > 0 && (
        <div className="rounded-xl border border-slate-200/80 bg-slate-50/50 p-4">
          <h3 className="text-sm font-bold text-slate-900">Evidence limitations</h3>
          <ul className="mt-2 list-disc space-y-1 pl-4 text-xs leading-relaxed text-slate-600">
            {data.limitations.map(text => <li key={text}>{text}</li>)}
          </ul>
        </div>
      )}
    </section>
  );
}
