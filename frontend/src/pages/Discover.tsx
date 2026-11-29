import MultiModelReview from "../components/MultiModelReview";
import type { MultiModelReport } from "../components/MultiModelReview";
import { saveRoadmap } from "../api/roadmapStorage";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";
import "katex/dist/katex.min.css";
import InnovationComparison, { type ComparisonSnapshot } from "../components/InnovationComparison";

import { useState, useEffect, type FormEvent } from "react";
import {
  BrainCircuit,
  Route,
  Columns2,
  Search,
  Sparkles,
  FlaskConical,
  AlertCircle,
  CheckCircle2,
} from "lucide-react";

const API = "http://127.0.0.1:8000";

type ProcessingEvent = {
  stage: string;
  status: string;
  message: string;
  elapsed_seconds: number;
  provider?: string;
  model?: string;
};

type ProcessingProgress = {
  request_id: string;
  mode: string;
  status: string;
  current_stage: string;
  elapsed_seconds: number;
  provider: string | null;
  model: string | null;
  events: ProcessingEvent[];
};



function stageLabel(value: string) {
  return value
    .replace(/_/g, " ")
    .replace(/^./, c => c.toUpperCase());
}

type Mechanism = {
  rank: number;
  mechanism_name: string;
  scientific_domain: string;
  working_principle: string;
  similarity: number;
  evidence_status: string;
  scientifically_verified: boolean;
  knowledge_graph?: {
    database_match?: boolean;
    mechanism_id?: string | number | null;
    matched_record_count?: number;
  };
};

type Innovation = {
  problem_analysis?: string;
  root_causes?: string[];
  innovation_title?: string;
  proposed_solution?: string;
  mechanisms_used?: string[];
  working_principle?: string;
  implementation_steps?: string[];
  advantages?: string[];
  limitations?: string[];
  validation_plan?: string[];
  novelty_explanation?: string;
  scientific_confidence?: string;
};

type DiscoveryResponse = {
  status: string;
  discovery: {
    results: Mechanism[];
  };
};

type InnovationResponse = {
  multi_model_review?: MultiModelReport;
  status: string;
  model_used: string;
  generation_mode?: string;
  fallback_used?: boolean;
  fallback_reason?: string;
  innovation: Innovation;
  retrieved_mechanisms: Mechanism[];
};

type RetrievalMode = "standard" | "experimental";

type SmartMode = "smart" | "research" | "innovation" | "offline";

type GeneralResult = {
  status: string;
  route: "general";
  title: string;
  answer: string;
  model_used: string;
  provider?: string;
  fallback_used?: boolean;
  suggested_followups?: string[];
  disclaimer?: string;
  elapsed_seconds?: number;
};


type Publication = {
  title: string;
  authors?: string[];
  year?: number;
  abstract?: string;
  url?: string;
  doi?: string;
  source?: string;
  reference_id?: string;
  journal?: string;
  citation_count?: number | null;
  publication_type?: string;
  open_access?: boolean | null;
  open_access_url?: string;
  evidence_basis?: string;
};

type ResearchSection =
  | "literature_summary"
  | "research_gaps"
  | "hypotheses"
  | "experimental_plan"
  | "paper_comparison";

type ResearchAnalysis = {
  status: string;
  model_used?: string;
  provider?: string;
  fallback_used?: boolean;
  publications_analyzed?: number;
  full_text_reviewed?: boolean;
  disclaimer?: string;
  note?: string;
  analysis?: Record<
    ResearchSection,
    { text: string; references: string[] }[]
  >;
};

type ResearchResult = {
  status: string;
  route: "research";
  papers?: Publication[];
  query?: string;
  sources_used?: string[];
  abstracts_available?: number;
  fallback_used?: boolean;
  elapsed_seconds?: number;
  note?: string;
  research_analysis?: ResearchAnalysis;
};

type SmartResponse =
  | GeneralResult
  | ResearchResult
  | (InnovationResponse & {
      route: "innovation" | "offline";
      retrieval_mode: RetrievalMode;
    });

const SMART_MODES: {
  id: SmartMode;
  label: string;
  description: string;
}[] = [
  {
    id: "smart",
    label: "Smart",
    description: "Automatically selects the appropriate scientific research or innovation route."
  },
  {
    id: "research",
    label: "Research",
    description: "Explore scientific publications and evidence-based AI research analysis."
  },
  {
    id: "innovation",
    label: "Innovation",
    description: "Generate scientific mechanism-based concepts."
  },
  {
    id: "offline",
    label: "Offline",
    description: "Retrieve scientific mechanisms without generative AI."
  }
];

const QUICK_ACTIONS = [
  {
    label: "Solve a scientific problem",
    prompt: "Develop a scientific or engineering solution for: ",
    mode: "smart" as const,
    icon: BrainCircuit
  },
  {
    label: "Explore scientific research",
    prompt: "Find research papers on ",
    mode: "research" as const,
    icon: Search
  },
  {
    label: "Discover an innovation",
    prompt: "Design a bio-inspired solution for ",
    mode: "innovation" as const,
    icon: Sparkles
  },
  {
    label: "Identify research gaps",
    prompt: "Find research papers to explore potential research gaps in ",
    mode: "research" as const,
    icon: FlaskConical
  }
];

