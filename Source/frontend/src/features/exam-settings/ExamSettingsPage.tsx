import { Check } from 'lucide-react';
import { useEffect, useMemo, useState } from 'react';
import PageHeader from '../../components/layout/PageHeader';
import Alert from '../../components/ui/Alert';
import { Button } from '../../components/ui/Button';
import { fetchSettings, fetchSubjects, saveSettings } from './api';
import HoursPanel from './HoursPanel';
import LocksPanel from './LocksPanel';
import RoomsPanel from './RoomsPanel';
import type { ExamSettings, SubjectOption } from './types';
import { validateSettings } from './validation';

export default function ExamSettingsPage() {
  const [saved, setSaved] = useState<ExamSettings | null>(null);
  const [draft, setDraft] = useState<ExamSettings | null>(null);
  const [subjects, setSubjects] = useState<SubjectOption[]>([]);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState<{ tone: 'success' | 'danger'; text: string } | null>(null);

  useEffect(() => {
    let cancelled = false;
    Promise.all([fetchSettings(), fetchSubjects()])
      .then(([settings, subjectList]) => {
        if (cancelled) return;
        setSaved(settings);
        setDraft(settings);
        setSubjects(subjectList);
      })
      .catch(reason => { if (!cancelled) setLoadError(reason instanceof Error ? reason.message : 'Không tải được thiết lập kỳ thi.'); });
    return () => { cancelled = true; };
  }, []);

  const dirty = useMemo(() => draft !== null && JSON.stringify(draft) !== JSON.stringify(saved), [draft, saved]);
  const validation = useMemo(() => (draft ? validateSettings(draft) : null), [draft]);

  // Nhắc khi đóng hoặc tải lại tab lúc còn thay đổi chưa lưu.
  useEffect(() => {
    if (!dirty) return;
    const warn = (event: BeforeUnloadEvent) => { event.preventDefault(); };
    window.addEventListener('beforeunload', warn);
    return () => window.removeEventListener('beforeunload', warn);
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
    <div className="grid items-start gap-5 xl:grid-cols-[minmax(0,1fr)_380px]">
      <div className="grid gap-5">
        <HoursPanel settings={draft} validation={validation} onChange={change} />
        <LocksPanel savedCount={saved?.fixed_assignments.length ?? 0} settings={draft} subjects={subjects} validation={validation} onChange={change} />
      </div>
      <RoomsPanel savedCount={saved?.rooms.length ?? 0} settings={draft} validation={validation} onChange={change} />
    </div>
  </>;
}
