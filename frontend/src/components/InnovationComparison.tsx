import { useState } from "react";
import {
  Columns2,
  BrainCircuit,
  Sparkles,
  AlertCircle,
  ShieldAlert
} from "lucide-react";

type Mode = "standard" | "experimental";

type Mechanism = {
  mechanism_name: string;
  scientific_domain: string;
  similarity: number;
  hybrid_score?: number;
  relevance_score?: number;
};

type Innovation = {
  innovation_title?: string;
  proposed_solution?: string;
  working_principle?: string;
  advantages?: string[];
  limitations?: string[];
  mechanisms_used?: string[];
};

type Response = {
  status: string;
  model_used: string;
  generation_mode?: string;
  fallback_used?: boolean;
  innovation: Innovation;
  retrieved_mechanisms: Mechanism[];
};

export type ComparisonSnapshot = {
  mode: Mode;
  problem: string;
  topK: number;
  payload: Record<string, unknown>;
  response: Response;
};

type Props = {
  baseline: ComparisonSnapshot;
  counterpart: ComparisonSnapshot | null;
  onCounterpart: (snapshot: ComparisonSnapshot) => void;
};

const API = "http://127.0.0.1:8000";

function isOffline(response: Response) {
  return (
    response.generation_mode === "retrieval_based_offline" ||
    response.model_used === "none"
  );
}

function formatScore(value?: number) {
  return typeof value === "number" && Number.isFinite(value)
    ? value.toFixed(4)
    : "Not available";
}

function meanSimilarity(mechanisms: Mechanism[]) {
  const values = mechanisms
    .map(item => item.similarity)
    .filter(value => Number.isFinite(value));

  return values.length
    ? values.reduce((sum, value) => sum + value, 0) /
        values.length
    : undefined;
}

function Details({
  title,
  items
}: {
  title: string;
  items?: string[];
}) {
  return (
    <div className="space-y-2">
      <h4 className="font-semibold text-cyan-300">
        {title}
      </h4>

      {items?.length ? (
        <ul className="list-disc space-y-2 pl-5 text-sm text-slate-300">
          {items.map((item, index) => (
            <li key={index}>{item}</li>
          ))}
        </ul>
      ) : (
        <p className="text-sm text-slate-500">
          Not provided
        </p>
      )}
    </div>
  );
}

