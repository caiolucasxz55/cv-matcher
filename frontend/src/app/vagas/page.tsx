'use client';

import { useEffect, useMemo, useState } from 'react';
import { useRouter } from 'next/navigation';
import { Button, Card, Spinner, Tag, type Tone } from '@/components/ui';
import {
  getAppliedJobs,
  getBestMatches,
  getJobPresets,
  postJobAction,
  searchJobs,
} from '@/lib/api';
import { stashJobForResume } from '@/lib/jobHandoff';
import type {
  AppliedJob,
  JobActionType,
  JobListing,
  JobModality,
  JobPreset,
  JobSource,
  JobSnapshot,
  JobsSearchSummary,
} from '@/lib/api-types';

/**
 * Aba "Vagas": busca pré-definida (ex.: "Dev Júnior") sobre as
 * empresas da config nas duas fontes (Greenhouse + InHire), numa lista
 * única, mais recentes primeiro; "Melhores matches" (todas as vagas de
 * tecnologia, ordenadas pelo score) e "Candidatadas". "Gerar CV" leva a
 * vaga para o fluxo normal (`/`).
 */

const SOURCE_LABEL: Record<JobSource, string> = {
  greenhouse: 'Greenhouse',
  inhire: 'InHire',
};

const MODALITY_LABEL: Record<JobModality, string> = {
  remoto: 'Remoto',
  híbrido: 'Híbrido',
  presencial: 'Presencial',
  desconhecido: 'Modalidade não informada',
};

const MODALITY_TONE: Record<JobModality, Tone> = {
  remoto: 'strong',
  híbrido: 'medium',
  presencial: 'neutral',
  desconhecido: 'neutral',
};

type View = 'buscar' | 'melhores' | 'candidatadas';

const VIEWS: { id: View; label: string }[] = [
  { id: 'buscar', label: 'Buscar' },
  { id: 'melhores', label: 'Melhores matches' },
  { id: 'candidatadas', label: 'Candidatadas' },
];

const MIN_SCORE_OPTIONS = [60, 70, 80, 90];

function snapshotOf(listing: JobListing): JobSnapshot {
  const { job } = listing;
  return {
    title: job.title,
    company: job.company,
    location_raw: job.location_raw,
    url: job.url,
    source: job.source,
    modality: job.modality,
  };
}

