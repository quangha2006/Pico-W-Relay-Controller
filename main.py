import network, socket, time, sys, ujson
import uasyncio as asyncio
from machine import Pin

# ====== Cấu hình mặc định ======
RELAY_PIN = 15              # GPIO nối IN của relay
ACTIVE_LOW = True           # Đa số module relay kích mức LOW
DEFAULT_PULSE_MS = 700      # Thời gian đóng relay mặc định (ms)
MIN_MS = 50                 # Giới hạn an toàn thấp nhất
MAX_MS = 10000              # Giới hạn an toàn cao nhất

CONFIG_FILE = "config.json"
STATE = {
    "pulse_ms": DEFAULT_PULSE_MS,
    "pulse_active": False,      # true khi đang kích relay
}

# On-board LED: trên Pico W dùng tên "LED"
led = Pin("LED", Pin.OUT)
def led_on():  led.value(1)
def led_off(): led.value(0)
def led_toggle(): led.value(0 if led.value() else 1)

# ====== Khởi tạo relay ======
relay = Pin(RELAY_PIN, Pin.OUT, value=1 if ACTIVE_LOW else 0)
def set_relay(active: bool):
    if ACTIVE_LOW:
        relay.value(0 if active else 1)
    else:
        relay.value(1 if active else 0)

# ====== Config lưu/đọc ======
def load_config():
    try:
        with open(CONFIG_FILE, "r") as f:
            data = ujson.loads(f.read())
        if isinstance(data.get("pulse_ms"), int) and MIN_MS <= data["pulse_ms"] <= MAX_MS:
            STATE["pulse_ms"] = data["pulse_ms"]
            print("Loaded config:", STATE)
        else:
            print("Config invalid, using default.")
    except Exception as e:
        print("No config, using default.", e)

def save_config():
    try:
        with open(CONFIG_FILE, "w") as f:
            f.write(ujson.dumps({"pulse_ms": STATE["pulse_ms"]}))
        return True
    except Exception as e:
        print("Save config failed:", e)
        return False

# ====== HTML UI ======
def render_html():
    ms = STATE["pulse_ms"]
    active = "LOW" if ACTIVE_LOW else "HIGH"
    return f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pico W Relay</title>