function ResultCard({
  snapshot,
  mode
}: {
  snapshot: ComparisonSnapshot | null;
  mode: Mode;
}) {
  const experimental = mode === "experimental";

  const Icon = experimental
    ? Sparkles
    : BrainCircuit;

  const color = experimental
    ? "text-cyan-300"
    : "text-slate-300";

  const response = snapshot?.response;

  const mechanisms =
    response?.retrieved_mechanisms || [];

  const innovation = response?.innovation;

  return (
    <article className="min-w-0 space-y-5 rounded-2xl border border-slate-700 bg-slate-900/60 p-5">

      <div className="flex items-center gap-3">
        <Icon className={`h-6 w-6 ${color}`} />

        <div>
          <h3 className={`text-xl font-bold ${color}`}>
            {experimental ? "Experimental" : "Standard"}
          </h3>

          <p className="text-xs text-slate-400">
            {experimental
              ? "Requested hybrid retrieval"
              : "Requested original retrieval"}
          </p>
        </div>
      </div>

      {!response ? (
        <div className="rounded-xl border border-dashed border-slate-700 p-8 text-center text-sm text-slate-500">
          Generate the missing innovation to compare.
        </div>
      ) : (
        <>
          <div className="space-y-2 rounded-xl bg-slate-950/70 p-4">

            <p className="text-xs text-slate-400">
              Generation model
            </p>

            <p className="break-all text-sm font-semibold text-white">
              {isOffline(response)
                ? "Offline retrieval outline"
                : response.model_used}
            </p>

            {response.generation_mode === "general_ai_fallback" && (
              <p className="rounded-lg bg-cyan-500/10 p-3 text-xs text-cyan-200">
                Archived response. No matching scientific
                mechanisms were retrieved.
              </p>
            )}

            {response.fallback_used && (
              <p className="text-xs text-amber-300">
                Fallback was used
              </p>
            )}

            {isOffline(response) && (
              <p className="text-xs text-amber-300">
                AI generation was unavailable.
                Offline retrieval may differ from
                the requested retrieval mode.
              </p>
            )}

          </div>

          <div className="grid grid-cols-2 gap-3">

            <div className="rounded-xl bg-slate-950/70 p-4">
              <p className="text-xs text-slate-400">
                Retrieved mechanisms
              </p>

              <p className={`mt-2 text-2xl font-bold ${color}`}>
                {mechanisms.length}
              </p>
            </div>

            <div className="rounded-xl bg-slate-950/70 p-4">
              <p className="text-xs text-slate-400">
                Mean similarity
              </p>

              <p className={`mt-2 text-xl font-bold ${color}`}>
                {formatScore(meanSimilarity(mechanisms))}
              </p>
            </div>

          </div>

          <div className="space-y-3">

            <h4 className="font-semibold text-white">
              Retrieved Scientific Mechanisms
            </h4>

            {mechanisms.length === 0 && (
              <p className="text-sm text-slate-400">
                No matching scientific mechanisms.
              </p>
            )}

            {mechanisms.map((mechanism, index) => (
              <div
                key={index}
                className="space-y-2 rounded-xl border border-slate-800 bg-slate-950/60 p-3"
              >

                <p className="text-sm font-semibold text-white">
                  {index + 1}. {mechanism.mechanism_name}
                </p>

                <p className="text-xs text-slate-500">
                  {mechanism.scientific_domain}
                </p>

                <div className="flex justify-between gap-2 text-xs">
                  <span className="text-slate-400">
                    Semantic similarity
                  </span>

                  <span className={color}>
                    {formatScore(mechanism.similarity)}
                  </span>
                </div>

                {Number.isFinite(mechanism.similarity) && (
                  <div className="h-1.5 overflow-hidden rounded-full bg-slate-800">
                    <div
                      className={
                        experimental
                          ? "h-full rounded-full bg-cyan-400"
                          : "h-full rounded-full bg-slate-400"
                      }
                      style={{
                        width: `${Math.max(
                          0,
                          Math.min(100, mechanism.similarity * 100)
                        )}%`
                      }}
                    />
                  </div>
                )}

                {typeof mechanism.hybrid_score === "number" && (
                  <div className="flex justify-between text-xs">
                    <span className="text-slate-400">
                      Hybrid score
                    </span>

                    <span className="text-violet-300">
                      {formatScore(mechanism.hybrid_score)}
                    </span>
                  </div>
                )}

                {typeof mechanism.relevance_score === "number" && (
                  <div className="flex justify-between text-xs">
                    <span className="text-slate-400">
                      Classifier relevance
                    </span>

                    <span className="text-emerald-300">
                      {formatScore(mechanism.relevance_score)}
                    </span>
                  </div>
                )}

              </div>
            ))}

          </div>

          <div className="space-y-4 border-t border-slate-700 pt-5">

            <h3 className={`text-lg font-bold ${color}`}>
              {innovation?.innovation_title ||
                "Untitled innovation"}
            </h3>

            <div className="space-y-2">
              <h4 className="font-semibold text-cyan-300">
                Proposed Solution
              </h4>

              <p className="text-sm leading-relaxed text-slate-300">
                {innovation?.proposed_solution ||
                  "Not provided"}
              </p>
            </div>

            <div className="space-y-2">
              <h4 className="font-semibold text-cyan-300">
                Working Principle
              </h4>

              <p className="text-sm leading-relaxed text-slate-300">
                {innovation?.working_principle ||
                  "Not provided"}
              </p>
            </div>

            <Details
              title="Mechanisms Used"
              items={innovation?.mechanisms_used}
            />

            <Details
              title="Advantages"
              items={innovation?.advantages}
            />

            <Details
              title="Limitations"
              items={innovation?.limitations}
            />

          </div>
        </>
      )}

    </article>
  );
}

