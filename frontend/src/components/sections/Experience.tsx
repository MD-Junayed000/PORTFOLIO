"use client";

import { useMemo, useState } from "react";
import { motion } from "framer-motion";
import { Briefcase, ExternalLink } from "lucide-react";
import Image from "next/image";
import { absolutizeUrl } from "@/lib/api";
import { usePortfolioData } from "@/components/layout/PortfolioLoadingGate";
import { sortExperiencesByDate } from "@/lib/experience";
import type { ExperienceType } from "@/types";

type ExperienceFilter = "all" | ExperienceType;

const EXPERIENCE_FILTERS: { value: ExperienceFilter; label: string }[] = [
  { value: "all", label: "All" },
  { value: "professional", label: "Professional" },
  { value: "academic", label: "Academic" },
  { value: "volunteer", label: "Volunteering" },
];

function getExperienceTypeLabel(type: ExperienceType) {
  if (type === "volunteer") return "Volunteering";
  return type === "academic" ? "Academic" : "Professional";
}

export default function Experience() {
  const { experiences } = usePortfolioData();
  const [activeFilter, setActiveFilter] = useState<ExperienceFilter>("all");
  const sortedExperiences = useMemo(
    () => sortExperiencesByDate(experiences),
    [experiences],
  );

  if (experiences.length === 0) {
    return null;
  }

  const filteredExperiences =
    activeFilter === "all"
      ? sortedExperiences
      : sortedExperiences.filter(
          (item) =>
            (item.experience_type ?? "professional") === activeFilter,
        );

  return (
    <section id="experience" className="py-20 bg-surface-hover/30">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.5 }}
        >
          <h2 className="text-3xl font-bold text-foreground mb-2 text-center">
            Experience
          </h2>
          <p className="text-muted text-center mb-12 max-w-md mx-auto">
            Professional, academic, and volunteer experience.
          </p>

          <div className="max-w-3xl mx-auto">
            <div
              className="mb-8 flex flex-wrap justify-center gap-2"
              role="group"
              aria-label="Filter experience by type"
            >
              {EXPERIENCE_FILTERS.map((filter) => {
                const count =
                  filter.value === "all"
                  ? sortedExperiences.length
                    : sortedExperiences.filter(
                        (item) =>
                          (item.experience_type ?? "professional") ===
                          filter.value,
                      ).length;
                const isActive = activeFilter === filter.value;

                return (
                  <button
                    key={filter.value}
                    type="button"
                    onClick={() => setActiveFilter(filter.value)}
                    aria-pressed={isActive}
                    className={`rounded-full border px-3.5 py-2 text-sm transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 ${
                      isActive
                        ? "border-[#d97757] bg-[#f7f1e8] text-[#39312c]"
                        : "border-border bg-surface text-muted hover:border-[#d97757]/60 hover:text-foreground"
                    }`}
                  >
                    {filter.label}
                    <span className="ml-1.5 text-xs opacity-70">{count}</span>
                  </button>
                );
              })}
            </div>

            <div className="relative">
              {/* Timeline line */}
              <div className="absolute left-4 top-0 bottom-0 w-px bg-border hidden sm:block" />

              {filteredExperiences.length > 0 ? (
                <div className="space-y-6">
                  {filteredExperiences.map((item, idx) => {
                    const experienceType =
                      item.experience_type ?? "professional";
                    const card = (
                      <div className="bg-surface border border-border rounded-xl p-5 hover:border-primary/30 hover:shadow-sm transition-all">
                        <div className="flex items-start gap-3">
                          <Briefcase
                            size={18}
                            className="text-primary flex-shrink-0 mt-0.5"
                          />
                          <div className="flex-1 min-w-0">
                            <h3 className="text-base font-semibold text-foreground mb-1">
                              {item.title}
                            </h3>
                            <p className="text-sm text-primary font-medium mb-1 inline-flex items-center gap-1">
                              {item.organization}
                              {item.company_url && (
                                <ExternalLink
                                  size={13}
                                  aria-hidden="true"
                                  className="opacity-70"
                                />
                              )}
                            </p>
                            <p className="text-xs text-muted mb-2">
                              {item.period}
                            </p>
                            <span className="mb-3 inline-flex rounded-full border border-[#e8ddd0] bg-[#fffaf4] px-2.5 py-1 text-[11px] text-[#6b5c51]">
                              {getExperienceTypeLabel(experienceType)}
                            </span>
                            {item.description && (
                              <p className="text-sm text-muted leading-relaxed">
                                {item.description}
                              </p>
                            )}
                          </div>
                          {item.logo_url &&
                            (() => {
                              const logoSrc = absolutizeUrl(item.logo_url);
                              return logoSrc ? (
                                <div className="flex-shrink-0 ml-4 flex items-center">
                                  <Image
                                    src={logoSrc}
                                    alt={`${item.organization} logo`}
                                    width={64}
                                    height={64}
                                    className="rounded-lg object-contain"
                                  />
                                </div>
                              ) : null;
                            })()}
                        </div>
                      </div>
                    );

                    return (
                      <motion.div
                        key={item.id}
                        initial={{ opacity: 0, x: -20 }}
                        whileInView={{ opacity: 1, x: 0 }}
                        viewport={{ once: true }}
                        transition={{ duration: 0.3, delay: idx * 0.1 }}
                        className="relative sm:pl-12"
                      >
                        <div className="absolute left-2.5 top-5 w-3 h-3 rounded-full bg-primary border-2 border-background hidden sm:block" />
                        {item.company_url ? (
                          <a
                            href={item.company_url}
                            target="_blank"
                            rel="noopener noreferrer"
                            aria-label={`Visit ${item.organization} website`}
                            className="block rounded-xl focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
                          >
                            {card}
                          </a>
                        ) : (
                          card
                        )}
                      </motion.div>
                    );
                  })}
                </div>
              ) : (
                <p className="rounded-xl border border-dashed border-[#d9cbbd] px-6 py-10 text-center text-sm text-muted">
                  No {activeFilter === "volunteer" ? "volunteering" : activeFilter}{" "}
                  experience has been added yet.
                </p>
              )}
            </div>
          </div>
        </motion.div>
      </div>
    </section>
  );
}
