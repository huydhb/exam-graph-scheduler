import { Check, Upload } from 'lucide-react';
import { useRef, useState, type DragEvent } from 'react';
import { Button } from './Button';

/** Vùng kéo thả / chọn tệp. Có tên tệp thì hiện dấu tích và nút "Đổi tệp". */
export default function FileDropzone({ label, accept, fileName, hint, invalid = false, onFileSelected }: {
  label: string; accept: string; fileName?: string | null; hint: string; invalid?: boolean;
  onFileSelected: (file: File) => void;
}) {
  const input = useRef<HTMLInputElement>(null);
  const [dragging, setDragging] = useState(false);
  const hasFile = Boolean(fileName);

  function onDrop(event: DragEvent<HTMLDivElement>) {
    event.preventDefault();
    setDragging(false);
    const file = event.dataTransfer.files[0];
    if (file) onFileSelected(file);
  }

  return <div
    onDragOver={event => { event.preventDefault(); setDragging(true); }}
    onDragLeave={() => setDragging(false)}
    onDrop={onDrop}
    className={`flex flex-col items-center gap-1.5 rounded-lg border border-dashed px-4 py-6 text-center transition-colors ${dragging ? 'border-primary bg-primary-soft' : 'border-primary/40 bg-primary-soft/40'}`}>
    {hasFile && !invalid
      ? <Check size={20} className="text-primary" aria-hidden="true" />
      : <Upload size={20} className="text-primary" aria-hidden="true" />}
    <strong className="text-sm font-semibold text-ink">{fileName ?? 'Kéo thả tệp vào đây'}</strong>
    <span className={`text-xs ${invalid ? 'font-medium text-danger' : 'text-ink-subtle'}`}>{hint}</span>
    <input ref={input} type="file" accept={accept} className="sr-only" tabIndex={-1} aria-label={label}
      onChange={event => { const file = event.target.files?.[0]; if (file) onFileSelected(file); event.target.value = ''; }} />
    <Button compact className="mt-1" onClick={() => input.current?.click()}>{hasFile && !invalid ? 'Đổi tệp' : 'Chọn tệp'}</Button>
  </div>;
}
