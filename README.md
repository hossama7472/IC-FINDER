# IC Finder (Production-Oriented Starter)

Bilingual (Arabic + English) paid web platform for E-WASTE mobile board IC identification.

## What is implemented

- **Secure auth** (phone + password, OTP flow, JWT)
- **Inactive by default** after signup
- **Manual payment approval flow** (pending/approved/rejected)
- **Admin-only activation via payment decision**
- **IC recognition endpoint** gated for active users only
- **OCR extraction pipeline** for board and reference images
- **Fuzzy + exact matching** with confidence status
- **`ic_reference` table** as source-of-truth storage
- **Admin APIs** for users/payments/IC/settings
- **Arabic/English mobile-first frontend** served at `/`

## Quick start (show me the project)

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Then open:

- UI: `http://localhost:8000/`
- API docs: `http://localhost:8000/docs`
- Health: `http://localhost:8000/health`

Create initial admin:

```bash
python create_admin.py
```

Admin default login for bootstrap only:

- Phone: `+10000000000`
- Password: `Admin@12345`

## Run tests

```bash
cd backend
pytest -q
```

## Critical production notes

1. Integrate a real SMS provider (Twilio/MessageBird) in `send_otp`.
2. Move from SQLite to PostgreSQL.
3. Add object storage (S3-compatible) for screenshots/images.
4. Add rate-limits, WAF, audit logs, and background workers.
5. Add supervised QA review for OCR-imported IC rows before publishing.

## API overview

- `POST /api/v1/auth/signup`
- `POST /api/v1/auth/otp/send`
- `POST /api/v1/auth/otp/verify`
- `POST /api/v1/auth/login`
- `POST /api/v1/payments/submit`
- `POST /api/v1/recognition/scan` (active users only)
- `GET /api/v1/admin/users`
- `GET /api/v1/admin/payments`
- `POST /api/v1/admin/payments/{id}/decision`
- `POST /api/v1/admin/ic-reference`
- `POST /api/v1/admin/ic-reference/import-images`
- `PUT /api/v1/admin/settings/subscription-price`

## Awaiting your reference images

As requested: once you upload verified reference images, they can be processed via
`/api/v1/admin/ic-reference/import-images`, then reviewed/validated by admin before go-live.
