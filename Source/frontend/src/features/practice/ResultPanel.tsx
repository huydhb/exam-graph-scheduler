import Alert from '../../components/ui/Alert';
import { Button, ButtonLink } from '../../components/ui/Button';
import Panel from '../../components/ui/Panel';
import type { Practice } from './usePractice';

const hintTitle = {
  assign: (subject: string, to: number) => `Gợi ý ${subject} → Ca ${to + 1}`,
  fix_conflict: () => 'Gợi ý gỡ xung đột',
  swap: () => 'Gợi ý đổi chỗ trước khi xếp',
  need_new_slot: () => 'Cần mở thêm ca',
  done: () => 'Đã xếp xong',
} as const;

/** Ô dưới bảng xếp ca: hướng dẫn, kết quả kiểm tra hoặc gợi ý bước tiếp theo. */
export default function ResultPanel({ practice }: { practice: Practice }) {
  const { panel } = practice;

  if (panel.kind === 'result') {
    return <Panel title="Kết quả kiểm tra">
      <Alert tone={panel.tone}><strong className="block text-sm">{panel.title}</strong>{panel.text}</Alert>
      {practice.savedRun && panel.tone === 'success' && (
        <div className="mt-3">
          <ButtonLink to="/timetable" compact>Xem trên Lịch thi</ButtonLink>
        </div>
      )}
    </Panel>;
  }

  if (panel.kind === 'hint') {
    const action = panel.hint.actions[panel.hint.actions.length - 1];
    const title = hintTitle[panel.hint.type](action?.subject_id ?? '', action?.to_color ?? 0);
    return <Panel title="Trợ giúp xếp lịch">
      <Alert tone="warning">
        <strong className="block text-sm">{title}</strong>{panel.hint.explanation}
      </Alert>
      {panel.hint.actions.length > 0 && (
        <div className="mt-3">
          <Button variant="primary" compact onClick={practice.applyHint} disabled={practice.busy}>Áp dụng gợi ý</Button>
        </div>
      )}
    </Panel>;
  }

  return <Panel title="Trợ giúp xếp lịch">
    <Alert tone="info">Kéo môn vào một ca rồi dùng <strong>Kiểm tra</strong> để xem xung đột và khả năng xếp trong K ca.</Alert>
  </Panel>;
}
