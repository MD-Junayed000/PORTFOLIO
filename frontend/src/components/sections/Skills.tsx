"use client";

import { useEffect, useMemo, useRef, useState, type CSSProperties } from "react";
import { Code2 } from "lucide-react";
import { motion, useReducedMotion } from "framer-motion";
import Image from "next/image";
import { usePortfolioData } from "@/components/layout/PortfolioLoadingGate";
import {
  normalizeSkillCategory,
  SKILL_CATEGORIES,
} from "@/lib/skillCategories";
import type { Skill } from "@/types";

const DEVICON_MAP: Record<string, string> = {
  python: "python",
  docker: "docker",
  fastapi: "fastapi",
  "node.js": "nodejs",
  nodejs: "nodejs",
  postgresql: "postgresql",
  react: "react",
  aws: "amazonwebservices",
  "amazon web services (aws)": "amazonwebservices",
  "c++": "cplusplus",
  javascript: "javascript",
  typescript: "typescript",
  pytorch: "pytorch",
  tensorflow: "tensorflow",
  java: "java",
  git: "git",
  linux: "linux",
  mongodb: "mongodb",
  redis: "redis",
  nextjs: "nextjs",
  "next.js": "nextjs",
  tailwind: "tailwindcss",
  tailwindcss: "tailwindcss",
  html: "html5",
  html5: "html5",
  css: "css3",
  css3: "css3",
  mysql: "mysql",
  flask: "flask",
  django: "django",
  vue: "vuejs",
  angular: "angularjs",
  kubernetes: "kubernetes",
  nginx: "nginx",
  go: "go",
  rust: "rust",
  php: "php",
  laravel: "laravel",
  swift: "swift",
  kotlin: "kotlin",
  figma: "figma",
  firebase: "firebase",
  graphql: "graphql",
  rabbitmq: "rabbitmq",
  pulumi: "pulumi",
  numpy: "numpy",
  pandas: "pandas",
  matplotlib: "matplotlib",
  opencv: "opencv",
  keras: "keras",
  "vs code": "vscode",
  vscode: "vscode",
  "adobe photoshop": "photoshop",
  bigquery: "googlecloud",
  "power bi": "microsoft",
  "microsoft word": "microsoft",
  "microsoft powerpoint": "microsoft",
  "cisco packet tracer": "cisco",
};

function getDeviconUrl(skillName: string): string | null {
  const icon = DEVICON_MAP[skillName.toLowerCase().trim()];
  return icon
    ? `https://cdn.jsdelivr.net/gh/devicons/devicon/icons/${icon}/${icon}-original.svg`
    : null;
}

export default function Skills() {
  const { skills } = usePortfolioData();
  const shouldReduceMotion = useReducedMotion();
  const groupedSkills = useMemo(() => {
    const groups = new Map<string, Skill[]>();
    const seenSkills = new Set<string>();

    for (const skill of skills) {
      const category = normalizeSkillCategory(skill.category, skill.name);
      const skillKey = `${category}:${skill.name.trim().toLowerCase()}`;
      if (seenSkills.has(skillKey)) continue;
      seenSkills.add(skillKey);

      const group = groups.get(category) ?? [];
      group.push(skill);
      groups.set(category, group);
    }

    return [...groups.entries()]
      .sort(([categoryA], [categoryB]) => {
        const indexA = SKILL_CATEGORIES.indexOf(
          categoryA as (typeof SKILL_CATEGORIES)[number],
        );
        const indexB = SKILL_CATEGORIES.indexOf(
          categoryB as (typeof SKILL_CATEGORIES)[number],
        );
        if (indexA === -1 && indexB === -1) {
          return categoryA.localeCompare(categoryB);
        }
        if (indexA === -1) return 1;
        if (indexB === -1) return -1;
        return indexA - indexB;
      })
      .map(([category, items]) => [
        category,
        items.sort((a, b) => a.name.localeCompare(b.name)),
      ] as const);
  }, [skills]);

  if (groupedSkills.length === 0) return null;

  return (
    <section id="skills" className="overflow-hidden py-20">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <motion.div
          initial={shouldReduceMotion ? false : { opacity: 0, y: 20 }}
          whileInView={shouldReduceMotion ? undefined : { opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.5 }}
        >
          <h2 className="mb-2 text-center text-3xl font-bold text-foreground">
            Skills
          </h2>
          <p className="mx-auto mb-12 max-w-md text-center text-sm text-muted">
            Tools and methods used across my work.
          </p>

          <div className="border-y border-[#e8ddd0]">
            {groupedSkills.map(([category, items], index) => (
              <motion.div
                key={category}
                className="grid grid-cols-[8.25rem_minmax(0,1fr)] items-center gap-3 border-b border-[#e8ddd0] py-4 last:border-b-0 sm:grid-cols-[13rem_minmax(0,1fr)] sm:gap-6"
                initial={shouldReduceMotion ? false : { opacity: 0, y: 12 }}
                whileInView={
                  shouldReduceMotion ? undefined : { opacity: 1, y: 0 }
                }
                viewport={{ once: true, amount: 0.2 }}
                transition={{ duration: 0.35, delay: Math.min(index * 0.03, 0.2) }}
              >
                <h3 className="flex min-h-16 items-center border-l-2 border-[#d97757] bg-[#f7f1e8] px-3 py-3 text-sm font-medium leading-snug text-[#39312c] sm:px-5 sm:text-base">
                  {category}
                </h3>
                <MarqueeRow skills={items} category={category} />
              </motion.div>
            ))}
          </div>
        </motion.div>
      </div>
      <style jsx global>{`
        @keyframes skills-marquee-left {
          to {
            transform: translateX(var(--skill-shift));
          }
        }

        @media (prefers-reduced-motion: reduce) {
          .skills-marquee {
            overflow-x: auto !important;
          }
          .skills-marquee-track {
            animation: none !important;
            transform: none !important;
          }
          .skills-marquee-copy:not(:first-child) {
            display: none;
          }
        }
      `}</style>
    </section>
  );
}

