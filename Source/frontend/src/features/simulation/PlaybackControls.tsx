import { ChevronLeft, ChevronRight, Pause, Play, RotateCcw } from 'lucide-react';
import { Button } from '../../components/ui/Button';
import { SelectInput } from '../../components/ui/FormField';
import { PLAYBACK_SPEEDS, type PlaybackSpeed, type SimulationAlgorithm } from './types';

export interface PlaybackControlsProps {
  algorithm: SimulationAlgorithm;
  onAlgorithmChange: (algorithm: SimulationAlgorithm) => void;
  stepIndex: number;
  totalSteps: number;
  isPlaying: boolean;
  speed: PlaybackSpeed;
  onSpeedChange: (speed: PlaybackSpeed) => void;
  onPlayToggle: () => void;
  onPrev: () => void;
  onNext: () => void;
  onReset: () => void;
  onSeek: (step: number) => void;
  disabled?: boolean;
  showF04Toggle?: boolean;
  useF04Example?: boolean;
  onToggleF04Example?: () => void;
}

/** Thanh điều khiển mô phỏng F07: chọn thuật toán, nút phát/tạm dừng/bước, tốc độ và thanh kéo bước. */
export default function PlaybackControls({
  algorithm,
  onAlgorithmChange,
  stepIndex,
  totalSteps,
  isPlaying,
  speed,
  onSpeedChange,
  onPlayToggle,
  onPrev,
  onNext,
  onReset,
  onSeek,
  disabled = false,
  showF04Toggle = false,
  useF04Example = false,
  onToggleF04Example,
}: PlaybackControlsProps) {
  const atStart = stepIndex <= 0;
  const atEnd = totalSteps === 0 || stepIndex >= totalSteps;
  const playLabel = isPlaying ? 'Tạm dừng' : atEnd && totalSteps > 0 ? 'Phát lại' : 'Phát';

  return (
    <div className="grid gap-3 rounded-lg border border-line bg-surface p-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex flex-wrap items-center gap-2">
          <div role="group" aria-label="Chọn thuật toán tô màu" className="flex flex-wrap items-center gap-1.5">
            <Button
              compact
              variant={algorithm === 'dsatur' ? 'primary' : 'secondary'}
              aria-pressed={algorithm === 'dsatur'}
              disabled={disabled}
              onClick={() => onAlgorithmChange('dsatur')}
            >
              DSATUR
            </Button>
            <Button
              compact
              variant={algorithm === 'welsh_powell' ? 'primary' : 'secondary'}
              aria-pressed={algorithm === 'welsh_powell'}
              disabled={disabled}
              onClick={() => onAlgorithmChange('welsh_powell')}
            >
              Welsh–Powell
            </Button>
          </div>

          {showF04Toggle && onToggleF04Example && (
            <Button
              compact
              variant={useF04Example ? 'primary' : 'secondary'}
              aria-pressed={useF04Example}
              disabled={disabled}
              onClick={onToggleF04Example}
            >
              Ví dụ 4 môn (F04)
            </Button>
          )}
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <div role="group" aria-label="Điều khiển bước mô phỏng" className="flex flex-wrap items-center gap-1.5">
            <Button
              compact
              disabled={disabled || atStart}
              onClick={onReset}
              aria-label="Đặt lại về bước 0"
            >
              <RotateCcw size={14} aria-hidden="true" />
              Đặt lại
            </Button>
            <Button
              compact
              disabled={disabled || atStart}
              onClick={onPrev}
              aria-label="Quay lại một bước"
            >
              <ChevronLeft size={14} aria-hidden="true" />
              Quay lại
            </Button>
            <Button
              compact
              variant="primary"
              disabled={disabled || totalSteps === 0}
              onClick={onPlayToggle}
            >
              {isPlaying ? <Pause size={14} aria-hidden="true" /> : <Play size={14} aria-hidden="true" />}
              {playLabel}
            </Button>
            <Button
              compact
              disabled={disabled || atEnd}
              onClick={onNext}
              aria-label="Tiếp theo một bước"
            >
              Tiếp theo
              <ChevronRight size={14} aria-hidden="true" />
            </Button>
          </div>

          <div className="flex items-center gap-1.5">
            <label htmlFor="sim-speed-select" className="text-[13px] font-semibold text-ink-muted">
              Tốc độ
            </label>
            <div className="w-20">
              <SelectInput
                id="sim-speed-select"
                value={String(speed)}
                disabled={disabled}
                onChange={event => onSpeedChange(Number(event.target.value) as PlaybackSpeed)}
                className="h-8 text-[13px]"
              >
                {PLAYBACK_SPEEDS.map(item => (
                  <option key={item} value={item}>
                    {item}×
                  </option>
                ))}
              </SelectInput>
            </div>
          </div>
        </div>
      </div>

      <div className="flex flex-wrap items-center gap-3">
        <input
          type="range"
          min={0}
          max={totalSteps}
          step={1}
          value={stepIndex}
          disabled={disabled || totalSteps === 0}
          onChange={event => onSeek(Number(event.target.value))}
          aria-label="Chọn bước mô phỏng"
          aria-valuemin={0}
          aria-valuemax={totalSteps}
          aria-valuenow={stepIndex}
          className="h-2 min-w-[160px] flex-1 cursor-pointer accent-primary disabled:cursor-not-allowed"
        />
        <span className="shrink-0 font-mono text-[13px] font-semibold tabular-nums text-ink">
          Bước {stepIndex} / {totalSteps}
        </span>
      </div>

      <p className="text-[11px] text-ink-muted">
        Phím tắt: Space Phát/Dừng · ← Quay lại · → Tiếp theo
      </p>
    </div>
  );
}
