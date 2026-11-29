import { ShieldCheck, CheckCircle2, AlertCircle } from "lucide-react";

export type ModelReview = {
  provider: string;
  model: string;
  status: string;
  review?: Record<string, string[]>;
  elapsed_seconds?: number;
  error_type?: string;
};

export type MultiModelReport = {
  status: string;
  configured_models?: number;
  successful_reviews?: number;
  refinement_applied?: boolean;
  refinement_status?: string;
  initial_generation_model?: string;
  final_generation_model?: string;
  synthesis_provider?: string;
  synthesis_model?: string;
  elapsed_seconds?: number;
  reviews?: ModelReview[];
};

const FIELD_LABELS: Record<string, string> = {
  scientific_errors: "Scientific Errors",
  unsupported_claims: "Unsupported Claims",
  logical_conflicts: "Logical Conflicts",
  feasibility_issues: "Feasibility Issues",
  suggested_corrections: "Suggested Corrections",
  additional_limitations: "Additional Limitations"
};

const STATUS_LABELS: Record<string, string> = {
  reviewed: "Reviewed",
  failed: "Unavailable / Failed",
  skipped_cooldown: "Provider Cooldown",
  budget_exhausted: "Time Budget Exhausted"
};

export default function MultiModelReview({
  report
}: {
  report: MultiModelReport;
}) {

  const reviews = Array.isArray(report.reviews)
    ? report.reviews
    : [];

  const successful = reviews.filter(
    item => item.status === "reviewed"
  ).length;

  const total = report.configured_models ?? reviews.length;

  const percentage = total > 0
    ? Math.min(100, Math.round(successful / total * 100))
    : 0;

  return (
    <section className="min-w-0 space-y-5 rounded-2xl border border-cyan-500/20 bg-slate-900/80 p-5">

      <div className="flex flex-wrap items-center gap-3">
        <ShieldCheck className="h-7 w-7 text-cyan-400" />

        <div>
          <h2 className="text-xl font-bold text-white">
            Multi-Model Scientific Review
          </h2>

          <p className="text-xs text-slate-400">
            Independent AI critiques and collaborative refinement
          </p>
        </div>
      </div>

      <div className="grid gap-3 sm:grid-cols-3">

        <div className="rounded-xl bg-slate-950/60 p-4">
          <p className="text-xs text-slate-400">
            Eligible Models
          </p>
          <p className="mt-1 text-2xl font-bold text-white">
            {report.configured_models ?? "Unknown"}
          </p>
        </div>

        <div className="rounded-xl bg-slate-950/60 p-4">
          <p className="text-xs text-slate-400">
            Successful Reviews
          </p>
          <p className="mt-1 text-2xl font-bold text-emerald-300">
            {successful}
          </p>
        </div>

        <div className="rounded-xl bg-slate-950/60 p-4">
          <p className="text-xs text-slate-400">
            Model Participation
          </p>
          <p className="mt-1 text-2xl font-bold text-cyan-300">
            {total > 0 ? percentage + "%" : "N/A"}
          </p>
        </div>

      </div>

      <div
        className="h-2 overflow-hidden rounded-full bg-slate-800"
        role="progressbar"
        aria-label="Model participation"
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={percentage}
      >
        <div
          className="h-full rounded-full bg-cyan-400 transition-all"
          style={{ width: percentage + "%" }}
        />
      </div>

      <div className="space-y-2 break-words rounded-xl border border-white/10 p-4 text-sm text-slate-300">

        <p>
          Initial model:{" "}
          <span className="text-cyan-300">
            {report.initial_generation_model || "Unknown"}
          </span>
        </p>

        <p>
          Synthesis model:{" "}
          <span className="text-cyan-300">
            {report.synthesis_model || "Not completed"}
          </span>
        </p>

        <p>
          Review status: {report.status.replace(/_/g, " ")}
        </p>

        {typeof report.elapsed_seconds === "number" && (
          <p>
            Review and refinement time:{" "}
            {report.elapsed_seconds.toFixed(1)} seconds
          </p>
        )}

      </div>

      <div className="space-y-3">

        {reviews.map((item, index) => (

          <details
            key={`${item.provider}-${item.model}-${index}`}
            className="min-w-0 rounded-xl border border-white/10 bg-slate-950/40 p-4"
          >

            <summary className="cursor-pointer">

              <span className="inline-flex max-w-full flex-wrap items-center gap-2 align-middle">

                {item.status === "reviewed" ? (
                  <CheckCircle2 className="h-4 w-4 shrink-0 text-emerald-400" />
                ) : (
                  <AlertCircle className="h-4 w-4 shrink-0 text-amber-400" />
                )}

                <span className="break-all text-sm font-semibold text-white">
                  {item.model}
                </span>

                <span className="text-xs text-slate-400">
                  {item.provider}
                </span>

                <span className={
                  item.status === "reviewed"
                    ? "text-xs text-emerald-300"
                    : "text-xs text-amber-300"
                }>
                  {STATUS_LABELS[item.status] || item.status}
                </span>

              </span>

            </summary>

            <div className="mt-4 space-y-4 border-t border-white/10 pt-4">

              {item.review && Object.entries(item.review)
                .filter(([, values]) =>
                  Array.isArray(values) && values.length > 0
                )
                .map(([field, values]) => (

                  <div key={field} className="space-y-2">

                    <h3 className="text-sm font-semibold text-cyan-300">
                      {FIELD_LABELS[field] || field}
                    </h3>

                    <ul className="list-disc space-y-1 pl-5 text-sm text-slate-300">
                      {values.map((value, i) => (
                        <li key={i} className="break-words">
                          {value}
                        </li>
                      ))}
                    </ul>

                  </div>

                ))}

              {item.status === "reviewed" &&
                !Object.values(item.review || {}).some(
                  values => Array.isArray(values) && values.length > 0
                ) && (
                  <p className="text-sm text-slate-400">
                    This reviewer returned no specific corrections.
                  </p>
                )}

              {item.error_type && (
                <p className="text-xs text-amber-300">
                  Error category: {item.error_type}
                </p>
              )}

              {typeof item.elapsed_seconds === "number" && (
                <p className="text-xs text-slate-500">
                  Review time: {item.elapsed_seconds.toFixed(1)} seconds
                </p>
              )}

            </div>

          </details>

        ))}

      </div>

      <div className="rounded-xl border border-cyan-500/20 bg-cyan-500/5 p-4">

        <p className="font-semibold text-cyan-300">
          {report.refinement_applied
            ? "Collaborative refinement applied"
            : report.refinement_status === "completed"
              ? "Synthesis completed without changes"
              : "Original innovation preserved"}
        </p>

        <p className="mt-2 text-xs leading-relaxed text-slate-400">
          Model participation is not a scientific accuracy score.
          AI agreement does not establish scientific validity.
          Independent evidence and experimental validation remain necessary.
        </p>

      </div>

    </section>
  );
}