function MarqueeRow({
  skills,
  category,
}: {
  skills: Skill[];
  category: string;
}) {
  const viewportRef = useRef<HTMLDivElement>(null);
  const sequenceRef = useRef<HTMLDivElement>(null);
  const [copyCount, setCopyCount] = useState(2);
  const [sequenceWidth, setSequenceWidth] = useState(0);

  useEffect(() => {
    const viewport = viewportRef.current;
    const sequence = sequenceRef.current;
    if (!viewport || !sequence) return;

    const updateMeasurements = () => {
      const measuredSequenceWidth = sequence.scrollWidth;
      const viewportWidth = viewport.clientWidth;
      if (!measuredSequenceWidth || !viewportWidth) return;

      setSequenceWidth(measuredSequenceWidth);
      setCopyCount(
        Math.max(2, Math.ceil(viewportWidth / measuredSequenceWidth) + 1),
      );
    };

    const observer = new ResizeObserver(updateMeasurements);
    observer.observe(viewport);
    observer.observe(sequence);
    updateMeasurements();

    return () => observer.disconnect();
  }, [skills]);

  const duration = Math.max(18, sequenceWidth / 42);
  const trackStyle: CSSProperties & { "--skill-shift": string } = {
    "--skill-shift": `${-sequenceWidth}px`,
    animationDuration: `${duration}s`,
  };

  return (
    <div
      ref={viewportRef}
      role="list"
      aria-label={`${category} skills`}
      tabIndex={0}
      className="skills-marquee group min-w-0 overflow-hidden rounded-sm outline-none focus-visible:ring-2 focus-visible:ring-[#d97757] focus-visible:ring-offset-2"
    >
      <div
        className="skills-marquee-track flex w-max"
        style={trackStyle}
      >
        {Array.from({ length: copyCount }, (_, copyIndex) => (
          <div
            key={copyIndex}
            ref={copyIndex === 0 ? sequenceRef : undefined}
            aria-hidden={copyIndex > 0}
            className="skills-marquee-copy flex w-max shrink-0 gap-3 pr-3"
          >
            {skills.map((skill) => (
              <SkillPill
                key={`${copyIndex}-${skill.id}`}
                skill={skill}
              />
            ))}
          </div>
        ))}
      </div>
      <style jsx>{`
        .skills-marquee:hover .skills-marquee-track,
        .skills-marquee:focus-visible .skills-marquee-track {
          animation-play-state: paused;
        }

        .skills-marquee-track {
          animation-name: skills-marquee-left;
          animation-timing-function: linear;
          animation-iteration-count: infinite;
          will-change: transform;
        }
      `}</style>
    </div>
  );
}

function SkillPill({ skill }: { skill: Skill }) {
  const iconUrl = getDeviconUrl(skill.name);
  const [iconFailed, setIconFailed] = useState(false);

  return (
    <span
      role="listitem"
      className="inline-flex min-h-11 items-center gap-2 whitespace-nowrap rounded-full border border-[#e8ddd0] bg-[#fffaf4] px-4 py-2 text-sm text-[#39312c] transition-colors hover:border-[#d97757]/70"
    >
      {iconUrl && !iconFailed ? (
        <Image
          src={iconUrl}
          alt=""
          aria-hidden="true"
          width={18}
          height={18}
          unoptimized
          onError={() => setIconFailed(true)}
          className="h-[18px] w-[18px] object-contain"
        />
      ) : (
        <Code2
          size={17}
          aria-hidden="true"
          className="shrink-0 text-primary"
        />
      )}
      {skill.name}
    </span>
  );
}