function safePublicationUrl(value?: string) {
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


function DetailList({
  title,
  items,
}: {
  title: string;
  items?: string[];
}) {
  if (!items?.length) return null;

  return (
    <div className="space-y-2">
      <h3 className="font-semibold text-cyan-300">
        {title}
      </h3>
      <ul className="list-disc space-y-1 pl-5 text-sm text-slate-300">
        {items.map((item, index) => (
          <li key={index}>{item}</li>
        ))}
      </ul>
    </div>
  );
}


const RESEARCH_TABS = [
  { id: "publications", label: "Scientific Publications" },
  { id: "literature_summary", label: "Literature Summary" },
  { id: "research_gaps", label: "Research Gaps" },
  { id: "hypotheses", label: "Research Hypotheses" },
  { id: "experimental_plan", label: "Experimental Plan" },
  { id: "paper_comparison", label: "Paper Comparison" }
] as const;

type ResearchTab = typeof RESEARCH_TABS[number]["id"];

function ResearchWorkspace({
  result,
  query
}: {
  result: ResearchResult;
  query: string;
}) {
  const [tab, setTab] =
    useState<ResearchTab>("publications");

  const papers = result.papers || [];
  const analysis = result.research_analysis;

  const available =
    analysis?.status === "success" &&
    !!analysis.analysis;

  const sources = result.sources_used?.length
    ? result.sources_used
    : [...new Set(papers.map(p => p.source || "Scholarly index"))];

  const abstractCount =
    result.abstracts_available ??
    papers.filter(p => !!p.abstract).length;

  const items = tab !== "publications"
    ? analysis?.analysis?.[tab] || []
    : [];

  const sectionNotes: Record<ResearchSection, string> = {
    literature_summary:
      "Preliminary synthesis of retrieved publication excerpts.",
    research_gaps:
      "Potential gaps within this limited publication sample.",
    hypotheses:
      "Untested hypotheses requiring independent validation.",
    experimental_plan:
      "Proposed experiments, not completed experimental results.",
    paper_comparison:
      "Comparison based only on available publication excerpts."
  };

  return (
    <section className="space-y-5">

      <div className="space-y-3">
        <h2 className="flex items-center gap-3 text-2xl font-bold text-white">
          <FlaskConical className="h-7 w-7 text-cyan-400" />
          Research Workspace
        </h2>

        <p className="break-words text-sm text-slate-400">
          {query}
        </p>
      </div>

      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        {[
          ["Publications", papers.length],
          ["Available abstracts", abstractCount],
          ["Publication sources", sources.join(", ") || "None"],
          ["AI analysis", available ? "Available" : "Unavailable"]
        ].map(([label, value]) => (
          <div
            key={label}
            className="rounded-xl border border-white/10 bg-slate-900/70 p-4"
          >
            <p className="text-xs text-slate-400">{label}</p>
            <p className="mt-2 break-words text-lg font-bold text-cyan-300">
              {value}
            </p>
          </div>
        ))}
      </div>

      {result.fallback_used && (
        <p className="text-xs text-slate-400">
          An alternative publication source was attempted.
        </p>
      )}

      <nav
        aria-label="Research sections"
        className="sticky top-0 z-20 flex flex-wrap gap-2 rounded-xl border border-slate-700/60 bg-slate-950/95 p-3 shadow-lg backdrop-blur"
      >
        {RESEARCH_TABS.map(item => (
          <button
            key={item.id}
            type="button"
            aria-pressed={tab === item.id}
            onClick={() => setTab(item.id)}
            className={
              "rounded-lg border px-4 py-3 text-sm font-semibold transition " +
              (tab === item.id
                ? "border-cyan-400/40 bg-cyan-500/15 text-cyan-300"
                : "border-slate-700 bg-slate-900 text-slate-400 hover:text-white")
            }
          >
            {item.label}
          </button>
        ))}
      </nav>

      {!available && papers.length > 0 && (
        <div className="rounded-xl border border-amber-500/20 bg-amber-500/5 p-4 text-sm text-amber-200">
          {analysis?.note ||
            "AI research analysis is unavailable. Retrieved publications remain accessible."}
        </div>
      )}

      {tab === "publications" && (
        <div className="space-y-4">

          {!papers.length && (
            <p className="rounded-xl border border-white/10 p-5 text-slate-300">
              No matching publications were found.
              Try a different scientific search query.
            </p>
          )}

          {papers.map((paper, index) => {
            const url = safePublicationUrl(paper.url);
            const openUrl = safePublicationUrl(paper.open_access_url);

            return (
              <article
                key={paper.reference_id || index}
                className="space-y-3 rounded-xl border border-white/10 bg-slate-900/70 p-5"
              >
                <div className="flex flex-wrap gap-2 text-xs">
                  <span className="rounded-lg bg-cyan-500/10 px-3 py-1 text-cyan-300">
                    {paper.reference_id || `R${index + 1}`}
                  </span>

                  <span className="rounded-lg bg-slate-800 px-3 py-1 text-slate-300">
                    {paper.source || "Scholarly index"}
                  </span>

                  <span className="rounded-lg bg-slate-800 px-3 py-1 text-slate-300">
                    {paper.abstract ? "Abstract available" : "Title only"}
                  </span>

                  {paper.open_access === true && (
                    <span className="rounded-lg bg-emerald-500/10 px-3 py-1 text-emerald-300">
                      Open access
                    </span>
                  )}
                </div>

                <h3 className="text-lg font-semibold text-cyan-300">
                  {paper.title}
                </h3>

                <p className="text-xs text-slate-400">
                  {paper.year || "Year unavailable"}
                  {" | "}
                  {paper.authors?.length
                    ? paper.authors.join(", ")
                    : "Authors unavailable"}
                </p>

                <div className="flex flex-wrap gap-3 text-xs text-slate-400">
                  {paper.journal && <span>{paper.journal}</span>}
                  {typeof paper.citation_count === "number" && (
                    <span>Citations: {paper.citation_count}</span>
                  )}
                  {paper.publication_type && (
                    <span>{paper.publication_type}</span>
                  )}
                </div>

                {paper.abstract ? (
                  <details className="rounded-lg border border-white/10 p-3">
                    <summary className="cursor-pointer text-sm font-semibold text-cyan-300">
                      Read available abstract
                    </summary>
                    <p className="mt-3 whitespace-pre-wrap text-sm leading-relaxed text-slate-300">
                      {paper.abstract}
                    </p>
                  </details>
                ) : (
                  <p className="text-sm text-slate-400">
                    Abstract unavailable. Findings cannot be assessed from the title alone.
                  </p>
                )}

                {paper.doi && (
                  <p className="break-all text-xs text-slate-400">
                    DOI: {paper.doi}
                  </p>
                )}

                <div className="flex flex-wrap gap-4">
                  {url && (
                    <a
                      href={url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-sm font-semibold text-cyan-400 hover:underline"
                    >
                      View publication
                    </a>
                  )}

                  {openUrl && (
                    <a
                      href={openUrl}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-sm font-semibold text-emerald-300 hover:underline"
                    >
                      Open-access version
                    </a>
                  )}
                </div>
              </article>
            );
          })}
        </div>
      )}

      {tab !== "publications" && (
        <div className="space-y-4 rounded-2xl border border-white/10 bg-slate-900/70 p-5">

          <h3 className="text-xl font-bold text-white">
            {RESEARCH_TABS.find(item => item.id === tab)?.label}
          </h3>

          <p className="text-sm text-amber-300">
            {sectionNotes[tab]}
          </p>

          {available && (
            <p className="text-xs text-slate-400">
              {analysis?.provider || "AI"}: {analysis?.model_used}
              {" | "}
              {analysis?.publications_analyzed || 0} abstracts analyzed
              {analysis?.fallback_used ? " | Fallback model" : ""}
            </p>
          )}

          {!items.length && (
            <p className="text-sm text-slate-400">
              {analysis?.note || "No analysis is available for this section."}
            </p>
          )}

          {items.map((item, index) => (
            <article
              key={index}
              className="space-y-3 rounded-xl border border-white/10 bg-slate-950/50 p-4"
            >
              <p className="whitespace-pre-wrap break-words text-sm leading-relaxed text-slate-200">
                {index + 1}. {item.text}
              </p>

              <div className="flex flex-wrap items-center gap-2">
                <span className="text-xs text-slate-400">
                  Related evidence:
                </span>

                {item.references.map((ref, refIndex) => {
                  const paper = papers.find(
                    p => p.reference_id === ref
                  );

                  const url = safePublicationUrl(paper?.url);

                  return url ? (
                    <a
                      key={`${ref}-${refIndex}`}
                      href={url}
                      title={paper?.title}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="rounded-lg border border-cyan-500/20 bg-cyan-500/10 px-3 py-1 text-xs font-semibold text-cyan-300 hover:bg-cyan-500/20"
                    >
                      [{ref}]
                    </a>
                  ) : (
                    <span
                      key={`${ref}-${refIndex}`}
                      className="rounded-lg bg-slate-800 px-3 py-1 text-xs text-slate-300"
                    >
                      [{ref}]
                    </span>
                  );
                })}
              </div>
            </article>
          ))}

          <button
            type="button"
            onClick={() => setTab("publications")}
            className="rounded-lg border border-white/10 px-4 py-2 text-sm text-cyan-300 hover:bg-white/5"
          >
            View source publications
          </button>
        </div>
      )}

      <div className="space-y-2 rounded-xl border border-amber-500/20 bg-amber-500/5 p-4 text-xs leading-relaxed text-amber-200">
        <p className="font-semibold">Evidence and scientific limitations</p>

        <p>
          {result.note ||
            "Publication records do not establish scientific validity."}
        </p>

        {analysis?.disclaimer && <p>{analysis.disclaimer}</p>}

        <p>
          Full texts have not been reviewed. Reference links do not
          guarantee that every AI-generated claim is supported.
        </p>
      </div>
    </section>
  );
}



const SYNAPSE_HISTORY_KEY = "synapse-v3-conversations";

type SavedTurn = {
  id: string;
  query: string;
  mode: SmartMode;
  retrieval: RetrievalMode;
  topK: number;
  response: SmartResponse;
  createdAt: string;
};

type SavedConversation = {
  id: string;
  title: string;
  updatedAt: string;
  turns: SavedTurn[];
};

function readConversations(): SavedConversation[] {
  try {
    const raw = localStorage.getItem(SYNAPSE_HISTORY_KEY);
    const data = raw ? JSON.parse(raw) : [];

    if (!Array.isArray(data)) return [];

    return data.filter(item =>
      item &&
      typeof item.id === "string" &&
      typeof item.title === "string" &&
      Array.isArray(item.turns) &&
      item.turns.length > 0 &&
      item.turns.every((turn: SavedTurn) =>
        turn &&
        typeof turn.query === "string" &&
        turn.response &&
        ["general", "research", "innovation", "offline"]
          .includes(turn.response.route)
      )
    ).slice(0, 20);

  } catch {
    return [];
  }
}

function responseText(response: SmartResponse): string {
  if (response.route === "general") {
    return [
      "# " + response.title,
      response.answer,
      "Model: " + response.model_used,
      response.disclaimer || ""
    ].join("\n\n");
  }

  if (response.route === "research") {
    const sections: string[] = [
      "# Scientific Research",
      response.query || ""
    ];

    for (const [name, items] of Object.entries(
      response.research_analysis?.analysis || {}
    )) {
      sections.push(
        "## " + name.replace(/_/g, " ")
      );

      for (const item of items) {
        sections.push(
          "- " + item.text + " " +
          item.references.map(ref => "[" + ref + "]").join(" ")
        );
      }
    }

    sections.push("## Source publications");

    for (const paper of response.papers || []) {
      sections.push([
        "### " + (paper.reference_id || "") + " " + paper.title,
        paper.authors?.join(", ") || "",
        String(paper.year || ""),
        paper.source || "",
        paper.abstract || "Abstract unavailable.",
        paper.url || ""
      ].join("\n"));
    }

    sections.push(
      "Model: " +
      (response.research_analysis?.model_used || "none"),
      response.note || "",
      response.research_analysis?.disclaimer || "",
      "Full texts and scientific validity have not been independently verified."
    );

    return sections.join("\n\n");
  }

  const sections = [
    "# " + (response.innovation.innovation_title || "Innovation"),
    "Model: " + response.model_used
  ];

  for (const [name, value] of Object.entries(response.innovation)) {
    if (!value) continue;

    sections.push(
      "## " + name.replace(/_/g, " "),
      Array.isArray(value)
        ? value.map(item => "- " + item).join("\n")
        : String(value)
    );
  }

  sections.push("## Retrieved mechanisms");

  for (const mechanism of response.retrieved_mechanisms || []) {
    sections.push(
      "- " + mechanism.mechanism_name +
      " | Similarity: " + mechanism.similarity +
      " | Evidence: " + mechanism.evidence_status
    );
  }

  sections.push(
    "Scientific verification pending. This is not a validated engineering solution."
  );

  return sections.join("\n\n");
}

function downloadResponse(text: string, extension: "md" | "txt") {
  const blob = new Blob(
    [text],
    { type: "text/plain;charset=utf-8" }
  );

  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");

  link.href = url;
  link.download = "SYNAPSE-response." + extension;

  document.body.appendChild(link);
  link.click();
  link.remove();

  setTimeout(() => URL.revokeObjectURL(url), 1000);
}


export default function Discover() {


  const [problem, setProblem] = useState("");

  const [conversations, setConversations] =
    useState<SavedConversation[]>(readConversations);

  const [activeConversation, setActiveConversation] =
    useState<string | null>(null);

  const [storageWarning, setStorageWarning] =
    useState("");

  const [actionMessage, setActionMessage] =
    useState("");

  const [displayedTurn, setDisplayedTurn] =
    useState<SavedTurn | null>(null);

  const currentConversation = conversations.find(
    item => item.id === activeConversation
  );

  useEffect(() => {
    try {
      localStorage.setItem(
        SYNAPSE_HISTORY_KEY,
        JSON.stringify(conversations)
      );

      setStorageWarning("");

    } catch {
      setStorageWarning(
        "Browser storage is unavailable or full. Export important results before leaving."
      );
    }
  }, [conversations]);
  const [smartMode, setSmartMode] = useState<SmartMode>("smart");
  const [preferredRetrieval, setPreferredRetrieval] =
    useState<RetrievalMode>("standard");
  const [generalResult, setGeneralResult] =
    useState<GeneralResult | null>(null);
  const [researchResult, setResearchResult] =
    useState<ResearchResult | null>(null);
  const [submittedQuery, setSubmittedQuery] = useState("");


  const [comparisonBaseline, setComparisonBaseline] =
    useState<ComparisonSnapshot | null>(null);

  const [comparisonCache, setComparisonCache] =
    useState<
      Record<
        string,
        Partial<Record<RetrievalMode, ComparisonSnapshot>>
      >
    >({});

  function comparisonKey(snapshot: ComparisonSnapshot) {
    return JSON.stringify(
      Object.entries(snapshot.payload)
        .sort(([a], [b]) => a.localeCompare(b))
    );
  }

  function cacheComparison(snapshot: ComparisonSnapshot) {
    const key = comparisonKey(snapshot);

    setComparisonCache(previous => ({
      ...previous,
      [key]: {
        ...previous[key],
        [snapshot.mode]: snapshot
      }
    }));
  }

  function recordComparison(snapshot: ComparisonSnapshot) {
    cacheComparison(snapshot);
    setComparisonBaseline(snapshot);
  }



  const [multiModelReview, setMultiModelReview] =
    useState<MultiModelReport | null>(null);

  const [analysisProblem, setAnalysisProblem] =
    useState("");
  const [topK, setTopK] = useState(5);

  const [loading, setLoading] = useState(false);
  const [stage, setStage] = useState("");

  const [progress, setProgress] =
    useState<ProcessingProgress | null>(null);

  const [progressUnavailable, setProgressUnavailable] =
    useState(false);

  const [error, setError] = useState("");
  const [mechanisms, setMechanisms] = useState<Mechanism[]>([]);
  const [innovation, setInnovation] = useState<Innovation | null>(null);
  const [model, setModel] = useState("");
  const isOffline = model === "none";

  const isGeneral =
    comparisonBaseline?.response.generation_mode
      === "general_ai_fallback";


  const providerName =
    model.startsWith("gemini-") ? "Google Gemini" :
    model.startsWith("openai/gpt-oss-") ? "Groq" :
    model.endsWith(":free") ? "OpenRouter" :
    model === "qwen3:4b" ? "Ollama (Local AI)" :
    "AI";

  const [retrievalMode, setRetrievalMode] =
    useState<RetrievalMode>("standard");

  // Distinguishes retrieval-only from AI generation.
  const [experimentalGenerated, setExperimentalGenerated] =
    useState(false);

  async function requestJSON<T>(
    endpoint: string,
    body: object
  ): Promise<T> {
    const requestId = crypto.randomUUID();

    let stopped = false;
    let timer: ReturnType<typeof setTimeout> | undefined;
    let pollController: AbortController | undefined;

    setProgress(null);
    setProgressUnavailable(false);

    async function pollProgress() {
      if (stopped) return;

      pollController = new AbortController();

      const timeout = setTimeout(
        () => pollController?.abort(),
        2500
      );

      try {
        const response = await fetch(
          `${API}/api/progress/${requestId}`,
          {
            signal: pollController.signal,
            cache: "no-store"
          }
        );

        if (response.ok) {
          const data =
            await response.json() as ProcessingProgress;

          if (!stopped) {
            setProgress(data);
            setProgressUnavailable(false);
          }

          if (data.status !== "running") return;
        } else if (response.status !== 404 && !stopped) {
          setProgressUnavailable(true);
        }
      } catch {
        if (!stopped) setProgressUnavailable(true);
      } finally {
        clearTimeout(timeout);
      }

      if (!stopped) {
        timer = setTimeout(pollProgress, 650);
      }
    }

    try {
      const pendingResponse = fetch(
        `${API}${endpoint}?request_id=${requestId}`,
        {
          signal: AbortSignal.timeout(600000),
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify(body),
        }
      );

      void pollProgress();

      const response = await pendingResponse;
      const data = await response.json().catch(() => null);

      if (!response.ok) {
        throw new Error(
          typeof data?.detail === "string"
            ? data.detail
             : typeof data?.answer === "string"
              ? data.answer
              : response.status === 503
                ? "The requested service is temporarily unavailable. Please try again later."
                : `Request failed (${response.status})`
        );
      }

      if (data === null) {
        throw new Error("Invalid backend response.");
      }

      return data as T;

    } finally {
      stopped = true;
      clearTimeout(timer);
      pollController?.abort();

      // Capture the final backend event history.
      try {
        const finalResponse = await fetch(
          `${API}/api/progress/${requestId}`,
          {
            signal: AbortSignal.timeout(1500),
            cache: "no-store"
          }
        );

        if (finalResponse.ok) {
          setProgress(await finalResponse.json());
          setProgressUnavailable(false);
        }
      } catch {
        // Progress reporting must not break innovation generation.
      }
    }
  }

  function validateProblem(): boolean {
    if (problem.trim().length < 10) {
      setError("Please describe your scientific problem in more detail.");
      return false;
    }

    return true;
  }

  function resetResults(mode: RetrievalMode) {
    setDisplayedTurn(null);
    setActionMessage("");
    setGeneralResult(null);
    setResearchResult(null);
    setSubmittedQuery(problem.trim());
    setError("");
    setMechanisms([]);
    setInnovation(null);
    setMultiModelReview(null);
    setComparisonBaseline(null);
    setModel("");
    setRetrievalMode(mode);
    setExperimentalGenerated(false);
  }

  // 65-mechanism experimental retrieval without generative AI.
  async function handleExperimentalSearch() {
    if (loading || !validateProblem()) return;

    setLoading(true);
    resetResults("experimental");

    try {
      setStage(
        "Searching the experimental 65-mechanism catalogue..."
      );

      const discovery = await requestJSON<DiscoveryResponse>(
        "/api/discover-experimental",
        {
          problem: problem.trim(),
          top_k: topK,
        }
      );

      const found = discovery.discovery?.results || [];
      setMechanisms(found);

      if (!found.length) {
        setError(
          "No matching experimental mechanisms were found."
        );
      }
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Experimental retrieval failed."
      );
    } finally {
      setLoading(false);
      setStage("");
    }
  }


  function saveTurn(
    query: string,
    response: SmartResponse,
    mode: SmartMode,
    retrieval: RetrievalMode,
    requestedTopK: number,
    replaceTurnId?: string
  ) {
    const now = new Date().toISOString();

    const conversationId =
      activeConversation || crypto.randomUUID();

    const turn: SavedTurn = {
      id: crypto.randomUUID(),
      query,
      response,
      mode,
      retrieval,
      topK: requestedTopK,
      createdAt: now
    };

    setConversations(previous => {
      const existing = previous.find(
        item => item.id === conversationId
      );

      const turns = existing?.turns || [];

      const nextTurns = replaceTurnId
        ? turns.map(item =>
            item.id === replaceTurnId ? turn : item
          )
        : [...turns, turn];

      const updated: SavedConversation = {
        id: conversationId,
        title: existing?.title || query.slice(0, 70),
        updatedAt: now,
        turns: nextTurns.slice(-20)
      };

      return [
        updated,
        ...previous.filter(
          item => item.id !== conversationId
        )
      ].slice(0, 20);
    });

    setActiveConversation(conversationId);
    setDisplayedTurn(turn);
  }

  function restoreTurn(turn: SavedTurn) {
    const response = turn.response;

    resetResults(turn.retrieval);
    setProgress(null);
    setProblem("");
    setSubmittedQuery(turn.query);
    setSmartMode(turn.mode);
    setPreferredRetrieval(turn.retrieval);
    setTopK(turn.topK);
    setDisplayedTurn(turn);

    if (response.route === "general") {
      setGeneralResult(response);
      return;
    }

    if (response.route === "research") {
      setResearchResult(response);
      return;
    }

    const actualMode = response.retrieval_mode;
    const offline = response.model_used === "none" ||
      response.generation_mode === "retrieval_based_offline";

    setRetrievalMode(actualMode);
    setMechanisms(response.retrieved_mechanisms);
    setInnovation(response.innovation);
    setMultiModelReview(response.multi_model_review ?? null);

    if (response.generation_mode !== "general_ai_fallback") {
      saveRoadmap(
        turn.query,
        response.innovation,
        response.retrieved_mechanisms
      );
    }
    setAnalysisProblem(turn.query);
    setModel(offline ? "none" : response.model_used);

    setExperimentalGenerated(
      actualMode === "experimental" && !offline
    );

    if (response.route !== "offline") {
      recordComparison({
        mode: actualMode,
        problem: turn.query,
        topK: turn.topK,
        payload: {
          problem: turn.query,
          top_k: turn.topK
        },
        response
      });
    }
  }

  function openConversation(conversation: SavedConversation) {
    if (loading) return;

    setActiveConversation(conversation.id);

    const last = conversation.turns[
      conversation.turns.length - 1
    ];

    if (last) restoreTurn(last);
  }

  function newConversation() {
    if (loading) return;

    setActiveConversation(null);
    setProblem("");
    setSmartMode("smart");
    resetResults(preferredRetrieval);
    setSubmittedQuery("");
    setProgress(null);
  }

  function deleteConversation(id: string) {
    if (loading) return;

    if (!window.confirm("Delete this saved conversation?")) {
      return;
    }

    setConversations(previous =>
      previous.filter(item => item.id !== id)
    );

    if (activeConversation === id) {
      newConversation();
    }
  }

  function buildHistory(excludeTurnId?: string) {
    const turns = currentConversation?.turns || [];

    const cutoff = excludeTurnId
      ? turns.findIndex(turn => turn.id === excludeTurnId)
      : turns.length;

    return turns
      .slice(0, cutoff < 0 ? turns.length : cutoff)
      .slice(-4)
      .flatMap(turn => [
        {
          role: "user",
          content: turn.query.slice(0, 2000)
        },
        {
          role: "assistant",
          content: responseText(turn.response).slice(0, 2000)
        }
      ]);
  }

  function exportText(turn: SavedTurn) {
    return [
      "SYNAPSE",
      "Question: " + turn.query,
      "Date: " + turn.createdAt,
      responseText(turn.response)
    ].join("\n\n");
  }

  async function copyCurrentResponse() {
    if (!displayedTurn) return;

    try {
      await navigator.clipboard.writeText(
        exportText(displayedTurn)
      );

      setActionMessage("Response copied.");

    } catch {
      setActionMessage(
        "Clipboard unavailable. Use Download instead."
      );
    }
  }


  async function handleSubmit(event: FormEvent) {
    event.preventDefault();

    await runQuery(problem.trim());
  }

  const selectedSmartMode = smartMode;
  const selectedRetrieval = preferredRetrieval;
  const selectedTopK = topK;

  async function runQuery(
    query: string,
    retry?: SavedTurn
  ) {
    const smartMode = retry?.mode ?? selectedSmartMode;
    const preferredRetrieval =
      retry?.retrieval ?? selectedRetrieval;
    const topK = retry?.topK ?? selectedTopK;

    if (loading) return;

    if (!query) {
      setError("Please enter a scientific research or engineering problem.");
      return;
    }

    if (
      (smartMode === "innovation" || smartMode === "offline")
      && (query.length < 10 || query.length > 2000)
    ) {
      setError("Scientific problems must contain 10 to 2000 characters.");
      return;
    }

    setLoading(true);
    resetResults(preferredRetrieval);
    setSubmittedQuery(query);

    try {
      setStage("Identifying your request...");

      const generated = await requestJSON<SmartResponse>(
        "/api/smart",
        {
          query,
          mode: smartMode,
          retrieval_mode: preferredRetrieval,
          top_k: topK,
          history: buildHistory(retry?.id)
        }
      );

      if (generated.route === "general") {
        throw new Error(
          "SYNAPSE supports scientific research and interdisciplinary innovation only."
        );
      }

      if (generated.route === "research") {
        if (
          !["success", "no_results"].includes(generated.status)
          || !Array.isArray(generated.papers)
        ) {
          throw new Error("Invalid publication search response.");
        }

        setResearchResult(generated);
        saveTurn(
          query, generated, smartMode,
          preferredRetrieval, topK, retry?.id
        );
        setProblem("");
        return;
      }

      if (
        generated.route !== "innovation"
        && generated.route !== "offline"
      ) {
        throw new Error("Unsupported response route.");
      }

      if (
        generated.status !== "success"
        || !generated.innovation
        || !Array.isArray(generated.retrieved_mechanisms)
      ) {
        throw new Error("Invalid scientific response.");
      }

      saveTurn(
        query, generated, smartMode,
        preferredRetrieval, topK, retry?.id
      );

      setProblem("");

      const actualMode = generated.retrieval_mode;
      const offline =
        generated.generation_mode === "retrieval_based_offline"
        || generated.model_used === "none";

      setRetrievalMode(actualMode);
      setMechanisms(generated.retrieved_mechanisms);
      setInnovation(generated.innovation);
      setMultiModelReview(generated.multi_model_review ?? null);

      if (generated.generation_mode !== "general_ai_fallback") {
        saveRoadmap(
          query,
          generated.innovation,
          generated.retrieved_mechanisms
        );
      }
      setAnalysisProblem(query);
      setModel(offline ? "none" : generated.model_used);

      setExperimentalGenerated(
        actualMode === "experimental" && !offline
      );

      if (generated.route !== "offline") {
        recordComparison({
          mode: actualMode,
          problem: query,
          topK,
          payload: {
            problem: query,
            top_k: topK
          },
          response: generated
        });
      }

    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "An unexpected error occurred."
      );
    } finally {
      setLoading(false);
      setStage("");
    }
  }


  return (
    <div className="mx-auto max-w-6xl space-y-8 pb-12">
      {!loading && (mechanisms.length > 0 || innovation) && (
        null
      )}


      <section className="space-y-3 rounded-xl border border-white/10 bg-slate-900/60 p-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="font-semibold text-white">
              Conversations
            </h2>

            <p className="text-xs text-slate-400">
              {currentConversation?.title || "New conversation"}
            </p>
          </div>

          <button
            type="button"
            disabled={loading}
            onClick={newConversation}
            className="rounded-lg border border-cyan-500/30 bg-cyan-500/10 px-4 py-2 text-sm text-cyan-300 disabled:opacity-50"
          >
            + New conversation
          </button>
        </div>

        <details className="rounded-lg border border-white/10 p-3">
          <summary className="cursor-pointer text-sm text-slate-300">
            Saved conversations ({conversations.length})
          </summary>

          <div className="mt-3 max-h-64 space-y-2 overflow-y-auto">
            {!conversations.length && (
              <p className="text-sm text-slate-400">
                Your completed conversations will appear here.
              </p>
            )}

            {conversations.map(item => (
              <div
                key={item.id}
                className="flex items-center gap-2 rounded-lg border border-white/10 p-2"
              >
                <button
                  type="button"
                  disabled={loading}
                  onClick={() => openConversation(item)}
                  className={
                    "min-w-0 flex-1 break-words p-2 text-left text-sm " +
                    (item.id === activeConversation
                      ? "text-cyan-300"
                      : "text-slate-300")
                  }
                >
                  {item.title}
                  <span className="mt-1 block text-xs text-slate-500">
                    {item.turns.length} exchanges
                  </span>
                </button>

                <button
                  type="button"
                  disabled={loading}
                  onClick={() => deleteConversation(item.id)}
                  className="rounded-lg px-3 py-2 text-xs text-red-300 hover:bg-red-500/10"
                >
                  Delete
                </button>
              </div>
            ))}
          </div>
        </details>

        {currentConversation && (
          <details className="rounded-lg border border-white/10 p-3">
            <summary className="cursor-pointer text-sm text-slate-300">
              Conversation messages ({currentConversation.turns.length})
            </summary>

            <div className="mt-3 space-y-2">
              {currentConversation.turns.map((turn, index) => (
                <button
                  key={turn.id}
                  type="button"
                  disabled={loading}
                  onClick={() => restoreTurn(turn)}
                  className="block w-full rounded-lg border border-white/10 p-3 text-left text-sm text-cyan-300 hover:bg-white/5"
                >
                  {index + 1}. {turn.query}
                </button>
              ))}
            </div>
          </details>
        )}

        <p className="text-xs text-slate-500">
          History is stored in this browser, not a cloud account.
          Up to 20 conversations and 20 exchanges per conversation
          are retained. New requests must focus on scientific research or innovation.
        </p>

        {storageWarning && (
          <p className="text-xs text-amber-300">
            {storageWarning}
          </p>
        )}
      </section>

      <header className="space-y-3 text-center">
        <BrainCircuit className="mx-auto h-12 w-12 text-cyan-400" />

        <h1 className="text-3xl font-bold text-white">
          What would you like to explore?
        </h1>

        <p className="mx-auto max-w-3xl text-slate-400">
          Ask questions, discover scientific research and develop
          innovative solutions with SYNAPSE.
        </p>
      </header>

      <form
        onSubmit={handleSubmit}
        className="space-y-5 rounded-2xl border border-white/10 bg-slate-900/70 p-5 shadow-xl"
      >
        <p className="text-xs text-cyan-300/80">
          Dedicated to scientific research, engineering problem-solving
          and interdisciplinary innovation.
        </p>

        <textarea
          aria-label="Your scientific research or engineering problem"
          value={problem}
          onChange={event => setProblem(event.target.value)}
          placeholder="Describe a scientific research problem or engineering challenge..."
          rows={4}
          required
          maxLength={smartMode === "smart" ? 6000 : 2000}
          disabled={loading}
          className="w-full resize-y rounded-xl border border-white/10 bg-slate-950 p-4 text-white outline-none focus:border-cyan-500 disabled:opacity-60"
        />

        <div className="flex flex-wrap gap-2">
          {SMART_MODES.map(mode => (
            <button
              key={mode.id}
              type="button"
              disabled={loading}
              aria-pressed={smartMode === mode.id}
              onClick={() => setSmartMode(mode.id)}
              className={
                "rounded-lg border px-4 py-2 text-sm font-semibold transition " +
                (smartMode === mode.id
                  ? "border-cyan-400/40 bg-cyan-500/15 text-cyan-300"
                  : "border-white/10 bg-slate-950 text-slate-400 hover:text-white")
              }
            >
              {mode.label}
            </button>
          ))}
        </div>

        <div className="flex flex-wrap items-center justify-between gap-3">
          <p className="text-xs text-slate-400">
            {SMART_MODES.find(mode => mode.id === smartMode)?.description}
          </p>

          <button
            type="submit"
            disabled={loading || !problem.trim()}
            className="flex items-center gap-2 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 px-6 py-3 font-semibold text-white transition hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <Sparkles className="h-5 w-5" />
            {loading ? "Processing..." : "Ask SYNAPSE"}
          </button>
        </div>

        <details className="rounded-xl border border-white/10 p-4">
          <summary className="cursor-pointer text-sm font-medium text-slate-300">
            Advanced settings
          </summary>

          <div className="mt-4 grid gap-4 md:grid-cols-2">
            <label className="space-y-2 text-sm text-slate-300">
              <span className="block">Maximum results</span>
              <select
                value={topK}
                disabled={loading}
                onChange={event => setTopK(Number(event.target.value))}
                className="w-full rounded-lg border border-white/10 bg-slate-800 p-2 text-white"
              >
                <option value={3}>3</option>
                <option value={5}>5</option>
                <option value={10}>10</option>
              </select>
            </label>

            <label className="space-y-2 text-sm text-slate-300">
              <span className="block">Innovation retrieval engine</span>
              <select
                value={preferredRetrieval}
                disabled={loading || smartMode === "offline"}
                onChange={event =>
                  setPreferredRetrieval(event.target.value as RetrievalMode)
                }
                className="w-full rounded-lg border border-white/10 bg-slate-800 p-2 text-white"
              >
                <option value="standard">Standard retrieval</option>
                <option value="experimental">Hybrid 65 + 400K retrieval</option>
              </select>
            </label>
          </div>

          <p className="mt-3 text-xs text-slate-400">
            Publication searches support up to ten papers.
            Offline mode automatically uses hybrid retrieval.
          </p>

          <button
            type="button"
            disabled={loading || problem.trim().length < 10 || problem.trim().length > 2000}
            onClick={handleExperimentalSearch}
            className="mt-4 rounded-lg border border-violet-400/30 bg-violet-500/10 px-4 py-2 text-sm text-violet-200 disabled:opacity-50"
          >
            Search Hybrid Mechanisms Only
          </button>
        </details>

        {!generalResult && !researchResult && !innovation && !mechanisms.length && !loading && (
          <div className="grid gap-3 sm:grid-cols-2">
            {QUICK_ACTIONS.map(action => {
              const Icon = action.icon;
              return (
                <button
                  key={action.label}
                  type="button"
                  onClick={() => {
                    setProblem(action.prompt);
                    setSmartMode(action.mode);
                    setError("");
                  }}
                  className="flex items-center gap-3 rounded-xl border border-white/10 bg-slate-950/60 p-4 text-left text-sm text-slate-300 transition hover:border-cyan-400/40 hover:text-white"
                >
                  <Icon className="h-5 w-5 shrink-0 text-cyan-400" />
                  {action.label}
                </button>
              );
            })}
          </div>
        )}

        <p className="text-xs text-slate-500">
          AI-generated information should be independently verified.
        </p>

        {loading && (
        <section className="space-y-4 rounded-2xl border border-cyan-500/20 bg-slate-950/50 p-5">

          <div className="flex items-center gap-3">
            <BrainCircuit className="h-6 w-6 text-cyan-400" />

            <h2 className="text-lg font-bold text-white">
              SYNAPSE Processing Engine
            </h2>
          </div>

          <div
            role="status"
            aria-live="polite"
            className="flex items-center gap-3 rounded-xl border border-cyan-500/10 bg-cyan-500/5 p-4"
          >

            <div className="h-5 w-5 shrink-0 animate-spin rounded-full border-2 border-cyan-400/20 border-t-cyan-400" />

            <p className="text-sm font-medium text-cyan-300">
              {progressUnavailable
                ? "Processing your request..."
                : progress?.status === "completed"
                  ? "Finalizing results..."
                  : progress?.status === "failed"
                    ? "Handling request failure..."
                    : progress?.current_stage
                      ? stageLabel(progress.current_stage) + "..."
                      : "Initializing processing engine..."
              }
            </p>

          </div>

        </section>
      )}

        {error && (
          <div
            role="alert"
            className="flex items-start gap-2 rounded-xl border border-red-500/20 bg-red-500/10 p-4 text-sm text-red-300"
          >
            <AlertCircle className="h-5 w-5 shrink-0" />
            {error}
          </div>
        )}
      </form>


      {!loading && displayedTurn && (
        <div className="space-y-2 rounded-xl border border-white/10 bg-slate-900/70 p-4">

          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              onClick={copyCurrentResponse}
              className="rounded-lg border border-white/10 px-4 py-2 text-sm text-cyan-300 hover:bg-white/5"
            >
              Copy response
            </button>

            <button
              type="button"
              onClick={() => {
                if (displayedTurn) {
                  void runQuery(
                    displayedTurn.query,
                    displayedTurn
                  );
                }
              }}
              disabled={
                currentConversation?.turns[
                  currentConversation.turns.length - 1
                ]?.id !== displayedTurn.id
              }
              className="rounded-lg border border-white/10 px-4 py-2 text-sm text-cyan-300 hover:bg-white/5 disabled:opacity-40"
            >
              Regenerate latest response
            </button>

            <button
              type="button"
              onClick={() =>
                downloadResponse(
                  exportText(displayedTurn), "md"
                )
              }
              className="rounded-lg border border-white/10 px-4 py-2 text-sm text-cyan-300 hover:bg-white/5"
            >
              Download Markdown
            </button>

            <button
              type="button"
              onClick={() =>
                downloadResponse(
                  exportText(displayedTurn), "txt"
                )
              }
              className="rounded-lg border border-white/10 px-4 py-2 text-sm text-cyan-300 hover:bg-white/5"
            >
              Download text
            </button>
          </div>

          {actionMessage && (
            <p role="status" className="text-xs text-cyan-300">
              {actionMessage}
            </p>
          )}

          <p className="text-xs text-slate-500">
            Regeneration makes a new API request.
            Reopening, copying and exporting saved responses do not.
          </p>
        </div>
      )}

      {!loading && generalResult && (
        <section className="space-y-5 rounded-2xl border border-cyan-500/20 bg-slate-900/70 p-6">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <span className="text-sm font-semibold text-cyan-300">
              Archived General Response
            </span>

            <span className="rounded-full bg-slate-800 px-3 py-1 text-xs text-slate-300">
              {generalResult.provider || "AI"}: {generalResult.model_used}
            </span>
          </div>

          <p className="text-sm text-slate-400">
            {submittedQuery}
          </p>

          <h2 className="text-2xl font-bold text-white">
            {generalResult.title}
          </h2>

          <div className="space-y-3 break-words text-sm leading-relaxed text-slate-200
            [&_h1]:text-xl [&_h2]:text-lg [&_h3]:text-base
            [&_h1]:font-bold [&_h2]:font-bold [&_h3]:font-semibold
            [&_h1]:text-white [&_h2]:text-white [&_h3]:text-cyan-300
            [&_p]:my-3 [&_ul]:list-disc [&_ol]:list-decimal
            [&_ul]:pl-6 [&_ol]:pl-6 [&_li]:my-1
            [&_pre]:overflow-x-auto [&_pre]:rounded-xl
            [&_pre]:bg-slate-950 [&_pre]:p-4
            [&_code]:text-cyan-200
            [&_table]:block [&_table]:overflow-x-auto
            [&_td]:border [&_td]:border-slate-700 [&_td]:p-2
            [&_th]:border [&_th]:border-slate-700 [&_th]:p-2
            [&_a]:text-cyan-400 [&_a]:underline">
            <ReactMarkdown
              remarkPlugins={[remarkGfm, remarkMath]}
              rehypePlugins={[rehypeKatex]}
              skipHtml
              components={{
                img: () => null
              }}
            >
              {generalResult.answer}
            </ReactMarkdown>
          </div>

          {generalResult.fallback_used && (
            <p className="text-xs text-slate-400">
              An available fallback AI model generated this response.
            </p>
          )}

          {generalResult.route !== "general" && Array.isArray(generalResult.suggested_followups)
            && generalResult.suggested_followups.length > 0 && (
              <div className="space-y-3 border-t border-white/10 pt-4">
                <h3 className="font-semibold text-white">
                  Continue exploring
                </h3>

                {generalResult.suggested_followups.map((question, index) => (
                  <button
                    key={index}
                    type="button"
                    onClick={() => {
                      setProblem(question);
                      setSmartMode("smart");
                    }}
                    className="block w-full rounded-xl border border-white/10 p-3 text-left text-sm text-cyan-300 hover:bg-white/5"
                  >
                    {question}
                  </button>
                ))}
              </div>
            )}

          <p className="text-xs text-amber-300">
            {generalResult.disclaimer || "AI-generated assistance. Independently verify important information."}
          </p>
        </section>
      )}


      {!loading && researchResult && (
        <ResearchWorkspace
          result={researchResult}
          query={submittedQuery}
        />
      )}

      <div>
{mechanisms.length > 0 && (
        <section className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-2">
              <FlaskConical className="h-6 w-6 text-cyan-400" />
              <h2 className="text-2xl font-bold text-white">
                Retrieved Scientific Mechanisms
              </h2>
            </div>

            <span
              className={`rounded-full border px-3 py-1 text-xs font-medium ${
                retrievalMode === "experimental"
                  ? "border-violet-400/30 bg-violet-500/10 text-violet-200"
                  : "border-cyan-400/30 bg-cyan-500/10 text-cyan-200"
              }`}
            >
              {retrievalMode === "experimental"
                ? "Hybrid 65-mechanism + 400K knowledge index"
                : "Standard 60-mechanism index"}
            </span>
          </div>

          <p className="text-sm text-amber-300">
            These are experimental retrieval candidates.
            Similarity scores do not represent scientific confidence.
            Scientific evidence requires independent verification.
          </p>

          {retrievalMode === "experimental" && (
            <p className="rounded-xl border border-violet-400/20 bg-violet-500/5 p-3 text-sm text-violet-200">
              This experimental catalogue includes five additional
              materials-science mechanisms. Knowledge-graph links
              may be unavailable for expansion mechanisms.
              {experimentalGenerated
                ? " The innovation below was generated using AI and candidates from this catalogue."
                : isOffline
                  ? " The outline below was assembled from retrieved mechanisms without generative AI."
                  : " This search displays retrieval results only; no generative AI was used."}
              {" "}Scientific verification remains pending.
            </p>
          )}

          <div className="grid gap-4 md:grid-cols-2">
            {mechanisms.map((item, index) => (
              <article
                key={`${item.mechanism_name}-${index}`}
                className="space-y-3 rounded-xl border border-white/10 bg-slate-900/70 p-5"
              >
                <div className="flex items-start justify-between gap-3">
                  <h3 className="font-semibold capitalize text-white">
                    {item.rank}. {item.mechanism_name}
                  </h3>

                  <div className="flex flex-wrap items-center justify-end gap-2">
                    <span className="rounded-full bg-cyan-500/10 px-3 py-1 text-xs text-cyan-300">
                      {Number(item.similarity).toFixed(3)}
                    </span>
                    <span className={`rounded-full px-3 py-1 text-xs ${
                      Number(item.similarity) >= 0.5
                        ? "bg-emerald-500/10 text-emerald-300"
                        : Number(item.similarity) >= 0.4
                          ? "bg-amber-500/10 text-amber-300"
                          : "bg-slate-700 text-slate-300"
                    }`}>
                      {Number(item.similarity) >= 0.5
                        ? "Higher similarity"
                        : Number(item.similarity) >= 0.4
                          ? "Moderate similarity"
                          : "Lower similarity"}
                    </span>
                  </div>
                </div>

                <p className="text-xs uppercase tracking-wide text-cyan-400">
                  {item.scientific_domain}
                </p>

                <p className="text-sm leading-relaxed text-slate-300">
                  {item.working_principle}
                </p>

                <div className="flex flex-wrap gap-2 text-xs">
                  <span className="rounded-full bg-slate-800 px-3 py-1 text-slate-300">
                    Evidence: {item.evidence_status || "Unverified"}
                  </span>

                  {item.knowledge_graph?.database_match && (
                    <span className="flex items-center gap-1 rounded-full bg-blue-500/10 px-3 py-1 text-blue-300">
                      <CheckCircle2 className="h-3 w-3" />
                      Database linked
                    </span>
                  )}
                </div>
              </article>
            ))}
          </div>
        </section>
      )}
      </div>






      <div>
{innovation && (
        <section
          className={`space-y-6 rounded-2xl border bg-slate-900/80 p-6 shadow-xl ${
            retrievalMode === "experimental"
              ? "border-violet-500/20"
              : "border-cyan-500/20"
          }`}
        >
          <div className="flex flex-wrap items-center justify-between gap-3">
            <h2 className="flex items-center gap-2 text-2xl font-bold text-white">
              <Sparkles
                className={`h-6 w-6 ${
                  retrievalMode === "experimental"
                    ? "text-violet-400"
                    : "text-cyan-400"
                }`}
              />
              {isOffline
                ? "Retrieval-Based Research Outline"
                : isGeneral
                  ? "AI-Assisted Solution"
                  : "AI-Generated Innovation"}
            </h2>

            <span className="rounded-full bg-cyan-500/10 px-3 py-1 text-xs text-cyan-300">
              {isOffline ? "No generative AI used" : `Generated using ${providerName}: ${model}`}
            </span>
          </div>

          {isGeneral && (
            <p className="rounded-xl border border-cyan-500/20 bg-cyan-500/5 p-4 text-sm text-cyan-200">
              No matching scientific mechanisms were found.
              SYNAPSE generated a practical AI-assisted
              solution instead.
            </p>
          )}

          {isOffline && (
            <p className="rounded-xl border border-amber-400/20 bg-amber-500/5 p-3 text-sm text-amber-200">
              This research outline is not saved as an AI-generated discovery.
            </p>
          )}

          <h3 className="text-xl font-semibold text-cyan-300">
            {innovation.innovation_title}
          </h3>

          <div className="space-y-2">
            <h4 className="font-semibold text-white">
              Problem Analysis
            </h4>
            <p className="text-sm leading-relaxed text-slate-300">
              {innovation.problem_analysis}
            </p>
          </div>

          <div className="space-y-2">
            <h4 className="font-semibold text-white">
              Proposed Solution
            </h4>
            <p className="text-sm leading-relaxed text-slate-300">
              {innovation.proposed_solution}
            </p>
          </div>

          <div className="space-y-2">
            <h4 className="font-semibold text-white">
              Working Principle
            </h4>
            <p className="text-sm leading-relaxed text-slate-300">
              {innovation.working_principle}
            </p>
          </div>

          <div className="grid gap-6 md:grid-cols-2">
            <DetailList
              title="Root Causes"
              items={innovation.root_causes}
            />
            <DetailList
              title="Mechanisms Used"
              items={innovation.mechanisms_used}
            />
            <DetailList
              title="Implementation Steps"
              items={innovation.implementation_steps}
            />
            <DetailList
              title="Advantages"
              items={innovation.advantages}
            />
            <DetailList
              title="Limitations"
              items={innovation.limitations}
            />
            <DetailList
              title="Validation Plan"
              items={innovation.validation_plan}
            />
          </div>

          {innovation.novelty_explanation && (
            <div className="space-y-2">
              <h4 className="font-semibold text-white">
                Potential Novelty
              </h4>
              <p className="text-sm text-slate-300">
                {innovation.novelty_explanation}
              </p>
            </div>
          )}

          <div className="rounded-xl border border-amber-500/20 bg-amber-500/5 p-4 text-sm text-amber-200">
            {isGeneral
              ? "Archived response. Scientific mechanism evidence and novelty assessment are unavailable."
              : isOffline
              ? "Scientific verification: Pending. This is a retrieval-based research outline. No generative AI was used, and no engineering solution has been validated."
              : "Scientific verification: Pending. This is an AI-generated conceptual proposal, not a validated engineering solution."}
          </div>

          <button
            type="button"
            onClick={() => window.print()}
            className="rounded-lg border border-white/20 px-4 py-2 text-sm text-white hover:bg-white/10"
          >
            Print / Save as PDF
          </button>

          {!loading && !isOffline && !isGeneral && multiModelReview && (
            <MultiModelReview report={multiModelReview} />
          )}

        </section>
      )}
      </div>
    </div>
  );
}
