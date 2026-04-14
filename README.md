# 🌻 SFL Telegram Notifier

Một bot tự động theo dõi trang trại **Sunflower Land** và gửi thông báo qua **Telegram** khi có các sự kiện quan trọng.

## ✨ Tính Năng

- 🚀 **Theo dõi trang trại** - Kiểm tra API mỗi 60 giây
- 💬 **Thông báo Telegram** - Gửi tin nhắn khi item sẵn sàng
- 🌱 **Hỗ trợ đầy đủ**:
  - 🌾 Cây trồng (Sunflower, Corn, Wheat, v.v.)
  - 🌸 Hoa (tất cả loại & màu)
  - 🐔 Động vật (Chicken, Cow, Sheep)
  - 🍄 Nấm (Mushroom)
  - 🍳 Nấu ăn, Crafting
  - 💎 VIP Chest (thứ Hai hàng tuần)
  - 🎁 Daily Rewards
  - 💕 Yêu cầu chăm sóc thú cưng
- 🔄 **Thông báo thông minh** - Tránh thông báo trùng lặp

## 🚀 Quick Start

### 1. Clone & Setup
```bash
# Copy project
cd d:\code\sfl\notisfl_py

# Tạo virtual environment
python -m venv venv
venv\Scripts\activate

# Cài dependencies
pip install -r requirements.txt
```

### 2. Cấu Hình `.env`
```bash
# Copy template
copy .env.example .env
```

Sửa file `.env`:
```env
FARM_ID=your_farm_id
API_KEY=your_api_key
TELEGRAM_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id
SFL_CHECK_INTERVAL_MS=60000
```

### 3. Kiểm Tra
```bash
python bot.py --once
```

Output:
```
[run] checked 153 items at 1776141904488
```

### 4. Chạy Bot
```bash
python bot.py
```

Output:
```
[run] checked 153 items at 1776141904488
[bot] Monitoring started. Interval: 60000ms
```

## ⚙️ Cấu Hình Chi Tiết

### `.env` File

| Biến | Ý Nghĩa | Ví Dụ |
|------|---------|-------|
| `FARM_ID` | ID trang trại Sunflower Land | `6940505xxxxxxxxx` |
| `API_KEY` | API key từ Sunflower Land | `sfl.Njk0Mxxxx...` |
| `TELEGRAM_TOKEN` | Bot token từ BotFather | `123456:ABCdef...` |
| `TELEGRAM_CHAT_ID` | Chat ID nhận thông báo | `987654321` |
| `SFL_CHECK_INTERVAL_MS` | Khoảng thời gian kiểm tra (ms) | `60000` (60 giây) |

### Làm Sao Lấy Thông Tin?

#### FARM_ID & API_KEY
1. Vào https://sunflower-land.com
2. Mở Setting → FAMID#xxxxxxx
3. Mở Setting → Deverloper Option → API Key

#### TELEGRAM_TOKEN
1. Mở Telegram, tìm **BotFather**
2. Gõ `/newbot`
3. Đặt tên bot và lấy token

#### TELEGRAM_CHAT_ID
1. Thêm bot @MissRose_bot vào group chat 
2. Gõ `/id` với bot
3. Bot sẽ gửi chat ID
![alt text]({C0A2689A-5585-46E0-9382-D1B9DEF813D6}.png)

## 📊 Workflow - Cách Bot Hoạt Động

```
┌─────────────────┐
│   Start Bot     │
│   (Every 60s)   │
└────────┬────────┘
         │
         ▼
┌─────────────────────────┐
│  Fetch API từ Sunflower │
│  Land (load_items)      │
└────────┬────────────────┘
         │
         ▼
┌─────────────────────────┐
│  Process Items:         │
│  - Tính thời gian sẵn   │
│  - Lọc theo category    │
│  - So sánh với lần trước │
└────────┬────────────────┘
         │
         ▼
┌─────────────────────────┐
│  Phát hiện item sẵn sàng│
│  (remainingSeconds <= 0)│
└────────┬────────────────┘
         │
         ▼
┌─────────────────────────┐
│  Kiểm tra event_id:     │
│  Đã gửi trước đó chưa?  │
└────────┬────────────────┘
         │
    ┌────┴────┐
    │          │
   Có        Không
    │          │
    ▼          ▼
 [Skip]    ┌──────────────────┐
           │ Gửi Telegram     │
           │ Lưu event_id     │
           └──────────────────┘
           │
           ▼
        [Done]
           │
           ▼
      [Chờ 60s]
```

### Chi Tiết Từng Bước

#### 1. **Fetch API** (`load_items`)
Bot gọi API Sunflower Land để lấy:
- 🌾 Cây trồng & lịch sử trồng
- 🌸 Hoa & thời gian phát triển
- 🐔 Động vật & thời gian thức dậy
- 🍳 Công việc nấu ăn/crafting
- 💎 VIP Chest status

