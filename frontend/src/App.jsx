import React, { useState } from 'react';
import Navbar from './components/Navbar';
import HeroSection from './components/HeroSection';
import FlashcardSection from './components/FlashcardSection';
import IdeaForm from './components/IdeaForm';
import AnalysisResults from './components/AnalysisResults';
import MarketOpportunityResults from './components/MarketOpportunityResults';
import CompetitorResults from './components/CompetitorResults';
import MVPRecommendationsResults from './components/MVPRecommendationsResults';
import SwotRiskResults from './components/SwotRiskResults';
import GTMStrategyResults from './components/GTMStrategyResults';
import AdvisorChat from './components/AdvisorChat';
import { extractStartupIdea } from './services/api';

export default function App() {
  const [activeTab, setActiveTab] = useState('home');
  const [analysisResult, setAnalysisResult] = useState(null);
  const [savedIdeas, setSavedIdeas] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [researchError, setResearchError] = useState(null);
  const [successMessage, setSuccessMessage] = useState(null);

  const scrollToSubmission = () => {
    setActiveTab('submit');
    const el = document.getElementById('submission-section');
    if (el) el.scrollIntoView({ behavior: 'smooth' });
  };

  const handleAnalyzeIdea = async (payload) => {
    setIsLoading(true);
    setError(null);
    setResearchError(null);
    setSuccessMessage(null);

    try {
      const data = await extractStartupIdea(payload);
      const ideaData = data?.idea || data;
      const normalizedRecord = {
        ...ideaData,
        market_research: data?.market_research || null,
        research_error: data?.research_error || null,
        market_opportunity: data?.market_opportunity || null,
        market_opportunity_error: data?.market_opportunity_error || null,
        competitor_analysis: data?.competitor_analysis || null,
        competitor_error: data?.competitor_error || null,
        mvp_recommendations: data?.mvp_recommendations || null,
        mvp_error: data?.mvp_error || null,
        swot_risk_analysis: data?.swot_risk_analysis || null,
        gtm_strategy: data?.gtm_strategy || null,
        gtm_error: data?.gtm_error || null,
      };

      setAnalysisResult(normalizedRecord);
      setResearchError(data?.research_error || null);
      setIsLoading(false);
      setSuccessMessage(
        `Successfully analyzed "${ideaData.startup_name}" across extraction, market opportunity, competitors, MVP features, GTM strategy, SWOT & risk analysis, and research.`
      );
      setActiveTab('my-ideas');

      setTimeout(() => {
        const resEl = document.getElementById('results-section');
        if (resEl) resEl.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
      }, 150);

      setSavedIdeas((prev) => [
        { ...normalizedRecord, id: Date.now(), analyzedAt: new Date().toLocaleTimeString() },
        ...prev,
      ]);
    } catch (err) {
      setError(err.message || 'Failed to analyze startup idea.');
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 antialiased selection:bg-indigo-100 selection:text-indigo-900">
      <Navbar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        savedCount={savedIdeas.length}
      />

      <main>
        <HeroSection onAnalyzeClick={scrollToSubmission} />

        <FlashcardSection />

        <section
          id="submission-section"
          className="border-t border-slate-200/70 bg-gradient-to-b from-white to-slate-100/70 py-16 sm:py-20"
        >
          <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
            <div className="mx-auto max-w-2xl text-center">
              <span className="inline-block rounded-full bg-violet-50 px-3.5 py-1 text-xs font-semibold uppercase tracking-wider text-violet-600">
                AI Startup Analyzer
              </span>
              <h2 className="mt-3 text-3xl font-bold tracking-tight text-slate-900 sm:text-4xl">
                Validate & Structure Your Venture
              </h2>
              <p className="mt-3 text-base text-slate-600">
                Enter your idea on the left and review structured extraction, market opportunity,
                competitor insights, MVP recommendations, GTM strategy, SWOT & risk analysis,
                conversational advisory, and live research on the right.
              </p>
            </div>

            <div className="mt-12 grid items-start gap-8 lg:grid-cols-12">
              <div className="lg:col-span-5">
                <IdeaForm onSubmitIdea={handleAnalyzeIdea} isLoading={isLoading} />
              </div>

              <div className="space-y-6 lg:col-span-7">
                <AnalysisResults
                  result={analysisResult}
                  isLoading={isLoading}
                  isResearchLoading={false}
                  error={error}
                  researchError={researchError}
                  successMessage={successMessage}
                />

                <MarketOpportunityResults
                  opportunityData={analysisResult?.market_opportunity}
                  opportunityError={analysisResult?.market_opportunity_error}
                />

                <CompetitorResults
                  competitorData={analysisResult?.competitor_analysis}
                  competitorError={analysisResult?.competitor_error}
                />

                <SwotRiskResults data={analysisResult?.swot_risk_analysis} />
                <MVPRecommendationsResults
                  mvpData={analysisResult?.mvp_recommendations}
                  mvpError={analysisResult?.mvp_error}
                  isLoading={isLoading}
                />

                <GTMStrategyResults
                  gtmData={analysisResult?.gtm_strategy}
                  gtmError={analysisResult?.gtm_error}
                  isLoading={isLoading}
                />

                <AdvisorChat analysisResult={analysisResult} />
              </div>
            </div>

            {savedIdeas.length > 1 && (
              <div className="mt-12 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                <h3 className="text-sm font-bold uppercase tracking-wider text-slate-500">
                  Recent Ideas Analyzed This Session ({savedIdeas.length})
                </h3>
                <div className="mt-4 flex flex-wrap gap-3">
                  {savedIdeas.map((item) => (
                    <button
                      key={item.id}
                      onClick={() => {
                        setAnalysisResult(item);
                        setError(null);
                        setResearchError(item.research_error || null);
                      }}
                      className={`rounded-xl border px-4 py-2 text-left text-xs transition ${
                        analysisResult?.startup_name === item.startup_name
                          ? 'border-indigo-500 bg-indigo-50 font-semibold text-indigo-700'
                          : 'border-slate-200 bg-slate-50 text-slate-700 hover:bg-slate-100'
                      }`}
                    >
                      <span className="block font-bold">{item.startup_name}</span>
                      <span className="text-[11px] text-slate-400">
                        {item.industry} • {item.analyzedAt}
                      </span>
                    </button>
                  ))}
                </div>
              </div>
            )}
          </div>
        </section>
      </main>

      <footer className="border-t border-slate-200 bg-white py-8 text-center text-xs text-slate-500">
        <p className="font-semibold text-slate-700">
          Team Draco - AI-Powered Startup Validation System
        </p>
        <p className="mt-1">
          Milestone 3 - Multi-Agent Extraction, Opportunity, Competitors, MVP, GTM, SWOT, Advisor & Research
        </p>
      </footer>
    </div>
  );
}