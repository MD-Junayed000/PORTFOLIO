"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from "react";
import { RefreshCw, Sparkles } from "lucide-react";
import api from "@/lib/api";
import type {
  About,
  Certificate,
  ContactInfo,
  Experience,
  Project,
  Research,
  Skill,
} from "@/types";

interface PortfolioData {
  about: About;
  certificates: Certificate[];
  contactInfo: ContactInfo;
  experiences: Experience[];
  projects: Project[];
  research: Research[];
  skills: Skill[];
}

const PortfolioDataContext = createContext<PortfolioData | null>(null);
const REQUEST_TIMEOUT_MS = 300_000;

export function usePortfolioData(): PortfolioData {
  const data = useContext(PortfolioDataContext);
  if (!data) {
    throw new Error("usePortfolioData must be used inside PortfolioLoadingGate");
  }
  return data;
}

async function fetchPortfolioData(): Promise<PortfolioData> {
  const requestConfig = { timeout: REQUEST_TIMEOUT_MS };
  const [
    about,
    projects,
    experiences,
    research,
    skills,
    certificates,
    contactInfo,
  ] = await Promise.all([
    api.get<About>("/api/about", requestConfig),
    api.get<Project[]>("/api/projects", requestConfig),
    api.get<Experience[]>("/api/experiences", requestConfig),
    api.get<Research[]>("/api/research", requestConfig),
    api.get<Skill[]>("/api/skills", requestConfig),
    api.get<Certificate[]>("/api/certificates", requestConfig),
    api.get<ContactInfo>("/api/contact-info", requestConfig),
  ]);

  return {
    about: about.data,
    projects: projects.data,
    experiences: experiences.data,
    research: research.data,
    skills: skills.data,
    certificates: certificates.data,
    contactInfo: contactInfo.data,
  };
}

export default function PortfolioLoadingGate({
  children,
}: {
  children: ReactNode;
}) {
  const [data, setData] = useState<PortfolioData | null>(null);
  const [phase, setPhase] = useState<"loading" | "error" | "ready">("loading");
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    let cancelled = false;

    fetchPortfolioData()
      .then((loadedData) => {
        if (!cancelled) {
          setData(loadedData);
          setPhase("ready");
        }
      })
      .catch((error: unknown) => {
        if (!cancelled) {
          console.error("Failed to load the portfolio data", error);
          setPhase("error");
        }
      });

    return () => {
      cancelled = true;
    };
  }, [attempt]);

  const retryLoading = useCallback(() => {
    setData(null);
    setPhase("loading");
    setAttempt((currentAttempt) => currentAttempt + 1);
  }, []);

  if (phase === "error") {
    return (
      <main className="flex min-h-screen items-center justify-center bg-background px-6 py-16 text-foreground">
        <section className="w-full max-w-lg text-center" role="alert">
          <div className="mx-auto mb-7 flex h-14 w-14 items-center justify-center rounded-full border border-border bg-surface text-primary">
            <RefreshCw size={23} />
          </div>
          <p className="mb-3 font-mono text-xs text-muted">
            PORTFOLIO CONNECTION INTERRUPTED
          </p>
          <h1 className="mb-4 text-3xl font-semibold tracking-tight sm:text-4xl">
            The portfolio is still waking up.
          </h1>
          <p className="mx-auto mb-8 max-w-sm text-sm leading-6 text-muted">
            The profile data did not arrive. Give the backend a moment, then try
            again.
          </p>
          <button
            type="button"
            onClick={retryLoading}
            className="inline-flex items-center gap-2 rounded-lg bg-primary px-5 py-3 text-sm font-medium text-white transition-colors hover:bg-primary-hover focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
          >
            <RefreshCw size={15} />
            Try again
          </button>
        </section>
      </main>
    );
  }

  if (phase === "loading" || !data) {
    return (
      <main
        className="flex min-h-screen items-center justify-center overflow-hidden bg-background px-6 py-16 text-foreground"
        role="status"
        aria-live="polite"
        aria-busy="true"
      >
        <div className="w-full max-w-xl text-center">
          <div className="relative mx-auto mb-9 flex h-16 w-16 items-center justify-center rounded-full border border-border bg-surface text-primary shadow-sm">
            <Sparkles size={26} strokeWidth={1.6} />
            <span className="absolute -right-0.5 top-1 h-2.5 w-2.5 rounded-full bg-primary motion-safe:animate-ping motion-reduce:animate-none" />
          </div>
          <p className="mb-3 font-mono text-xs text-muted">
            PORTFOLIO INITIALIZING
          </p>
          <h1 className="text-4xl font-semibold tracking-tight sm:text-6xl">
            Unlocking
            <span className="mt-2 block text-primary">Muhammad Junayed</span>
          </h1>
          <p className="mx-auto mt-5 max-w-sm text-sm leading-6 text-muted">
            Gathering projects, research, and experience. The first visit can
            take a little longer while the portfolio wakes up.
          </p>
          <div
            className="loading-track mx-auto mt-10 h-1 w-full max-w-xs overflow-hidden rounded-full bg-border"
            aria-hidden="true"
          >
            <div className="loading-bar h-full rounded-full bg-primary" />
          </div>
          <p className="mt-4 font-mono text-xs text-muted">
            Connecting to the portfolio
          </p>
        </div>
        <style jsx>{`
          .loading-bar {
            width: 34%;
            animation: loader-sweep 1.8s ease-in-out infinite;
          }

          @keyframes loader-sweep {
            from {
              transform: translateX(-110%);
            }
            to {
              transform: translateX(310%);
            }
          }

          @media (prefers-reduced-motion: reduce) {
            .loading-bar {
              width: 100%;
              animation: none;
              opacity: 0.45;
            }
          }
        `}</style>
      </main>
    );
  }

  return (
    <PortfolioDataContext.Provider value={data}>
      {children}
    </PortfolioDataContext.Provider>
  );
}
