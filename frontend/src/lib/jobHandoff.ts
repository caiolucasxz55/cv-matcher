/**
 * Passa uma vaga da aba "Vagas" para o fluxo de geração de
 * currículo (`/`), sem precisar de rota nova nem backend: guarda no
 * sessionStorage da aba, a página inicial lê e limpa ao montar.
 */
import type { JobSnapshot } from '@/lib/api-types';

const STORAGE_KEY = 'cv-matcher:prefill-job';

export interface PrefillJob {
  description: string;
  company?: string;
  jobTitle?: string;
  /** Id e link da vaga na aba "Vagas": o fluxo mostra o link e deixa marcar
   * como candidatada sem voltar para a lista. */
  jobId?: string;
  url?: string;
  alreadyApplied?: boolean;
  /** Ficha mínima (sem descrição) guardada ao marcar como candidatada. */
  snapshot?: JobSnapshot;
}

export function stashJobForResume(job: PrefillJob): void {
  try {
    sessionStorage.setItem(STORAGE_KEY, JSON.stringify(job));
  } catch {
    // sessionStorage indisponível (ex.: modo privado) — handoff não acontece,
    // a pessoa ainda pode colar a descrição manualmente.
  }
}

export function consumePrefillJob(): PrefillJob | null {
  try {
    const raw = sessionStorage.getItem(STORAGE_KEY);
    if (!raw) return null;
    sessionStorage.removeItem(STORAGE_KEY);
    return JSON.parse(raw) as PrefillJob;
  } catch {
    return null;
  }
}
