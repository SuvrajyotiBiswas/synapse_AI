import { useState } from "react";
import {
  BookOpen,
  Search,
  ExternalLink,
  ShieldAlert,
  Loader2
} from "lucide-react";

type Publication = {
  title: string;
  authors?: string[];
  year?: number;
  abstract?: string;
  url?: string;
  doi?: string;
  similarity?: number;
  semantic_similarity?: number;
  comparison_basis?: string;
};

type Assessment = {
  status: string;
  assessment?: string;
  queries?: string[];
  queries_attempted?: number;
  successful_searches?: number;
  unique_publications?: number;
  publications_with_abstracts?: number;
  maximum_similarity?: number | null;
  mean_similarity?: number | null;
  closest_publications?: Publication[];
  patent_search_performed?: boolean;
  novelty_confirmed?: boolean;
  scientifically_verified?: boolean;
  limitations?: string[];
  elapsed_seconds?: number;
};

type Props = {
  problem: string;
  innovation: object;
  mechanisms: object[];
};

function formatScore(value?: number | null) {
  return typeof value === "number" &&
    Number.isFinite(value)
    ? value.toFixed(4)
    : "N/A";
}

function safeUrl(value?: string) {
  if (!value) return undefined;

  try {
    const url = new URL(value);

    return ["http:", "https:"].includes(url.protocol)
      ? url.href
      : undefined;
  } catch {
    return undefined;
  }
}

