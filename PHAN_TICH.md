# Phân tích và thiết kế: lịch hẹn Vinmec

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem lịch hẹn** (`snapshot()`) | Chọn `"1"` (`str`) ở menu chính | In danh sách lịch theo thứ tự `(giờ, mã)` tăng dần, mỗi dòng `<stt>. <HH:MM> \| <MÃ>` (ví dụ `1. 07:45 \| VM1002`, cùng giờ thì mã nhỏ đứng trước như `VM1001` trước `VM1004`). | Lịch trống: in `Không còn lịch hẹn`. Không làm thay đổi dữ liệu gốc do `snapshot()` trả bản sao. |
| **2. Thêm lịch hẹn** (`add(code, time_text)`) | Chọn `"2"`, nhập `Mã hẹn` (`str`, không phân biệt hoa/thường, tự cắt khoảng trắng) và `Giờ khám (HH:MM)` (`str`) | In `Đã thêm, đứng thứ <k> trong lịch` (`k` đếm từ 1, kể cả khi chèn vào giữa nhóm cùng giờ). | Mã sai dạng (`VN1008`, `VM12`...): `Lỗi: Mã hẹn phải có dạng VM và 4 chữ số`. Mã trùng (`vm1001`, `VM1001`): `Lỗi: Mã hẹn đã có: <MÃ>`. Giờ sai định dạng hoặc ngoài `07:00`–`17:00` (`17:30`, `06:59`, `08:61`): `Lỗi: Giờ khám phải có dạng HH:MM từ 07:00 đến 17:00`. |
| **3. Gọi bệnh nhân tiếp theo** (`pop_next()`) | Chọn `"3"` (`str`) | Lấy lịch sớm nhất khỏi lịch hẹn và in `Mời bệnh nhân <MÃ> (hẹn <HH:MM>)` (ví dụ `Mời bệnh nhân VM1005 (hẹn 07:00)`). | Lịch đang trống: `Lỗi: Không còn lịch hẹn` (chương trình không dừng). |
| **4. Chọn giải pháp** (`switch(schedule, which)`) | Chọn `"4"`, nhập ở menu phụ `"1"` hoặc `"2"` (`str`) | Tạo đối tượng `ScheduleV1` hoặc `ScheduleV2` mới chứa nguyên lịch và tập mã hiện có, in `Đang dùng giải pháp <1\|2>`. | Nhập khác `"1"`/`"2"` (ví dụ `"3"`, `""`): `Lỗi: Giải pháp phải là 1 hoặc 2`; giữ nguyên giải pháp và dữ liệu đang dùng. |
| **5. Đo so sánh hai giải pháp** (`benchmark()`) | Chọn `"5"` (`str`) | In bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` cho `n = 100, 200, 400` với dữ liệu ngẫu nhiên cố định hạt giống `7`. | Không làm thay đổi lịch hẹn hiện tại của người dùng (tạo lịch mới tách biệt khi đo). |
| **6. Thoát** | Chọn `"6"` (`str`) | In `Tạm biệt!` và kết thúc chương trình sạch sẽ. | Nhập lựa chọn menu chính không thuộc `1`–`6` (ví dụ `"0"`, `"9"`, `"abc"`): in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` và quay lại menu chính. |

## 2. Luồng chương trình

Chương trình CLI trong `main.py` hoạt động theo vòng lặp menu không bị ngắt bởi lỗi nhập liệu:

```text
B1. Khởi tạo schedule = make_schedule()  # mặc định ScheduleV2 với 4 lịch mẫu
    Đặt active_solution = "2"

B2. Lặp vô hạn:
    a) Gọi show_menu() để in 6 chức năng.
    b) Đọc lựa chọn choice từ bàn phím (strip khoảng trắng).
       Nếu gặp EOF thì in "Tạm biệt!" và thoát vòng lặp.
    c) Rẽ nhánh theo choice:
       - "1": Lấy items = schedule.snapshot().
              Nếu rỗng -> in "Không còn lịch hẹn".
              Ngược lại -> duyệt từ 1, in "<stt>. <giờ> | <mã>".
       - "2": Đọc code và time_text.
              Trong khối try: gọi position = schedule.add(code, time_text),
                              in "Đã thêm, đứng thứ <position> trong lịch".
              Nếu bắt được ValueError e -> in "Lỗi: <e>".
       - "3": Trong khối try: gọi (time_text, code) = schedule.pop_next(),
                              in "Mời bệnh nhân <code> (hẹn <time_text>)".
              Nếu bắt được ValueError e -> in "Lỗi: <e>".
       - "4": In menu phụ (giải pháp 1 / giải pháp 2), đọc sub_choice.
              Trong khối try: gọi schedule = switch(schedule, sub_choice),
                              cập nhật active_solution = sub_choice,
                              in "Đang dùng giải pháp <active_solution>".
              Nếu bắt được ValueError e -> in "Lỗi: <e>".
       - "5": Gọi rows = benchmark().
              In tiêu đề "n | giải pháp 1 (ms) | giải pháp 2 (ms)"
              và từng dòng "<n> | <ms1:.1f> | <ms2:.1f>".
       - "6": In "Tạm biệt!" và thoát vòng lặp.
       - Khác: In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.".
```

