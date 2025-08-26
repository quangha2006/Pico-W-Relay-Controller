# Pico W Relay Controller

**English below 👇**

---

## 🇻🇳 Hướng dẫn Tiếng Việt

Chương trình này chạy trên **Raspberry Pi Pico W** (MicroPython), cho phép điều khiển **module relay** thông qua **giao diện web**.

## ✨ Tính năng

- Pico W kết nối Wi-Fi và chạy **web server** trên cổng 80.
- Giao diện web trực quan:
  - Nút **Kích relay** để đóng relay trong thời gian định sẵn.
  - Thanh trượt + ô nhập số để chỉnh **thời gian giữ relay (ms)**.
  - Nút **Lưu thời gian** để ghi cấu hình vào `config.json` (giữ lại sau khi khởi động lại).
- **LED trên board Pico W** thể hiện trạng thái:
  - **Chớp** → chưa kết nối Wi-Fi hoặc đang mất kết nối.
  - **Luôn sáng** → đã kết nối Wi-Fi và relay đang ở trạng thái nghỉ.
  - **Tắt** → trong lúc relay đang được kích.
- **Tự động thử kết nối lại Wi-Fi** khi bị rớt mạng.

## 🛠 Yêu cầu phần cứng

- Raspberry Pi Pico W.
- Module Relay 1 kênh (3.3V hoặc 5V, loại có opto cách ly càng tốt).
- Dây nối.
- Nguồn USB cấp cho Pico W.

> ⚠️ **Lưu ý an toàn:** Pico W chỉ điều khiển chân **IN** của module relay. Không được kết nối tải AC trực tiếp vào Pico. Module relay đã có mạch cách ly và transistor điều khiển.

## 📂 Cấu trúc file

- `secrets.py` — chứa thông tin Wi-Fi.
- `main.py` — chương trình chính (web server, logic relay, LED, watchdog).
- `config.json` — file tự sinh, lưu giá trị thời gian giữ relay.

## 🔧 Cài đặt

1. **Cài MicroPython** cho Pico W:
   - Nhấn giữ nút **BOOTSEL** và cắm Pico vào USB → máy tính nhận ổ `RPI-RP2`.
   - Dùng **Thonny** (menu `Tools → Options… → Interpreter → Install or update MicroPython`).
   - Chọn **Raspberry Pi Pico W**, nhấn **Install**.

2. **Kết nối với Pico bằng Thonny**:
   - Interpreter: `MicroPython (Raspberry Pi Pico)`.
   - Cổng COM (Windows) hoặc `/dev/ttyACM0` (Linux) hoặc `/dev/tty.usbmodem…` (macOS).

3. **Tạo file `secrets.py`** trên Pico:
   ```python
   WIFI_SSID = "Tên_WiFi_của_bạn"
   WIFI_PASSWORD = "Mật_khẩu_WiFi"


# Pico W Relay Controller

## English Guide

This project runs on a **Raspberry Pi Pico W** (MicroPython) and allows you to control a **relay module** through a simple **web interface**.

## ✨ Features

- Pico W connects to Wi-Fi and runs a **web server** on port 80.
- Web interface includes:
  - A **Trigger Relay** button to activate the relay for a configurable time.
  - A **slider + number input** to adjust the **relay hold time (ms)**.
  - A **Save Time** button to store the configuration in `config.json` (persisted after reboot).
- **On-board LED** indicates system state:
  - **Blinking** → not connected to Wi-Fi or connection lost.
  - **Always ON** → connected to Wi-Fi and relay is idle.
  - **OFF** → while relay is being triggered.
- **Automatic Wi-Fi reconnection** if the connection drops.

## 🛠 Hardware Requirements

- Raspberry Pi Pico W
- 1-channel Relay Module (3.3V or 5V, opto-isolated recommended)
- Jumper wires
- USB power supply for Pico W

> ⚠️ **Safety note:** The Pico only drives the **IN** pin of the relay module.  
> Do not connect AC loads directly to the Pico. Use a proper relay module with isolation.

## 📂 Project Files

- `secrets.py` — Wi-Fi credentials.
- `main.py` — main program (web server, relay logic, LED, watchdog).
- `config.json` — auto-generated file that stores relay hold time.

## 🔧 Setup

1. **Install MicroPython** on Pico W:
   - Hold the **BOOTSEL** button and plug in Pico → computer shows a drive `RPI-RP2`.
   - Use **Thonny** (`Tools → Options… → Interpreter → Install or update MicroPython`).
   - Select **Raspberry Pi Pico W**, then click **Install**.

2. **Connect Pico to Thonny**:
   - Interpreter: `MicroPython (Raspberry Pi Pico)`.
   - Serial port: COMx (Windows) / `/dev/ttyACM0` (Linux) / `/dev/tty.usbmodem…` (macOS).

3. **Create `secrets.py`** on Pico:
   ```python
   WIFI_SSID = "Your_WiFi_Name"
   WIFI_PASSWORD = "Your_WiFi_Password"
