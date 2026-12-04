import KeyValueList from '../../components/ui/KeyValueList';
import Panel from '../../components/ui/Panel';
import { slotColor, slotLabel } from '../../components/ui/slotColors';
import StatusBadge from '../../components/ui/StatusBadge';
import type { AlgorithmRun, SimulationAlgorithm, SimulationStepState } from './types';

export interface CurrentStepPanelProps {
  algorithm: SimulationAlgorithm;
  run: AlgorithmRun | null;
  stepState: SimulationStepState | null;
  loading: boolean;
}

function SlotPill({ colorId }: { colorId: number | null }) {
  if (colorId === null) {
    return <StatusBadge tone="neutral">Chưa tô</StatusBadge>;
  }
  return (
    <span
      className="inline-flex items-center whitespace-nowrap rounded-md px-2 py-0.5 text-[11px] font-semibold text-white"
      style={{ backgroundColor: slotColor(colorId) }}
    >
      {slotLabel(colorId)}
    </span>
  );
}

/** Khung "Bước hiện tại" (F07): giải thích lý do chọn đỉnh, gán ca và danh sách môn kề tại bước i. */
export default function CurrentStepPanel({
  algorithm,
  run,
  stepState,
  loading,
}: CurrentStepPanelProps) {
  const algoLabel = algorithm === 'dsatur' ? 'DSATUR' : 'Welsh–Powell';
  const stepBadge = stepState ? (
    <StatusBadge
      tone={
        stepState.totalSteps > 0 && stepState.stepIndex >= stepState.totalSteps
          ? 'success'
          : 'info'
      }
    >
      Bước {stepState.stepIndex} / {stepState.totalSteps}
    </StatusBadge>
  ) : undefined;

  return (
    <Panel title="Bước hiện tại" actions={stepBadge}>
      {run && (
        <div className="mb-4 grid grid-cols-2 gap-2 rounded-lg border border-line bg-surface p-3 text-xs">
          <div>
            <span className="block text-ink-muted">Thuật toán</span>
            <strong className="text-[13px] font-semibold text-ink">{algoLabel}</strong>
          </div>
          <div>
            <span className="block text-ink-muted">Số ca thuật toán dùng</span>
            <strong className="text-[13px] font-semibold text-ink">
              {run.metrics.colors_used} ca
            </strong>
          </div>
          <div className="col-span-2 flex items-center justify-between border-t border-line pt-2 text-[12px]">
            <span className="text-ink-muted">Thời gian chạy</span>
            <span className="font-mono font-semibold text-ink">
              {run.metrics.execution_time_ms.toLocaleString('vi-VN', { maximumFractionDigits: 2 })} ms
            </span>
          </div>
        </div>
      )}

      {loading && (
        <p role="status" className="text-[13px] text-ink-muted">
          Đang tải nhật ký mô phỏng…
        </p>
      )}

      {!loading && stepState && (!stepState.currentStep || !stepState.activeSubject) && (
        <div className="grid gap-3">
          <div className="rounded-lg border border-line bg-surface p-3">
            <h3 className="text-sm font-semibold text-ink">Chưa tô môn nào (Bước 0)</h3>
            <p className="mt-1 text-[13px] leading-relaxed text-ink-muted">
              Nhấn <strong>Phát</strong> (hoặc phím <kbd className="rounded border border-line bg-white px-1 font-mono text-[11px]">Space</kbd>)
              hay <strong>Tiếp theo</strong> (phím <kbd className="rounded border border-line bg-white px-1 font-mono text-[11px]">→</kbd>)
              để bắt đầu phát lại từng bước từ nhật ký backend.
            </p>
          </div>
          <p className="text-xs leading-relaxed text-ink-muted">
            {algorithm === 'dsatur'
              ? 'Nguyên lý DSATUR: mỗi bước chọn môn chưa tô có độ bão hòa d_sat lớn nhất (nhiều ca kề khác nhau nhất); nếu bằng nhau thì ưu tiên bậc lớn hơn rồi thứ tự đầu vào.'
              : 'Nguyên lý Welsh–Powell: sắp môn theo bậc giảm dần (bằng bậc giữ thứ tự đầu vào); mỗi vòng mở một Ca n mới và xếp vào đó các môn không kề nhau.'}
          </p>
        </div>
      )}

      {!loading && stepState && stepState.currentStep && stepState.activeSubject && (
        <div className="grid gap-4">
          <div className="flex flex-wrap items-start justify-between gap-2">
            <div className="min-w-0">
              <div className="flex flex-wrap items-center gap-2">
                <span className="font-mono text-base font-bold text-ink">
                  {stepState.activeSubject.id}
                </span>
                {stepState.currentStep.is_fixed && (
                  <StatusBadge tone="warning">Khóa cố định</StatusBadge>
                )}
              </div>
              <p className="text-[13px] text-ink-muted">{stepState.activeSubject.name}</p>
            </div>
            <SlotPill colorId={stepState.currentStep.assigned_color} />
          </div>

          <KeyValueList
            items={[
              { label: 'Bậc đỉnh deg(v)', value: stepState.activeSubject.degree },
              algorithm === 'dsatur'
                ? {
                    label: 'Độ bão hòa d_sat',
                    value: stepState.currentStep.is_fixed
                      ? 'Khóa cố định'
                      : (stepState.currentStep.dsat_value ?? '–'),
                  }
                : {
                    label: 'Thứ tự theo bậc',
                    value: stepState.currentStep.is_fixed
                      ? 'Khóa cố định'
                      : `#${stepState.degreeOrderRank[stepState.activeSubject.id] ?? '–'}`,
                  },
              {
                label: 'Tiến độ tô màu',
                value: `${stepState.coloredCount} / ${stepState.totalSteps} môn`,
              },
            ]}
          />

          <div className="rounded-lg border border-line bg-surface p-3">
            <h3 className="mb-1 text-xs font-semibold uppercase tracking-wide text-ink-muted">
              Giải thích bước này
            </h3>
            <p className="text-[13px] leading-relaxed text-ink">
              {stepState.currentStep.explanation}
            </p>
          </div>

          <div>
            <h3 className="mb-2 text-xs font-semibold uppercase tracking-wide text-ink-muted">
              Môn kề ({stepState.activeNeighbors.length})
            </h3>
            {stepState.activeNeighbors.length === 0 ? (
              <p className="text-[13px] text-ink-muted">
                Môn cô lập — không trùng sinh viên với môn nào.
              </p>
            ) : (
              <ul className="grid max-h-60 grid-cols-1 gap-1.5 overflow-y-auto pr-1">
                {stepState.activeNeighbors.map(({ node, weight, colorId }) => (
                  <li
                    key={node.id}
                    className="flex min-w-0 items-center justify-between gap-2 rounded-lg border border-line bg-surface px-3 py-2 text-[13px]"
                  >
                    <span className="min-w-0 truncate">
                      <span className="font-mono font-semibold text-ink">{node.id}</span>{' '}
                      <span className="text-ink-muted">· {node.name}</span>
                      <span className="ml-1.5 text-[11px] text-ink-muted">({weight} SV)</span>
                    </span>
                    <SlotPill colorId={colorId} />
                  </li>
                ))}
              </ul>
            )}
          </div>
        </div>
      )}
    </Panel>
  );
}