#### 2. **Tính Thời Gian** (`get_time_remaining`)
Cho mỗi item, bot tính:
```
remainingSeconds = (readyTime - currentTime) / 1000
```

Nếu `remainingSeconds <= 0` → **Item sẵn sàng** ✅

#### 3. **Tạo Event ID** (`build_ready_event_id`)
Bot tạo ID duy nhất cho mỗi sự kiện:
```
event_id = "ready:flower:Purple Gladiolus:1234567"
                │       │        │             │
                │       │        │             └─ Ready time (rounded to minute)
                │       │        └──────────────── Item name
                │       └──────────────────────── Category
                └───────────────────────────────── Event type
```

#### 4. **Kiểm Tra State** (`sent_event_ids`)
- Nếu `event_id` đã tồn tại → **Skip** (tránh báo lặp)
- Nếu `event_id` mới → **Gửi Telegram** + **Lưu state**

#### 5. **Gửi Telegram**
```
🌻 Wake up, Bumpkin!
Purple Gladiolus 🌸, Red Cosmos 🌸 is ready
```

#### 6. **Lưu State** (`state.json`)
```json
{
  "sent_event_ids": {
    "ready:flower:Purple Gladiolus:1234567": 1776141904488,
    "ready:crop:Sunflower:1234567": 1776141904488
  },
  "last_run_at": 1776141904488,
  "snapshots": {
    "sick_animals": { ... },
    "completed_trades": { ... }
  }
}
```

## 📁 Cấu Trúc Project

```
notisfl_py/
├── bot.py              ← Entry point chính
├── core.py             ← Xử lý logic chính
├── constants.py        ← Hằng số (thời gian hoa, cây, v.v.)
├── utils.py            ← Hàm tiện ích
├── state.py            ← Quản lý state
├── requirements.txt    ← Dependencies
├── .env                ← Config
├── .env.example        ← Template .env
├── .gitignore          ← Git ignore rules
└── README.md           ← File này
```

## 📖 Các File Chính

### `bot.py` - Entry Point
```python
main()                  # Hàm chính, khởi động bot
check_and_notify()      # Kiểm tra & gửi thông báo
send_telegram_message() # Gửi tin nhắn Telegram
build_ready_groups()    # Nhóm items sẵn sàng
prune_sent_event_ids()  # Xóa event_id cũ (>14 ngày)
```

### `core.py` - Logic Xử Lý
```python
SFLClient.load_items()        # Fetch API & parse item
SFLClient.process_items()     # Xử lý & tính thời gian
SFLClient.get_current_*()     # Snapshot động vật, trade, v.v.

get_time_remaining()          # Tính thời gian còn lại
time_remaining_seconds()      # Helper - thời gian từ grow time
```

### `constants.py` - Hằng Số
```python
CROPS_TIMES          # Thời gian trồng cây
FRUITS_TIMES         # Thời gian trồng trái cây
FLOWERS_TIMES        # Thời gian trồng hoa (50+ loại)
GREENHOUSE_TIMES     # Thời gian nhà kính
MUSHROOMS_TIMES      # Thời gian nấm
POWER_COOLDOWN_TIMES # Cooldown power
DEFAULT_CATEGORY_FILTERS  # Filter item
```

### `utils.py` - Utility Functions
```python
normalize_ts()                  # Normalize timestamp
get_today_start_ms()            # Đầu ngày hôm nay
get_next_daily_reset_ms()       # Reset hàng ngày
get_first_monday_start_for_timestamp()  # VIP Chest time
```

## ⚙️ Tuỳ Chỉnh

### Thay Đổi Khoảng Kiểm Tra
```env
# Mặc định: 60 giây
SFL_CHECK_INTERVAL_MS=60000

# Kiểm tra mỗi 30 giây
SFL_CHECK_INTERVAL_MS=30000

# Kiểm tra mỗi 5 phút
SFL_CHECK_INTERVAL_MS=300000
```

### Enable/Disable Thể Loại Item
Sửa file `constants.py` → `DEFAULT_CATEGORY_FILTERS`:

```python
DEFAULT_CATEGORY_FILTERS = {
    "animal": True,        # 🐔 Động vật
    "flower": True,        # 🌸 Hoa
    "crop": True,          # 🌾 Cây trồng
    "mushroom": False,     # 🍄 Nấm (disable)
    "vip_chest": False,    # 💎 VIP Chest (disable)
    "daily": True,         # 🎁 Daily Rewards
    "pet": True,           # 🐱 Thú cưng
    # ... more options
}
```


## 📚 Tài Liệu Tham Khảo

- **Sunflower Land**: https://sunflower-land.com
- **Telegram Bot API**: https://core.telegram.org/bots/api
- **Python Requests**: https://requests.readthedocs.io

## 📄 License

MIT License - Tự do sử dụng & chỉnh sửa

---

**Phiên Bản**: 1.0.0  
**Cập Nhật Cuối**: April 14, 2026  
**Ngôn Ngữ**: Python 3.10+
