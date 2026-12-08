/**
 * Frontend chạy được cả khi backend chưa xong: mặc định dùng dữ liệu mẫu cục bộ (mock).
 * Khi API thật đã sẵn sàng, tạo file `.env.local` với dòng `VITE_USE_MOCK=false`.
 */
export const USE_MOCK = import.meta.env.VITE_USE_MOCK !== 'false';

/**
 * Ghép đường dẫn `/api/...` với `VITE_API_BASE_URL` khi deploy frontend/backend khác tên miền
 * (Vercel → Render). Khi chạy cục bộ không đặt biến này sẽ giữ nguyên `/api/...` để đi qua Vite proxy.
 */
export function apiUrl(path: string): string {
  const base = (import.meta.env.VITE_API_BASE_URL as string | undefined)?.trim().replace(/\/+$/, '');
  if (!base) return path;
  return path.startsWith('/') ? `${base}${path}` : `${base}/${path}`;
}

/** Gọi API trả JSON; lỗi nghiệp vụ dạng `{ "detail": "..." }` được đưa thẳng vào thông báo. */
export async function requestJson<T>(url: string, init?: RequestInit): Promise<T> {
  const response = await fetch(apiUrl(url), init);
  if (!response.ok) {
    let detail = `Máy chủ trả về lỗi ${response.status}.`;
    try {
      const body = await response.json() as { detail?: unknown };
      if (typeof body.detail === 'string') detail = body.detail;
    } catch { /* thân phản hồi không phải JSON, giữ thông báo mặc định */ }
    throw new Error(detail);
  }
  return response.json() as Promise<T>;
}
