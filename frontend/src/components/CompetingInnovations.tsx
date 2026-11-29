import { useState } from "react";
import {
  Wallet,
  Leaf,
  Zap,
  Sparkles,
  Loader2,
  ShieldAlert,
  GitCompare
} from "lucide-react";

type Profile =
  | "low_cost"
  | "sustainable"
  | "high_performance";

type Alternative = {
  profile: Profile;
  innovation_title: string;
  proposed_solution: string;
  working_principle: string;
  optimization_rationale: string;
  trade_offs: string;
  mechanisms_used: string[];
  implementation_steps: string[];
  advantages: string[];
  limitations: string[];
  validation_plan: string[];
  scientifically_verified: boolean;
};

type AlternativesResponse = {
  status: string;
  alternatives: Alternative[];
  comparison?: Record<Profile, string> | null;
  comparison_type?: string;
  model_used?: string;
  provider?: string;
  fallback_used?: boolean;
  elapsed_seconds?: number;
  note?: string;
  disclaimer?: string;
};

type Props = {
  problem: string;
  innovation: object;
  mechanisms: object[];
};

const profiles = {
  low_cost: {
    label: "Low Cost",
    icon: Wallet,
    color: "text-emerald-300",
    border: "border-emerald-500/25",
    background: "bg-emerald-500/5"
  },
  sustainable: {
    label: "Sustainable",
    icon: Leaf,
    color: "text-cyan-300",
    border: "border-cyan-500/25",
    background: "bg-cyan-500/5"
  },
  high_performance: {
    label: "High Performance",
    icon: Zap,
    color: "text-amber-300",
    border: "border-amber-500/25",
    background: "bg-amber-500/5"
  }
};

const profileOrder: Profile[] = [
  "low_cost",
  "sustainable",
  "high_performance"
];

function DetailList({
  title,
  items
}: {
  title: string;
  items?: string[];
}) {
  if (!items?.length) return null;

  return (
    <div className="space-y-2">
      <h4 className="text-sm font-semibold text-slate-200">
        {title}
      </h4>

      <ul className="list-disc space-y-1 pl-5 text-sm leading-relaxed text-slate-400">
        {items.map((item, index) => (
          <li key={index}>{item}</li>
        ))}
      </ul>
    </div>
  );
}

