'use client';

import { useCallback, useEffect, useMemo, useState } from 'react';
import { useRouter } from 'next/navigation';
import { Button, Card, Field, Spinner, Tag, type Tone } from '@/components/ui';
import { getJobsFeed, postJobAction } from '@/lib/api';
import { stashJobForResume } from '@/lib/jobHandoff';
import type { EligibilityCategory, JobActionType, JobListing } from '@/lib/api-types';

/**
 * Aba "Vagas internacionais" (primeira fatia): coleta vagas júnior/trainee
 * de fontes abertas (hoje só Remotive e Greenhouse — mais fontes entram
 * depois, uma de cada vez), classifica elegibilidade/idioma/nível e pontua
 * contra o currículo base reaproveitando o mesmo motor de match do resto
 * do app. "Gerar CV" leva a vaga pro fluxo normal (`/`).
 */

const ELIGIBILITY_LABEL: Record<EligibilityCategory, string> = {
  remoto_global: 'Remoto global',
  remoto_latam_br: 'Remoto LATAM/Brasil',
  presencial_com_visto: 'Presencial com visto',
  remoto_restrito: 'Remoto restrito',
  presencial_sem_visto: 'Presencial sem visto',
  indefinida: 'Elegibilidade indefinida',
};

const ELIGIBILITY_TONE: Record<EligibilityCategory, Tone> = {
  remoto_global: 'strong',
  remoto_latam_br: 'strong',
  presencial_com_visto: 'medium',
  remoto_restrito: 'missing',
  presencial_sem_visto: 'missing',
  indefinida: 'neutral',
};

const HIDDEN_BY_DEFAULT: EligibilityCategory[] = ['remoto_restrito', 'presencial_sem_visto'];

export default function VagasInternacionaisPage() {
  const router = useRouter();
  const [listings, setListings] = useState<JobListing[] | null>(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [actingOn, setActingOn] = useState<string | null>(null);

  const [showRestricted, setShowRestricted] = useState(false);
  const [minScore, setMinScore] = useState(0);
  const [hideExtraLanguage, setHideExtraLanguage] = useState(true);
  const [locationFilter, setLocationFilter] = useState('');

  const load = useCallback(async (refresh: boolean) => {
    if (refresh) setRefreshing(true);
    else setLoading(true);
    setError(null);
    try {
      const response = await getJobsFeed(refresh);
      setListings(response.listings);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Erro inesperado.');
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }, []);

  useEffect(() => {
    load(false);
  }, [load]);

  const visible = useMemo(() => {
    if (!listings) return [];
    return listings.filter((item) => {
      if (item.action === 'discarded') return false;
      if (item.level !== 'junior_trainee') return false;
      if (item.score < minScore) return false;
      if (!showRestricted && HIDDEN_BY_DEFAULT.includes(item.eligibility)) return false;
      if (hideExtraLanguage && item.extra_language_required) return false;
      if (
        locationFilter.trim() &&
        !item.job.location_raw.toLowerCase().includes(locationFilter.trim().toLowerCase())
      ) {
        return false;
      }
      return true;
    });
  }, [listings, minScore, showRestricted, hideExtraLanguage, locationFilter]);

  async function handleAction(jobId: string, action: JobActionType): Promise<void> {
    setActingOn(jobId);
    setError(null);
    try {
      const response = await postJobAction(jobId, action);
      setListings(response.listings);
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
    });
    router.push('/');
  }

  return (
    <main className="mx-auto max-w-4xl px-5 py-12">
      <header className="mb-10">
        <h1 className="text-2xl font-semibold tracking-tight text-zinc-900">
          Vagas internacionais
        </h1>
        <p className="mt-1 text-sm text-zinc-600">
          Vagas júnior e trainee coletadas de fontes abertas, ordenadas pelo match com o seu
          currículo base. Primeira fatia: Remotive e Greenhouse — mais fontes entram depois, uma
          de cada vez. Um clique em "Gerar CV" leva a vaga para o fluxo normal do CV Matcher.
        </p>
      </header>

      <Card>
        <div className="flex flex-wrap items-end gap-x-6 gap-y-3">
          <Field label="Local ou país contém">
            <input
              value={locationFilter}
              onChange={(event) => setLocationFilter(event.target.value)}
              placeholder="Ex.: Brazil, Worldwide, Germany…"
              className="w-48 rounded-md border border-zinc-300 px-2 py-1.5 text-xs outline-none focus:border-zinc-900"
            />
          </Field>
          <Field label={`Score mínimo: ${minScore}%`}>
            <input
              type="range"
              min={0}
              max={100}
              step={5}
              value={minScore}
              onChange={(event) => setMinScore(Number(event.target.value))}
              className="w-40 accent-zinc-900"
            />
          </Field>
          <label className="flex items-center gap-1.5 pb-1.5 text-xs text-zinc-600">
            <input
              type="checkbox"
              checked={showRestricted}
              onChange={(event) => setShowRestricted(event.target.checked)}
            />
            Mostrar remoto restrito / sem visto
          </label>
          <label className="flex items-center gap-1.5 pb-1.5 text-xs text-zinc-600">
            <input
              type="checkbox"
              checked={hideExtraLanguage}
              onChange={(event) => setHideExtraLanguage(event.target.checked)}
            />
            Esconder vagas que exigem outro idioma
          </label>
          <div className="ml-auto pb-0.5">
            <Button variant="secondary" size="sm" loading={refreshing} onClick={() => load(true)}>
              Atualizar vagas
            </Button>
          </div>
        </div>
      </Card>

      {error && (
        <p className="mt-4 rounded-lg border border-rose-200 bg-rose-50 p-3 text-sm text-rose-800">
          {error}
        </p>
      )}

      {loading ? (
        <p className="mt-6 flex items-center gap-2 text-sm text-zinc-500">
          <Spinner className="h-4 w-4" /> Buscando vagas…
        </p>
      ) : (
        <div className="mt-6 space-y-3">
          <p className="text-xs text-zinc-500">
            {visible.length} de {listings?.length ?? 0} vagas coletadas (com os filtros atuais).
          </p>
          {visible.length === 0 && (
            <p className="rounded-lg border border-zinc-200 bg-white p-4 text-sm text-zinc-500">
              Nenhuma vaga júnior/trainee com os filtros atuais.
            </p>
          )}
          {visible.map((listing) => (
            <JobCard
              key={listing.job.id}
              listing={listing}
              busy={actingOn === listing.job.id}
              onAction={(action) => handleAction(listing.job.id, action)}
              onGenerateCv={() => handleGenerateCv(listing)}
            />
          ))}
        </div>
      )}
    </main>
  );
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
          </p>
        </div>
        <Tag tone={scoreTone(listing.score)}>{listing.score}% match</Tag>
      </div>

      <div className="mt-2 flex flex-wrap gap-1.5">
        <Tag tone={ELIGIBILITY_TONE[listing.eligibility]}>
          {ELIGIBILITY_LABEL[listing.eligibility]}
        </Tag>
        {listing.extra_language_required && (
          <Tag tone="weak">Exige {listing.extra_language_required}</Tag>
        )}
        <Tag tone="neutral">via {job.source === 'remotive' ? 'Remotive' : 'Greenhouse'}</Tag>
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
        <Button size="sm" onClick={onGenerateCv}>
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
