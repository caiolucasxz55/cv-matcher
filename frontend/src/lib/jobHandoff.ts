/**
 * Passa uma vaga da aba "Vagas internacionais" para o fluxo de geração de
 * currículo (`/`), sem precisar de rota nova nem backend: guarda no
 * sessionStorage da aba, a página inicial lê e limpa ao montar.
 */
const STORAGE_KEY = 'cv-matcher:prefill-job';

export interface PrefillJob {
  description: string;
  company?: string;
  jobTitle?: string;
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
