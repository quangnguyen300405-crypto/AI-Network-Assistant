# Quy trình xử lý mất kết nối Internet

## Bước 1: Kiểm tra vật lý
Kiểm tra dây cáp mạng, đèn tín hiệu trên cổng, công tắc Wi-Fi, thử cắm sang cổng khác.

## Bước 2: Kiểm tra cấu hình IP
Chạy `ipconfig /all` (Windows) hoặc `ip a` (Linux).
Nếu IP có dạng 169.254.x.x nghĩa là máy không nhận được địa chỉ từ DHCP.

## Bước 3: Ping gateway
`ping 192.168.1.1` (thay bằng địa chỉ gateway thật). Không thông nghĩa là lỗi mạng nội bộ.

## Bước 4: Ping Internet và DNS
`ping 8.8.8.8` thông nhưng `ping google.com` không thông nghĩa là lỗi DNS.
Khắc phục: đổi DNS sang 8.8.8.8 hoặc chạy `ipconfig /flushdns`.

## Bước 5: Xác định điểm nghẽn
Dùng `tracert google.com` (Windows) hoặc `traceroute google.com` (Linux) để xem gói tin dừng ở chặng nào.