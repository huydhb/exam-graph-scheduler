/**
 * Nội dung trang Hướng dẫn. Tách riêng khỏi giao diện để Vinh chỉnh câu chữ mà không phải sửa code React.
 */

export interface GuideStep { title: string; text: string; to: string; action: string }

export const guideSteps: GuideStep[] = [
  { title: '1. Nạp dữ liệu', text: 'Chọn bộ Nhỏ trong danh sách bộ dữ liệu hoặc tải tệp đăng ký thi.', to: '/datasets', action: 'Mở Dữ liệu' },
  { title: '2. Kiểm tra thiết lập', text: 'Đặt giờ thi, danh sách phòng, giới hạn K và ca cố định.', to: '/settings', action: 'Mở Thiết lập' },
  { title: '3. Chạy thuật toán', text: 'Chọn DSATUR hoặc Welsh–Powell rồi phát mô phỏng từng bước.', to: '/graph', action: 'Mở Đồ thị' },
  { title: '4. Kiểm tra và xuất lịch', text: 'Xem thời khóa biểu, tra cứu MSSV hoặc tải Excel và .ics.', to: '/timetable', action: 'Mở Lịch thi' },
];

export interface FaqItem { question: string; answer: string; openByDefault: boolean }

export const faqItems: FaqItem[] = [
  { question: 'Khi nào hai môn bị xung đột?', answer: 'Khi có ít nhất một sinh viên đăng ký cả hai môn và chúng được xếp cùng ca.', openByDefault: true },
  { question: 'Bậc bão hòa là gì?', answer: 'Số màu phân biệt đã xuất hiện ở các đỉnh kề được tô.', openByDefault: true },
  { question: 'Khi nào biết lịch đã dùng ít ca nhất?', answer: 'Khi số ca đang dùng bằng cận dưới xác lập từ một clique.', openByDefault: true },
  { question: 'Xuất lịch cá nhân ở đâu?', answer: 'Mở trang Lịch thi, chọn tab Lịch cá nhân, tra cứu theo MSSV rồi bấm Thêm vào lịch để tải tệp .ics hoặc xem mã QR.', openByDefault: false },
];
