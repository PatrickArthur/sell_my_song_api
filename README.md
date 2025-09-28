# 🎵 Sell My Song API

A **FastAPI backend** for selling digital music online with secure payments, expiring download links, and fan email subscriptions.  

This project is both a **portfolio demo of modern Python API development** and a foundation for an actual product — selling music directly to listeners.

---

## ✨ Features

- **Stripe Integration**  
  Secure checkout sessions for one-time purchases.  
  Webhook handling for payment confirmation.  

- **Tokenized Downloads**  
  Generates one-time, expiring links for purchased songs.  
  Prevents unauthorized sharing.  

- **Fan Email Collection**  
  Collect and store fan emails in Postgres.  
  Ensures validation and prevents duplicate sign-ups.  

- **Modern Python Stack**  
  Built with FastAPI, SQLAlchemy (async), Alembic migrations, and Pydantic for validation.  
  Tested with Pytest.  

---

## 🛠 Tech Stack

- **Backend**: [FastAPI](https://fastapi.tiangolo.com/)  
- **Database**: Postgres (local testing uses SQLite)  
- **ORM**: SQLAlchemy (async) + Alembic  
- **Payments**: Stripe API  
- **Auth/Tokenization**: itsdangerous (secure token signing)  
- **Testing**: Pytest + HTTPX  
- **Frontend**: React (separate repo)  

---

## 🚀 Getting Started

### 1. Clone the repo
```bash
git clone https://github.com/PatrickArthur/sell_my_song_api.git
cd sell_my_song_api/server
