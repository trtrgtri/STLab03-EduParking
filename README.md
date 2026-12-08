# STLab03 – Unit Testing & Assertions: EduParking

Sinh viên: Trần Trọng Trí – MSSV 23110216 – Lớp 23TTH – Kiểm thử phần mềm (MTH10332)

GitHub: https://github.com/trtrgtri/STLab03-EduParking

## Cấu trúc
| File | Nội dung |
|---|---|
| `STLab03_EduParking.ipynb` | Notebook đã chạy (còn output) |
| `parking_app_v1.py` | Ứng dụng gốc v1 (có lỗi) |
| `parking_app.py` | Ứng dụng v2 sau khi sửa 4 defect |
| `test_functions.py` | Unit test REQ-01 → REQ-05 (hàm thuần) |
| `test_parking.py` | Unit test REQ-04 (check-in), REQ-06 → REQ-12 (ParkingLot) |
| `test_report.py` | Sinh Test Report (giữ nguyên của lab) |
| `test_part3.py`, `demo_review.py` | Minh chứng Phần 3 và code review Phần 4 |
| `reports/v1`, `reports/v2` | Excel, HTML, CSV, JUnit XML, chart.png, coverage.json |
| `reports/mutants_v2.csv` | Kết quả mutant trên v2 |

## Chạy lại
```bash
pip install -r requirements.txt
python -m pytest -v test_functions.py test_parking.py   # 81 test trên v2 -> 81 passed
python -m pytest -v test_part3.py                        # Phần 3 -> 6 passed, 5 xfailed
python -m pytest -v demo_review.py                       # Phần 4: CỐ Ý có 1 failed (đoạn D bản lỗi)
# Test Report v1/v2: chạy notebook STLab03_EduParking.ipynb (Bước 5 và Bước 7)
```

## Kết quả
| Phiên bản | Executed | PASS | FAIL | Pass rate | REQ covered | Line cov | Branch cov |
|---|---|---|---|---|---|---|---|
| v1 | 81 | 73 | 8 | 90.1% | 12/12 | 100.0% | 100.0% |
| v2 | 81 | 81 | 0 | 100.0% | 12/12 | 100.0% | 100.0% |

## Defect đã sửa
| ID | REQ | Lỗi | Sửa |
|---|---|---|---|
| DEF-01 | REQ-02 | Đúng 60/120 phút bị tính thêm 1 giờ | `max(1, (minutes + 59) // 60)` |
| DEF-02 | REQ-06 | Nợ đúng 100.000 vẫn được vào | `<= DEBT_LIMIT` → `< DEBT_LIMIT` |
| DEF-03 | REQ-09 | Check-in trùng bị từ chối nhưng occupied vẫn tăng | Kiểm tra ALREADY_INSIDE trước khi tăng |
| DEF-04 | REQ-12 | Phụ thu mất vé không vào doanh thu | Cộng phụ thu trước khi cộng doanh thu |

## Mutant
8/9 mutant bị kill; mutant còn sống (M9) là mutant tương đương (`hours < 1` ↔ `hours <= 0`).
