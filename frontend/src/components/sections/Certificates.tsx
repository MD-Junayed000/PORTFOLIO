"use client";

import { motion } from "framer-motion";
import { Award, ExternalLink } from "lucide-react";
import { absolutizeUrl } from "@/lib/api";
import { usePortfolioData } from "@/components/layout/PortfolioLoadingGate";

export default function Certificates() {
  const { certificates } = usePortfolioData();

  return (
    <section id="certificates" className="py-20">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.5 }}
        >
          <h2 className="text-3xl font-bold text-foreground mb-12 text-center">
            Certificates
          </h2>

          <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
            {certificates.map((cert, idx) => {
              const certificateUrl = cert.file_path
                ? absolutizeUrl(cert.file_path) ?? cert.file_path
                : null;
              const issuerUrl = cert.issuer_url
                ? absolutizeUrl(cert.issuer_url) ?? cert.issuer_url
                : null;

              return (
                <motion.article
                  key={cert.id}
                  initial={{ opacity: 0, y: 16 }}
                  whileInView={{ opacity: 1, y: 0 }}
                  viewport={{ once: true }}
                  transition={{ duration: 0.3, delay: idx * 0.04 }}
                  className="group relative overflow-hidden rounded-xl border border-[#e8ddd0] bg-[#fffaf4] p-5 transition duration-300 hover:-translate-y-0.5 hover:border-[#d97757]/60 hover:shadow-[0_12px_30px_rgba(70,50,35,0.08)] focus-within:border-[#d97757]/70"
                >
                  {certificateUrl && (
                    <a
                      href={certificateUrl}
                      target="_blank"
                      rel="noopener noreferrer"
                      aria-label={`Open ${cert.name} certificate`}
                      className="absolute inset-0 z-10 rounded-xl focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-[#d97757]"
                    >
                      <span className="sr-only">Open certificate</span>
                    </a>
                  )}

                  <div className="pointer-events-none">
                    <div className="mb-5 flex items-center justify-between">
                      <span className="flex h-10 w-10 items-center justify-center rounded-full border border-[#e8ddd0] bg-[#f7f1e8] text-[#b65f43]">
                        <Award size={19} aria-hidden="true" />
                      </span>
                      <span className="text-xs text-[#8a786a]">{cert.date}</span>
                    </div>

                    <h3 className="mb-2 text-base font-semibold leading-snug text-[#39312c]">
                      {cert.name}
                    </h3>
                    <div className="flex min-h-6 items-center gap-1.5 text-sm text-[#6b5c51]">
                      <span>{cert.issuer}</span>
                      {issuerUrl && (
                        <a
                          href={issuerUrl}
                          target="_blank"
                          rel="noopener noreferrer"
                          aria-label={`Visit ${cert.issuer || "issuer"} website`}
                          className="pointer-events-auto relative z-20 rounded-sm text-[#8a786a] transition-colors hover:text-[#b65f43] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#d97757]"
                        >
                          <ExternalLink size={13} aria-hidden="true" />
                        </a>
                      )}
                    </div>
                  </div>

                  {certificateUrl && (
                    <div className="mt-4 max-h-0 overflow-hidden opacity-0 transition-all duration-300 group-hover:max-h-12 group-hover:opacity-100 group-focus-within:max-h-12 group-focus-within:opacity-100 motion-reduce:transition-none max-sm:max-h-12 max-sm:opacity-100">
                      <div className="flex items-center justify-between border-t border-[#e8ddd0] pt-3 text-xs font-medium text-[#9b5039]">
                        <span>View certificate</span>
                        <ExternalLink size={14} aria-hidden="true" />
                      </div>
                    </div>
                  )}
                </motion.article>
              );
            })}
          </div>
        </motion.div>
      </div>
    </section>
  );
}