export default function VagasPage() {
  const router = useRouter();
  const [view, setView] = useState<View>('buscar');
  const [presets, setPresets] = useState<JobPreset[]>([]);
  const [presetId, setPresetId] = useState<string | null>(null);
  const [includeUnleveled, setIncludeUnleveled] = useState(false);

  const [listings, setListings] = useState<JobListing[] | null>(null);
  const [summary, setSummary] = useState<JobsSearchSummary | null>(null);
  const [searching, setSearching] = useState<'search' | 'refresh' | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [actingOn, setActingOn] = useState<string | null>(null);

  // Aba "Melhores matches": busca invisível, ordenada pelo score.
  const [best, setBest] = useState<JobListing[] | null>(null);
  const [bestSummary, setBestSummary] = useState<JobsSearchSummary | null>(null);
  const [loadingBest, setLoadingBest] = useState<'load' | 'refresh' | null>(null);
  const [minScore, setMinScore] = useState<number>(60);
  const [remoteOnly, setRemoteOnly] = useState(false);

  useEffect(() => {
    getJobPresets()
      .then((loaded) => {
        setPresets(loaded);
        setPresetId((current) => current ?? loaded[0]?.id ?? null);
      })
      .catch((caught) => setError(caught instanceof Error ? caught.message : 'Erro inesperado.'));
  }, []);

  async function runSearch(refresh: boolean): Promise<void> {
    if (!presetId) return;
    setSearching(refresh ? 'refresh' : 'search');
    setError(null);
    try {
      const response = await searchJobs(presetId, { includeUnleveled, refresh });
      setListings(response.listings);
      setSummary(response.summary);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Erro inesperado.');
    } finally {
      setSearching(null);
    }
  }

  async function loadBest(refresh: boolean): Promise<void> {
    setLoadingBest(refresh ? 'refresh' : 'load');
    setError(null);
    try {
      const response = await getBestMatches({ refresh });
      setBest(response.listings);
      setBestSummary(response.summary);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Erro inesperado.');
    } finally {
      setLoadingBest(null);
    }
  }

  function openView(next: View): void {
    setView(next);
    setError(null);
    // Carrega sozinha na primeira vez: é o ponto de ser "invisível".
    if (next === 'melhores' && best === null && loadingBest === null) void loadBest(false);
  }

  const visible = useMemo(
    () => (listings ?? []).filter((item) => item.action !== 'discarded'),
    [listings],
  );
  const visibleBest = useMemo(
    () =>
      (best ?? []).filter(
        (item) =>
          item.action !== 'discarded' &&
          item.score >= minScore &&
          (!remoteOnly || item.job.modality === 'remoto'),
      ),
    [best, minScore, remoteOnly],
  );

  async function handleAction(listing: JobListing, action: JobActionType): Promise<void> {
    const jobId = listing.job.id;
    setActingOn(jobId);
    setError(null);
    try {
      await postJobAction(jobId, action, snapshotOf(listing));
      const update = (current: JobListing[] | null) =>
        current?.map((item) => (item.job.id === jobId ? { ...item, action } : item)) ?? null;
      setListings(update);
      setBest(update);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Erro inesperado.');
    } finally {
      setActingOn(null);
    }
  }

  function handleGenerateCv(listing: JobListing): void {
    stashJobForResume({
      description: listing.job.description,
      company: listing.job.company,
      jobTitle: listing.job.title,
      jobId: listing.job.id,
      url: listing.job.url,
      alreadyApplied: listing.action === 'applied',
      snapshot: snapshotOf(listing),
    });
    router.push('/');
  }

  function renderCards(items: JobListing[]) {
    return items.map((listing) => (
      <JobCard
        key={listing.job.id}
        listing={listing}
        busy={actingOn === listing.job.id}
        onAction={(action) => handleAction(listing, action)}
        onGenerateCv={() => handleGenerateCv(listing)}
      />
    ));
  }

  return (
    <main className="mx-auto max-w-4xl px-5 py-12">
      <header className="mb-6">
        <h1 className="text-2xl font-semibold tracking-tight text-zinc-900">Vagas</h1>
        <p className="mt-1 text-sm text-zinc-600">
          Vagas presenciais/híbridas em São Paulo ou remotas aceitando o Brasil, coletadas da
          Greenhouse e do InHire. Use &quot;Gerar CV&quot; para levar a vaga ao fluxo normal do CV
          Matcher.
        </p>
      </header>

      <nav className="mb-6 flex gap-1 border-b border-zinc-200" aria-label="Seções de vagas">
        {VIEWS.map((item) => {
          const active = item.id === view;
          return (
            <button
              key={item.id}
              type="button"
              onClick={() => openView(item.id)}
              aria-current={active ? 'page' : undefined}
              className={`-mb-px border-b-2 px-3 py-2 text-sm transition-colors ${
                active
                  ? 'border-zinc-900 font-medium text-zinc-900'
                  : 'border-transparent text-zinc-500 hover:text-zinc-800'
              }`}
            >
              {item.label}
            </button>
          );
        })}
      </nav>

      {error && (
        <p className="mb-4 rounded-lg border border-rose-200 bg-rose-50 p-3 text-sm text-rose-800">
          {error}
        </p>
      )}

      {view === 'buscar' && (
        <>
          <Card>
            <div className="space-y-4">
              <div>
                <p className="mb-2 text-xs font-medium text-zinc-700">Busca</p>
                <div className="flex flex-wrap gap-2">
                  {presets.map((preset) => {
                    const active = preset.id === presetId;
                    return (
                      <button
                        key={preset.id}
                        type="button"
                        onClick={() => setPresetId(preset.id)}
                        aria-pressed={active}
                        className={`rounded-full border px-3 py-1 text-xs transition-colors ${
                          active
                            ? 'border-zinc-900 bg-zinc-900 text-white'
                            : 'border-zinc-300 bg-white text-zinc-700 hover:border-zinc-500'
                        }`}
                      >
                        {preset.label}
                      </button>
                    );
                  })}
                  {presets.length === 0 && !error && (
                    <span className="flex items-center gap-2 text-xs text-zinc-500">
                      <Spinner className="h-3.5 w-3.5" /> Carregando buscas…
                    </span>
                  )}
                </div>
              </div>

              <div className="flex flex-wrap items-center gap-x-6 gap-y-3">
                <label className="flex items-center gap-1.5 text-xs text-zinc-600">
                  <input
                    type="checkbox"
                    checked={includeUnleveled}
                    onChange={(event) => setIncludeUnleveled(event.target.checked)}
                  />
                  Incluir vagas sem nível no título
                </label>
                <div className="ml-auto flex items-center gap-2">
                  <Button
                    size="sm"
                    loading={searching === 'search'}
                    disabled={!presetId || searching !== null}
                    onClick={() => runSearch(false)}
                  >
                    Buscar
                  </Button>
                  <Button
                    variant="secondary"
                    size="sm"
                    loading={searching === 'refresh'}
                    disabled={!presetId || searching !== null}
                    onClick={() => runSearch(true)}
                  >
                    Atualizar
                  </Button>
                </div>
              </div>
            </div>
          </Card>

          {searching && (
            <p className="mt-6 flex items-center gap-2 text-sm text-zinc-500">
              <Spinner className="h-4 w-4" />
              {searching === 'refresh'
                ? 'Coletando de novo em todas as empresas…'
                : 'Buscando vagas (a primeira busca coleta todas as empresas e leva alguns segundos)…'}
            </p>
          )}

          {!searching && summary && (
            <div className="mt-6 space-y-3">
              <SummaryBar summary={summary} />
              {visible.length === 0 && (
                <p className="rounded-lg border border-zinc-200 bg-white p-4 text-sm text-zinc-500">
                  Nenhuma vaga encontrada com esta busca.
                  {!includeUnleveled && ' Tente marcar "Incluir vagas sem nível no título".'}
                </p>
              )}
              {renderCards(visible)}
            </div>
          )}
        </>
      )}

      {view === 'melhores' && (
        <>
          <Card>
            <div className="flex flex-wrap items-center gap-x-6 gap-y-3">
              <p className="min-w-0 flex-1 text-xs text-zinc-600">
                Todas as vagas de tecnologia (júnior ou sem nível no título) das empresas da
                config, ordenadas pelo match com o seu currículo — sem escolher palavra-chave.
              </p>
              <label className="flex items-center gap-1.5 text-xs text-zinc-600">
                <input
                  type="checkbox"
                  checked={remoteOnly}
                  onChange={(event) => setRemoteOnly(event.target.checked)}
                />
                Só remotas
              </label>
              <label className="flex items-center gap-1.5 text-xs text-zinc-600">
                Match mínimo
                <select
                  value={minScore}
                  onChange={(event) => setMinScore(Number(event.target.value))}
                  className="rounded-md border border-zinc-300 bg-white px-2 py-1 text-xs"
                >
                  {MIN_SCORE_OPTIONS.map((option) => (
                    <option key={option} value={option}>
                      {option}%
                    </option>
                  ))}
                </select>
              </label>
              <Button
                variant="secondary"
                size="sm"
                loading={loadingBest === 'refresh'}
                disabled={loadingBest !== null}
                onClick={() => loadBest(true)}
              >
                Atualizar
              </Button>
            </div>
          </Card>

          {loadingBest && (
            <p className="mt-6 flex items-center gap-2 text-sm text-zinc-500">
              <Spinner className="h-4 w-4" />
              Pontuando todas as vagas contra o seu currículo (a primeira vez leva até ~1 minuto)…
            </p>
          )}

          {!loadingBest && bestSummary && (
            <div className="mt-6 space-y-3">
              <SummaryBar summary={filteredSummary(bestSummary, visibleBest)} />
              {visibleBest.length === 0 && (
                <p className="rounded-lg border border-zinc-200 bg-white p-4 text-sm text-zinc-500">
                  Nenhuma vaga{remoteOnly ? ' remota' : ''} com match de {minScore}% ou mais.
                </p>
              )}
              {renderCards(visibleBest)}
            </div>
          )}
        </>
      )}

      {view === 'candidatadas' && <AppliedJobsView />}
    </main>
  );
}