export default function InnovationComparison({
  baseline,
  counterpart,
  onCounterpart
}: Props) {

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const targetMode: Mode =
    baseline.mode === "standard"
      ? "experimental"
      : "standard";

  const standard =
    baseline.mode === "standard"
      ? baseline
      : counterpart;

  const experimental =
    baseline.mode === "experimental"
      ? baseline
      : counterpart;

  async function generateCounterpart() {

    if (loading || counterpart) return;

    setLoading(true);
    setError("");

    try {

      const endpoint =
        targetMode === "experimental"
          ? "/api/innovate-experimental"
          : "/api/innovate";

      const response = await fetch(
        `${API}${endpoint}`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify(baseline.payload),
          signal: AbortSignal.timeout(420000)
        }
      );

      const data = await response.json().catch(() => null);

      if (
        !response.ok ||
        !data ||
        data.status !== "success" ||
        !data.innovation ||
        !Array.isArray(data.retrieved_mechanisms)
      ) {
        throw new Error(
          "The comparison innovation could not be generated."
        );
      }

      onCounterpart({
        mode: targetMode,
        problem: baseline.problem,
        topK: baseline.topK,
        payload: baseline.payload,
        response: data
      });

    } catch {

      setError(
        "Comparison generation failed. Your original innovation remains unchanged. Please try again."
      );

    } finally {

      setLoading(false);

    }
  }

  return (
    <section className="space-y-6 rounded-2xl border border-cyan-500/20 bg-slate-950/50 p-5">

      <div className="flex items-center gap-3">

        <Columns2 className="h-7 w-7 text-cyan-400" />

        <div>
          <h2 className="text-2xl font-bold text-white">
            Innovation Comparison
          </h2>

          <p className="text-sm text-slate-400">
            Standard vs Experimental SYNAPSE
          </p>
        </div>

      </div>

      <div className="space-y-3 rounded-xl border border-slate-800 bg-slate-900/70 p-4">

        <p className="text-xs font-semibold text-cyan-300">
          Shared Research Problem
        </p>

        <p className="text-sm text-white">
          {baseline.problem}
        </p>

        <p className="text-xs text-slate-400">
          Requested Top K: {baseline.topK}
        </p>

      </div>

      {!counterpart && (
        <div className="space-y-3">

          <button
            type="button"
            disabled={loading}
            onClick={generateCounterpart}
            className="flex items-center gap-3 rounded-xl bg-cyan-500 px-5 py-3 text-sm font-bold text-slate-950 transition hover:bg-cyan-400 disabled:opacity-50"
          >

            {loading ? (
              <span className="h-4 w-4 animate-spin rounded-full border-2 border-slate-950/30 border-t-slate-950" />
            ) : (
              <Columns2 className="h-4 w-4" />
            )}

            {loading
              ? "Generating comparison innovation..."
              : `Generate ${targetMode === "standard"
                  ? "Standard"
                  : "Experimental"} Comparison`}

          </button>

          <p className="text-xs text-slate-400">
            Your existing innovation will be reused.
            The missing result requires one additional
            innovation request and may be saved to discovery history.
          </p>

        </div>
      )}

      {error && (
        <div
          role="alert"
          className="flex items-start gap-3 rounded-xl border border-red-500/20 bg-red-500/5 p-4 text-sm text-red-300"
        >
          <AlertCircle className="h-5 w-5 shrink-0" />
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">

        <ResultCard
          mode="standard"
          snapshot={standard}
        />

        <ResultCard
          mode="experimental"
          snapshot={experimental}
        />

      </div>

      <div className="overflow-x-auto rounded-xl border border-slate-800">

        <table className="w-full text-left text-sm">

          <thead className="bg-slate-900 text-slate-300">
            <tr>
              <th className="p-3">Designed capability</th>
              <th className="p-3">Standard</th>
              <th className="p-3">Experimental</th>
            </tr>
          </thead>

          <tbody className="divide-y divide-slate-800 text-slate-400">

            {[
              ["Semantic retrieval", "Yes", "Yes"],
              ["400K knowledge index", "No", "Yes"],
              ["Hybrid ranking", "No", "Yes"],
              ["Classifier reranking", "No", "Yes"],
              ["Phrase explainability", "No", "Yes"],
              ["Knowledge graph", "Yes", "Yes"],
              ["AI provider fallback", "Yes", "Yes"]
            ].map(([feature, standardValue, experimentalValue]) => (
              <tr key={feature}>

                <td className="p-3">{feature}</td>

                <td className="p-3">{standardValue}</td>

                <td className="p-3 text-cyan-300">
                  {experimentalValue}
                </td>

              </tr>
            ))}

          </tbody>

        </table>

      </div>

      <div className="flex items-start gap-3 rounded-xl border border-amber-500/20 bg-amber-500/5 p-4">

        <ShieldAlert className="h-5 w-5 shrink-0 text-amber-400" />

        <p className="text-xs leading-relaxed text-slate-400">
          This comparison demonstrates differences in
          retrieval and generated concepts. Designed
          capabilities may be unavailable during fallback.
          Similarity scores from different retrieval
          engines are not necessarily directly comparable.
          Neither innovation has been experimentally
          validated. Different AI models and generation
          variability may also influence the results.
        </p>

      </div>

    </section>
  );
}