export default function NoveltyAssessment({
  problem,
  innovation,
  mechanisms
}: Props) {

  const [loading, setLoading] = useState(false);

  const [error, setError] = useState("");

  const [assessment, setAssessment] =
    useState<Assessment | null>(null);

  async function assessNovelty() {

    setLoading(true);
    setError("");
    setAssessment(null);

    try {

      const response = await fetch(
        "http://127.0.0.1:8000/api/assess-novelty",
        {
          method: "POST",
          signal: AbortSignal.timeout(120000),
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            problem,
            innovation,
            mechanisms
          })
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Scientific assessment request failed."
        );
      }

      if (!data.novelty_assessment) {
        throw new Error("Assessment data unavailable.");
      }

      setAssessment(data.novelty_assessment);

    } catch (err) {

      setError(
        err instanceof Error
          ? err.message
          : "Scientific assessment unavailable."
      );

    } finally {
      setLoading(false);
    }
  }

  const metrics = [
    {
      label: "Publications found",
      value: assessment?.unique_publications ?? "N/A"
    },
    {
      label: "Maximum literature similarity",
      value: formatScore(assessment?.maximum_similarity)
    },
    {
      label: "Mean literature similarity",
      value: formatScore(assessment?.mean_similarity)
    },
    {
      label: "Successful literature searches",
      value: assessment
        ? `${assessment.successful_searches ?? 0}/${assessment.queries_attempted ?? 0}`
        : "N/A"
    },
    {
      label: "Publications with abstracts",
      value: assessment?.publications_with_abstracts ?? "N/A"
    },
    {
      label: "Assessment time",
      value: typeof assessment?.elapsed_seconds === "number"
        ? `${assessment.elapsed_seconds.toFixed(2)}s`
        : "N/A"
    }
  ];

  return (
    <section className="space-y-5 rounded-2xl border border-violet-500/20 bg-slate-950/50 p-5 md:p-6">

      <div className="flex flex-wrap items-center justify-between gap-4">

        <div className="flex items-center gap-3">

          <BookOpen className="h-7 w-7 text-violet-400" />

          <div>
            <h2 className="text-xl font-bold text-white">
              Scientific Novelty Assessment
            </h2>

            <p className="text-sm text-slate-400">
              Preliminary literature comparison using OpenAlex
            </p>
          </div>

        </div>

        <button
          type="button"
          disabled={loading || !problem.trim()}
          onClick={assessNovelty}
          className="flex items-center gap-2 rounded-xl border border-violet-500/30 bg-violet-500/15 px-4 py-3 text-sm font-semibold text-violet-200 transition hover:bg-violet-500/25 disabled:opacity-50"
        >

          {loading
            ? <Loader2 className="h-4 w-4 animate-spin" />
            : <Search className="h-4 w-4" />
          }

          {loading
            ? "Searching literature..."
            : assessment
              ? "Reassess Novelty"
              : "Assess Scientific Novelty"
          }

        </button>

      </div>

      {!assessment && !loading && !error && (
        <p className="text-sm leading-relaxed text-slate-400">
          Compare this innovation against related scientific
          publications to identify potential conceptual overlap
          and guide further research.
        </p>
      )}

      {loading && (
        <div role="status" className="rounded-xl bg-violet-500/5 p-4 text-sm text-violet-300">
          Retrieving related publications and calculating
          semantic similarity using the local embedding model.
        </div>
      )}

      {error && (
        <div role="alert" className="rounded-xl border border-red-500/20 bg-red-500/10 p-4 text-sm text-red-300">
          {error}
          {" "}Your original innovation remains available.
        </div>
      )}

      {assessment && (
        <>

          <div className="rounded-xl border border-slate-700 bg-slate-900/70 p-4">

            <p className="text-xs text-slate-400">
              Assessment status
            </p>

            <p className="mt-1 font-semibold capitalize text-violet-300">
              {assessment.status.replace(/_/g, " ")}
            </p>

            {assessment.assessment && (
              <p className="mt-2 text-sm text-slate-300">
                {assessment.assessment}
              </p>
            )}

          </div>

          <div className="grid grid-cols-2 gap-3 lg:grid-cols-3">

            {metrics.map(metric => (
              <div
                key={metric.label}
                className="rounded-xl border border-slate-800 bg-slate-900/60 p-4"
              >
                <p className="text-xs text-slate-400">
                  {metric.label}
                </p>

                <p className="mt-2 text-xl font-bold text-violet-300">
                  {metric.value}
                </p>
              </div>
            ))}

          </div>

          {!!assessment.queries?.length && (
            <div className="space-y-2">

              <h3 className="text-sm font-semibold text-white">
                Literature search queries
              </h3>

              {assessment.queries.map((query, index) => (
                <p
                  key={index}
                  className="rounded-lg bg-slate-900 p-3 text-xs text-slate-400"
                >
                  {query}
                </p>
              ))}

            </div>
          )}

          <div className="space-y-3">

            <h3 className="text-lg font-semibold text-white">
              Closest Scientific Publications
            </h3>

            {!assessment.closest_publications?.length && (
              <p className="text-sm text-slate-400">
                No comparable publications available.
                This does not establish originality.
              </p>
            )}

            {assessment.closest_publications?.map((paper, index) => {

              const score =
                paper.semantic_similarity ?? paper.similarity;

              const url = safeUrl(paper.url);

              return (
                <article
                  key={`${paper.title}-${index}`}
                  className="space-y-3 rounded-xl border border-slate-800 bg-slate-900/60 p-4"
                >

                  <div className="flex items-start justify-between gap-3">

                    <h4 className="font-semibold text-white">
                      {index + 1}. {paper.title}
                    </h4>

                    {url && (
                      <a
                        href={url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="shrink-0 text-cyan-400 hover:text-cyan-200"
                        aria-label="Open publication"
                      >
                        <ExternalLink className="h-4 w-4" />
                      </a>
                    )}

                  </div>

                  <p className="text-xs text-slate-400">
                    {paper.authors?.join(", ") || "Authors unavailable"}
                    {paper.year && ` | ${paper.year}`}
                  </p>

                  {typeof score === "number" &&
                    Number.isFinite(score) && (
                    <div className="space-y-2">

                      <div className="flex justify-between text-xs">
                        <span className="text-slate-400">
                          Semantic similarity
                        </span>

                        <span className="font-mono text-violet-300">
                          {formatScore(score)}
                        </span>
                      </div>

                      <div className="h-2 overflow-hidden rounded-full bg-slate-800">
                        <div
                          className="h-full rounded-full bg-violet-400"
                          style={{
                            width: `${Math.max(0, Math.min(100, score * 100))}%`
                          }}
                        />
                      </div>

                    </div>
                  )}

                  {paper.comparison_basis && (
                    <p className="text-xs capitalize text-slate-500">
                      Comparison basis:{" "}
                      {paper.comparison_basis.replace(/_/g, " ")}
                    </p>
                  )}

                  {paper.abstract && (
                    <p className="text-sm leading-relaxed text-slate-300">
                      {paper.abstract}
                    </p>
                  )}

                  {paper.doi && (
                    <p className="break-all text-xs text-cyan-300">
                      DOI: {paper.doi}
                    </p>
                  )}

                </article>
              );
            })}

          </div>

          <div className="grid grid-cols-2 gap-3">

            <div className="rounded-xl border border-amber-500/20 bg-amber-500/5 p-4">

              <p className="text-xs text-slate-400">
                Patent search
              </p>

              <p className="mt-1 font-semibold text-amber-300">
                {assessment.patent_search_performed
                  ? "Performed"
                  : "Not performed"}
              </p>

            </div>

            <div className="rounded-xl border border-amber-500/20 bg-amber-500/5 p-4">

              <p className="text-xs text-slate-400">
                Scientific novelty
              </p>

              <p className="mt-1 font-semibold text-amber-300">
                Not established
              </p>

            </div>

          </div>

          {!!assessment.limitations?.length && (
            <div className="space-y-2">

              <h3 className="font-semibold text-amber-300">
                Assessment Limitations
              </h3>

              <ul className="list-disc space-y-1 pl-5 text-sm text-slate-400">

                {assessment.limitations.map((item, index) => (
                  <li key={index}>{item}</li>
                ))}

              </ul>

            </div>
          )}

        </>
      )}

      <div className="flex items-start gap-3 rounded-xl border border-amber-500/20 bg-amber-500/5 p-4">

        <ShieldAlert className="h-5 w-5 shrink-0 text-amber-400" />

        <p className="text-xs leading-relaxed text-slate-400">
          Literature similarity measures conceptual overlap.
          It is not a novelty percentage, patentability assessment,
          plagiarism score or proof of scientific feasibility.
          Independent literature review and experimental
          validation remain necessary.
        </p>

      </div>

    </section>
  );
}
