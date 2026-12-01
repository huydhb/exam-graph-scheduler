# F08 – So sánh thuật toán

| Mục | Nội dung |
| :--- | :--- |
| **Trang** | So sánh (`/benchmark`) |
| **Phụ trách** | Quân (đo đạc, API), Nhật (biểu đồ, giao diện), Hiếu (lấy số liệu cho Bảng 4.2) |
| **Ưu tiên** | Cao — bằng chứng cho phần phản biện |
| **Liên quan** | F04, F05, F10 (bộ dữ liệu), F14 (biểu đồ thứ tự ngẫu nhiên) |

## 1. Mục tiêu

Đặt Welsh–Powell và DSATUR cạnh nhau **trên cùng bộ dữ liệu và cùng thiết lập** để trả lời bằng số liệu: thuật toán nào dùng ít ca hơn, chạy nhanh hơn, và vì sao nhóm không chọn cách khác.

## 2. Chỉ số so sánh

| Chỉ số | Cách đo |
| :--- | :--- |
| Số ca thuật toán dùng | Từ kết quả F04 |
| Thời gian chạy (ms) | `time.perf_counter()`, **chạy riêng không ghi nhật ký**, lặp 5 lần lấy trung vị; tách hẳn khỏi thời gian animation |
| Số phòng sử dụng | Từ kết quả F05: tách **số phòng dùng đồng thời lớn nhất trong 1 ca** (`peak_rooms`) và tổng lượt gán phòng (`total_allocations`) |
| Số SV thi > N môn/ngày | Từ lịch sau khi quy đổi ca → ngày, theo `max_exams_per_day` ở F11 (mặc định 2) |
| Thông tin bộ dữ liệu | Số môn, số SV, số cạnh, mật độ |
| Cận dưới $\omega(G)$ | Từ F13, để biết thuật toán nào đã tối ưu |

## 3. Luồng sử dụng

1. Chọn bộ dữ liệu (Nhỏ, Vừa, Lớn, Bẫy, hoặc bộ đã nhập) → bấm **So sánh**.
2. Backend chạy cả hai thuật toán, trả số liệu.
3. Giao diện hiện bảng + biểu đồ cột; dòng kết luận tự sinh, ví dụ: *"Trên bộ Bẫy, DSATUR dùng 2 ca, Welsh–Powell dùng 4 ca. DSATUR đạt cận dưới nên đã tối ưu."*
4. Nút **Chạy cả 4 bộ** → bảng tổng hợp cho Bảng 4.2 của báo cáo; nút **Sao chép bảng** / **Xuất CSV**.

## 4. Dữ liệu & API

`GET /api/benchmark?dataset=counterexample`:

```json
{
  "dataset": { "id": "counterexample", "vertices": 8, "students": 80, "edges": 12, "density": 0.4286 },
  "lower_bound": 2,
  "results": [
    { "algorithm": "welsh_powell", "colors_used": 4, "execution_time_ms": 0.03, "peak_rooms": 2, "total_allocations": 8, "heavy_students": 0, "is_valid": true },
    { "algorithm": "dsatur",       "colors_used": 2, "execution_time_ms": 0.05, "peak_rooms": 4, "total_allocations": 8, "heavy_students": 0, "is_valid": true }
  ]
}
```

*(Số liệu trên chỉ là ví dụ định dạng; số thật lấy khi chạy.)*

## 5. Mục "Vì sao không chọn cách khác" (hiển thị trên trang)

| Cách khác | Vì sao không chọn |
| :--- | :--- |
| Vét cạn / quay lui | Cho số ca nhỏ nhất nhưng thời gian tăng theo hàm mũ; bài toán NP-khó, không chạy nổi với 150 môn |
| Tô tham lam theo thứ tự nhập | Nhanh nhưng số ca phụ thuộc thứ tự, thường tốn ca hơn (minh chứng: F14) |
| Xếp tay bằng Excel | Dễ sót trùng, mỗi lần đổi dữ liệu phải làm lại |
| Dùng thư viện NetworkX | Không xem được từng bước nên không trực quan hóa, không giải thích được thuật toán |

## 6. Tiêu chí hoàn thành

- [ ] Hai thuật toán chạy trên cùng dữ liệu, cùng thiết lập.
- [ ] Thời gian đo không bao gồm ghi nhật ký và vẽ giao diện.
- [ ] Bộ Bẫy cho kết quả DSATUR < Welsh–Powell.
- [ ] Số liệu 4 bộ dữ liệu xuất ra được để đưa vào báo cáo.
