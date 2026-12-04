"use client";

import { useEffect, useState, useRef } from "react";
import { Plus, Pencil, Trash2, Loader2, X, Upload } from "lucide-react";
import api, { absolutizeUrl } from "@/lib/api";
import { formatExperiencePeriod, sortExperiencesByDate } from "@/lib/experience";
import toast from "react-hot-toast";
import type { Experience, ExperienceType } from "@/types";

interface ExperienceForm {
  title: string;
  organization: string;
  experience_type: ExperienceType;
  start_date: string;
  end_date: string;
  company_url: string;
  description: string;
  logo_url: string;
}

const emptyForm: ExperienceForm = {
  title: "",
  organization: "",
  experience_type: "professional",
  start_date: "",
  end_date: "",
  company_url: "",
  description: "",
  logo_url: "",
};

export default function AdminExperiences() {
  const [experiences, setExperiences] = useState<Experience[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [form, setForm] = useState<ExperienceForm>(emptyForm);
  const [saving, setSaving] = useState(false);
  const [uploading, setUploading] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleLogoUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploading(true);
    try {
      const formData = new FormData();
      formData.append("file", file);
      // Editing an existing experience → persist to that row only. Creating
      // a new one → just upload to Cloudinary (the URL is sent in the POST
      // /experiences payload below).
      const params = editingId
        ? `?target=experience&target_id=${editingId}`
        : "?target=none";
      const res = await api.post(`/api/admin/upload-photo${params}`, formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setForm({ ...form, logo_url: res.data.photo_url });
      toast.success("Logo uploaded");
    } catch {
      toast.error("Upload failed");
    } finally {
      setUploading(false);
      if (fileInputRef.current) fileInputRef.current.value = "";
    }
  };

  const fetchExperiences = () => {
    api
      .get("/api/experiences")
      .then((res) => setExperiences(sortExperiencesByDate(res.data)))
      .catch(() => setExperiences([]))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchExperiences();
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (
      form.end_date &&
      form.start_date &&
      form.end_date < form.start_date
    ) {
      toast.error("End month must be on or after start month");
      return;
    }

    setSaving(true);
    try {
      const payload = {
        title: form.title,
        organization: form.organization,
        experience_type: form.experience_type,
        start_date: form.start_date,
        end_date: form.end_date || null,
        company_url: form.company_url || null,
        period: formatExperiencePeriod(form.start_date, form.end_date),
        description: form.description || null,
        logo_url: form.logo_url || null,
      };
      let savedExperience: Experience;
      if (editingId) {
        const response = await api.put<Experience>(
          `/api/admin/experiences/${editingId}`,
          payload,
        );
        savedExperience = response.data;
      } else {
        const response = await api.post<Experience>(
          "/api/admin/experiences",
          payload,
        );
        savedExperience = response.data;
      }
      if (savedExperience.experience_type !== form.experience_type) {
        throw new Error(
          "The backend did not confirm the selected type. Deploy the latest backend, then try again.",
        );
      }
      toast.success(editingId ? "Experience updated" : "Experience created");
      setShowForm(false);
      setEditingId(null);
      setForm(emptyForm);
      fetchExperiences();
    } catch (error) {
      toast.error(
        error instanceof Error ? error.message : "Operation failed",
      );
    } finally {
      setSaving(false);
    }
  };

  const handleEdit = (exp: Experience) => {
    setForm({
      title: exp.title,
      organization: exp.organization,
      experience_type: exp.experience_type ?? "professional",
      start_date: exp.start_date || "",
      end_date: exp.end_date || "",
      company_url: exp.company_url || "",
      description: exp.description || "",
      logo_url: exp.logo_url || "",
    });
    setEditingId(exp.id);
    setShowForm(true);
  };

  const handleDelete = async (id: number) => {
    if (!confirm("Delete this experience?")) return;
    try {
      await api.delete(`/api/admin/experiences/${id}`);
      toast.success("Experience deleted");
      fetchExperiences();
    } catch {
      toast.error("Delete failed");
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20">
        <Loader2 size={24} className="animate-spin text-muted" />
      </div>
    );
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-foreground">Experiences</h1>
        <button
          onClick={() => {
            setForm(emptyForm);
            setEditingId(null);
            setShowForm(true);
          }}
          className="inline-flex items-center gap-2 px-3 py-2 bg-primary hover:bg-primary-hover text-white rounded-lg text-sm font-medium transition-colors"
        >
          <Plus size={16} />
          Add Experience
        </button>
      </div>

      {/* Form */}
      {showForm && (
        <div className="mb-6 bg-surface border border-border rounded-lg p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-foreground">
              {editingId ? "Edit Experience" : "New Experience"}
            </h2>
            <button
              onClick={() => setShowForm(false)}
              className="text-muted hover:text-foreground"
            >
              <X size={18} />
            </button>
          </div>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="grid sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm text-muted mb-1">Title</label>
                <input
                  type="text"
                  value={form.title}
                  onChange={(e) => setForm({ ...form, title: e.target.value })}
                  className="w-full bg-background border border-border rounded-lg px-3 py-2 text-sm text-foreground focus:outline-none focus:border-primary"
                  required
                />
              </div>
              <div>
                <label className="block text-sm text-muted mb-1">
                  Organization
                </label>
                <input
                  type="text"
                  value={form.organization}
                  onChange={(e) =>
                    setForm({ ...form, organization: e.target.value })
                  }
                  className="w-full bg-background border border-border rounded-lg px-3 py-2 text-sm text-foreground focus:outline-none focus:border-primary"
                  required
                />
              </div>
              <div>
                <label className="block text-sm text-muted mb-1">
                  Experience Type
                </label>
                <select
                  value={form.experience_type}
                  onChange={(e) =>
                    setForm({
                      ...form,
                      experience_type: e.target.value as ExperienceType,
                    })
                  }
                  className="w-full bg-background border border-border rounded-lg px-3 py-2 text-sm text-foreground focus:outline-none focus:border-primary"
                >
                  <option value="professional">Professional</option>
                  <option value="academic">Academic</option>
                  <option value="volunteer">Volunteering</option>
                </select>
              </div>
              <div>
                <label className="block text-sm text-muted mb-1">
                  Start Month
                </label>
                <input
                  type="month"
                  value={form.start_date}
                  onChange={(e) =>
                    setForm({ ...form, start_date: e.target.value })
                  }
                  className="w-full bg-background border border-border rounded-lg px-3 py-2 text-sm text-foreground focus:outline-none focus:border-primary"
                  required
                />
              </div>
              <div>
                <label className="block text-sm text-muted mb-1">
                  End Month
                </label>
                <input
                  type="month"
                  value={form.end_date}
                  min={form.start_date || undefined}
                  onChange={(e) =>
                    setForm({ ...form, end_date: e.target.value })
                  }
                  className="w-full bg-background border border-border rounded-lg px-3 py-2 text-sm text-foreground focus:outline-none focus:border-primary"
                />
                <p className="mt-1 text-xs text-muted">
                  Leave blank for an ongoing experience.
                </p>
              </div>
            </div>
            <div>
              <label className="block text-sm text-muted mb-1">
                Organization Website
              </label>
              <input
                type="url"
                value={form.company_url}
                onChange={(e) =>
                  setForm({ ...form, company_url: e.target.value })
                }
                className="w-full bg-background border border-border rounded-lg px-3 py-2 text-sm text-foreground focus:outline-none focus:border-primary"
                placeholder="https://company.example"
              />
            </div>
            <div>
              <label className="block text-sm text-muted mb-1">
                Description
              </label>
              <textarea
                value={form.description}
                onChange={(e) =>
                  setForm({ ...form, description: e.target.value })
                }
                rows={3}
                className="w-full bg-background border border-border rounded-lg px-3 py-2 text-sm text-foreground focus:outline-none focus:border-primary resize-none"
              />
            </div>
            <div>
              <label className="block text-sm text-muted mb-1">
                Organization Logo
              </label>
              <div className="flex items-center gap-2">
                <input
                  type="text"
                  value={form.logo_url}
                  onChange={(e) =>
                    setForm({ ...form, logo_url: e.target.value })
                  }
                  className="flex-1 bg-background border border-border rounded-lg px-3 py-2 text-sm text-foreground focus:outline-none focus:border-primary"
                  placeholder="Upload or paste URL..."
                />
                <input
                  ref={fileInputRef}
                  type="file"
                  accept="image/*"
                  onChange={handleLogoUpload}
                  className="hidden"
                />
                <button
                  type="button"
                  onClick={() => fileInputRef.current?.click()}
                  disabled={uploading}
                  className="inline-flex items-center gap-1 px-3 py-2 bg-background border border-border rounded-lg text-sm text-muted hover:text-foreground hover:border-primary/50 transition-colors disabled:opacity-50"
                >
                  {uploading ? (
                    <Loader2 size={14} className="animate-spin" />
                  ) : (
                    <Upload size={14} />
                  )}
                  Upload
                </button>
              </div>
            </div>
            <button
              type="submit"
              disabled={saving}
              className="inline-flex items-center gap-2 px-4 py-2 bg-primary hover:bg-primary-hover text-white rounded-lg text-sm font-medium transition-colors disabled:opacity-50"
            >
              {saving && <Loader2 size={14} className="animate-spin" />}
              {editingId ? "Update" : "Create"}
            </button>
          </form>
        </div>
      )}

      {/* Experience list */}
      <div className="space-y-3">
        {experiences.length === 0 && (
          <p className="text-sm text-muted text-center py-8">
            No experiences added yet.
          </p>
        )}
        {experiences.map((exp) => (
          <div
            key={exp.id}
            className="bg-surface border border-border rounded-lg p-4 flex items-center justify-between"
          >
            <div className="flex items-center gap-3">
              {exp.logo_url && (() => {
                const logoSrc = absolutizeUrl(exp.logo_url);
                return logoSrc ? (
                  <img
                    src={logoSrc}
                    alt={exp.organization}
                    className="w-8 h-8 rounded object-cover"
                  />
                ) : null;
              })()}
              <div>
                <h3 className="text-sm font-semibold text-foreground">
                  {exp.title}
                </h3>
                <p className="text-xs text-muted mt-1">
                  {exp.organization} &middot; {exp.period}
                </p>
              </div>
            </div>
            <span className="rounded-full border border-border px-2.5 py-1 text-xs text-muted">
              {exp.experience_type === "volunteer"
                ? "Volunteering"
                : exp.experience_type === "academic"
                  ? "Academic"
                  : "Professional"}
            </span>
            <div className="flex items-center gap-2">
              <button
                onClick={() => handleEdit(exp)}
                className="p-2 text-muted hover:text-foreground transition-colors"
                aria-label="Edit"
              >
                <Pencil size={14} />
              </button>
              <button
                onClick={() => handleDelete(exp.id)}
                className="p-2 text-muted hover:text-red-400 transition-colors"
                aria-label="Delete"
              >
                <Trash2 size={14} />
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
