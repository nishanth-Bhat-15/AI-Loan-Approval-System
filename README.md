# AI-Based Loan Approval System

## Overview
This project is a multi-loan approval system that evaluates user eligibility 
based on financial and credit parameters.

## Features
- Supports multiple loan types:
  Quick Cash, Personal, Business, Student, Home, Others
- EMI calculation
- Risk score (0–100)
- Rule-based intelligent decision system
- Provides reasons for decisions

## Working
User inputs financial details → system calculates EMI and risk score → 
applies loan-specific rules → outputs Approved, Risky, or Rejected.

## Tech Stack
- Python
- Streamlit
- Pandas
- Scikit-learn

## How to Run
pip install -r requirements.txt  
streamlit run app.py