function AppliedJobsView() {
  const [items, setItems] = useState<AppliedJob[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getAppliedJobs()
      .then(setItems)
      .catch((caught) => setError(caught instanceof Error ? caught.message : 'Erro inesperado.'));
  }, []);

  if (error) {
    return (
      <p className="rounded-lg border border-rose-200 bg-rose-50 p-3 text-sm text-rose-800">{error}</p>
    );
  }
  if (items === null) {
    return (
      <p className="flex items-center gap-2 text-sm text-zinc-500">
        <Spinner className="h-4 w-4" /> Carregando candidaturas…
      </p>
    );
  }
  if (items.length === 0) {
    return (
      <p className="rounded-lg border border-zinc-200 bg-white p-4 text-sm text-zinc-500">
        Nenhuma vaga marcada como candidatada ainda. Use &quot;Marcar candidatada&quot; numa vaga
        ou depois de gerar o CV.
      </p>
    );
  }

  return (
    <div className="space-y-3">
      <p className="text-xs text-zinc-600">
        <span className="font-semibold text-zinc-900">{items.length} candidaturas</span>, mais
        recentes primeiro
      </p>
      {items.map((item) => {
        const appliedAt = formatDate(item.applied_at);
        const modality = item.modality as JobModality | undefined;
        const source = item.source as JobSource | undefined;
        return (
          <div
            key={item.job_id}
            className="flex flex-wrap items-center gap-3 rounded-xl border border-zinc-200 bg-white p-4 shadow-sm"
          >
            <div className="min-w-0 flex-1">
              <p className="font-semibold text-zinc-900">
                {item.title || 'Vaga que já saiu das fontes'}
              </p>
              <p className="text-sm text-zinc-600">
                {item.company || item.job_id}
                {item.location_raw && <> · {item.location_raw}</>}
                {appliedAt && <> · candidatada em {appliedAt}</>}
              </p>
              <div className="mt-2 flex flex-wrap gap-1.5">
                {modality && MODALITY_LABEL[modality] && (
                  <Tag tone={MODALITY_TONE[modality]}>{MODALITY_LABEL[modality]}</Tag>
                )}
                {source && SOURCE_LABEL[source] && <Tag tone="neutral">{SOURCE_LABEL[source]}</Tag>}
              </div>
            </div>
            {item.url && (
              <a
                href={item.url}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center justify-center rounded-lg border border-zinc-300 bg-white px-3 py-1.5 text-xs font-medium text-zinc-800 transition-colors hover:border-zinc-400 hover:bg-zinc-50"
              >
                Abrir vaga ↗
              </a>
            )}
          </div>
        );
      })}
    </div>
  );
}

