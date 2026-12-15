import type {
  AnalyzeResponse,
  AppliedJob,
  CreateVersionPayload,
  CreateVersionResponse,
  GupyResponse,
  JobActionResponse,
  JobActionType,
  JobAnalysis,
  JobPayload,
  JobPreset,
  JobsFeedResponse,
  JobSnapshot,
  Resume,
  RevalidateResponse,
  SkillsOverview,
} from './api-types';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000';

/** Erro de API com a mensagem já extraída do corpo da resposta. */
export class ApiError extends Error {
  constructor(
    message: string,
    readonly status: number,
  ) {
    super(message);
    this.name = 'ApiError';
  }
}

async function extractErrorMessage(response: Response, fallback: string): Promise<string> {
  try {
    const payload: unknown = await response.json();
    if (typeof payload === 'object' && payload !== null && 'detail' in payload) {
      const detail = (payload as { detail: unknown }).detail;
      if (typeof detail === 'string') return detail;
      if (Array.isArray(detail) && detail.length > 0) {
        const first = detail[0] as { msg?: unknown };
        if (typeof first?.msg === 'string') return first.msg;
      }
      if (typeof detail === 'object' && detail !== null && 'error' in detail) {
        return String((detail as { error: unknown }).error);
      }
    }
  } catch {
    // corpo não-JSON: usa o fallback
  }
  return fallback;
}

async function postJson<T>(path: string, body: unknown, fallback: string): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  if (!response.ok) {
    throw new ApiError(await extractErrorMessage(response, fallback), response.status);
  }
  return (await response.json()) as T;
}

async function getJson<T>(path: string, fallback: string): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`);
  if (!response.ok) {
    throw new ApiError(await extractErrorMessage(response, fallback), response.status);
  }
  return (await response.json()) as T;
}

/** Etapa 1 — avalia o currículo base (+ confirmações de gap) contra a vaga. Não adapta nada. */
export function analyzeJob(payload: JobPayload): Promise<AnalyzeResponse> {
  return postJson<AnalyzeResponse>('/api/analyze', payload, 'Falha ao analisar a vaga.');
}

/** Etapa 2 — cria as TRÊS variantes: balanced, ats_focus, experience_focus (regra 9). */
export function createVersion(payload: CreateVersionPayload): Promise<CreateVersionResponse> {
  return postJson<CreateVersionResponse>(
    '/api/versions',
    payload,
    'Falha ao criar a versão adaptada.',
  );
}

/**
 * "Currículo versão Gupy": gera o parágrafo de atividades e a lista de
 * palavras-chave prontos para colar nos campos separados que a Gupy exige
 * em vez de aceitar PDF direto. Mesma validação de `analyzeJob`.
 */
export function buildGupyFormat(payload: JobPayload): Promise<GupyResponse> {
  return postJson<GupyResponse>(
    '/api/gupy',
    payload,
    'Falha ao gerar o currículo no formato Gupy.',
  );
}

/**
 * "CV Matcher Novo" (experimental): mesmas TRÊS variantes de `createVersion`,
 * mas com a seção de habilidades curada pela categoria dominante da vaga em
 * vez de só reordenada — para comparar lado a lado qual versão traz mais
 * retorno em vagas reais.
 */
export function createFocusedVersion(
  payload: CreateVersionPayload,
): Promise<CreateVersionResponse> {
  return postJson<CreateVersionResponse>(
    '/api/focused/versions',
    payload,
    'Falha ao criar a versão adaptada.',
  );
}

export async function generatePdf(params: {
  resume: Resume;
  company?: string;
  jobTitle?: string;
}): Promise<Blob> {
  const response = await fetch(`${API_BASE_URL}/api/pdf`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      resume: params.resume,
      company: params.company,
      job_title: params.jobTitle,
    }),
  });

  if (!response.ok) {
    throw new ApiError(
      await extractErrorMessage(response, 'Falha ao gerar o PDF.'),
      response.status,
    );
  }
  return response.blob();
}

/** Habilidades técnicas do currículo base (originais + adicionadas pelo usuário). */
export function getSkills(): Promise<SkillsOverview> {
  return getJson<SkillsOverview>('/api/base-resume/skills', 'Falha ao carregar habilidades.');
}

export function addSkill(categoryId: string, term: string): Promise<SkillsOverview> {
  return postJson<SkillsOverview>(
    '/api/base-resume/skills',
    { category_id: categoryId, term },
    'Falha ao adicionar habilidade.',
  );
}

export function removeSkill(categoryId: string, term: string): Promise<SkillsOverview> {
  return postJson<SkillsOverview>(
    '/api/base-resume/skills/remove',
    { category_id: categoryId, term },
    'Falha ao remover habilidade.',
  );
}

/**
 * Botão "Reanalisar" (regra 12): recalcula match, validação E recomendação
 * juntos a partir do currículo editado na tela de revisão — nunca só a
 * validação isolada. Reaproveita `analysis` já obtida em `analyzeJob`/
 * `createVersion`, mas NÃO reaproveita o `match` antigo (ele é recalculado
 * do zero contra o índice de evidências atual).
 */
export function revalidateResume(params: {
  resume: Resume;
  analysis: JobAnalysis;
  confirmations?: JobPayload['confirmations'];
}): Promise<RevalidateResponse> {
  return postJson<RevalidateResponse>(
    '/api/revalidate',
    params,
    'Falha ao reanalisar o currículo.',
  );
}

/** Buscas pré-definidas da aba "Vagas" (vêm de `config/presets.json`). */
export function getJobPresets(): Promise<JobPreset[]> {
  return getJson<JobPreset[]>('/api/jobs-feed/presets', 'Falha ao carregar as buscas.');
}

/**
 * Busca vagas no Brasil (Greenhouse + InHire) com uma busca pré-definida.
 * `refresh` ignora o cache de 6h do backend.
 */
export function searchJobs(
  preset: string,
  { includeUnleveled = false, refresh = false } = {},
): Promise<JobsFeedResponse> {
  const params = new URLSearchParams({
    preset,
    include_unleveled: String(includeUnleveled),
    refresh: String(refresh),
  });
  return getJson<JobsFeedResponse>(`/api/jobs-feed?${params}`, 'Falha ao buscar vagas.');
}

/**
 * Busca "invisível": todas as vagas de tecnologia (júnior ou sem nível) que
 * passam no filtro de local, ordenadas pelo match com o currículo base.
 */
export function getBestMatches({ refresh = false } = {}): Promise<JobsFeedResponse> {
  return getJson<JobsFeedResponse>(
    `/api/jobs-feed/best?refresh=${refresh}`,
    'Falha ao buscar os melhores matches.',
  );
}

export function getAppliedJobs(): Promise<AppliedJob[]> {
  return getJson<AppliedJob[]>('/api/jobs-feed/applied', 'Falha ao carregar as candidaturas.');
}

/** `job` é a ficha mínima da vaga (sem descrição) para a aba Candidatadas. */
export function postJobAction(
  jobId: string,
  action: JobActionType,
  job?: JobSnapshot,
): Promise<JobActionResponse> {
  return postJson<JobActionResponse>(
    `/api/jobs-feed/${encodeURIComponent(jobId)}/action`,
    { action, job },
    'Falha ao registrar a ação.',
  );
}

export function downloadBlob(blob: Blob, filename: string): void {
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement('a');
  anchor.href = url;
  anchor.download = filename;
  document.body.appendChild(anchor);
  anchor.click();
  anchor.remove();
  URL.revokeObjectURL(url);
}
