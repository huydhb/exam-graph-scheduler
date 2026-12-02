import { Check } from 'lucide-react';
import { useEffect, useMemo, useState } from 'react';
import PageHeader from '../../components/layout/PageHeader';
import Alert from '../../components/ui/Alert';
import { Button } from '../../components/ui/Button';
import { fetchConflictPairs, fetchSettings, fetchSubjects, saveSettings } from './api';
import HoursPanel from './HoursPanel';
import LocksPanel from './LocksPanel';
import RoomsPanel from './RoomsPanel';
import WarningsPanel from './WarningsPanel';
import type { ExamSettings, SubjectOption } from './types';
import { validateSettings } from './validation';

export default function ExamSettingsPage() {
  const [saved, setSaved] = useState<ExamSettings | null>(null);
  const [draft, setDraft] = useState<ExamSettings | null>(null);
  const [subjects, setSubjects] = useState<SubjectOption[]>([]);
  const [pairs, setPairs] = useState<[string, string][]>([]);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState<{ tone: 'success' | 'danger'; text: string } | null>(null);

  useEffect(() => {
    let cancelled = false;
    Promise.all([fetchSettings(), fetchSubjects(), fetchConflictPairs()])
      .then(([settings, subjectList, conflictPairs]) => {
        if (cancelled) return;
        setSaved(settings);
        setDraft(settings);
        setSubjects(subjectList);
        setPairs(conflictPairs);
      })
      .catch(reason => { if (!cancelled) setLoadError(reason instanceof Error ? reason.message : 'Không tải được thiết lập kỳ thi.'); });
    return () => { cancelled = true; };
  }, []);

  const dirty = useMemo(() => draft !== null && JSON.stringify(draft) !== JSON.stringify(saved), [draft, saved]);
  const validation = useMemo(() => (draft ? validateSettings(draft, pairs) : null), [draft, pairs]);

  // Nhắc khi đóng hoặc tải lại tab lúc còn thay đổi chưa lưu.
  useEffect(() => {
    if (!dirty) return;
    const warn = (event: BeforeUnloadEvent) => { event.preventDefault(); };
    // Hỏi lại khi bấm sang trang khác trong ứng dụng (BrowserRouter không có useBlocker).
    const confirmLeave = (event: MouseEvent) => {
      const link = (event.target as Element).closest('a[href]');
      if (link && !window.confirm('Thiết lập chưa được lưu. Rời trang và bỏ thay đổi?')) {
        event.preventDefault();
        event.stopPropagation();
      }
    };
    window.addEventListener('beforeunload', warn);
    document.addEventListener('click', confirmLeave, true);
    return () => {
      window.removeEventListener('beforeunload', warn);
      document.removeEventListener('click', confirmLeave, true);
    };
  }, [dirty]);

  function change(next: ExamSettings) {
    setDraft(next);
    setMessage(null);
  }

  async function save() {
    if (!draft || !validation?.isValid) return;
    setSaving(true);
    setMessage(null);
    try {
      const stored = await saveSettings(draft);
      setSaved(stored);
      setDraft(stored);
      setMessage({ tone: 'success', text: 'Đã lưu thiết lập kỳ thi.' });
    } catch (reason) {
      setMessage({ tone: 'danger', text: reason instanceof Error ? reason.message : 'Không thể lưu thiết lập.' });
    } finally {
      setSaving(false);
    }
  }

  const header = (description: string, actions?: React.ReactNode) =>
    <PageHeader title="Thiết lập kỳ thi" description={description} actions={actions} />;

  if (loadError) return <>{header('Không thể tải thiết lập.')}<Alert tone="danger">{loadError}</Alert></>;
  if (!draft || !validation) return <>{header('Đang tải thiết lập…')}</>;

  const description = validation.slotErrors.length > 0
    ? 'Cảnh báo ngay khi hai ca thi chồng giờ.'
    : 'Cấu hình thời lượng các ca, giới hạn số ca, phòng thi và môn có ca cố định.';
  return <>
    {header(description, <Button variant="primary" onClick={save} disabled={!validation.isValid || saving}>
      <Check size={16} aria-hidden="true" />{saving ? 'Đang lưu…' : 'Lưu thiết lập'}
    </Button>)}
    {message && <div className="mb-5"><Alert tone={message.tone}>{message.text}</Alert></div>}
    <div className="grid items-start gap-5 xl:grid-cols-[minmax(0,1fr)_440px]">
      <div className="grid gap-5">
        <HoursPanel settings={draft} validation={validation} onChange={change} />
        <LocksPanel settings={draft} subjects={subjects} validation={validation} onChange={change} />
      </div>
      <div className="grid gap-5">
        <RoomsPanel settings={draft} validation={validation} onChange={change} />
        <WarningsPanel settings={draft} onChange={change} />
      </div>
    </div>
  </>;
}
