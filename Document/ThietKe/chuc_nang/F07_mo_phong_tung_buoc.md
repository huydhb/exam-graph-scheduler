# F07 – Mô phỏng từng bước

| Mục | Nội dung |
| :--- | :--- |
| **Trang** | Đồ thị & Mô phỏng (`/graph`) |
| **Phụ trách** | Huy (`features/simulation`), Quân (nhật ký từng bước trong F04) |
| **Ưu tiên** | Cao nhất — phần trực quan hóa ăn điểm nhất |
| **Liên quan** | F04 (nhật ký `steps`), F06 (vẽ đồ thị) |

## 1. Mục tiêu

Cho người xem thấy thuật toán chạy **từng bước**: đang xét môn nào, vì sao chọn môn đó, vì sao gán ca đó. Đây là câu trả lời trực tiếp cho yêu cầu "trực quan hóa" của giảng viên và là công cụ để cả nhóm luyện Q&A.

## 2. Nguyên tắc

- Frontend **chỉ phát lại** mảng `steps` do backend trả về; không tự chạy lại thuật toán.
- Trạng thái tại bước $i$ = áp dụng lần lượt `steps[0..i]` lên đồ thị chưa tô (nhờ vậy nút Quay lại luôn đúng).
- Hàng $d_{sat}$ trong bảng trạng thái đọc trực tiếp từ `step.dsat_snapshot` (các môn đã tô trước hoặc tại bước này hiển thị `–`), không tính lại ở trình duyệt; riêng bước khóa ca (`is_fixed = true`) gắn nhãn *"Khóa cố định"* ở cột môn đang xét để giữ bước 0 chưa tô và tổng số bước đúng $|V|$.

## 3. Thành phần giao diện

| Thành phần | Nội dung |
| :--- | :--- |
| Thanh điều khiển | Quay lại · Phát/Dừng · Tiếp theo · Tốc độ (0.5×, 1×, 2×) · thanh kéo chọn bước · "Bước i / n" |
| Chọn thuật toán | Welsh–Powell / DSATUR (đổi thuật toán → tải nhật ký mới, về bước 0) |
| Đồ thị | Môn đang xét phát sáng; các cạnh của nó làm nổi; môn vừa tô đổi màu |
| **Bảng trạng thái** | Mỗi cột một môn; hàng Bậc, $d_{sat}$, Màu; cột đang xét tô nổi |
| **Khung "Bước hiện tại"** | Môn đang xét, bậc, $d_{sat}$, danh sách môn kề kèm ca của chúng, lời giải thích (`explanation`) |

Với Welsh–Powell, hàng $d_{sat}$ thay bằng "Thứ tự theo bậc" và khung giải thích ghi "Vòng tô Ca n: môn này không kề môn nào đã có Ca n".

## 4. Lưu đồ điều khiển

```mermaid
stateDiagram-v2
    [*] --> ChuaChay: Tải nhật ký
    ChuaChay --> DangPhat: Phát
    DangPhat --> TamDung: Dừng
    TamDung --> DangPhat: Phát
    DangPhat --> KetThuc: Hết bước
    TamDung --> TamDung: Tiếp theo / Quay lại / Kéo thanh bước
    KetThuc --> TamDung: Quay lại
    KetThuc --> ChuaChay: Chạy lại
```

## 5. Tiêu chí hoàn thành

- [ ] Ví dụ 4 môn ở F04 phát đúng 4 bước, bảng $d_{sat}$ khớp bảng tay.
- [ ] Quay lại từ bước cuối về bước 0 ra đồ thị chưa tô.
- [ ] Ở mọi bước: số môn đã tô = số thứ tự bước; $d_{sat}$ mỗi môn khớp với số ca khác nhau của các môn kề đã tô.
- [ ] Có chế độ giảm chuyển động; bàn phím điều khiển được (Space, ←, →).

## 6. Câu hỏi Q&A có thể gặp

- *Tại bước này, vì sao chọn môn X mà không chọn Y?* — Đọc từ bảng: X có $d_{sat}$ lớn hơn, hoặc bằng $d_{sat}$ nhưng bậc lớn hơn.
- *Vì sao X được Ca 3 mà không phải Ca 1?* — Các môn kề X đã có Ca 1 và Ca 2.