/** Resumo da aba Melhores matches refeito sobre o que passou no match mínimo. */
function filteredSummary(summary: JobsSearchSummary, items: JobListing[]): JobsSearchSummary {
  const bySource: Record<string, number> = Object.fromEntries(
    Object.keys(summary.by_source).map((source) => [source, 0]),
  );
  for (const item of items) bySource[item.job.source] = (bySource[item.job.source] ?? 0) + 1;
  return { ...summary, total: items.length, by_source: bySource };
}

function SummaryBar({ summary }: { summary: JobsSearchSummary }) {
  const failed = summary.failed_companies.length;
  return (
    <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-zinc-600">
      <span className="font-semibold text-zinc-900">{summary.total} vagas</span>
      {Object.entries(summary.by_source).map(([source, count]) => (
        <span key={source}>
          {SOURCE_LABEL[source as JobSource] ?? source}: {count}
        </span>
      ))}
      <span
        className={failed > 0 ? 'text-rose-700' : 'text-zinc-500'}
        title={failed > 0 ? summary.failed_companies.join(', ') : undefined}
      >
        {failed} de {summary.companies_total} empresas falharam
      </span>
    </div>
  );
}

function formatDate(iso: string): string | null {
  if (!iso) return null;
  const date = new Date(iso);
  return Number.isNaN(date.getTime()) ? null : date.toLocaleDateString('pt-BR');
}