<style>
  body{{font-family:system-ui,-apple-system,Segoe UI,Roboto,Arial;max-width:560px;margin:24px auto;padding:0 14px}}
  .card{{border:1px solid #ddd;border-radius:12px;padding:18px;box-shadow:0 2px 8px rgba(0,0,0,.05)}}
  h1{{font-size:1.25rem;margin:0 0 12px}}
  .row{{margin-top:10px;display:flex;gap:10px;align-items:center;flex-wrap:wrap}}
  input[type=number]{{width:120px;padding:8px;border-radius:10px;border:1px solid #ccc}}
  input[type=range]{{width:100%}}
  button{{font-size:1rem;padding:10px 14px;border-radius:10px;border:0;cursor:pointer}}
  .primary{{background:#1a73e8;color:#fff}}
  .secondary{{background:#efefef}}
  .hint{{color:#666;font-size:.9rem;margin-top:8px}}
  .ok{{color:#0a8a0a}}
  .err{{color:#c62828}}
  code{{background:#f6f8fa;padding:2px 6px;border-radius:6px}}
  .meta{{color:#333;font-size:.95rem;margin:6px 0}}
</style>
</head>
<body>
  <div class="card">
    <h1>Điều khiển Relay (Pico W)</h1>
    <div class="meta">GPIO: <code>GP{RELAY_PIN}</code> (active {active})</div>

    <div class="meta"><b>Thời gian giữ relay</b></div>
    <input type="range" id="slider" min="{MIN_MS}" max="{MAX_MS}" step="10" value="{ms}">
    <div class="row">
      <input type="number" id="ms" min="{MIN_MS}" max="{MAX_MS}" step="10" value="{ms}"> ms
      <button class="secondary" id="save">Lưu thời gian</button>
      <button class="primary" id="trigger">Kích relay</button>
    </div>

    <div class="hint" style="margin-top:12px">
      Giới hạn: {MIN_MS}–{MAX_MS} ms. LED trên board: chớp = chưa kết nối Wi-Fi, sáng = đã kết nối; tắt tạm thời khi đang kích relay.
    </div>

    <div class="hint" id="status">Sẵn sàng.</div>
  </div>

<script>
const msInput = document.getElementById('ms');
const slider = document.getElementById('slider');
const saveBtn = document.getElementById('save');
const triggerBtn = document.getElementById('trigger');
const statusEl = document.getElementById('status');

function clamp(v, lo, hi){{ return Math.max(lo, Math.min(hi, v)); }}

slider.addEventListener('input', () => {{
  msInput.value = slider.value;
}});

msInput.addEventListener('change', () => {{
  const v = clamp(parseInt(msInput.value||0,10), {MIN_MS}, {MAX_MS});
  msInput.value = v;
  slider.value = v;
}});

saveBtn.addEventListener('click', async () => {{
  const v = clamp(parseInt(msInput.value||0,10), {MIN_MS}, {MAX_MS});
  msInput.value = v; slider.value = v;
  saveBtn.disabled = true;
  statusEl.textContent = 'Đang lưu...';
  try {{
    const res = await fetch('/set?ms=' + v, {{ method: 'POST' }});
    const text = await res.text();
    if (res.ok) {{
      statusEl.innerHTML = '<span class="ok">Đã lưu:</span> ' + text;
    }} else {{
      statusEl.innerHTML = '<span class="err">Lỗi:</span> ' + text;
    }}
  }} catch (e) {{
    statusEl.innerHTML = '<span class="err">Không kết nối được.</span>';
  }} finally {{
    saveBtn.disabled = false;
  }}
}});

triggerBtn.addEventListener('click', async () => {{
  triggerBtn.disabled = true;
  statusEl.textContent = 'Đang kích...';
  try {{
    const res = await fetch('/trigger', {{ method: 'POST' }});
    const text = await res.text();
    if (res.ok) {{
      statusEl.innerHTML = '<span class="ok">Thành công:</span> ' + text;
    }} else {{
      statusEl.innerHTML = '<span class="err">Lỗi:</span> ' + text;
    }}
  }} catch (e) {{
    statusEl.innerHTML = '<span class="err">Không kết nối được.</span>';
  }} finally {{
    setTimeout(()=>{{ triggerBtn.disabled = false; }}, 500);
  }}
}});
</script>
</body>
</html>
"""

# ====== Wi-Fi ======
def connect_wifi():
    import secrets
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        print("Kết nối Wi-Fi...", secrets.WIFI_SSID)
        wlan.connect(secrets.WIFI_SSID, secrets.WIFI_PASSWORD)
        t0 = time.ticks_ms()
        while not wlan.isconnected():
            if time.ticks_diff(time.ticks_ms(), t0) > 15000:
                # cho watchdog xử lý tiếp
                print("Chưa kết nối được Wi-Fi (timeout khởi động).")
                break
            time.sleep(0.2)
    if wlan.isconnected():
        print("Đã kết nối:", wlan.ifconfig())
    return wlan

# Watchdog tự reconnect + điều khiển LED theo trạng thái Wi-Fi & relay
async def system_watchdog(wlan):
    # Nhịp chớp khi mất Wi-Fi (ms)
    BLINK_MS = 300
    import secrets
    while True:
        try:
            if STATE["pulse_active"]:
                # Đang kích relay: LED phải tắt
                led_off()
                await asyncio.sleep_ms(50)
                continue

            if wlan.isconnected():
                # Đã kết nối: LED luôn sáng
                led_on()
                await asyncio.sleep_ms(300)
            else:
                # Chưa kết nối: chớp LED và thử reconnect
                led_toggle()
                # thử reconnect nếu chưa ở trạng thái đang thử
                try:
                    wlan.disconnect()
                except:
                    pass
                wlan.connect(secrets.WIFI_SSID, secrets.WIFI_PASSWORD)
                # chờ vài nhịp xem có lên không
                for _ in range(5):
                    if wlan.isconnected():
                        print("Kết nối lại thành công:", wlan.ifconfig())
                        break
                    await asyncio.sleep_ms(BLINK_MS)
        except Exception as e:
            # tránh task chết
            print("Watchdog error:", e)
            await asyncio.sleep_ms(500)

# ====== Logic relay ======
trigger_lock = asyncio.Lock()

async def pulse_once():
    async with trigger_lock:
        STATE["pulse_active"] = True
        set_relay(True)
        try:
            # Khi kích relay: đảm bảo LED tắt (watchdog cũng sẽ giữ tắt)
            led_off()
            await asyncio.sleep_ms(STATE["pulse_ms"])
        finally:
            set_relay(False)
            STATE["pulse_active"] = False
            # Nếu Wi-Fi đã kết nối, LED sẽ được watchdog bật lại sáng;
            # nếu chưa, watchdog sẽ tiếp tục chớp.

# ====== Helpers HTTP ======
def parse_path(line: str):
    # line ví dụ: "GET /set?ms=900 HTTP/1.1"
    parts = line.split(" ")
    if len(parts) < 2:
        return "/", ""
    path = parts[1]
    if "?" in path:
        p, q = path.split("?", 1)
        return p, q
    return path, ""

def get_qs_int(qs: str, key: str, default=None):
    # qs "ms=900&a=1"
    for kv in qs.split("&"):
        if "=" in kv:
            k, v = kv.split("=", 1)
            if k == key:
                try:
                    return int(v)
                except:
                    return default
    return default

async def send_response(writer, status, content_type, body):
    reason = {200:"OK",400:"Bad Request",404:"Not Found",429:"Too Many Requests",500:"Internal Server Error"}.get(status,"OK")
    if isinstance(body, str):
        body_bytes = body.encode("utf-8")
    else:
        body_bytes = body
    hdr = (
        "HTTP/1.1 %d %s\r\n"
        "Content-Type: %s\r\n"
        "Content-Length: %d\r\n"
        "Connection: close\r\n"
        "Cache-Control: no-store\r\n"
        "\r\n"
    ) % (status, reason, content_type, len(body_bytes))
    await writer.awrite(hdr)
    await writer.awrite(body_bytes)

async def send_html(writer, status, body):
    await send_response(writer, status, "text/html; charset=utf-8", body)

async def send_text(writer, status, text):
    await send_response(writer, status, "text/plain; charset=utf-8", text)

# ====== HTTP server ======
async def handle_client(reader, writer):
    try:
        req_line = await reader.readline()
        if not req_line:
            await writer.aclose(); return
        req = req_line.decode().strip()

        # Bỏ phần header
        while True:
            line = await reader.readline()
            if not line or line == b"\r\n":
                break

        method = req.split(" ", 1)[0] if " " in req else "GET"
        path, qs = parse_path(req)

        if method == "GET" and path == "/":
            await send_html(writer, 200, render_html())

        elif path == "/trigger" and method in ("POST", "GET"):
            if trigger_lock.locked():
                await send_text(writer, 429, "Đang kích, vui lòng đợi...")
            else:
                asyncio.create_task(pulse_once())
                await send_text(writer, 200, "Relay đóng trong {} ms.".format(STATE["pulse_ms"]))

        elif path == "/set" and method in ("POST", "GET"):
            new_ms = get_qs_int(qs, "ms", None)
            if new_ms is None:
                await send_text(writer, 400, "Thiếu tham số ms")
            else:
                new_ms = max(MIN_MS, min(MAX_MS, int(new_ms)))
                STATE["pulse_ms"] = new_ms
                if save_config():
                    await send_text(writer, 200, "Đã đặt thời gian = {} ms".format(new_ms))
                else:
                    await send_text(writer, 500, "Không lưu được cấu hình")

        elif path == "/get" and method == "GET":
            await send_response(writer, 200, "application/json", ujson.dumps({"pulse_ms": STATE["pulse_ms"]}))

        else:
            await send_text(writer, 404, "Not Found")

    except Exception as e:
        try:
            await send_text(writer, 500, "Server error")
        except:
            pass
    finally:
        try:
            await writer.aclose()
        except:
            pass

async def main():
    load_config()
    # bật chớp trong lúc khởi động (chưa có Wi-Fi)
    led_off()

    wlan = connect_wifi()
    # Khởi động task watchdog (reconnect + LED)
    asyncio.create_task(system_watchdog(wlan))

    addr = socket.getaddrinfo("0.0.0.0", 80)[0][-1]
    srv = await asyncio.start_server(handle_client, addr[0], addr[1])
    if wlan.isconnected():
        ip = wlan.ifconfig()[0]
        print("Mở trình duyệt:", "http://%s/" % ip)
    print("Thời gian hiện tại:", STATE["pulse_ms"], "ms")
    try:
        await srv.wait_closed()
    except:
        pass

asyncio.run(main())
