/**
 * Màu của từng ca thi, dùng chung cho đồ thị, lưới lịch thi và trang Tự xếp lịch.
 * Quy ước thiết kế: không dùng đỏ, vàng, cam cho màu ca vì ba màu này dành cho cảnh báo.
 */
export const slotColors = [
  '#2563eb', '#0b8d84', '#7951c6', '#12634c', '#0e7490',
  '#4f46e5', '#9333ea', '#0f766e', '#1d4ed8', '#6d28d9',
] as const;

/** Màu của ca `colorId` (bắt đầu từ 0); quay vòng khi vượt quá số màu có sẵn. */
export function slotColor(colorId: number): string {
  return slotColors[((colorId % slotColors.length) + slotColors.length) % slotColors.length];
}

/** Tên hiển thị: color_id 0 → "Ca 1". */
export function slotLabel(colorId: number): string {
  return `Ca ${colorId + 1}`;
}
