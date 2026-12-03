export interface TabItem { id: string; label: string }

/** Thanh tab gạch chân; điều khiển từ bên ngoài bằng value / onChange. */
export default function Tabs({ tabs, value, onChange, label }: {
  tabs: TabItem[]; value: string; onChange: (id: string) => void; label: string;
}) {
  return <div role="tablist" aria-label={label} className="mb-5 flex gap-6 border-b border-line">
    {tabs.map(tab => {
      const active = tab.id === value;
      return <button key={tab.id} type="button" role="tab" id={`tab-${tab.id}`} aria-selected={active} aria-controls={`panel-${tab.id}`}
        onClick={() => onChange(tab.id)}
        className={`-mb-px border-b-2 px-0.5 pb-2.5 text-sm transition-colors ${active
          ? 'border-primary font-semibold text-primary-strong'
          : 'border-transparent font-medium text-ink-muted hover:text-ink'}`}>
        {tab.label}
      </button>;
    })}
  </div>;
}
