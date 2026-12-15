'use client';

import { useState } from 'react';
import { Button } from '@/components/ui';
import { postJobAction } from '@/lib/api';
import type { JobSnapshot } from '@/lib/api-types';

export interface SourceJob {
  jobId: string;
  url: string;
  title?: string;
  company?: string;
  alreadyApplied?: boolean;
  snapshot?: JobSnapshot;
}

/**
 * Vaga que veio da aba "Vagas": fica visível em todas as etapas do fluxo com
 * o link da vaga original e "Marcar como candidatada", para a pessoa se
 * candidatar logo depois de gerar o CV sem precisar procurar a vaga de novo.
 */
export function SourceJobBanner({ job }: { job: SourceJob }) {
  const [applied, setApplied] = useState(Boolean(job.alreadyApplied));
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleApplied(): Promise<void> {
    setSaving(true);
    setError(null);
    try {
      await postJobAction(
        job.jobId,
        'applied',
        job.snapshot ?? { title: job.title, company: job.company, url: job.url },
      );
      setApplied(true);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Erro inesperado.');
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="mb-6 rounded-xl border border-zinc-200 bg-white p-4 shadow-sm">
      <div className="flex flex-wrap items-center gap-3">
        <div className="min-w-0 flex-1">
          <p className="text-xs font-medium tracking-wide text-zinc-500 uppercase">
            Vaga da aba Vagas
          </p>
          <p className="truncate text-sm font-semibold text-zinc-900">
            {job.title || 'Vaga'}
            {job.company && <span className="font-normal text-zinc-600"> · {job.company}</span>}
          </p>
        </div>
        <a
          href={job.url}
          target="_blank"
          rel="noopener noreferrer"
          className="inline-flex items-center justify-center gap-2 rounded-lg bg-zinc-900 px-3 py-1.5 text-xs font-medium text-white transition-colors hover:bg-zinc-700 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-zinc-900"
        >
          Abrir vaga original ↗
        </a>
        {applied ? (
          <span className="inline-flex items-center rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-1.5 text-xs font-medium text-emerald-800">
            ✓ Candidatada
          </span>
        ) : (
          <Button variant="secondary" size="sm" loading={saving} onClick={handleApplied}>
            Marcar como candidatada
          </Button>
        )}
      </div>
      {error && <p className="mt-2 text-xs text-rose-700">{error}</p>}
    </div>
  );
}
