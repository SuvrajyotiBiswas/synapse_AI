import type { ComponentProps } from "react";
import type ImplementationRoadmap from "../components/ImplementationRoadmap";

type RoadmapProps = ComponentProps<typeof ImplementationRoadmap>;

export type SavedRoadmap = {
  id: string;
  problem: string;
  innovation: RoadmapProps["innovation"];
  mechanisms: RoadmapProps["mechanisms"];
  createdAt: string;
};

const STORAGE_KEY = "synapse_saved_roadmaps_v1";

export function readRoadmaps(): SavedRoadmap[] {
  try {
    const data = JSON.parse(
      localStorage.getItem(STORAGE_KEY) || "[]"
    );

    return Array.isArray(data)
      ? data.filter(item =>
          item &&
          typeof item.id === "string" &&
          item.innovation &&
          Array.isArray(item.mechanisms)
        )
      : [];
  } catch {
    return [];
  }
}

export function saveRoadmap(
  problem: string,
  innovation: RoadmapProps["innovation"],
  mechanisms: RoadmapProps["mechanisms"]
) {
  if (!innovation || !Array.isArray(mechanisms)) return;

  const signature = JSON.stringify([
    problem,
    innovation,
    mechanisms
  ]);

  const existing = readRoadmaps();

  const duplicate = existing.find(item =>
    JSON.stringify([
      item.problem,
      item.innovation,
      item.mechanisms
    ]) === signature
  );

  if (duplicate) return duplicate.id;

  const entry: SavedRoadmap = {
    id: crypto.randomUUID(),
    problem,
    innovation,
    mechanisms,
    createdAt: new Date().toISOString()
  };

  try {
    localStorage.setItem(
      STORAGE_KEY,
      JSON.stringify([entry, ...existing])
    );

    return entry.id;
  } catch {
    console.warn("Unable to save innovation roadmap.");
    return undefined;
  }
}
