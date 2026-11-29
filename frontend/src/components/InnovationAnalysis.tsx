import { BarChart3, BrainCircuit, ShieldAlert } from "lucide-react";

type PhraseMatch = {
  phrase: string;
  semantic_similarity: number;
  removal_sensitivity?: number;
};

type AnalysisMechanism = {
  mechanism_name: string;
  scientific_domain: string;
  similarity: number;
  evidence_status: string;
  scientifically_verified: boolean;
  hybrid_score?: number;
  relevance_score?: number;
  predicted_relevance?: number;
  retrieval_sources?: string[];
  explainability?: {
    status: string;
    full_problem_similarity?: number;
    phrases_evaluated?: number;
    matched_phrases?: PhraseMatch[];
  };
  knowledge_graph?: {
    database_match?: boolean;
  };
};

type AnalysisInnovation = {
  innovation_title?: string;
  limitations?: string[];
  advantages?: string[];
  validation_plan?: string[];
  implementation_steps?: string[];
};

type Props = {
  mechanisms: AnalysisMechanism[];
  innovation: AnalysisInnovation | null;
  model: string;
  retrievalMode: string;
  elapsedSeconds?: number;
};

function Metric({
  label,
  value,
  color = "text-cyan-300"
}: {
  label: string;
  value: string | number;
  color?: string;
}) {
  return (
    <div className="rounded-xl border border-slate-700/60 bg-slate-900/70 p-4">
      <p className="text-xs text-slate-400">{label}</p>
      <p className={`mt-2 break-words text-xl font-bold ${color}`}>
        {value}
      </p>
    </div>
  );
}

function ScoreBar({
  label,
  value,
  color
}: {
  label: string;
  value?: number;
  color: string;
}) {
  if (
    typeof value !== "number" ||
    !Number.isFinite(value)
  ) return null;

  const width = Math.max(0, Math.min(100, value * 100));

  return (
    <div className="space-y-1.5">
      <div className="flex justify-between gap-2 text-xs">
        <span className="text-slate-400">{label}</span>
        <span className="font-mono text-slate-200">
          {value.toFixed(4)}
        </span>
      </div>

      <div className="h-2 overflow-hidden rounded-full bg-slate-800">
        <div
          className={`h-full rounded-full ${color}`}
          style={{ width: `${width}%` }}
        />
      </div>
    </div>
  );
}