## 3. Hai giải pháp: ý tưởng, hình, mã giả

Cả hai lớp đều lưu lịch dạng danh sách các cặp `(giờ, mã)` theo thứ tự tăng dần (`tuple` so sánh `giờ` trước, cùng giờ so sánh `mã`), kèm tập `self._codes` (`set`) để kiểm tra trùng mã trong $O(1)$ và dùng chung hàm `_validate(code, time_text)` nhằm bảo đảm cùng thứ tự kiểm tra và cùng thông báo lỗi.

### Giải pháp 1 (`ScheduleV1`): Thêm vào cuối rồi sắp xếp lại cả lịch bằng Selection Sort

**Ý tưởng:** Sau khi kiểm tra hợp lệ, nối lịch mới `(giờ, mã)` vào cuối danh sách `self._items`, rồi chạy thuật toán **Selection Sort** trên toàn bộ danh sách để sắp lại theo thứ tự tăng dần. Cuối cùng tìm lại vị trí của lịch vừa thêm và trả về chỉ số tính từ 1.

**Hình minh họa khi thêm `("07:00", "VM1005")` vào lịch mẫu:**
- Lịch ban đầu (4 phần tử):
  `[(07:45, VM1002), (08:30, VM1001), (08:30, VM1004), (10:15, VM1003)]`
- Bước 1 — Thêm vào cuối:
  `[(07:45, VM1002), (08:30, VM1001), (08:30, VM1004), (10:15, VM1003), (07:00, VM1005)]`
- Bước 2 — Chạy Selection Sort trên cả 5 phần tử:
  - Lượt `i = 0`: tìm nhỏ nhất là `(07:00, VM1005)` ở chỉ số `4`, đổi với chỉ số `0`:
    `[(07:00, VM1005), (08:30, VM1001), (08:30, VM1004), (10:15, VM1003), (07:45, VM1002)]`
  - Lượt `i = 1`: tìm nhỏ nhất trong `1..4` là `(07:45, VM1002)` ở chỉ số `4`, đổi với chỉ số `1`:
    `[(07:00, VM1005), (07:45, VM1002), (08:30, VM1004), (10:15, VM1003), (08:30, VM1001)]`
  - Lượt `i = 2`: tìm nhỏ nhất trong `2..4` là `(08:30, VM1001)` ở chỉ số `4`, đổi với chỉ số `2`:
    `[(07:00, VM1005), (07:45, VM1002), (08:30, VM1001), (10:15, VM1003), (08:30, VM1004)]`
  - Lượt `i = 3`: tìm nhỏ nhất trong `3..4` là `(08:30, VM1004)` ở chỉ số `4`, đổi với chỉ số `3`:
    `[(07:00, VM1005), (07:45, VM1002), (08:30, VM1001), (08:30, VM1004), (10:15, VM1003)]`
- Bước 3 — Tìm lại `("07:00", "VM1005")` ở chỉ số `0` → trả về vị trí `1`.

**Mã giả (`ScheduleV1.add`):**
```text
HÀM add(code, time_text):
    entry ← _validate(code, time_text)
    thêm entry vào cuối items; thêm entry.code vào codes
    m ← độ dài items
    FOR i từ 0 đến m - 2:
        smallest ← i
        FOR j từ i + 1 đến m - 1:
            IF items[j] < items[smallest]:
                smallest ← j
        IF smallest != i:
            đổi chỗ items[i] và items[smallest]
    Tìm chỉ số idx sao cho items[idx] == entry
    TRẢ VỀ idx + 1
```

### Giải pháp 2 (`ScheduleV2`): Tìm kiếm nhị phân rồi chèn trực tiếp đúng vị trí

