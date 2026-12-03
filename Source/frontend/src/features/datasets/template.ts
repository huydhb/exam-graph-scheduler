/** Tạo và tải tệp đăng ký thi mẫu (.csv) ngay ở trình duyệt; toàn bộ là dữ liệu giả. */
export function downloadRegistrationTemplate(): void {
  const content = '﻿mssv,ho_ten,ma_mon,ten_mon\r\nSV0001,Nguyễn Văn An,CTDL,Cấu trúc dữ liệu\r\nSV0001,Nguyễn Văn An,LTDT,Lý thuyết đồ thị\r\nSV0002,Trần Thị Bình,CTDL,Cấu trúc dữ liệu\r\n';
  const url = URL.createObjectURL(new Blob([content], { type: 'text/csv;charset=utf-8' }));
  const link = document.createElement('a');
  link.href = url;
  link.download = 'dang-ky-thi-mau.csv';
  link.click();
  URL.revokeObjectURL(url);
}
