# HackReaper: Intelligent Honeypot and Threat Analysis System

HackReaper is a distributed cybersecurity monitoring system designed to capture, classify, store, and visualize cyberattack activity in a safe educational lab environment.

## Main Components

- Web, SSH, and Network honeypots
- Ingestion and aggregation services
- Machine Learning classification module
- Flask backend API
- PostgreSQL database
- React/Vite threat intelligence dashboard

## Technologies Used

- Python
- Flask
- PostgreSQL
- React
- Vite
- Tailwind CSS
- Docker
- ZeroTier
- XGBoost

## Project Structure

```text
Backend-HackReaper/        Flask backend API, PostgreSQL integration, API endpoints
Dashboard-HackReaper/      React/Vite SOC-style threat intelligence dashboard
Honeypots/                 Web, SSH, and Network honeypot sensors
Ingestion-API/             API/service for receiving and normalizing honeypot logs
Aggregation-Server/        Service for grouping related malicious events into alert groups
AI-Model/                  Placeholder for AI classifier, trained model, and evaluation scripts

Backend Setup
cd Backend-HackReaper
cp .env.example .env
docker-compose up -d --build

Dashboard Setup
cd Dashboard-HackReaper
npm install
npm run dev

Authors

Fadi Abubasha
Yahia Owais
Ahmad Hassouneh
Ahmad Fawair

Supervisor: Prof. Saleh Al-Sharaeh
