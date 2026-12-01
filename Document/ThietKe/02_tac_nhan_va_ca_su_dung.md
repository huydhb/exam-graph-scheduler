# 02 — Tác nhân & Ca sử dụng

## 1. Tác nhân

| Tác nhân | Mô tả | Ca sử dụng chính |
| :--- | :--- | :--- |
| **Cán bộ khảo thí (CBKT)** | Người chuẩn bị dữ liệu, chạy thuật toán và hoàn thiện lịch thi | UC01–UC11, UC14 |
| **Sinh viên (SV)** | Người tra cứu lịch thi cá nhân | UC12, UC13, UC14 |

## 2. Sơ đồ ca sử dụng

```mermaid
flowchart LR
    CB["Cán bộ khảo thí"]
    SV["Sinh viên"]

    subgraph APP["ExamGraph"]
        direction TB
        subgraph D["Chuẩn bị"]
            UC01(["UC01 Nhập dữ liệu từ file"])
            UC02(["UC02 Tạo bài toán mẫu / ngẫu nhiên"])
            UC03(["UC03 Thiết lập kỳ thi"])
        end
        subgraph X["Xếp lịch & Phân tích"]
            UC04(["UC04 Xem đồ thị xung đột"])
            UC05(["UC05 Chạy thuật toán tô màu"])
            UC06(["UC06 Xem mô phỏng từng bước"])
            UC07(["UC07 Xem cận dưới số ca"])
            UC08(["UC08 Tự xếp lịch"])
            UC08a(["UC08a Kiểm tra lịch"])
            UC08b(["UC08b Xin gợi ý"])
            UC08c(["UC08c Kiểm tra xếp được trong K ca"])
            UC09(["UC09 So sánh thuật toán"])
            UC09a(["UC09a Thử thứ tự ngẫu nhiên"])
        end
        subgraph L["Lịch thi"]
            UC10(["UC10 Xem & chỉnh lịch thi"])
            UC10a(["UC10a Phân phòng"])
            UC11(["UC11 Xuất Excel"])
            UC12(["UC12 Tra cứu lịch cá nhân"])
            UC13(["UC13 Xuất .ics + QR"])
        end
        UC14(["UC14 Xem hướng dẫn"])
    end

    CB --- UC01 & UC02 & UC03 & UC04 & UC05 & UC08 & UC09 & UC10 & UC11 & UC14
    SV --- UC12 & UC14

    UC05 -. include .-> UC04
    UC06 -. extend .-> UC05
    UC07 -. extend .-> UC04
    UC08 -. include .-> UC08a
    UC08b -. extend .-> UC08
    UC08c -. extend .-> UC08
    UC09a -. extend .-> UC09
    UC10 -. include .-> UC10a
    UC13 -. extend .-> UC12
```

## 3. Danh sách ca sử dụng

| Mã | Tên | Tác nhân | Chức năng | Mô tả ngắn |
| :---: | :--- | :--- | :---: | :--- |
| UC01 | Nhập dữ liệu từ file | CBKT | F01 | Tải Excel/CSV, xem trước, sửa lỗi, chọn làm dữ liệu hiện hành |
| UC02 | Tạo bài toán | CBKT | F10 | Chọn bộ dữ liệu mẫu hoặc sinh ngẫu nhiên |
| UC03 | Thiết lập kỳ thi | CBKT | F11 | Ca, giờ, K, phòng, khóa ca |
| UC04 | Xem đồ thị xung đột | CBKT | F02, F03, F06 | Xem đỉnh, cạnh, bậc, các cụm môn |
| UC05 | Chạy thuật toán tô màu | CBKT | F04 | Chọn Welsh–Powell hoặc DSATUR, nhận lịch theo ca |
| UC06 | Xem mô phỏng từng bước | CBKT | F07 | Phát lại thuật toán, đọc giải thích từng bước |
| UC07 | Xem cận dưới số ca | CBKT | F13 | Xem clique lớn nhất, biết lịch đã tối ưu chưa |
| UC08 | Tự xếp lịch | CBKT | F12 | Kéo thả môn vào ca |
| UC08a | Kiểm tra lịch | CBKT | F12 | Phát hiện môn trùng ca, môn chưa xếp |
| UC08b | Xin gợi ý | CBKT | F12 | Nhận môn nên xếp tiếp và ca đề xuất |
| UC08c | Kiểm tra xếp được trong K ca | CBKT | F12, F13 | Kết luận Được / Không / Chưa kết luận |
| UC09 | So sánh thuật toán | CBKT | F08 | Số ca, thời gian, số phòng của hai thuật toán |
| UC09a | Thử thứ tự ngẫu nhiên | CBKT | F14 | Biểu đồ phân bố số ca |
| UC10 | Xem & chỉnh lịch thi | CBKT | F09 | Lưới Ngày × Ca × Phòng, kéo đổi ca có kiểm tra |
| UC10a | Phân phòng | Hệ thống | F05 | Xếp môn vào phòng theo sức chứa |
| UC11 | Xuất Excel | CBKT | F09 | Tải lịch thi và danh sách phòng |
| UC12 | Tra cứu lịch cá nhân | SV | F09 | Nhập MSSV, xem các môn, ngày giờ, phòng |
| UC13 | Xuất `.ics` + QR | SV | F15 | Đưa lịch vào ứng dụng lịch, mở nhanh bằng QR |
| UC14 | Xem hướng dẫn | CBKT, SV | — | Đọc cách sử dụng |

