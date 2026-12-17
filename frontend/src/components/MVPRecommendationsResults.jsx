import React from 'react';
import {
  Layers,
  CheckCircle2,
  Sparkles,
  Compass,
  Wrench,
  AlertTriangle,
  ShieldAlert,
  Loader2,
} from 'lucide-react';

function FeatureCard({ feature, badgeClasses }) {
  return (
    <div className="min-w-0 rounded-xl border border-slate-200/80 bg-slate-50/50 p-4 transition hover:border-slate-300">
      <div className="flex flex-wrap items-start justify-between gap-2">
        <h6 className="text-sm font-bold text-slate-900">{feature.name}</h6>
        <span
          className={`rounded-full px-2.5 py-0.5 text-[11px] font-semibold ${badgeClasses}`}
        >
          {feature.priority}
        </span>
      </div>

      {feature.description && (
        <p className="mt-2 text-xs leading-relaxed text-slate-700">
          {feature.description}
        </p>
      )}

      <div className="mt-3 space-y-1.5 border-t border-slate-200/70 pt-2.5 text-xs text-slate-600">
        {feature.why_needed && (
          <p className="leading-relaxed">
            <span className="font-semibold text-slate-800">Why Needed:</span>{' '}
            {feature.why_needed}
          </p>
        )}
        {feature.solves_problem && (
          <p className="leading-relaxed">
            <span className="font-semibold text-slate-800">Solves Problem:</span>{' '}
            {feature.solves_problem}
          </p>
        )}
      </div>
    </div>
  );
}

function PriorityTierSection({
  title,
  subtitle,
  features,
  badgeClasses,
  headerAccentClass,
}) {
  if (!Array.isArray(features) || features.length === 0) return null;

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h5 className={`text-sm font-bold ${headerAccentClass}`}>
            {title} ({features.length})
          </h5>
          {subtitle && <p className="text-xs text-slate-500">{subtitle}</p>}
        </div>
      </div>

      <div className="grid gap-3 md:grid-cols-2">
        {features.map((feat, idx) => (
          <FeatureCard
            key={`${feat.name}-${idx}`}
            feature={feat}
            badgeClasses={badgeClasses}
          />
        ))}
      </div>
    </div>
  );
}