function scoreTone(score: number): Tone {
  if (score >= 70) return 'strong';
  if (score >= 40) return 'medium';
  return 'weak';
}

function JobCard({
  listing,
  busy,
  onAction,
  onGenerateCv,
}: {
  listing: JobListing;
  busy: boolean;
  onAction: (action: JobActionType) => void;
  onGenerateCv: () => void;
}) {
  const { job } = listing;
  const posted = formatDate(job.posted_at);
  return (
    <div className="rounded-xl border border-zinc-200 bg-white p-4 shadow-sm">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="min-w-0">
          <div className="flex flex-wrap items-center gap-2">
            <p className="font-semibold text-zinc-900">{job.title}</p>
            {listing.is_new && <Tag tone="medium">Nova</Tag>}
          </div>
          <p className="text-sm text-zinc-600">
            {job.company}
            {job.location_raw && <> · {job.location_raw}</>}
            {posted && <> · {posted}</>}
          </p>
        </div>
        <Tag tone={scoreTone(listing.score)}>{listing.score}% match</Tag>
      </div>

      <div className="mt-2 flex flex-wrap gap-1.5">
        <Tag tone={MODALITY_TONE[job.modality]}>{MODALITY_LABEL[job.modality]}</Tag>
        <Tag tone="neutral">{SOURCE_LABEL[job.source]}</Tag>
        {listing.action === 'saved' && <Tag tone="medium">Salva</Tag>}
        {listing.action === 'applied' && <Tag tone="strong">Candidatada</Tag>}
      </div>

      {(listing.covered.length > 0 || listing.missing.length > 0) && (
        <p className="mt-2 text-xs text-zinc-500">
          {listing.covered.length > 0 && (
            <>
              Cobre: <span className="text-zinc-700">{listing.covered.slice(0, 6).join(', ')}</span>
            </>
          )}
          {listing.covered.length > 0 && listing.missing.length > 0 && ' · '}
          {listing.missing.length > 0 && (
            <>
              Falta: <span className="text-rose-700">{listing.missing.slice(0, 6).join(', ')}</span>
            </>
          )}
        </p>
      )}

      <div className="mt-3 flex flex-wrap items-center gap-2 border-t border-zinc-100 pt-3">
        <Button size="sm" onClick={onGenerateCv} disabled={!job.description}>
          Gerar CV para esta vaga
        </Button>
        <a
          href={job.url}
          target="_blank"
          rel="noopener noreferrer"
          className="text-xs text-zinc-500 underline underline-offset-2 hover:text-zinc-800"
        >
          Ver vaga original
        </a>
        <div className="ml-auto flex items-center gap-2">
          <Button
            variant="secondary"
            size="sm"
            loading={busy}
            disabled={listing.action === 'saved'}
            onClick={() => onAction('saved')}
          >
            Salvar
          </Button>
          <Button
            variant="secondary"
            size="sm"
            loading={busy}
            disabled={listing.action === 'applied'}
            onClick={() => onAction('applied')}
          >
            Marcar candidatada
          </Button>
          <Button variant="ghost" size="sm" loading={busy} onClick={() => onAction('discarded')}>
            Descartar
          </Button>
        </div>
      </div>
    </div>
  );
}