## 4. Đặc tả các ca sử dụng chính

### UC05 + UC06 — Chạy thuật toán và xem mô phỏng

| Mục | Nội dung |
| :--- | :--- |
| Tác nhân | Cán bộ khảo thí |
| Điều kiện trước | Đã có dữ liệu hiện hành (UC01 hoặc UC02) |
| Luồng chính | 1. Mở trang Đồ thị & Mô phỏng. 2. Chọn thuật toán, bấm **Chạy**. 3. Hệ thống dựng đồ thị, tô màu, trả lịch và nhật ký. 4. Đồ thị đổi màu theo ca, hiện số ca thuật toán dùng. 5. CBKT bấm **Phát** hoặc **Tiếp theo** để xem từng bước, đọc bảng $d_{sat}$ và lời giải thích. |
| Luồng thay thế | 2a. Có môn bị khóa ca mâu thuẫn (hai môn trùng SV khóa cùng ca) → báo lỗi, mở trang Thiết lập. |
| Điều kiện sau | Lần chạy được lưu; có thể dùng cho Lịch thi và So sánh |

### UC08 — Tự xếp lịch

| Mục | Nội dung |
| :--- | :--- |
| Tác nhân | Cán bộ khảo thí |
| Điều kiện trước | Có dữ liệu hiện hành, đã đặt K |
| Luồng chính | 1. Mở trang Tự xếp lịch. 2. Kéo từng môn vào một ca. 3. Hệ thống tô đỏ ngay các môn trùng sinh viên cùng ca (UC08a). 4. Khi cần, bấm **Gợi ý** (UC08b) và **Áp dụng gợi ý**. 5. Bấm **Kiểm tra** để xem lịch hợp lệ chưa và có xếp được trong K ca không (UC08c). 6. Hoàn thành khi mọi môn đã xếp, không xung đột. |
| Luồng thay thế | 4a. Đang có xung đột → gợi ý ưu tiên cách sửa xung đột. 4b. Không còn ca trống ≤ K → gợi ý đổi chỗ một môn hoặc mở thêm ca. |
| Điều kiện sau | Có thể lưu lịch tự xếp làm lịch thi |

### UC12 + UC13 — Tra cứu lịch cá nhân và xuất `.ics`

| Mục | Nội dung |
| :--- | :--- |
| Tác nhân | Sinh viên |
| Điều kiện trước | Đã có lịch thi |
| Luồng chính | 1. Mở trang Lịch thi (hoặc quét QR). 2. Nhập MSSV. 3. Hệ thống hiện các môn của SV: ngày, giờ, phòng. 4. SV bấm **Thêm vào lịch** để tải file `.ics`. |
| Luồng thay thế | 2a. MSSV không tồn tại → "Không tìm thấy sinh viên". 3a. Chưa có lịch → "Chưa có lịch thi". |
| Điều kiện sau | Lịch thi xuất hiện trong ứng dụng lịch của SV |