export default function MVPRecommendationsResults({
  mvpData,
  mvpError,
  isLoading = false,
}) {
  if (isLoading) {
    return (
      <div className="rounded-2xl border border-slate-200/90 bg-white p-6 shadow-sm">
        <div className="flex items-center gap-3">
          <Loader2 className="h-5 w-5 animate-spin text-indigo-600" />
          <div>
            <h4 className="text-sm font-bold text-slate-900">
              MVP Feature Recommendations
            </h4>
            <p className="text-xs text-slate-500">
              Synthesizing prioritized v1 features and differentiation strategy...
            </p>
          </div>
        </div>
      </div>
    );
  }

  if (!mvpData && !mvpError) return null;

  if (!mvpData && mvpError) {
    return (
      <div className="rounded-2xl border border-amber-200 bg-amber-50/80 p-6 shadow-sm">
        <div className="flex items-start gap-3">
          <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-amber-600" />
          <div>
            <h4 className="text-sm font-bold text-amber-900">
              MVP Feature Recommendations Unavailable
            </h4>
            <p className="mt-1 text-sm text-amber-800">{mvpError}</p>
          </div>
        </div>
      </div>
    );
  }

  const overview = mvpData?.mvp_overview || {};
  const targetUsers = Array.isArray(overview.target_users)
    ? overview.target_users
    : [];
  const mustHave = Array.isArray(mvpData?.must_have_features)
    ? mvpData.must_have_features
    : [];
  const shouldHave = Array.isArray(mvpData?.should_have_features)
    ? mvpData.should_have_features
    : [];
  const niceToHave = Array.isArray(mvpData?.nice_to_have_features)
    ? mvpData.nice_to_have_features
    : [];
  const differentiation = Array.isArray(mvpData?.competitor_differentiation)
    ? mvpData.competitor_differentiation
    : [];
  const devOrder = Array.isArray(mvpData?.development_recommendations)
    ? mvpData.development_recommendations
    : [];
  const limitations = Array.isArray(mvpData?.limitations)
    ? mvpData.limitations
    : [];

  const totalFeatures = mustHave.length + shouldHave.length + niceToHave.length;

  return (
    <div className="space-y-6 overflow-hidden rounded-2xl border border-slate-200/90 bg-white p-6 shadow-sm">
      {/* Section Header */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-4">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600">
            <Layers className="h-5 w-5" />
          </div>
          <div>
            <span className="text-[11px] font-semibold uppercase tracking-wider text-indigo-600">
              Milestone 3 • Product Scope
            </span>
            <h4 className="text-lg font-bold text-slate-900">
              MVP Feature Recommendations
            </h4>
          </div>
        </div>
        <span className="rounded-full border border-indigo-200 bg-indigo-50 px-3 py-1 text-xs font-semibold text-indigo-700">
          {totalFeatures} Prioritized Features
        </span>
      </div>

      {mvpError && (
        <div className="rounded-xl border border-amber-200 bg-amber-50/80 p-3.5 text-xs text-amber-800">
          {mvpError}
        </div>
      )}

      {/* 1. MVP Overview */}
      {(overview.description || overview.primary_problem || targetUsers.length > 0) && (
        <div className="space-y-3 rounded-xl border border-slate-200/80 bg-slate-50/60 p-4">
          <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-slate-600">
            <Sparkles className="h-4 w-4 text-indigo-600" />
            <span>MVP Overview</span>
          </div>

          {overview.description && (
            <p className="text-sm leading-relaxed text-slate-800">
              {overview.description}
            </p>
          )}

          {overview.primary_problem && (
            <p className="text-xs leading-relaxed text-slate-700">
              <span className="font-semibold text-slate-900">Primary Problem:</span>{' '}
              {overview.primary_problem}
            </p>
          )}

          {targetUsers.length > 0 && (
            <div className="pt-1">
              <span className="mr-2 text-xs font-semibold text-slate-700">
                Target Users:
              </span>
              <div className="mt-1.5 flex flex-wrap gap-1.5">
                {targetUsers.map((user, i) => (
                  <span
                    key={i}
                    className="rounded-full border border-slate-200 bg-white px-2.5 py-0.5 text-xs font-medium text-slate-700"
                  >
                    {user}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* 2. Feature Prioritization */}
      {totalFeatures > 0 ? (
        <div className="space-y-5">
          <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-slate-600">
            <CheckCircle2 className="h-4 w-4 text-emerald-600" />
            <span>Feature Prioritization</span>
          </div>

          <PriorityTierSection
            title="Must-Have Features"
            subtitle="Essential capabilities required for the initial v1 release"
            features={mustHave}
            badgeClasses="bg-emerald-50 text-emerald-700 ring-1 ring-emerald-200"
            headerAccentClass="text-emerald-800"
          />

          <PriorityTierSection
            title="Should-Have Features"
            subtitle="High-impact enhancements that strengthen usability and retention"
            features={shouldHave}
            badgeClasses="bg-amber-50 text-amber-800 ring-1 ring-amber-200"
            headerAccentClass="text-amber-800"
          />

          <PriorityTierSection
            title="Nice-to-Have Features"
            subtitle="Optional post-MVP capabilities for future iterations"
            features={niceToHave}
            badgeClasses="bg-slate-100 text-slate-700 ring-1 ring-slate-200"
            headerAccentClass="text-slate-700"
          />
        </div>
      ) : (
        <div className="rounded-xl border border-slate-200 bg-slate-50 p-4 text-xs text-slate-600">
          No MVP features were generated for this run.
        </div>
      )}

      {/* 3. Competitor Differentiation */}
      {differentiation.length > 0 && (
        <div className="space-y-2.5 border-t border-slate-100 pt-4">
          <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-slate-600">
            <Compass className="h-4 w-4 text-violet-600" />
            <span>Competitor Differentiation</span>
          </div>
          <ul className="space-y-2 text-xs text-slate-700">
            {differentiation.map((item, idx) => (
              <li
                key={idx}
                className="rounded-lg border border-slate-200/80 bg-slate-50/50 p-3 leading-relaxed"
              >
                {item}
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* 4. Development Recommendations */}
      {devOrder.length > 0 && (
        <div className="space-y-2.5 border-t border-slate-100 pt-4">
          <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-slate-600">
            <Wrench className="h-4 w-4 text-sky-600" />
            <span>Development Recommendations</span>
          </div>
          <ol className="list-decimal space-y-1.5 pl-5 text-xs text-slate-700">
            {devOrder.map((step, idx) => (
              <li key={idx} className="leading-relaxed">
                {step}
              </li>
            ))}
          </ol>
        </div>
      )}

      {/* Caveats */}
      {limitations.length > 0 && (
        <div className="rounded-xl border border-slate-200 bg-slate-50 p-3.5 text-xs text-slate-600">
          <div className="flex items-center gap-1.5 font-semibold text-slate-800">
            <ShieldAlert className="h-4 w-4 text-amber-600" />
            <span>Scope &amp; Validation Notes</span>
          </div>
          <ul className="mt-1.5 list-disc space-y-1 pl-5">
            {limitations.map((lim, i) => (
              <li key={i}>{lim}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}