export default function CompetingInnovations({
  problem,
  innovation,
  mechanisms
}: Props) {

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [result, setResult] =
    useState<AlternativesResponse | null>(null);

  const [selected, setSelected] =
    useState<Profile>("low_cost");

  async function generateAlternatives() {

    setLoading(true);
    setError("");

    try {

      const response = await fetch(
        "http://127.0.0.1:8000/api/generate-alternatives",
        {
          method: "POST",
          signal: AbortSignal.timeout(420000),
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
            : "Alternative generation failed."
        );
      }

      if (
        data.status !== "success" ||
        !Array.isArray(data.alternatives) ||
        data.alternatives.length !== 3 ||
        !profileOrder.every(profile =>
          data.alternatives.some(
            (item: Alternative) => item.profile === profile
          )
        )
      ) {
        throw new Error(
          data.note ||
          "Competing innovations are temporarily unavailable."
        );
      }

      setResult(data);
      setSelected("low_cost");

    } catch (err) {

      setError(
        err instanceof Error
          ? err.message
          : "Alternative generation unavailable."
      );

    } finally {
      setLoading(false);
    }
  }

  const active = result?.alternatives.find(
    item => item.profile === selected
  );

  return (
    <section className="space-y-6 rounded-2xl border border-emerald-500/20 bg-slate-950/50 p-5 md:p-6">

      <div className="flex flex-wrap items-center justify-between gap-4">

        <div className="flex items-center gap-3">

          <GitCompare className="h-7 w-7 text-emerald-400" />

          <div>
            <h2 className="text-xl font-bold text-white">
              Competing Innovation Strategies
            </h2>

            <p className="text-sm text-slate-400">
              Explore three different optimization objectives
            </p>
          </div>

        </div>

        <button
          type="button"
          disabled={loading || !problem.trim()}
          onClick={generateAlternatives}
          className="flex items-center gap-2 rounded-xl border border-emerald-500/30 bg-emerald-500/15 px-4 py-3 text-sm font-semibold text-emerald-200 transition hover:bg-emerald-500/25 disabled:opacity-50"
        >

          {loading
            ? <Loader2 className="h-4 w-4 animate-spin" />
            : <Sparkles className="h-4 w-4" />
          }

          {loading
            ? "Generating alternatives..."
            : result
              ? "Regenerate Alternatives"
              : "Generate 3 Competing Innovations"
          }

        </button>

      </div>

      {!result && (
        <div className="grid gap-3 md:grid-cols-3">

          {profileOrder.map(profile => {

            const config = profiles[profile];
            const Icon = config.icon;

            return (
              <div
                key={profile}
                className={`space-y-3 rounded-xl border p-5 ${config.border} ${config.background}`}
              >

                <Icon className={`h-7 w-7 ${config.color}`} />

                <h3 className={`font-semibold ${config.color}`}>
                  {config.label}
                </h3>

                <p className="text-sm text-slate-400">
                  {profile === "low_cost"
                    ? "Prioritize affordability and accessible implementation."
                    : profile === "sustainable"
                      ? "Prioritize resource efficiency and environmental considerations."
                      : "Prioritize technical effectiveness and reliability."
                  }
                </p>

              </div>
            );
          })}

        </div>
      )}

      {loading && (
        <div
          role="status"
          className="flex items-center gap-3 rounded-xl bg-emerald-500/5 p-4 text-sm text-emerald-300"
        >
          <Loader2 className="h-5 w-5 shrink-0 animate-spin" />

          Generating three distinct research concepts using
          the original innovation and retrieved mechanisms.
        </div>
      )}

      {error && (
        <div
          role="alert"
          className="rounded-xl border border-red-500/20 bg-red-500/10 p-4 text-sm text-red-300"
        >
          {error}
          {" "}Your original innovation remains available.
        </div>
      )}

      {result && (
        <>

          <div className="grid grid-cols-2 gap-3 md:grid-cols-4">

            {[
              ["Alternatives", result.alternatives.length],
              ["AI model", result.model_used || "Unavailable"],
              ["Generation time",
                typeof result.elapsed_seconds === "number"
                  ? `${result.elapsed_seconds.toFixed(2)}s`
                  : "N/A"
              ],
              ["Scientific validation", "Pending"]
            ].map(([label, value]) => (
              <div
                key={label}
                className="rounded-xl border border-slate-800 bg-slate-900/60 p-4"
              >

                <p className="text-xs text-slate-400">
                  {label}
                </p>

                <p className="mt-2 break-all text-sm font-bold text-emerald-300">
                  {value}
                </p>

              </div>
            ))}

          </div>

          <div className="grid gap-3 md:grid-cols-3">

            {profileOrder.map(profile => {

              const config = profiles[profile];
              const Icon = config.icon;

              const alternative = result.alternatives.find(
                item => item.profile === profile
              );

              if (!alternative) return null;

              return (
                <button
                  type="button"
                  key={profile}
                  aria-pressed={selected === profile}
                  onClick={() => setSelected(profile)}
                  className={`space-y-3 rounded-xl border p-4 text-left transition ${config.border} ${config.background} ${
                    selected === profile
                      ? "ring-2 ring-cyan-400/60"
                      : "hover:bg-slate-800"
                  }`}
                >

                  <Icon className={`h-6 w-6 ${config.color}`} />

                  <p className={`text-sm font-semibold ${config.color}`}>
                    {config.label}
                  </p>

                  <h3 className="font-semibold text-white">
                    {alternative.innovation_title}
                  </h3>

                  <p className="text-xs text-slate-400">
                    View detailed strategy
                  </p>

                </button>
              );
            })}

          </div>

          {active && (
            <div className="space-y-5 rounded-xl border border-slate-700 bg-slate-900/60 p-5">

              <p className={`text-sm font-semibold ${profiles[selected].color}`}>
                {profiles[selected].label} Strategy
              </p>

              <h3 className="text-xl font-bold text-white">
                {active.innovation_title}
              </h3>

              {[
                ["Proposed solution", active.proposed_solution],
                ["Working principle", active.working_principle],
                ["Optimization rationale", active.optimization_rationale],
                ["Trade-offs", active.trade_offs]
              ].map(([title, text]) => (
                <div key={title} className="space-y-2">

                  <h4 className="font-semibold text-cyan-300">
                    {title}
                  </h4>

                  <p className="text-sm leading-relaxed text-slate-300">
                    {text}
                  </p>

                </div>
              ))}

              <div className="grid gap-5 lg:grid-cols-2">

                <DetailList
                  title="Mechanisms used"
                  items={active.mechanisms_used}
                />

                <DetailList
                  title="Implementation steps"
                  items={active.implementation_steps}
                />

                <DetailList
                  title="Proposed advantages"
                  items={active.advantages}
                />

                <DetailList
                  title="Limitations"
                  items={active.limitations}
                />

                <DetailList
                  title="Validation plan"
                  items={active.validation_plan}
                />

              </div>

            </div>
          )}

          <div className="space-y-4">

            <h3 className="text-lg font-semibold text-white">
              Side-by-Side Strategy Comparison
            </h3>

            <p className="text-xs text-slate-400">
              Qualitative AI-generated comparison.
              No experimentally measured performance data.
            </p>

            <div className="overflow-x-auto rounded-xl border border-slate-800">

              <table className="w-full min-w-[700px] text-left text-sm">

                <thead className="bg-slate-900">

                  <tr>

                    <th className="p-4 text-slate-300">
                      Comparison
                    </th>

                    {profileOrder.map(profile => (
                      <th
                        key={profile}
                        className={`p-4 ${profiles[profile].color}`}
                      >
                        {profiles[profile].label}
                      </th>
                    ))}

                  </tr>

                </thead>

                <tbody className="divide-y divide-slate-800">

                  {[
                    {
                      label: "Innovation",
                      field: "innovation_title"
                    },
                    {
                      label: "Optimization",
                      field: "optimization_rationale"
                    },
                    {
                      label: "Trade-offs",
                      field: "trade_offs"
                    },
                    {
                      label: "Qualitative comparison",
                      field: "comparison"
                    }
                  ].map(row => (
                    <tr key={row.label}>

                      <th className="p-4 align-top font-medium text-slate-300">
                        {row.label}
                      </th>

                      {profileOrder.map(profile => {

                        const alternative =
                          result.alternatives.find(
                            item => item.profile === profile
                          );

                        const value =
                          row.field === "comparison"
                            ? result.comparison?.[profile]
                            : alternative?.[
                                row.field as
                                  "innovation_title" |
                                  "optimization_rationale" |
                                  "trade_offs"
                              ];

                        return (
                          <td
                            key={profile}
                            className="p-4 align-top leading-relaxed text-slate-400"
                          >
                            {value || "Unavailable"}
                          </td>
                        );
                      })}

                    </tr>
                  ))}

                </tbody>

              </table>

            </div>

          </div>

        </>
      )}

      <div className="flex items-start gap-3 rounded-xl border border-amber-500/20 bg-amber-500/5 p-4">

        <ShieldAlert className="h-5 w-5 shrink-0 text-amber-400" />

        <p className="text-xs leading-relaxed text-slate-400">
          These alternatives are AI-generated research hypotheses.
          Optimization objectives do not establish actual cost
          savings, sustainability benefits or performance improvements.
          All proposed mechanisms and advantages require independent
          scientific and experimental validation.
        </p>

      </div>

    </section>
  );
}
