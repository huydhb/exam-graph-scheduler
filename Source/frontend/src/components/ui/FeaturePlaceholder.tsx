export default function FeaturePlaceholder({ title, description, tasks }: {
  title: string; description: string; tasks: string[];
}) {
  return <section className="panel placeholder">
    <span className="eyebrow">SẴN SÀNG PHÁT TRIỂN</span>
    <h2>{title}</h2><p>{description}</p>
    <ul>{tasks.map(task => <li key={task}>{task}</li>)}</ul>
    <p className="muted">Chức năng chưa được triển khai trong bản khung.</p>
  </section>;
}
