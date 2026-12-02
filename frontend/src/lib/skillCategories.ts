export const SKILL_CATEGORIES = [
  "Software Engineering",
  "AI & Machine Learning",
  "Data Engineering & MLOps",
  "Cloud & DevOps",
  "Engineering & Productivity Tools",
] as const;

const LEGACY_CATEGORIES: Record<string, (typeof SKILL_CATEGORIES)[number]> = {
  "Programming Languages": "Software Engineering",
  "Frontend Development": "Software Engineering",
  "Backend & APIs": "Software Engineering",
  "Programming & Web Development": "Software Engineering",
  "AI & Intelligent Systems": "AI & Machine Learning",
  "LLM & Retrieval": "AI & Machine Learning",
  "Databases & Messaging": "Data Engineering & MLOps",
  "Data Science & MLOps": "Data Engineering & MLOps",
  "Design & Engineering Tools": "Engineering & Productivity Tools",
  "Writing & Office Tools": "Engineering & Productivity Tools",
  "AI/ML": "AI & Machine Learning",
  "LLM Systems": "AI & Machine Learning",
  MLOps: "Data Engineering & MLOps",
  Backend: "Software Engineering",
  Frontend: "Software Engineering",
  Deployment: "Cloud & DevOps",
  Languages: "Software Engineering",
};

const DATA_SKILLS = new Set([
  "airflow",
  "bigquery",
  "matplotlib",
  "mlflow",
  "mongodb",
  "numpy",
  "pandas",
  "postgresql",
  "power bi",
  "rabbitmq",
  "redis",
  "reproducible ml training",
  "sql",
  "zenml",
]);

export function normalizeSkillCategory(
  category: string,
  skillName?: string,
): string {
  if (skillName && DATA_SKILLS.has(skillName.trim().toLowerCase())) {
    return "Data Engineering & MLOps";
  }
  return LEGACY_CATEGORIES[category] ?? category;
}
