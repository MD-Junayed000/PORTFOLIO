import type { Experience } from "@/types";

export function sortExperiencesByDate(experiences: Experience[]): Experience[] {
  return [...experiences].sort((a, b) => {
    const startComparison = (b.start_date ?? "").localeCompare(
      a.start_date ?? "",
    );
    if (startComparison !== 0) return startComparison;

    if (a.end_date === null && b.end_date !== null) return -1;
    if (b.end_date === null && a.end_date !== null) return 1;

    const endComparison = (b.end_date ?? "").localeCompare(a.end_date ?? "");
    return endComparison || b.id - a.id;
  });
}

export function formatExperienceMonth(value: string): string {
  const [year, month] = value.split("-").map(Number);
  return new Intl.DateTimeFormat("en-US", {
    month: "short",
    year: "numeric",
    timeZone: "UTC",
  }).format(new Date(Date.UTC(year, month - 1, 1)));
}

export function formatExperiencePeriod(
  startDate: string,
  endDate: string,
): string {
  const start = formatExperienceMonth(startDate);
  const end = endDate ? formatExperienceMonth(endDate) : "Present";
  return `${start} - ${end}`;
}
