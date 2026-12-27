"use client";

import { useEffect, useState } from "react";
import type { components } from "@/types/api";

type Schemas = components["schemas"];
export type Allocation = Schemas["Allocation"];
export type AreaEstimate = Schemas["AreaEstimate"];
export type AreaPlan = Schemas["AreaPlan"];
export type Assumptions = Schemas["Assumptions"];
export type Evaluation = Schemas["Evaluation"];
export type Setup = Schemas["Setup"];
export type Strategy = Schemas["StrategyResult"]["strategy"];

/** Calls the engine. Sends a POST when there is a body, otherwise a GET. */
export async function request<T>(path: string, body?: unknown): Promise<T> {
  let response: Response;
  try {
    response = await fetch(
      `/api${path}`,
      body === undefined
        ? undefined
        : {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(body),
          },
    );
  } catch {
    throw new Error("The engine cannot be reached. Is it running?");
  }
  if (!response.ok) {
    const problem = (await response.json().catch(() => null)) as { detail?: unknown } | null;
    throw new Error(
      typeof problem?.detail === "string"
        ? problem.detail
        : `The engine did not answer correctly (error ${response.status}).`,
    );
  }
  return (await response.json()) as T;
}

interface Settled<T> {
  id: string;
  data?: T;
  error?: string;
}

/**
 * Loads data when the component appears and again whenever the path or body changes.
 * The previous data stays available while the next answer is loading.
 */
export function useRequest<T>(path: string, body?: unknown) {
  const [attempt, setAttempt] = useState(0);
  const [settled, setSettled] = useState<Settled<T> | null>(null);
  const bodyJson = body === undefined ? undefined : JSON.stringify(body);
  const id = `${path} ${bodyJson} ${attempt}`;

  useEffect(() => {
    let current = true; // ignore an old answer that arrives after a newer request
    request<T>(path, bodyJson === undefined ? undefined : JSON.parse(bodyJson)).then(
      (data) => current && setSettled({ id, data }),
      (error: Error) => current && setSettled({ id, error: error.message }),
    );
    return () => {
      current = false;
    };
  }, [id, path, bodyJson]);

  const loading = settled?.id !== id;
  return {
    data: settled?.data,
    error: loading ? undefined : settled?.error,
    loading,
    retry: () => setAttempt((n) => n + 1),
  };
}