**Ý tưởng:** Vì `self._items` luôn giữ nguyên thứ tự tăng dần sau mọi thao tác, không cần sắp xếp lại cả lịch. Khi có lịch mới, dùng **tìm kiếm nhị phân** (Binary Search) để xác định đúng chỉ số chèn `left` sao cho mọi phần tử trước `left` đều nhỏ hơn `entry`, sau đó gọi `self._items.insert(left, entry)` và trả về ngay `left + 1`.

**Hình minh họa khi thêm `("07:00", "VM1005")` vào lịch mẫu:**
- Lịch ban đầu (4 phần tử, đã có thứ tự):
  `[0:(07:45, VM1002), 1:(08:30, VM1001), 2:(08:30, VM1004), 3:(10:15, VM1003)]`
- Bước 1 — Tìm kiếm nhị phân với `entry = ("07:00", "VM1005")`:
  - Khởi đầu: `left = 0, right = 4`.
  - Lần 1: `mid = 2`, so `("08:30", "VM1004") < ("07:00", "VM1005")` → Sai → `right = 2`.
  - Lần 2: `mid = 1`, so `("08:30", "VM1001") < ("07:00", "VM1005")` → Sai → `right = 1`.
  - Lần 3: `mid = 0`, so `("07:45", "VM1002") < ("07:00", "VM1005")` → Sai → `right = 0`.
  - Dừng vì `left == right == 0` (chỉ tốn **3 phép so sánh**).
- Bước 2 — Chèn vào chỉ số `0`:
  `[(07:00, VM1005), (07:45, VM1002), (08:30, VM1001), (08:30, VM1004), (10:15, VM1003)]`
- Bước 3 — Trả về ngay `left + 1 = 1` (không phải tìm lại).

**Mã giả (`ScheduleV2.add`):**
```text
HÀM add(code, time_text):
    entry ← _validate(code, time_text)
    left ← 0
    right ← độ dài items
    WHILE left < right:
        mid ← (left + right) // 2
        IF items[mid] < entry:
            left ← mid + 1
        ELSE:
            right ← mid
    chèn entry vào items tại vị trí left
    thêm entry.code vào codes
    TRẢ VỀ left + 1
```

## 4. Số phép so sánh mỗi lần thêm

Gọi $n$ là số lịch hẹn hiện có trong danh sách **trước khi thêm** (sau khi thêm danh sách có $n + 1$ phần tử):

- **Giải pháp 1 (`ScheduleV1.add`):**
  - Vòng lặp Selection Sort trên $n + 1$ phần tử luôn thực hiện đúng:
    $$C_1(n) = n + (n - 1) + \dots + 1 = \frac{n(n + 1)}{2} = \Theta(n^2)$$
    phép so sánh giá trị (cộng thêm từ $1$ đến $n + 1$ phép so sánh để tìm lại chỉ số trả về).
  - Nếu thêm liên tiếp $N$ lịch hẹn từ danh sách rỗng, tổng số phép so sánh tăng theo bậc ba:
    $$\sum_{k=0}^{N-1} \frac{k(k + 1)}{2} = \frac{(N - 1)N(N + 1)}{6} = \Theta(N^3)$$
- **Giải pháp 2 (`ScheduleV2.add`):**
  - Tìm kiếm nhị phân chia đôi khoảng tìm kiếm $[0, n]$ sau mỗi bước nên chỉ tốn:
    $$C_2(n) = \lceil \log_2(n + 1) \rceil \text{ (hoặc } \lfloor \log_2 n \rfloor + 1 \text{)} = \Theta(\log n)$$
    phép so sánh trong **mọi trường hợp** (ví dụ khi $n = 400$ chỉ cần $\approx 9$ phép so sánh so với `80.200` phép của Giải pháp 1; khi $n = 5.000$ chỉ cần $\approx 13$ phép so sánh).
  - Sau khi tìm ra vị trí `left`, thao tác `list.insert` không cần so sánh giá trị mà chỉ dịch chuyển tối đa $n$ (trung bình $n/2$) con trỏ phần tử trong bộ nhớ ($O(n)$ được tối ưu bằng C). Khi thêm liên tiếp $N$ lịch hẹn: tổng số phép so sánh chỉ là $O(N \log N)$ và tổng chi phí dịch chuyển là $O(N^2)$.

## 5. So sánh 5 tiêu chí và số đo

### Kết quả đo chức năng 5 (thêm `n` lịch hẹn ngẫu nhiên, hạt giống `7`)

