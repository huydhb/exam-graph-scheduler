import type { ReactNode } from 'react';

export interface Column<T> {
  key: string;
  header: string;
  cell: (row: T) => ReactNode;
  className?: string;
}

/** Bảng dữ liệu có đầu bảng nền nhạt, dùng cho xem trước dữ liệu, ca thi, phòng thi… */
export default function DataTable<T>({ caption, columns, rows, getRowKey }: {
  caption: string; columns: Column<T>[]; rows: T[]; getRowKey: (row: T, index: number) => string;
}) {
  return <div className="overflow-x-auto rounded-lg border border-line">
    <table className="w-full border-collapse text-left text-[13px]">
      <caption className="sr-only">{caption}</caption>
      <thead className="bg-canvas">
        <tr>{columns.map(column => <th key={column.key} scope="col" className={`px-4 py-2.5 text-xs font-semibold text-ink-muted ${column.className ?? ''}`}>{column.header}</th>)}</tr>
      </thead>
      <tbody>
        {rows.map((row, index) => <tr key={getRowKey(row, index)} className="border-t border-line">
          {columns.map(column => <td key={column.key} className={`px-4 py-3 text-ink ${column.className ?? ''}`}>{column.cell(row)}</td>)}
        </tr>)}
      </tbody>
    </table>
  </div>;
}
