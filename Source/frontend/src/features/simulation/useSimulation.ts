import { useCallback, useEffect, useMemo, useState } from 'react';
import { runColoringAlgorithm } from './api';
import { buildStepState, clampStepIndex } from './simulationState';
import {
  BASE_STEP_DELAY_MS,
  type AlgorithmRun,
  type PlaybackSpeed,
  type SimulationAlgorithm,
  type SimulationStepState,
} from './types';

export interface UseSimulationOptions {
  datasetId: string;
  enabled: boolean;
  initialAlgorithm?: SimulationAlgorithm;
}

export interface UseSimulationResult {
  algorithm: SimulationAlgorithm;
  setAlgorithm: (algorithm: SimulationAlgorithm) => void;
  run: AlgorithmRun | null;
  loading: boolean;
  error: string | null;
  stepIndex: number;
  totalSteps: number;
  isPlaying: boolean;
  speed: PlaybackSpeed;
  setSpeed: (speed: PlaybackSpeed) => void;
  stepState: SimulationStepState | null;
  play: () => void;
  pause: () => void;
  togglePlay: () => void;
  next: () => void;
  prev: () => void;
  reset: () => void;
  seek: (step: number) => void;
  retry: () => void;
}

const INTERACTIVE_TAGS = new Set(['INPUT', 'SELECT', 'TEXTAREA', 'BUTTON', 'A']);

function isInteractiveTarget(target: EventTarget | null): boolean {
  if (!(target instanceof HTMLElement)) return false;
  if (INTERACTIVE_TAGS.has(target.tagName)) return true;
  if (target.isContentEditable) return true;
  if (target.getAttribute('role') === 'slider') return true;
  if (target.closest('[role="tablist"]')) return true;
  return false;
}

/**
 * Hook quản lý tải nhật ký `AlgorithmRun`, trạng thái phát lại từng bước (F07),
 * tự động dừng ở bước cuối và phím tắt bàn phím (`Space`, `←`, `→`).
 */
export function useSimulation({
  datasetId,
  enabled,
  initialAlgorithm = 'dsatur',
}: UseSimulationOptions): UseSimulationResult {
  const [algorithm, setAlgorithmState] = useState<SimulationAlgorithm>(initialAlgorithm);
  const [runEntry, setRunEntry] = useState<{ datasetId: string; data: AlgorithmRun } | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [stepIndex, setStepIndex] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);
  const [speed, setSpeed] = useState<PlaybackSpeed>(1);
  const [reloadTick, setReloadTick] = useState(0);

  const run = runEntry && runEntry.datasetId === datasetId ? runEntry.data : null;

  useEffect(() => {
    if (!enabled) {
      setIsPlaying(false);
      return;
    }

    let cancelled = false;
    setIsPlaying(false);
    setStepIndex(0);
    setError(null);
    setLoading(true);
    setRunEntry(prev => (prev && prev.datasetId === datasetId ? prev : null));

    runColoringAlgorithm(algorithm, datasetId)
      .then(data => {
        if (cancelled) return;
        setRunEntry({ datasetId, data });
        setLoading(false);
      })
      .catch(reason => {
        if (cancelled) return;
        setRunEntry(null);
        setError(reason instanceof Error ? reason.message : 'Không tải được nhật ký mô phỏng.');
        setLoading(false);
      });

    return () => {
      cancelled = true;
    };
  }, [enabled, algorithm, datasetId, reloadTick]);

  const totalSteps = run?.steps.length ?? 0;

  useEffect(() => {
    if (!enabled || !isPlaying || !run) return;
    if (totalSteps === 0 || stepIndex >= totalSteps) {
      setIsPlaying(false);
      return;
    }

    const delayMs = Math.round(BASE_STEP_DELAY_MS / speed);
    const timerId = window.setTimeout(() => {
      const nextStep = clampStepIndex(stepIndex + 1, totalSteps);
      setStepIndex(nextStep);
      if (nextStep >= totalSteps) {
        setIsPlaying(false);
      }
    }, delayMs);

    return () => {
      window.clearTimeout(timerId);
    };
  }, [enabled, isPlaying, run, totalSteps, stepIndex, speed]);

  const setAlgorithm = useCallback((nextAlgorithm: SimulationAlgorithm) => {
    setAlgorithmState(nextAlgorithm);
  }, []);

  const play = useCallback(() => {
    if (!run || totalSteps === 0) return;
    if (stepIndex >= totalSteps) {
      setStepIndex(0);
    }
    setIsPlaying(true);
  }, [run, totalSteps, stepIndex]);

  const pause = useCallback(() => {
    setIsPlaying(false);
  }, []);

  const togglePlay = useCallback(() => {
    if (isPlaying) {
      pause();
    } else {
      play();
    }
  }, [isPlaying, pause, play]);

  const next = useCallback(() => {
    setIsPlaying(false);
    setStepIndex(prev => clampStepIndex(prev + 1, totalSteps));
  }, [totalSteps]);

  const prev = useCallback(() => {
    setIsPlaying(false);
    setStepIndex(prev => clampStepIndex(prev - 1, totalSteps));
  }, [totalSteps]);

  const reset = useCallback(() => {
    setIsPlaying(false);
    setStepIndex(0);
  }, []);

  const seek = useCallback(
    (step: number) => {
      setIsPlaying(false);
      setStepIndex(clampStepIndex(step, totalSteps));
    },
    [totalSteps],
  );

  const retry = useCallback(() => {
    setReloadTick(t => t + 1);
  }, []);

  useEffect(() => {
    if (!enabled || !run || loading) return;

    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.metaKey || event.ctrlKey || event.altKey) return;
      if (isInteractiveTarget(event.target)) return;

      if (event.key === ' ' || event.code === 'Space') {
        event.preventDefault();
        togglePlay();
      } else if (event.key === 'ArrowRight') {
        event.preventDefault();
        next();
      } else if (event.key === 'ArrowLeft') {
        event.preventDefault();
        prev();
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => {
      window.removeEventListener('keydown', handleKeyDown);
    };
  }, [enabled, run, loading, togglePlay, next, prev]);

  const stepState = useMemo(
    () => (run ? buildStepState(run, stepIndex) : null),
    [run, stepIndex],
  );

  return {
    algorithm,
    setAlgorithm,
    run,
    loading,
    error,
    stepIndex,
    totalSteps,
    isPlaying,
    speed,
    setSpeed,
    stepState,
    play,
    pause,
    togglePlay,
    next,
    prev,
    reset,
    seek,
    retry,
  };
}
