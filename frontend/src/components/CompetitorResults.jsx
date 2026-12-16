import React from 'react';
import {
  Swords,
  Sparkles,
  Compass,
  AlertTriangle,
  CheckCircle2,
  XCircle,
} from 'lucide-react';

export default function CompetitorResults({
  competitorData,
  competitorError,
}) {
  if (!competitorData && !competitorError) return null;

  if (!competitorData && competitorError) {
    return (
      <div className="rounded-2xl border border-amber-200 bg-amber-50/80 p-6 shadow-sm">
        <div className="flex items-start gap-3">
          <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-amber-600" />
          <div>
            <h4 className="text-sm font-bold text-amber-900">
              Competitor Analysis Unavailable
            </h4>
            <p className="mt-1 text-sm text-amber-800">{competitorError}</p>
          </div>
        </div>
      </div>
    );
  }

  const competitors = Array.isArray(competitorData?.competitors)
    ? competitorData.competitors
    : [];
  const gaps = Array.isArray(competitorData?.gaps) ? competitorData.gaps : [];
  const differentiators = Array.isArray(
    competitorData?.differentiation_suggestions
  )
    ? competitorData.differentiation_suggestions
    : [];
  const location = competitorData?.location || 'Global';
  const messages = [...new Set((competitorData?.errors || []).map(error => error.message).filter(Boolean))];
  const limitations = competitorData?.limitations || [];

  return (
    <div className="space-y-5 rounded-2xl border border-slate-200/90 bg-white p-6 shadow-sm">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-4">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-rose-50 text-rose-600">
            <Swords className="h-5 w-5" />
          </div>
          <div>
            <span className="text-[11px] font-semibold uppercase tracking-wider text-rose-600">
              Competitive Landscape
            </span>
            <h4 className="text-lg font-bold text-slate-900">
              Competitor Discovery & Differentiation
            </h4>
          </div>
        </div>
        <span className="rounded-full border border-rose-200 bg-rose-50 px-3 py-1 text-xs font-semibold text-rose-700">
          Region: {location}
        </span>
      </div>

      {(competitorError || messages.length > 0) && (
        <div className="rounded-xl border border-amber-200 bg-amber-50/80 p-3.5 text-xs text-amber-800">
          {messages.length ? (
            <>
              <p className="font-semibold">{competitors.length
                ? `Showing ${competitors.length} source-backed competitor${competitors.length === 1 ? '' : 's'}`
                : 'Competitor analysis unavailable'}</p>
              {messages.map(message => <p key={message} className="mt-1">{message}</p>)}
            </>
          ) : competitorError}
        </div>
      )}

      {/* Competitor Cards */}
      {competitors.length > 0 && (
        <div className="grid gap-4 md:grid-cols-2">
          {competitors.map((comp, idx) => (
            <div
              key={idx}
              className="rounded-xl border border-slate-200/80 bg-slate-50/50 p-4"
            >
              <div className="flex items-center justify-between gap-2">
                <h5 className="text-sm font-bold text-slate-900">
                  {comp.name || `Competitor ${idx + 1}`}
                </h5>
                {comp.category && (
                  <span className="rounded-full bg-white px-2.5 py-0.5 text-[11px] font-semibold text-slate-600 ring-1 ring-slate-200">
                    {comp.category}
                  </span>
                )}
              </div>
              {comp.summary && (
                <p className="mt-1.5 text-xs leading-relaxed text-slate-600">
                  {comp.summary}
                </p>
              )}
              {Array.isArray(comp.strengths) && comp.strengths.length > 0 && (
                <div className="mt-2.5 space-y-1 text-xs">
                  {comp.strengths.map((s, i) => (
                    <p key={i} className="flex items-start gap-1.5 text-emerald-700">
                      <CheckCircle2 aria-hidden="true" className="mt-0.5 h-3.5 w-3.5 shrink-0" />
                      <span>{s}</span>
                    </p>
                  ))}
                </div>
              )}
              {Array.isArray(comp.weaknesses) && comp.weaknesses.length > 0 && (
                <div className="mt-1.5 space-y-1 text-xs">
                  {comp.weaknesses.map((w, i) => (
                    <p key={i} className="flex items-start gap-1.5 text-rose-700">
                      <XCircle aria-hidden="true" className="mt-0.5 h-3.5 w-3.5 shrink-0" />
                      <span>{w}</span>
                    </p>
                  ))}
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {/* Market Gaps & Differentiation Suggestions */}
      <div className="grid gap-4 md:grid-cols-2">
        {gaps.length > 0 && (
          <div className="rounded-xl border border-amber-200/80 bg-amber-50/40 p-4">
            <div className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-amber-800">
              <Compass aria-hidden="true" className="h-4 w-4 text-amber-600" />
              <span>Identified Market Gaps</span>
            </div>
            <ul className="mt-2 list-disc space-y-1.5 pl-4 text-xs text-slate-700">
              {gaps.map((g, i) => (
                <li key={i}>{g}</li>
              ))}
            </ul>
          </div>
        )}

        {differentiators.length > 0 && (
          <div className="rounded-xl border border-indigo-200/80 bg-indigo-50/40 p-4">
            <div className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-indigo-800">
              <Sparkles aria-hidden="true" className="h-4 w-4 text-indigo-600" />
              <span>Differentiation Angles</span>
            </div>
            <ul className="mt-2 list-disc space-y-1.5 pl-4 text-xs text-slate-700">
              {differentiators.map((d, i) => (
                <li key={i}>{d}</li>
              ))}
            </ul>
          </div>
        )}
      </div>
      {limitations.length > 0 && (
        <details className="text-xs leading-relaxed text-slate-600">
          <summary className="cursor-pointer font-semibold">Evidence limitations</summary>
          <ul className="mt-2 list-disc space-y-1 pl-4">
            {limitations.map((note, i) => <li key={i}>{note}</li>)}
          </ul>
        </details>
      )}
    </div>
  );
}
