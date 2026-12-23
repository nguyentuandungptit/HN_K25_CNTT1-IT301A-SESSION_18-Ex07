"""Lịch hẹn khám trong ngày của Vinmec: hai giải pháp cùng giao diện, đổi giải pháp giữa chừng, đo so sánh."""
import random
import timeit


def check_code(code):
    """Có sẵn. Mã hẹn dạng VM và 4 chữ số; trả mã viết hoa."""
    c = code.strip().upper()
    if len(c) != 6 or c[:2] != "VM" or not c[2:].isdigit():
        raise ValueError("Mã hẹn phải có dạng VM và 4 chữ số")
    return c


def check_time(text):
    """Có sẵn. Giờ khám HH:MM từ 07:00 đến 17:00."""
    t = text.strip()
    if not (len(t) == 5 and t[2] == ":" and t[:2].isdigit() and t[3:].isdigit()) or int(t[3:]) > 59 \
            or not "07:00" <= t <= "17:00":
        raise ValueError("Giờ khám phải có dạng HH:MM từ 07:00 đến 17:00")
    return t


class ScheduleV1:
    """Giải pháp 1: thêm vào cuối rồi xếp lại cả lịch. Lỗi: mã sai, mã trùng ("Mã hẹn đã có: <mã>"), giờ sai, lịch trống ("Không còn lịch hẹn")."""

    def __init__(self, items=()):
        """Khởi tạo lịch từ chuỗi cặp (giờ, mã) đã theo thứ tự khám."""
        self._items = list(items)
        self._codes = {code for _, code in self._items}

    def _validate(self, code, time_text):
        """Kiểm tra mã hẹn, trùng mã, giờ khám; trả về cặp (giờ, mã) chuẩn hóa."""
        clean_code = check_code(code)
        if clean_code in self._codes:
            raise ValueError(f"Mã hẹn đã có: {clean_code}")
        clean_time = check_time(time_text)
        return (clean_time, clean_code)

    def add(self, code, time_text):
        """Thêm lịch hẹn vào cuối rồi sắp xếp lại cả lịch bằng Selection Sort; trả vị trí (từ 1).

        Độ phức tạp mỗi lần thêm: thời gian O(n^2), bộ nhớ phụ O(1).
        """
        entry = self._validate(code, time_text)
        self._items.append(entry)
        self._codes.add(entry[1])

        n = len(self._items)
        for i in range(n - 1):
            smallest_index = i
            for j in range(i + 1, n):
                if self._items[j] < self._items[smallest_index]:
                    smallest_index = j
            if smallest_index != i:
                self._items[i], self._items[smallest_index] = (
                    self._items[smallest_index],
                    self._items[i],
                )

        for idx, item in enumerate(self._items):
            if item == entry:
                return idx + 1
        return n

    def pop_next(self):
        """Lấy ra lịch hẹn sớm nhất; trả (giờ, mã)."""
        if not self._items:
            raise ValueError("Không còn lịch hẹn")
        earliest = self._items.pop(0)
        self._codes.remove(earliest[1])
        return earliest

    def snapshot(self):
        """List (giờ, mã) theo thứ tự khám (bản chép)."""
        return list(self._items)


class ScheduleV2(ScheduleV1):
    """Giải pháp 2: cùng giao diện ScheduleV1, nhưng không được xếp lại cả lịch ở mỗi lần thêm."""

    def add(self, code, time_text):
        """Tìm vị trí chèn bằng tìm kiếm nhị phân rồi chèn trực tiếp vào lịch đã xếp; trả vị trí (từ 1).

        Độ phức tạp mỗi lần thêm: O(log n) phép so sánh, O(n) dịch chuyển bộ nhớ; bộ nhớ phụ O(1).
        """
        entry = self._validate(code, time_text)
        left = 0
        right = len(self._items)
        while left < right:
            mid = (left + right) // 2
            if self._items[mid] < entry:
                left = mid + 1
            else:
                right = mid

        self._items.insert(left, entry)
        self._codes.add(entry[1])
        return left + 1


def switch(schedule, which):
    """Tạo lịch của giải pháp which ("1" hoặc "2") với đúng dữ liệu hiện có."""
    choice = str(which).strip()
    if choice == "1":
        return ScheduleV1(schedule.snapshot())
    if choice == "2":
        return ScheduleV2(schedule.snapshot())
    raise ValueError("Giải pháp phải là 1 hoặc 2")


def make_schedule(kind=ScheduleV2):
    """Có sẵn. Lịch mẫu 4 lịch hẹn."""
    s = kind()
    for code, time in (("VM1001", "08:30"), ("VM1002", "07:45"), ("VM1003", "10:15"), ("VM1004", "08:30")):
        s.add(code, time)
    return s


def benchmark(sizes=(100, 200, 400)):
    """Mỗi n một dòng (n, ms giải pháp 1, ms giải pháp 2): thêm n lịch hẹn ngẫu nhiên (hạt giống 7)."""
    results = []
    for n in sizes:
        rng = random.Random(7)
        samples = []
        for idx in range(n):
            total_minutes = rng.randint(7 * 60, 17 * 60)
            hour, minute = divmod(total_minutes, 60)
            samples.append((f"VM{idx:04d}", f"{hour:02d}:{minute:02d}"))

        def run_v1():
            sched = ScheduleV1()
            for code, time_text in samples:
                sched.add(code, time_text)

        def run_v2():
            sched = ScheduleV2()
            for code, time_text in samples:
                sched.add(code, time_text)

        ms_v1 = timeit.timeit(run_v1, number=1) * 1000
        ms_v2 = timeit.timeit(run_v2, number=1) * 1000
        results.append((n, ms_v1, ms_v2))
    return results
