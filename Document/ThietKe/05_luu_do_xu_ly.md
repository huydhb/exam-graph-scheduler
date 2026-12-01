# 05 — Lưu đồ xử lý

## 1. Quy trình tổng của một kỳ thi

```mermaid
flowchart TD
    S(["Bắt đầu"]) --> A["Đưa dữ liệu vào<br/>Nhập file (F01) hoặc chọn/sinh bộ mẫu (F10)"]
    A --> B["Thiết lập kỳ thi (F11)<br/>ca, giờ, K, phòng, khóa ca"]
    B --> C["Xem đồ thị xung đột (F02, F03, F06)"]
    C --> D{"Cách xếp lịch?"}
    D -->|"Tự động"| E["Chạy Welsh–Powell / DSATUR (F04)<br/>xem mô phỏng (F07)"]
    D -->|"Thủ công"| F["Tự xếp lịch có Kiểm tra, Gợi ý (F12)"]
    E --> G["Đánh giá: cận dưới (F13), so sánh (F08, F14)"]
    F --> G
    G --> H{"Lịch đạt yêu cầu?"}
    H -->|"Chưa"| D
    H -->|"Đạt"| I["Phân phòng (F05), xem và chỉnh lịch (F09)"]
    I --> J["Xuất Excel (F09)"]
    J --> K["Sinh viên tra cứu, tải .ics (F09, F15)"]
    K --> Z(["Kết thúc"])
```

## 2. Đưa dữ liệu vào (F01, F10)

```mermaid
flowchart TD
    S(["Trang Dữ liệu"]) --> Q{"Nguồn dữ liệu?"}
    Q -->|"Tải file"| U["Chọn .xlsx / .csv"]
    Q -->|"Bộ mẫu"| M["Chọn Nhỏ / Vừa / Lớn / Bẫy"]
    Q -->|"Sinh ngẫu nhiên"| R["Nhập số môn, số SV, mức xung đột, seed"]
    U --> V["Kiểm tra cấu trúc, từng dòng<br/>chuẩn hóa mã môn, bỏ dòng trùng"]
    V --> E{"Có lỗi nghiêm trọng?"}
    E -->|"Có"| X["Hiện lỗi theo dòng<br/>yêu cầu sửa file"] --> U
    E -->|"Không"| P["Xem trước + cảnh báo"]
    M --> P
    R --> G["Sinh dữ liệu bằng random.Random(seed)"] --> P
    P --> OK["Chọn làm bộ dữ liệu hiện hành"]
```

## 3. Chạy thuật toán và mô phỏng (F04, F07)

```mermaid
flowchart TD
    S(["Bấm Chạy"]) --> L{"Khóa ca có mâu thuẫn?"}
    L -->|"Có"| ERR["Báo lỗi, mở trang Thiết lập"]
    L -->|"Không"| G["Dựng đồ thị (F02)"]
    G --> P["Tô trước các môn bị khóa ca"]
    P --> T["Chạy thuật toán đã chọn<br/>mỗi lần gán ca ghi 1 bước nhật ký"]
    T --> V["Kiểm chứng: 0 cạnh trùng ca"]
    V --> R["Phân phòng từng ca (F05)"]
    R --> SAVE["Lưu lần chạy"]
    SAVE --> UI["Tô màu đồ thị, hiện số ca thuật toán dùng"]
    UI --> SIM{"Xem mô phỏng?"}
    SIM -->|"Có"| STEP["Phát / Tiếp theo / Quay lại<br/>bảng Bậc–d_sat–Màu + giải thích"]
    SIM -->|"Không"| END(["Xong"])
    STEP --> END
```

## 4. Tự xếp lịch — Kiểm tra & Gợi ý (F12)