```text
n | giải pháp 1 (ms) | giải pháp 2 (ms)
100 | 10.2 | 0.2
200 | 76.4 | 0.3
400 | 609.6 | 0.7
```

*(Kiểm chứng thêm Bẫy 4: Giải pháp 2 thêm **5.000** lịch hẹn ngẫu nhiên với hạt giống `8` chỉ mất **18,7 ms ≈ 0,02 giây**, nhanh hơn ngưỡng 2 giây hơn 100 lần; trong khi Giải pháp 1 khi tăng $n$ gấp đôi từ 100 → 200 → 400 tăng thời gian xấp xỉ $7{,}5\times$ rồi $8{,}0\times$, đúng quy luật $O(N^3)$.)*

| Tiêu chí | Giải pháp 1 (`ScheduleV1`) | Giải pháp 2 (`ScheduleV2`) |
|---|---|---|
| **Tốc độ** | Rất chậm khi lịch dài: $O(n^2)$ mỗi lần thêm, $O(N^3)$ cho $N$ lần thêm (`400` lịch mất `609,6 ms`, `5.000` lịch sẽ mất hàng phút). | Rất nhanh: $O(\log n)$ phép so sánh + $O(n)$ dịch chuyển mỗi lần thêm (`400` lịch chỉ `0,7 ms` — nhanh hơn ~900×; `5.000` lịch chỉ `18,7 ms`). |
| **Bộ nhớ** | Bộ nhớ phụ $O(1)$ cho mỗi lần `add`; tổng bộ nhớ lưu lịch + tập mã là $O(n)$. | Bộ nhớ phụ $O(1)$ cho mỗi lần `add`; tổng bộ nhớ lưu lịch + tập mã là $O(n)$ (tương đương Giải pháp 1). |
| **Độ dễ đọc** | Rất dễ hiểu vì chỉ nối cuối và gọi lại Selection Sort quen thuộc. | Ngắn gọn, sáng sủa (vòng lặp tìm kiếm nhị phân 6 dòng + `insert`), người có kiến thức cơ bản đọc hiểu ngay. |
| **Dễ bảo trì** | Dễ sửa nhưng có thêm bước dò lại vị trí sau khi sắp xếp; bất kỳ thay đổi nào vẫn phụ thuộc vào vòng lặp lồng nhau chậm. | Dễ bảo trì: kế thừa toàn bộ `_validate`, `pop_next`, `snapshot` từ `ScheduleV1`, chỉ ghi đè đúng hàm `add`; trả về ngay `left + 1`. |
| **Phù hợp bối cảnh** | Không phù hợp: bệnh viện có hàng nghìn lịch/ngày đến liên tục sẽ gây chậm trễ nghiêm trọng cho tổng đài và ứng dụng. | Rất phù hợp: tận dụng được tính chất danh sách đã có sẵn thứ tự, đáp ứng mượt mà hàng nghìn lượt đăng ký trong ngày. |

Phiên bản Python, máy đo: **Python 3.14.10**, Linux (`7.3.7-arch1-1 x86_64`), CPU **AMD Ryzen 5 7520U with Radeon Graphics**.

## 6. Lựa chọn

**Giải pháp được chọn mặc định cho hệ thống Vinmec:** **Giải pháp 2 (`ScheduleV2`)**.

**Giải thích:**
1. **Hiệu năng vượt trội đúng bản chất bài toán trực tuyến:** Lịch hẹn đến từng lượt một và danh sách hiện có luôn ở trạng thái đã sắp xếp. Việc sắp xếp lại toàn bộ danh sách như Giải pháp 1 tốn $O(N^3)$ (mới 400 lịch đã mất `609,6 ms`), còn Giải pháp 2 tận dụng thứ tự sẵn có để tìm chỗ chèn bằng tìm kiếm nhị phân chỉ trong $O(\log n)$ phép so sánh, giúp 400 lịch chỉ còn `0,7 ms` và 5.000 lịch chỉ còn `18,7 ms` (đạt xa yêu cầu `< 2 giây`).
2. **Không đánh đổi bộ nhớ hay độ phức tạp mã nguồn:** Bộ nhớ sử dụng hoàn toàn tương đương Giải pháp 1, cùng giao diện `add` / `pop_next` / `snapshot`, bảo đảm kết quả giống hệt Giải pháp 1 kể cả khi trùng giờ hoặc phát sinh lỗi, và hỗ trợ chuyển đổi linh hoạt qua `switch()`.
