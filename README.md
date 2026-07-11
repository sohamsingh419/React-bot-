# 🤖 Telegram Unlimited Reaction Bot - Python Version

Ye bot kisi bhi Telegram post par **unlimited reactions** dene ke liye banaya gaya hai. Ye original JavaScript bot ka **improved Python version** hai.

---

## ✨ Features

- ✅ **Unlimited Reactions** - Kisi bhi Telegram post par positive/negative reactions
- ✅ **No Account Required** - Bina kisi account add kiye reactions milega
- ✅ **Channel Verification** - Users ko pehle channels join karne padenge
- ✅ **Cooldown System** - Har order ke baad 5 minute ka wait
- ✅ **Admin Panel** - Total users, total orders stats
- ✅ **Broadcast** - Sabhi users ko ek saath message bhejna
- ✅ **Auto Notifications** - Naye user/order par admin ko alert

---

## 📦 Installation

### Step 1: Requirements Install Karein

```bash
pip install -r requirements.txt
```

### Step 2: Bot Token Lein

1. Telegram par **@BotFather** search karein
2. `/newbot` command bhejein
3. Bot ka naam enter karein
4. **Bot Token** copy karein

### Step 3: Config Setup

`config.py` file ko open karke apne settings daalein:

```python
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"  # BotFather se mila token
ADMIN_ID = 7126663855              # Apna Telegram user ID
```

**Admin ID kaise pata karein?**
- @userinfobot ko message karein, aapka ID mil jayega

### Step 4: Channels Setup

```python
REQUIRED_CHANNELS = [
    -1002317376591,  # Apna channel 1 ID
    -1002327711543,  # Apna channel 2 ID
]

CHANNEL_LINKS = [
    "https://t.me/yourchannel1",
    "https://t.me/yourchannel2",
]
```

**Channel ID kaise pata karein?**
- Channel ko forward karein @userinfobot par
- Ya @getidsbot use karein

### Step 5: Bot Chalayein

```bash
python bot.py
```

---

## 🎯 Bot Commands

| Command | Description |
|---------|-------------|
| `/start` | Bot start karein |
| `/admin` | Admin panel dekhein |
| `/stats` | Statistics dekhein |
| `/cancel` | Current operation cancel karein |

---

## 📁 File Structure

```
telegram_reaction_bot/
├── bot.py              # Main bot file
├── config.py           # Settings aur configuration
├── requirements.txt    # Python dependencies
└── README.md          # Ye file
```

---

## 🔄 How It Works

1. **User `/start` karega** → Channel join check hoga
2. **"Order Reaction Now" button** → Reaction type select karega (1 ya 2)
3. **Post URL bhejega** → Bot API call karega
4. **Reaction mil jayegi!** → 5 min cooldown shuru

---

## ⚙️ API Details

Ye bot ek external API use karta hai reactions ke liye:

```
API: https://xwalletbot.shop/ISHANX/tg-reaction.php
Parameters:
  - token: API authentication token
  - url: Telegram post URL
  - type: 1 (Positive) ya 2 (Negative)
```

---

## 🚀 VPS/Server par Deploy Karna

### Using PM2 (Recommended)

```bash
# PM2 install karein
npm install -g pm2

# Python script ko PM2 se chalayein
pm2 start bot.py --name reaction-bot --interpreter python3

# Auto-start on reboot
pm2 startup
pm2 save
```

### Using Screen

```bash
screen -S reaction-bot
python3 bot.py
# Ctrl+A, D to detach
```

### Using Systemd

```bash
sudo nano /etc/systemd/system/reaction-bot.service
```

```ini
[Unit]
Description=Telegram Reaction Bot
After=network.target

[Service]
Type=simple
User=your_username
WorkingDirectory=/path/to/bot
ExecStart=/usr/bin/python3 /path/to/bot/bot.py
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable reaction-bot
sudo systemctl start reaction-bot
sudo systemctl status reaction-bot
```

---

## 📝 Important Notes

1. **Bot Token** kabhi share mat karein
2. **Admin ID** zaroor set karein
3. **Channel IDs** correct honi chahiye
4. Cooldown timer har user ke liye alag hota hai
5. Bot ko channels mein **admin** banna padta hai for membership check

---

## 🛠️ Troubleshooting

| Problem | Solution |
|---------|----------|
| Bot start nahi ho raha | Check `BOT_TOKEN` config.py mein |
| Reactions nahi aa rahi | API token check karein |
| Channel check fail | Bot ko channel mein admin banayein |
| Users ko message nahi ja raha | Bot ko unse pehle interact hone dein |

---

## 📞 Support

Koi problem ho toh contact karein: **@Ishan_ofc**

---

## 🏷️ Credits

- **Original Bot:** @Ishan_ofc
- **Python Version:** AI Assistant