```mermaid
flowchart TD
    S(["Trang Tự xếp lịch"]) --> A{"Thao tác"}
    A -->|"Kéo môn vào ca"| D["Kiểm tra tức thì môn vừa thả"]
    D --> C{"Trùng môn kề cùng ca?"}
    C -->|"Có"| RED["Tô đỏ hai môn + cạnh"] --> A
    C -->|"Không"| A
    A -->|"Gợi ý"| H1{"Đang có xung đột?"}
    H1 -->|"Có"| H2["Đề xuất chuyển 1 môn của cặp trùng nhiều SV nhất<br/>sang ca nhỏ nhất còn hợp lệ"]
    H1 -->|"Không"| H3["Chọn môn chưa xếp có d_sat lớn nhất<br/>đề xuất ca nhỏ nhất trong Ca 1..K (color_id < K) còn trống"]
    H3 --> H4{"Còn ca trống?"}
    H4 -->|"Không"| H5["Đề xuất đổi chỗ 1 môn chặn<br/>hoặc mở thêm ca"]
    H2 --> A
    H4 -->|"Có"| A
    H5 --> A
    A -->|"Kiểm tra"| K1["Liệt kê xung đột, môn chưa xếp"]
    K1 --> K2{"DSATUR ≤ K?"}
    K2 -->|"Có"| YES["Kết luận: Được (kèm lịch mẫu)"]
    K2 -->|"Không"| K3{"Clique lớn nhất > K?"}
    K3 -->|"Có"| NO["Kết luận: Không được (chỉ ra clique)"]
    K3 -->|"Không"| K4{"Đồ thị nhỏ, thử hết được?"}
    K4 -->|"Có, tìm thấy"| YES
    K4 -->|"Có, không thấy"| NO
    K4 -->|"Không"| UNK["Kết luận: Chưa kết luận được"]
```

## 5. Chỉnh lịch thi bằng kéo thả (F09)

```mermaid
flowchart TD
    S(["Kéo môn m sang ca c'"]) --> T["Kiểm tra thử (không lưu)"]
    T --> Q{"Môn kề m đang ở ca c'?"}
    Q -->|"Không"| OK["Chuyển ca, phân phòng lại ca cũ và ca c'"]
    Q -->|"Có"| W["Hiện danh sách MSSV bị trùng<br/>tô đỏ cạnh trên đồ thị"]
    W --> U{"Người dùng chọn"}
    U -->|"Hoàn tác"| BACK["Trả m về ca cũ"]
    U -->|"Vẫn giữ"| KEEP["Lưu, đánh dấu 'có xung đột'"]
    OK --> SOFT["Cập nhật cảnh báo thi dồn"]
```

## 6. So sánh thuật toán (F08, F14)

```mermaid
flowchart LR
    S(["Chọn bộ dữ liệu"]) --> R1["Chạy Welsh–Powell<br/>(không ghi nhật ký, lấy trung vị 5 lần)"]
    S --> R2["Chạy DSATUR<br/>(như trên)"]
    S --> R3["Tìm clique lớn nhất (F13)"]
    S --> R4["100 thứ tự ngẫu nhiên (F14)"]
    R1 & R2 & R3 & R4 --> T["Bảng số ca, thời gian, số phòng<br/>+ biểu đồ phân bố"]
    T --> C["Câu kết luận tự sinh<br/>+ mục 'Vì sao không chọn cách khác'"]
```

## 7. Sinh viên tra cứu lịch (F09, F15)

```mermaid
flowchart TD
    S(["Mở trang Lịch thi / quét QR"]) --> I["Nhập MSSV"]
    I --> F{"Có sinh viên?"}
    F -->|"Không"| E1["Báo 'Không tìm thấy sinh viên'"]
    F -->|"Có"| L{"Đã có lịch?"}
    L -->|"Chưa"| E2["Báo 'Chưa có lịch thi'"]
    L -->|"Rồi"| V["Hiện các môn: ngày, giờ, phòng"]
    V --> X{"Muốn lưu?"}
    X -->|"Thêm vào lịch"| ICS["Sinh file .ics (giờ UTC) và tải về"]
    X -->|"Mã QR"| QR["Hiện QR trỏ tới trang tra cứu trên link deploy"]
```

## 8. Bảng ánh xạ lưu đồ

| Lưu đồ | Ca sử dụng (file 02) | Chức năng |
| :--- | :--- | :--- |
| 1. Quy trình tổng | Toàn bộ | F01–F15 |
| 2. Đưa dữ liệu vào | UC01, UC02 | F01, F10 |
| 3. Chạy thuật toán & mô phỏng | UC04, UC05, UC06 | F02, F04, F05, F07 |
| 4. Tự xếp lịch | UC08, UC08a–c | F12, F13 |
| 5. Chỉnh lịch | UC10, UC10a | F05, F09 |
| 6. So sánh | UC07, UC09, UC09a | F08, F13, F14 |
| 7. Tra cứu lịch | UC12, UC13 | F09, F15 |