export default function InnovationAnalysis({
  mechanisms,
  innovation,
  model,
  retrievalMode,
  elapsedSeconds
}: Props) {

  if (!mechanisms.length && !innovation) return null;

  const validScores = mechanisms
    .map(item => item.similarity)
    .filter(value =>
      typeof value === "number" &&
      Number.isFinite(value)
    );

  const averageSimilarity = validScores.length
    ? validScores.reduce((sum, value) => sum + value, 0)
      / validScores.length
    : null;

  const graphMatches = mechanisms.filter(
    item => item.knowledge_graph?.database_match === true
  ).length;

  const hybridMatches = mechanisms.filter(
    item => (item.retrieval_sources?.length ?? 0) > 1
  ).length;

  const explainedMechanisms = mechanisms.filter(
    item => (item.explainability?.matched_phrases?.length ?? 0) > 0
  ).length;

  const domains = new Set(
    mechanisms
      .map(item => item.scientific_domain)
      .filter(value =>
        value && value.toLowerCase() !== "unspecified"
      )
  );

  return (
    <section className="space-y-6 rounded-2xl border border-cyan-500/20 bg-slate-950/50 p-5 md:p-6">

      <div className="flex items-center gap-3">
        <BarChart3 className="h-7 w-7 text-cyan-400" />

        <div>
          <h2 className="text-2xl font-bold text-white">
            Innovation Analysis Dashboard
          </h2>

          <p className="text-sm text-slate-400">
            Retrieval statistics and scientific assessment
          </p>
        </div>
      </div>

      {innovation?.innovation_title && (
        <div className="rounded-xl border border-violet-500/20 bg-violet-500/10 p-4">
          <p className="text-xs text-violet-300">
            Innovation under analysis
          </p>

          <h3 className="mt-2 text-lg font-semibold text-white">
            {innovation.innovation_title}
          </h3>
        </div>
      )}

      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">

        <Metric
          label="Retrieved mechanisms"
          value={mechanisms.length}
        />

        <Metric
          label="Mean semantic similarity"
          value={
            averageSimilarity === null
              ? "N/A"
              : averageSimilarity.toFixed(4)
          }
        />

        <Metric
          label="Scientific domains"
          value={domains.size}
          color="text-violet-300"
        />

        <Metric
          label="Backend request time"
          value={
            typeof elapsedSeconds === "number"
              ? `${elapsedSeconds.toFixed(2)}s`
              : "N/A"
          }
          color="text-emerald-300"
        />

        <Metric
          label="Retrieval mode"
          value={
            retrievalMode === "experimental"
              ? "Hybrid"
              : "Standard"
          }
        />

        <Metric
          label="Knowledge graph matches"
          value={`${graphMatches}/${mechanisms.length}`}
        />

        <Metric
          label="AI model"
          value={
            model === "none"
              ? "Offline"
              : model || "Not used"
          }
          color="text-violet-300"
        />

        <Metric
          label="Innovation validation"
          value="Pending"
          color="text-amber-300"
        />

      </div>

      {retrievalMode === "experimental" && (
        <div className="grid grid-cols-2 gap-3">

          <Metric
            label="Multi-source mechanisms"
            value={hybridMatches}
            color="text-violet-300"
          />

          <Metric
            label="Mechanisms with phrase matches"
            value={`${explainedMechanisms}/${mechanisms.length}`}
          />

        </div>
      )}

      <div className="space-y-4">

        <h3 className="text-lg font-semibold text-white">
          Mechanism Relevance Analysis
        </h3>

        <div className="flex flex-wrap gap-4 text-xs text-slate-400">

          <span className="flex items-center gap-2">
            <span className="h-2 w-2 rounded-full bg-cyan-400" />
            Semantic similarity
          </span>

          {retrievalMode === "experimental" && (
            <>
              <span className="flex items-center gap-2">
                <span className="h-2 w-2 rounded-full bg-violet-400" />
                Classifier relevance
              </span>

              <span className="flex items-center gap-2">
                <span className="h-2 w-2 rounded-full bg-emerald-400" />
                Hybrid ranking
              </span>
            </>
          )}

        </div>

        {mechanisms.map((item, index) => (
          <div
            key={`${item.mechanism_name}-${index}`}
            className="space-y-4 rounded-xl border border-slate-800 bg-slate-900/60 p-4"
          >

            <div className="flex items-start justify-between gap-3">

              <div>
                <h4 className="font-semibold text-white">
                  {index + 1}. {item.mechanism_name}
                </h4>

                <p className="text-xs text-slate-400">
                  {item.scientific_domain}
                </p>
              </div>

              <span className="rounded-full border border-amber-500/20 bg-amber-500/10 px-2 py-1 text-xs text-amber-300">
                {item.scientifically_verified
                  ? "Marked verified"
                  : "Unverified"}
              </span>

            </div>

            <ScoreBar
              label="Semantic similarity"
              value={item.similarity}
              color="bg-cyan-400"
            />

            <ScoreBar
              label="Classifier relevance"
              value={item.relevance_score}
              color="bg-violet-400"
            />

            <ScoreBar
              label="Hybrid ranking score"
              value={item.hybrid_score}
              color="bg-emerald-400"
            />

            {!!item.retrieval_sources?.length && (
              <div className="flex flex-wrap gap-2">
                {item.retrieval_sources.map(source => (
                  <span
                    key={source}
                    className="rounded-md border border-cyan-500/20 bg-cyan-500/10 px-2 py-1 text-xs text-cyan-300"
                  >
                    {source.replace(/_/g, " ")}
                  </span>
                ))}
              </div>
            )}

            {item.explainability && (
              <div className="space-y-3 border-t border-slate-800 pt-4">

                <div className="flex items-center gap-2">
                  <BrainCircuit className="h-4 w-4 text-violet-400" />

                  <h5 className="text-sm font-semibold text-violet-300">
                    Why this mechanism matched
                  </h5>
                </div>

                {item.explainability.matched_phrases?.length ? (
                  item.explainability.matched_phrases.map(
                    (match, matchIndex) => (
                      <div
                        key={matchIndex}
                        className="space-y-2 rounded-lg bg-slate-950/60 p-3"
                      >

                        <p className="text-sm text-cyan-200">
                          "{match.phrase}"
                        </p>

                        <ScoreBar
                          label="Phrase semantic similarity"
                          value={match.semantic_similarity}
                          color="bg-violet-400"
                        />

                        {typeof match.removal_sensitivity === "number" && (
                          <p className="text-xs text-slate-400">
                            Removal sensitivity:{" "}
                            {match.removal_sensitivity.toFixed(4)}
                          </p>
                        )}

                      </div>
                    )
                  )
                ) : (
                  <p className="text-xs text-slate-400">
                    No phrase matches available.
                    Status: {item.explainability.status}
                  </p>
                )}

              </div>
            )}

          </div>
        ))}

      </div>

      {innovation && (
        <div className="space-y-3">

          <h3 className="text-lg font-semibold text-white">
            Innovation Structure
          </h3>

          <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">

            <Metric
              label="Proposed advantages"
              value={innovation.advantages?.length ?? 0}
              color="text-emerald-300"
            />

            <Metric
              label="Identified limitations"
              value={innovation.limitations?.length ?? 0}
              color="text-amber-300"
            />

            <Metric
              label="Implementation steps"
              value={innovation.implementation_steps?.length ?? 0}
            />

            <Metric
              label="Proposed validation tasks"
              value={innovation.validation_plan?.length ?? 0}
              color="text-violet-300"
            />

          </div>

        </div>
      )}

      <div className="flex items-start gap-3 rounded-xl border border-amber-500/20 bg-amber-500/5 p-4">

        <ShieldAlert className="h-5 w-5 shrink-0 text-amber-400" />

        <div className="space-y-1">

          <p className="text-sm font-semibold text-amber-300">
            Scientific verification required
          </p>

          <p className="text-xs leading-relaxed text-slate-400">
            Similarity and ranking scores measure model-based
            relevance, not scientific accuracy, feasibility or
            probability of success. Phrase removal sensitivity
            is not proof of causation. Database matches are not
            independently verified scientific evidence.
            Proposed advantages and implementation steps
            require experimental validation.
          </p>

        </div>

      </div>

    </section>
  );
}
