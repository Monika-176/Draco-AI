import React from 'react';

function SourceLinks({ urls }) {
  if (!Array.isArray(urls) || urls.length === 0) return null;

  return (
    <div className="mt-2 flex flex-wrap gap-1.5">
      {urls.map((url, idx) => (
        <a
          key={`${url}-${idx}`}
          href={url}
          target="_blank"
          rel="noopener noreferrer"
          className="inline-flex items-center rounded-md border border-slate-200 bg-slate-50 px-2 py-0.5 text-[11px] font-medium text-indigo-600 hover:bg-indigo-50 hover:text-indigo-700"
        >
          Source {idx + 1}
        </a>
      ))}
    </div>
  );
}

function StringList({ items }) {
  if (!Array.isArray(items) || items.length === 0) return null;

  return (
    <ul className="mt-1.5 list-disc space-y-1 pl-4 text-xs text-slate-600">
      {items.map((item, idx) => (
        <li key={idx}>{typeof item === 'string' ? item : JSON.stringify(item)}</li>
      ))}
    </ul>
  );
}

export default function GTMStrategyResults({ gtmData, gtmError, isLoading }) {
  if (isLoading) {
    return (
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="h-5 w-48 animate-pulse rounded bg-slate-200" />
        <div className="mt-4 space-y-3">
          <div className="h-4 w-full animate-pulse rounded bg-slate-100" />
          <div className="h-4 w-5/6 animate-pulse rounded bg-slate-100" />
          <div className="h-4 w-2/3 animate-pulse rounded bg-slate-100" />
        </div>
      </div>
    );
  }

  if (!gtmData && !gtmError) return null;

  const {
    industry,
    geographic_scope,
    market_positioning,
    value_proposition,
    pricing_strategy,
    marketing_channels = [],
    customer_acquisition = [],
    launch_strategy = [],
    strategic_partnerships = [],
    success_metrics = [],
    sources = [],
    limitations = [],
  } = gtmData || {};

  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
      <div className="flex flex-wrap items-start justify-between gap-2 border-b border-slate-100 pb-4">
        <div>
          <span className="inline-block rounded-full bg-emerald-50 px-2.5 py-0.5 text-[11px] font-semibold uppercase tracking-wider text-emerald-700">
            Go-To-Market Strategy
          </span>
          <h3 className="mt-1 text-lg font-bold text-slate-900">
            GTM &amp; Launch Plan
          </h3>
        </div>
        {(industry || geographic_scope) && (
          <div className="flex flex-wrap gap-1.5 text-[11px] font-medium text-slate-600">
            {industry && (
              <span className="rounded-md bg-slate-100 px-2 py-0.5">{industry}</span>
            )}
            {geographic_scope && (
              <span className="rounded-md bg-slate-100 px-2 py-0.5">
                {geographic_scope}
              </span>
            )}
          </div>
        )}
      </div>

      {gtmError && (
        <div className="mt-4 rounded-xl border border-amber-200 bg-amber-50 p-3 text-xs text-amber-800">
          <span className="font-semibold">GTM Notice: </span>
          {gtmError}
        </div>
      )}

      {gtmData && (
        <div className="mt-5 space-y-6">
          {/* Market Positioning */}
          {market_positioning && (
            <section>
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500">
                Market Positioning
              </h4>
              <div className="mt-2 rounded-xl border border-slate-100 bg-slate-50/70 p-4 text-xs text-slate-700 space-y-2">
                {market_positioning.positioning_statement && (
                  <p>
                    <span className="font-semibold text-slate-900">Positioning: </span>
                    {market_positioning.positioning_statement}
                  </p>
                )}
                {market_positioning.differentiation && (
                  <p>
                    <span className="font-semibold text-slate-900">Differentiation: </span>
                    {market_positioning.differentiation}
                  </p>
                )}
                {market_positioning.target_market && (
                  <p>
                    <span className="font-semibold text-slate-900">Target Market: </span>
                    {market_positioning.target_market}
                  </p>
                )}
              </div>
            </section>
          )}

          {/* Value Proposition */}
          {value_proposition && (
            <section>
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500">
                Value Proposition
              </h4>
              <div className="mt-2 rounded-xl border border-slate-100 bg-slate-50/70 p-4 text-xs text-slate-700 space-y-3">
                {value_proposition.core_value && (
                  <p>
                    <span className="font-semibold text-slate-900">Core Value: </span>
                    {value_proposition.core_value}
                  </p>
                )}
                <div className="grid gap-3 sm:grid-cols-2">
                  {Array.isArray(value_proposition.customer_benefits) &&
                    value_proposition.customer_benefits.length > 0 && (
                      <div>
                        <p className="font-semibold text-slate-900">Customer Benefits</p>
                        <StringList items={value_proposition.customer_benefits} />
                      </div>
                    )}
                  {Array.isArray(value_proposition.customer_pain_points_addressed) &&
                    value_proposition.customer_pain_points_addressed.length > 0 && (
                      <div>
                        <p className="font-semibold text-slate-900">Pain Points Addressed</p>
                        <StringList items={value_proposition.customer_pain_points_addressed} />
                      </div>
                    )}
                </div>
              </div>
            </section>
          )}

          {/* Pricing Strategy */}
          {pricing_strategy && (
            <section>
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500">
                Pricing Strategy
              </h4>
              <div className="mt-2 rounded-xl border border-slate-100 bg-slate-50/70 p-4 text-xs text-slate-700 space-y-2">
                {pricing_strategy.recommended_model && (
                  <p>
                    <span className="font-semibold text-slate-900">Recommended Model: </span>
                    {pricing_strategy.recommended_model}
                  </p>
                )}
                {pricing_strategy.rationale && (
                  <p>
                    <span className="font-semibold text-slate-900">Rationale: </span>
                    {pricing_strategy.rationale}
                  </p>
                )}
                {Array.isArray(pricing_strategy.pricing_considerations) &&
                  pricing_strategy.pricing_considerations.length > 0 && (
                    <div>
                      <p className="font-semibold text-slate-900">Considerations</p>
                      <StringList items={pricing_strategy.pricing_considerations} />
                    </div>
                  )}
                {pricing_strategy.evidence && (
                  <p className="text-slate-600">
                    <span className="font-semibold text-slate-800">Evidence: </span>
                    {Array.isArray(pricing_strategy.evidence)
                      ? pricing_strategy.evidence.join(' • ')
                      : pricing_strategy.evidence}
                  </p>
                )}
                <SourceLinks urls={pricing_strategy.source_urls} />
              </div>
            </section>
          )}

          {/* Marketing Channels */}
          {Array.isArray(marketing_channels) && marketing_channels.length > 0 && (
            <section>
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500">
                Marketing Channels
              </h4>
              <div className="mt-2 grid gap-3 sm:grid-cols-2">
                {marketing_channels.map((ch, idx) => (
                  <div
                    key={idx}
                    className="rounded-xl border border-slate-100 bg-white p-3.5 text-xs shadow-xs"
                  >
                    <p className="font-bold text-slate-900">{ch.channel}</p>
                    {ch.description && <p className="mt-1 text-slate-600">{ch.description}</p>}
                    {ch.suitability && (
                      <p className="mt-1.5 text-slate-700">
                        <span className="font-semibold">Suitability: </span>
                        {ch.suitability}
                      </p>
                    )}
                    {ch.evidence && (
                      <p className="mt-1 text-slate-500">
                        <span className="font-semibold">Evidence: </span>
                        {Array.isArray(ch.evidence) ? ch.evidence.join(' • ') : ch.evidence}
                      </p>
                    )}
                    <SourceLinks urls={ch.source_urls} />
                  </div>
                ))}
              </div>
            </section>
          )}

          {/* Customer Acquisition */}
          {Array.isArray(customer_acquisition) && customer_acquisition.length > 0 && (
            <section>
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500">
                Customer Acquisition
              </h4>
              <div className="mt-2 space-y-2.5">
                {customer_acquisition.map((item, idx) => (
                  <div
                    key={idx}
                    className="rounded-xl border border-slate-100 bg-slate-50/70 p-3.5 text-xs"
                  >
                    <p className="font-bold text-slate-900">{item.strategy}</p>
                    {item.description && <p className="mt-1 text-slate-600">{item.description}</p>}
                    {item.target_customers && (
                      <p className="mt-1 text-slate-700">
                        <span className="font-semibold">Target Customers: </span>
                        {item.target_customers}
                      </p>
                    )}
                    <SourceLinks urls={item.source_urls} />
                  </div>
                ))}
              </div>
            </section>
          )}

          {/* Launch Strategy */}
          {Array.isArray(launch_strategy) && launch_strategy.length > 0 && (
            <section>
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500">
                Launch Strategy
              </h4>
              <div className="mt-2 space-y-2.5">
                {launch_strategy.map((phaseItem, idx) => (
                  <div
                    key={idx}
                    className="rounded-xl border border-slate-100 bg-white p-3.5 text-xs"
                  >
                    <p className="font-bold text-indigo-700">{phaseItem.phase}</p>
                    {Array.isArray(phaseItem.activities) && phaseItem.activities.length > 0 && (
                      <div className="mt-2">
                        <p className="font-semibold text-slate-800">Activities</p>
                        <StringList items={phaseItem.activities} />
                      </div>
                    )}
                    {Array.isArray(phaseItem.objectives) && phaseItem.objectives.length > 0 && (
                      <div className="mt-2">
                        <p className="font-semibold text-slate-800">Objectives</p>
                        <StringList items={phaseItem.objectives} />
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </section>
          )}

          {/* Strategic Partnerships */}
          {Array.isArray(strategic_partnerships) && strategic_partnerships.length > 0 && (
            <section>
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500">
                Strategic Partnerships
              </h4>
              <div className="mt-2 grid gap-3 sm:grid-cols-2">
                {strategic_partnerships.map((partner, idx) => (
                  <div
                    key={idx}
                    className="rounded-xl border border-slate-100 bg-slate-50/70 p-3.5 text-xs"
                  >
                    <p className="font-bold text-slate-900">{partner.partner_type}</p>
                    {partner.purpose && <p className="mt-1 text-slate-600">{partner.purpose}</p>}
                    {partner.potential_benefits && (
                      <p className="mt-1 text-slate-700">
                        <span className="font-semibold">Benefits: </span>
                        {Array.isArray(partner.potential_benefits)
                          ? partner.potential_benefits.join(' • ')
                          : partner.potential_benefits}
                      </p>
                    )}
                    <SourceLinks urls={partner.source_urls} />
                  </div>
                ))}
              </div>
            </section>
          )}

          {/* Success Metrics */}
          {Array.isArray(success_metrics) && success_metrics.length > 0 && (
            <section>
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500">
                Success Metrics
              </h4>
              <div className="mt-2 overflow-x-auto rounded-xl border border-slate-100">
                <table className="min-w-full divide-y divide-slate-100 text-left text-xs">
                  <thead className="bg-slate-50 text-slate-600">
                    <tr>
                      <th className="px-3 py-2 font-semibold">Metric</th>
                      <th className="px-3 py-2 font-semibold">Purpose</th>
                      <th className="px-3 py-2 font-semibold">Measurement</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 bg-white text-slate-700">
                    {success_metrics.map((m, idx) => (
                      <tr key={idx}>
                        <td className="px-3 py-2 font-medium text-slate-900">{m.metric}</td>
                        <td className="px-3 py-2">{m.purpose || '—'}</td>
                        <td className="px-3 py-2">{m.measurement || 'Not specified'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          )}

          {/* Limitations */}
          {Array.isArray(limitations) && limitations.length > 0 && (
            <section className="rounded-xl border border-slate-200 bg-slate-50 p-3.5 text-xs text-slate-600">
              <h4 className="font-bold text-slate-800">Limitations</h4>
              <StringList items={limitations} />
            </section>
          )}

          {/* Sources */}
          {Array.isArray(sources) && sources.length > 0 && (
            <section className="border-t border-slate-100 pt-3">
              <h4 className="text-[11px] font-bold uppercase tracking-wider text-slate-500">
                GTM Research Sources ({sources.length})
              </h4>
              <div className="mt-2 flex flex-wrap gap-2">
                {sources.map((src, idx) => {
                  const url = typeof src === 'string' ? src : src?.url;
                  const label =
                    typeof src === 'string'
                      ? `Source ${idx + 1}`
                      : src?.title || `Source ${idx + 1}`;
                  if (!url) return null;
                  return (
                    <a
                      key={`${url}-${idx}`}
                      href={url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="rounded-md border border-slate-200 bg-white px-2.5 py-1 text-[11px] text-indigo-600 hover:bg-indigo-50"
                    >
                      {label}
                    </a>
                  );
                })}
              </div>
            </section>
          )}
        </div>
      )}
    </div>
  );
}