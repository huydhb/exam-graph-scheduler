import PageHeader from '../layout/PageHeader';
import Panel from './Panel';

/** Trang tạm cho chức năng chưa làm; mỗi nhánh tính năng sẽ thay bằng trang thật. */
export default function FeaturePlaceholder({ title, description, tasks }: {
  title: string; description: string; tasks: string[];
}) {
  return <>
    <PageHeader title={title} description={description} />
    <Panel title="Sẽ triển khai">
      <ul className="list-disc space-y-2 pl-5 text-sm text-ink-muted">{tasks.map(task => <li key={task}>{task}</li>)}</ul>
      <p className="mt-5 text-[13px] text-ink-subtle">Chức năng này chưa được triển khai.</p>
    </Panel>
  </>;
}
