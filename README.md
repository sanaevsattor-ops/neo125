# 👶 Prenatal Skrining Tahlillar Bazasi
### Navoiy viloyati perinatal markazi uchun prenatal skrining tizimi

<p align="center">
  <img src="https://img.icons8.com/color/96/000000/pregnant.png" width="120"/>
</p>

<p align="center">
  <b>🤖 AI asosida xavf hisoblash • 13+ modul • 5 xil metod • Telegram bot</b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-3.0.0-blue.svg" />
  <img src="https://img.shields.io/badge/python-3.11+-green.svg" />
  <img src="https://img.shields.io/badge/streamlit-1.28.0-red.svg" />
  <img src="https://img.shields.io/badge/license-MIT-yellow.svg" />
</p>

---

## 📋 MUNDARIJA
- [Loyiha haqida](#-loyiha-haqida)
- [Asosiy imkoniyatlar](#-asosiy-imkoniyatlar-13-modul)
- [Xavf darajalari](#-xavf-darajalari)
- [O'rnatish](#-o‘rnatish)
- [Ishga tushirish](#-ishga-tushirish)
- [Foydalanuvchi rollari](#-foydalanuvchi-rollari)
- [Xavf hisoblash metodlari](#-xavf-hisoblash-metodlari-5-xil)
- [Modullar ro'yxati](#-modullar-ro‘yxati)
- [Telegram bot](#-telegram-bot)
- [Tarmoq konfiguratsiyasi](#-tarmoq-konfiguratsiyasi)
- [Muammolar va yechimlar](#-muammolar-va-yechimlar)
- [Git va .gitignore](#-git-va-gitignore)
- [Litsenziya](#-litsenziya)

---

## 📋 Loyiha haqida

**Prenatal Skrining Tahlillar Bazasi** – bu Navoiy viloyati perinatal markazi uchun maxsus ishlab chiqilgan, homilador ayollarning prenatal skrining tahlillarini saqlash, qayta ishlash va irsiy kasalliklar xavfini AI asosida hisoblash tizimi.

### 🎯 Maqsad:
- Homilador ayollarning 1- va 2-trimestr tahlillarini raqamlashtirish
- Daun, Edvards, Patau, Terner sindromlari xavfini aniq hisoblash
- Shifokorlar o'rtasida ma'lumot almashish (chat, izohlar)
- Telegram bot orqali bemorlarga natijalarni yuborish
- Statistik hisobotlar va tahlillar

---

## 🚀 Asosiy imkoniyatlar (13+ modul)

| Modul | Tavsif | Ruxsat |
|-------|--------|--------|
| 👥 **Homiladorlar** | Bemorlarni ro'yxatga olish, tahrirlash, qidirish | Barcha |
| 📋 **Bemor kartasi** | Har bir bemor haqida to'liq ma'lumot | Barcha |
| 1️⃣ **1-trimestr** | PAPP-A, hCG, NT (78 analiz/protokol) | Ginekolog+ |
| 2️⃣ **2-trimestr** | AFP, uE3, Inhibin A, hCG (84 analiz/protokol) | Ginekolog+ |
| 🤖 **Xavf hisoblash** | 5 xil metod (FMF, PRISCA, LifeCycle, Astraia, AI 2023) | Genetik+ |
| 📊 **Statistika** | Tumanlar, vaqt, xavf darajalari bo'yicha tahlil | Barcha |
| 📄 **Hisobotlar** | Excel, CSV, PDF, JSON eksport | Barcha |
| ❌ **Yaroqsiz namunalar** | Laboratoriya sifatini nazorat qilish | Admin/Genetik |
| 🧮 **Kalkulyator** | MoM, BMI, xavf, doza hisoblash | Barcha |
| 📝 **Eslatmalar** | Shaxsiy eslatmalar va rejalar | Barcha |
| 👨‍⚕️ **Shifokorlar uchun** | Tez qo'llanma va algoritmlar | Barcha |
| 💬 **Tarmoq chat** | Xodimlar o'rtasida muloqot (audio+fayl) | Barcha |
| ⚡ **Tez kiritish** | Tezkor ma'lumot kiritish | Ginekolog+ |
| 🔍 **Ilg'or qidirish** | Murakkab filtrlar va qidiruv | Barcha |
| 🏷️ **Teglar** | Bemorlarni teglash va guruhlash | Barcha |
| 🔔 **Ogohlantirishlar** | Muddatli tekshirishlar | Barcha |
| 🤖 **Telegram bot** | Bemorlarga natijalarni yuborish | Admin |

---

## 📊 Xavf darajalari

| Daraja | Chegara | Rang | Harakat | Kod |
|--------|---------|------|---------|-----|
| **YUQORI XAVF** | 1:100 dan yuqori | 🔴 Qizil | Invaziv diagnostika | `#f44336` |
| **O'RTA XAVF** | 1:250 - 1:100 | 🟡 Sariq | NIPT testi | `#ff9800` |
| **PAST XAVF** | 1:1000 - 1:250 | 🟢 Yashil | Kuzatuv | `#4CAF50` |
| **XAVF YO'Q** | 1:1000 dan past | 🔵 Ko'k | Oddiy kuzatuv | `#2196F3` |

### Sindromlar bo'yicha xavf chegaralari:
```python
RISK_THRESHOLDS = {
    "down_syndrome": {"high": 1/100, "medium": 1/250, "low": 1/1000},
    "edwards_syndrome": {"high": 1/100, "medium": 1/250, "low": 1/1000},
    "patau_syndrome": {"high": 1/100, "medium": 1/250, "low": 1/1000},
    "turner_syndrome": {"high": 1/100, "medium": 1/250, "low": 1/1000},
    "klinefelter_syndrome": {"high": 1/5000, "medium": 1/10000, "low": 1/20000},
    "ntd": {"high": 1/100, "medium": 1/250, "low": 1/1000}
}