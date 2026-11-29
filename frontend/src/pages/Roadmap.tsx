import { useState } from "react";
import { Link } from "react-router-dom";
import { Route } from "lucide-react";
import ImplementationRoadmap from "../components/ImplementationRoadmap";
import { readRoadmaps } from "../api/roadmapStorage";

export default function Roadmap() {
  const [roadmaps] = useState(readRoadmaps);

  const [selectedId, setSelectedId] = useState(
    roadmaps[0]?.id || ""
  );

  const selected = roadmaps.find(
    item => item.id === selectedId
  );

  return (
    <div className="mx-auto w-full max-w-6xl space-y-6">

      <div className="flex items-center gap-3">
        <Route className="h-9 w-9 text-cyan-400" />

        <div>
          <h1 className="text-3xl font-bold text-white">
            Innovation Roadmap
          </h1>

          <p className="mt-1 text-sm text-slate-400">
            Transform generated scientific innovations into
            structured implementation pathways.
          </p>
        </div>
      </div>

      {roadmaps.length === 0 ? (
        <section className="rounded-2xl border border-slate-800 bg-slate-900/60 p-8 text-center">

          <Route className="mx-auto mb-4 h-12 w-12 text-cyan-400" />

          <h2 className="text-xl font-semibold text-white">
            No innovation roadmaps yet
          </h2>

          <p className="mt-3 text-sm text-slate-400">
            Generate a scientific innovation or reopen an
            existing innovation conversation in Discover.
            Its implementation roadmap will appear here.
          </p>

          <Link
            to="/app/discover"
            className="mt-5 inline-block rounded-lg bg-cyan-500 px-5 py-3 font-semibold text-slate-950"
          >
            Go to Discover
          </Link>

        </section>
      ) : (
        <>
          <section className="space-y-3 rounded-xl border border-slate-800 bg-slate-900/60 p-5">

            <label
              htmlFor="roadmap-selection"
              className="block text-sm font-semibold text-cyan-300"
            >
              Select Innovation
            </label>

            <select
              id="roadmap-selection"
              value={selectedId}
              onChange={event =>
                setSelectedId(event.target.value)
              }
              className="w-full rounded-lg border border-slate-700 bg-slate-950 p-3 text-white"
            >
              {roadmaps.map(item => (
                <option key={item.id} value={item.id}>
                  {item.innovation.innovation_title ||
                    item.problem}
                </option>
              ))}
            </select>

            {selected && (
              <div className="space-y-1">
                <p className="text-xs text-slate-500">
                  Original research problem
                </p>

                <p className="text-sm text-slate-300">
                  {selected.problem}
                </p>
              </div>
            )}

            <p className="text-xs text-slate-500">
              {roadmaps.length} innovation roadmap(s)
              available in this browser.
            </p>

          </section>

          {selected && (
            <ImplementationRoadmap
              key={selected.id}
              innovation={selected.innovation}
              mechanisms={selected.mechanisms}
            />
          )}
        </>
      )}

    </div>
  );
}
